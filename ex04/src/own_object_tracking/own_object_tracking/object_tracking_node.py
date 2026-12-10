import importlib

import cv2
import numpy as np
import rclpy

from cv_bridge import CvBridge
from geometry_msgs.msg import Point
from message_filters import Subscriber, ApproximateTimeSynchronizer
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image, CameraInfo, PointCloud2, PointField
from sensor_msgs_py import point_cloud2
from std_msgs.msg import Header
from visualization_msgs.msg import Marker, MarkerArray


BOX_EDGES = (
    (0, 1), (1, 3), (3, 2), (2, 0),
    (4, 5), (5, 7), (7, 6), (6, 4),
    (0, 4), (1, 5), (2, 6), (3, 7),
)

LIME_BGR = (0, 255, 0)
LIME_RGBA = (0.0, 1.0, 0.0, 1.0)


class ObjectTrackingNode(Node):

    def __init__(self):

        super().__init__("object_tracking_node")

        # Parameter declaration
        self.declare_parameter("algorithm_module", "workspace.scan_algorithms")
        self.declare_parameter("rgb_topic", "/camera/color/image_raw")
        self.declare_parameter("depth_topic", "/camera/aligned_depth_to_color/image_raw")
        self.declare_parameter("camera_info_topic", "/camera/color/camera_info")
        self.declare_parameter("overlay_topic", "~/overlay_image")
        self.declare_parameter("scene_cloud_topic", "~/scene_cloud")
        self.declare_parameter("masked_cloud_topic", "~/masked_cloud")
        self.declare_parameter("marker_topic", "~/markers")

        # Algorithm parameters
        self.declare_parameter("min_area", 300)
        self.declare_parameter("kernel_size", 5)
        self.declare_parameter("track_distance", 0.10)
        self.declare_parameter("max_depth", 1.5)
        self.declare_parameter("mask_stride", 3)
        self.declare_parameter("scene_stride", 8)
        self.declare_parameter("max_missed_frames", 5)

        self.algorithm_module_name = str(self.get_parameter("algorithm_module").value)

        self.algorithms = importlib.import_module(self.algorithm_module_name)
        required = (
            "make_colored_mask",
            "clean_colored_mask",
            "extract_colored_components",
            "associate_detections",
        )

        if not getattr(self.algorithms, "IMPLEMENTED", False) or not all(
            callable(getattr(self.algorithms, name, None))
            for name in required
        ):
            raise RuntimeError(
                f"Algorithm module {self.algorithm_module_name!r} "
                "is incomplete."
            )
        
        self.min_area = max(1, int(self.get_parameter("min_area").value))
        self.kernel_size = max(1, int(self.get_parameter("kernel_size").value))
        self.track_distance = float(self.get_parameter("track_distance").value)
        self.max_depth = float(self.get_parameter("max_depth").value)
        self.mask_stride = max(1, int(self.get_parameter("mask_stride").value))
        self.scene_stride = max(1, int(self.get_parameter("scene_stride").value))
        self.max_missed_frames = max(0, int(self.get_parameter("max_missed_frames").value))

        # Cam calibration parameters
        self.fx = None
        self.fy = None
        self.cx = None
        self.cy = None

        self.camera_frame = None
        self.camera_info_received = False
        camera_info_topic = self.get_parameter("camera_info_topic").value
        self.camera_info_sub = self.create_subscription(
            CameraInfo,
            camera_info_topic,
            self.camera_info_callback,
            qos_profile_sensor_data
        )

        rgb_topic = self.get_parameter("rgb_topic").value
        depth_topic = self.get_parameter("depth_topic").value

        self.rgb_sub = Subscriber(
            self,
            Image,
            rgb_topic,
            qos_profile=qos_profile_sensor_data
        )

        self.depth_sub = Subscriber(
            self,
            Image,
            depth_topic,
            qos_profile=qos_profile_sensor_data
        )

        self.sync = ApproximateTimeSynchronizer(
            [self.rgb_sub, self.depth_sub],
            queue_size=10,
            slop=0.1
        )

        self.sync.registerCallback(self.image_callback)
        self.bridge = CvBridge()

        overlay_topic = self.get_parameter("overlay_topic").value
        scene_cloud_topic = self.get_parameter("scene_cloud_topic").value
        masked_cloud_topic = self.get_parameter("masked_cloud_topic").value
        marker_topic = self.get_parameter("marker_topic").value

        self.overlay_pub = self.create_publisher(Image, overlay_topic, 2)
        self.scene_cloud_pub = self.create_publisher(PointCloud2, scene_cloud_topic, 2)
        self.mask_cloud_pub = self.create_publisher(PointCloud2, masked_cloud_topic, 2)
        self.marker_pub = self.create_publisher(MarkerArray, marker_topic, 2)

        # Tracks
        self.tracks = {}
        self.next_track_id = 0
        self.frame_count = 0

        self.get_logger().info(
            "Object tracking initialized.\n"
            f"Algorithm module: {self.algorithm_module_name}\n"
            f"RGB topic: {rgb_topic}\n"
            f"Depth topic: {depth_topic}\n"
            f"Camera info: {camera_info_topic}\n"
            f"Overlay: {overlay_topic}\n"
            f"Scene cloud: {scene_cloud_topic}\n"
            f"Masked cloud: {masked_cloud_topic}\n"
            f"Markers: {marker_topic}"
        )

    def camera_info_callback(self, msg):

        self.fx = float(msg.k[0])
        self.fy = float(msg.k[4])

        self.cx = float(msg.k[2])
        self.cy = float(msg.k[5])

        self.camera_frame = msg.header.frame_id
        self.camera_info_received = True

    @staticmethod
    def depth_to_metres(depth, encoding):

        depth = depth.astype(np.float32)
        if encoding == "16UC1":
            depth *= 0.001
        elif encoding == "32FC1":
            pass
        else:
            raise ValueError(f"Unsupported depth encoding: {encoding}")

        return depth


    def project_depth(self, depth, stride=1, mask=None):

        height, width = depth.shape
        v, u = np.mgrid[0:height:stride, 0:width:stride]
        z = depth[::stride, ::stride]
        valid = (
            np.isfinite(z)
            & (z > 0.05)
            & (z < self.max_depth)
        )

        if mask is not None:
            valid &= mask[::stride, ::stride] > 0

        u = u[valid]
        v = v[valid]
        z = z[valid]

        x = (u - self.cx) * z / self.fx
        y = (v - self.cy) * z / self.fy

        xyz = np.column_stack((x, y, z)).astype(np.float32)

        return xyz, u, v

    @staticmethod
    def cloud_message(header, xyz, rgb):

        fields = [
            PointField(
                name="x",
                offset=0,
                datatype=PointField.FLOAT32,
                count=1
            ),
            PointField(
                name="y",
                offset=4,
                datatype=PointField.FLOAT32,
                count=1
            ),
            PointField(
                name="z",
                offset=8,
                datatype=PointField.FLOAT32,
                count=1
            ),
            PointField(
                name="rgb",
                offset=12,
                datatype=PointField.FLOAT32,
                count=1
            ),
        ]

        if len(xyz) == 0:
            return point_cloud2.create_cloud(
                header, fields, []
            )

        rgb = rgb.astype(np.uint32)

        # Pack RGB values into the standard PCL RGB field.
        packed_rgb = (
            (rgb[:, 0] << 16)
            | (rgb[:, 1] << 8)
            | rgb[:, 2]
        )

        packed_rgb = packed_rgb.view(np.float32)

        points = np.column_stack((
            xyz,
            packed_rgb
        ))

        return point_cloud2.create_cloud(
            header,
            fields,
            points.tolist()
        )

    def build_detection(self, color, depth, mask):

        # Get sampled component pixels
        ys, xs = np.nonzero(
            mask[::self.mask_stride, ::self.mask_stride]
        )

        u_pixels = xs * self.mask_stride
        v_pixels = ys * self.mask_stride

        # Extract depth
        z = depth[v_pixels, u_pixels]

        valid = (
            np.isfinite(z)
            & (z > 0.05)
            & (z < self.max_depth)
        )

        u_pixels = u_pixels[valid]
        v_pixels = v_pixels[valid]
        z = z[valid]

        if len(z) < 20:
            return None

        # Project into camera coordinates
        x = (u_pixels - self.cx) * z / self.fx
        y = (v_pixels - self.cy) * z / self.fy

        xyz = np.column_stack(
            (x, y, z)
        ).astype(np.float32)

        # Robust object center
        center = np.median(
            xyz, axis=0
        ).astype(np.float32)

        # Bounding box limits
        minimum = np.percentile(
            xyz, 5, axis=0
        ).astype(np.float32)

        maximum = np.percentile(
            xyz, 95, axis=0
        ).astype(np.float32)

        # Object RGB values
        rgb = color[v_pixels, u_pixels, ::-1]

        pixels = color[mask > 0]

        median_bgr = np.median(
            pixels, axis=0
        ).astype(np.uint8)

        rgba = (
            float(median_bgr[2]) / 255.0,
            float(median_bgr[1]) / 255.0,
            float(median_bgr[0]) / 255.0,
            1.0
        )

        return {
            "mask": mask,
            "world": xyz,
            "rgb": rgb,
            "center": center,
            "minimum": minimum,
            "maximum": maximum,
            "bgr": tuple(int(v) for v in median_bgr),
            "rgba": rgba,
        }

    def update_tracks(self, detections):

        previous = {
            track_id: track["center"]
            for track_id, track in self.tracks.items()
            if track["missed"] <= self.max_missed_frames
        }

        centers = [
            detection["center"]
            for detection in detections
        ]

        assignments = self.algorithms.associate_detections(
            previous,
            centers,
            self.track_distance
        )

        # Increment missed-frame counters
        for track in self.tracks.values():
            track["missed"] += 1

        # Assign track IDs
        for detection, track_id in zip(detections, assignments):

            if track_id is None:

                track_id = self.next_track_id
                self.next_track_id += 1

                self.tracks[track_id] = {
                    "center": detection["center"],
                    "trail": [],
                    "rgba": detection["rgba"],
                    "missed": 0,
                }

            track = self.tracks[track_id]

            track["center"] = detection["center"]
            track["rgba"] = detection["rgba"]
            track["missed"] = 0

            track["trail"].append(
                detection["center"].copy()
            )

            track["trail"] = track["trail"][-60:]

            detection["track_id"] = track_id

        # Remove expired tracks
        expired = [
            track_id
            for track_id, track in self.tracks.items()
            if track["missed"] > self.max_missed_frames
        ]

        for track_id in expired:
            del self.tracks[track_id]

    def image_callback(self, rgb_msg, depth_msg):

        if not self.camera_info_received:
            return

        try:

            color = self.bridge.imgmsg_to_cv2(rgb_msg, desired_encoding="bgr8")
            depth_raw = self.bridge.imgmsg_to_cv2(depth_msg, desired_encoding="passthrough")
            depth = self.depth_to_metres(depth_raw, depth_msg.encoding)

        except Exception as error:
            self.get_logger().error(
                f"Image conversion failed: {error}"
            )

            return

        if color.shape[:2] != depth.shape[:2]:

            self.get_logger().error(
                "RGB and depth image dimensions do not match."
            )

            return

        if self.fx <= 0.0 or self.fy <= 0.0:
            return

        self.frame_count += 1

        
        # Color segmentation
        raw_mask = self.algorithms.make_colored_mask(color)

        clean_mask = self.algorithms.clean_colored_mask(raw_mask, self.kernel_size)

        component_masks = self.algorithms.extract_colored_components(clean_mask, self.min_area)

        # Detections
        detections = []

        for mask in component_masks:

            detection = self.build_detection(
                color,
                depth,
                mask
            )

            if detection is not None:
                detections.append(detection)

        # Update tracks
        self.update_tracks(detections)

        # Create message header
        frame_id = (
            rgb_msg.header.frame_id
            if rgb_msg.header.frame_id
            else self.camera_frame
        )

        header = Header(stamp=rgb_msg.header.stamp, frame_id=frame_id)

        # Get ready to publish point cloud
        scene_xyz, scene_u, scene_v = self.project_depth(
            depth,
            stride=self.scene_stride
        )

        scene_rgb = color[scene_v, scene_u, ::-1]

        scene_cloud = self.cloud_message(
            header,
            scene_xyz,
            scene_rgb
        )

        self.scene_cloud_pub.publish(scene_cloud)

        # Get ready to publish segmented point cloud
        if detections:

            object_xyz = np.concatenate([item["world"] for item in detections], axis=0)
            object_rgb = np.concatenate([item["rgb"] for item in detections], axis=0)

        else:
            object_xyz = np.empty((0, 3), dtype=np.float32)
            object_rgb = np.empty((0, 3), dtype=np.uint8)
        object_cloud = self.cloud_message(
            header,
            object_xyz,
            object_rgb
        )

        self.mask_cloud_pub.publish(object_cloud)

        # Crate RGB overlay
        overlay = color.copy()
        tint = color.copy()

        for detection in detections:

            mask = detection["mask"]
            tint[mask > 0] = detection["bgr"]

        overlay = cv2.addWeighted(
            overlay,
            0.68,
            tint,
            0.32,
            0
        )

        for detection in detections:

            mask = detection["mask"]

            x, y, width, height = cv2.boundingRect(mask)

            # Bounding box
            cv2.rectangle(
                overlay,
                (x, y),
                (x + width - 1, y + height - 1),
                LIME_BGR,
                1
            )

            # Track ID
            label = f"ID {detection['track_id']}"

            label_y = y - 5 if y >= 16 else y + 13

            cv2.putText(
                overlay,
                label,
                (x + 2, label_y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.42,
                (0, 0, 0),
                3,
                cv2.LINE_AA
            )

            cv2.putText(
                overlay,
                label,
                (x + 2, label_y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.42,
                LIME_BGR,
                1,
                cv2.LINE_AA
            )

        overlay_msg = self.bridge.cv2_to_imgmsg(
            overlay,
            encoding="bgr8"
        )

        overlay_msg.header = header

        self.overlay_pub.publish(overlay_msg)

        self.marker_pub.publish(
            self.make_markers(header, detections)
        )


    @staticmethod
    def point(values):

        return Point(
            x=float(values[0]),
            y=float(values[1]),
            z=float(values[2])
        )

    def line_marker(
        self,
        header,
        marker_id,
        namespace,
        points,
        color,
        width
    ):

        marker = Marker(
            header=header,
            ns=namespace,
            id=marker_id,
            type=Marker.LINE_STRIP,
            action=Marker.ADD
        )

        marker.scale.x = width

        (
            marker.color.r,
            marker.color.g,
            marker.color.b,
            marker.color.a
        ) = color

        marker.points = [
            self.point(value)
            for value in points
        ]

        return marker

    def make_markers(self, header, detections):

        markers = [
            Marker(
                header=header,
                action=Marker.DELETEALL
            )
        ]
        for track_id, track in self.tracks.items():

            if len(track["trail"]) > 1:

                markers.append(
                    self.line_marker(
                        header,
                        track_id,
                        "object_tracks",
                        track["trail"],
                        track["rgba"],
                        0.002
                    )
                )

        for detection in detections:

            track_id = detection["track_id"]

            minimum = detection["minimum"]
            maximum = detection["maximum"]

            corners = np.asarray([
                [x, y, z]
                for z in (minimum[2], maximum[2])
                for y in (minimum[1], maximum[1])
                for x in (minimum[0], maximum[0])
            ])

            # Bounding box
            box = Marker(
                header=header,
                ns="object_boxes",
                id=track_id,
                type=Marker.LINE_LIST,
                action=Marker.ADD
            )

            box.scale.x = 0.0015

            (
                box.color.r,
                box.color.g,
                box.color.b,
                box.color.a
            ) = LIME_RGBA

            box.points = [
                self.point(corners[index])
                for edge in BOX_EDGES
                for index in edge
            ]

            markers.append(box)

            # Object center
            sphere = Marker(
                header=header,
                ns="object_centers",
                id=track_id,
                type=Marker.SPHERE,
                action=Marker.ADD
            )

            sphere.pose.position = self.point(
                detection["center"]
            )

            sphere.pose.orientation.w = 1.0

            sphere.scale.x = 0.014
            sphere.scale.y = 0.014
            sphere.scale.z = 0.014

            (
                sphere.color.r,
                sphere.color.g,
                sphere.color.b,
                sphere.color.a
            ) = detection["rgba"]

            markers.append(sphere)

            # Track ID text
            text = Marker(
                header=header,
                ns="object_labels",
                id=track_id,
                type=Marker.TEXT_VIEW_FACING,
                action=Marker.ADD
            )

            text.pose.position = self.point(
                detection["center"] + np.array([0, 0, 0.04])
            )

            text.pose.orientation.w = 1.0

            text.scale.z = 0.025

            text.color.r = 1.0
            text.color.g = 1.0
            text.color.b = 1.0
            text.color.a = 1.0

            text.text = f"ID {track_id}"

            markers.append(text)

        return MarkerArray(markers=markers)

def main(args=None):

    rclpy.init(args=args)

    node = ObjectTrackingNode()

    try:

        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:

        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
