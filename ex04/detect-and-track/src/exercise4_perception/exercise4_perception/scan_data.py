"""Access the selected moving-camera frames and their supplied camera poses."""

from pathlib import Path

import numpy as np
import yaml
from ament_index_python.packages import get_package_share_directory

from .bag_reader import get_camera_info, image_pairs


def _package_config_path(filename):
    return Path(get_package_share_directory("exercise4_perception")) / "config" / filename


def load_scan_config(path=None):
    """Load dataset topics, scale, and selected frame indices from YAML."""
    config_path = Path(path) if path is not None else _package_config_path("object_scan_001_config.yaml")
    data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    required = {"color_topic", "depth_topic", "camera_info_topic", "depth_scale", "pair_indices"}
    missing = sorted(required.difference(data))
    if missing:
        raise ValueError(f"Scan configuration is missing: {', '.join(missing)}")
    data["pair_indices"] = tuple(int(value) for value in data["pair_indices"])
    return data


def load_scan_intrinsics(bag_path, depth_scale=None, config_path=None, camera_info_topic=None):
    """Read aligned-depth intrinsics directly from the ROS bag."""
    config = load_scan_config(config_path)
    topic = camera_info_topic or config["camera_info_topic"]
    scale = float(config["depth_scale"] if depth_scale is None else depth_scale)
    info = get_camera_info(bag_path, topic=topic)
    if info is None or len(info.k) != 9:
        raise ValueError(f"Bag does not contain {topic}")
    return {
        "width": int(info.width),
        "height": int(info.height),
        "fx": float(info.k[0]),
        "fy": float(info.k[4]),
        "cx": float(info.k[2]),
        "cy": float(info.k[5]),
        "depth_scale": scale,
        "frame_id": str(info.header.frame_id or "ee_cam_color_optical_frame"),
    }


def load_scan_poses(path=None):
    """Load the small prerecorded camera trajectory packaged with the exercise."""
    if path is None:
        path = _package_config_path("object_scan_001_camera_poses.yaml")
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    poses = np.asarray(data["poses"], dtype=np.float64).reshape(-1, 4, 4)
    return poses


def scan_frames(
    bag_path,
    limit=0,
    pose_path=None,
    config_path=None,
    color_topic=None,
    depth_topic=None,
):
    """Yield selected raw bag RGB-D frames with packaged camera poses."""
    config = load_scan_config(config_path)
    pair_indices = config["pair_indices"]
    poses = load_scan_poses(pose_path)
    if len(poses) != len(pair_indices):
        raise ValueError("Camera trajectory does not match selected bag frames")
    selected = set(pair_indices[:limit] if limit else pair_indices)
    output_index = 0
    for pair_index, (color, depth, stamp) in enumerate(
        image_pairs(
            bag_path,
            color_topic=color_topic or config["color_topic"],
            depth_topic=depth_topic or config["depth_topic"],
        )
    ):
        if pair_index not in selected:
            if pair_index > max(selected):
                break
            continue
        output_index += 1
        yield {
            "pair_index": pair_index,
            "color": color,
            "depth": depth,
            "stamp_ns": stamp,
            "pose": poses[output_index - 1],
        }
        if limit and output_index >= limit:
            break




def transform_points(points, camera_to_world):
    if not len(points):
        return np.empty((0, 3), dtype=np.float32)
    homogeneous = np.column_stack((points, np.ones(len(points), dtype=np.float32)))
    return (homogeneous @ np.asarray(camera_to_world, dtype=np.float64).T)[:, :3].astype(np.float32)
