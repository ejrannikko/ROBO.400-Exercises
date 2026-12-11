import math
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, DurabilityPolicy, ReliabilityPolicy, qos_profile_sensor_data
from geometry_msgs.msg import Twist
from nav_msgs.msg import OccupancyGrid
from sensor_msgs.msg import LaserScan
from tf2_ros import Buffer, TransformListener


class Explorer(Node):
    def __init__(self):
        super().__init__('explorer', automatically_declare_parameters_from_overrides=True)

        self.base_frame = self.get_parameter('base_frame').value
        self.max_lin = self.get_parameter('max_lin').value
        self.max_ang = self.get_parameter('max_ang').value
        self.stop_dist = self.get_parameter('stop_dist').value
        self.slow_dist = self.get_parameter('slow_dist').value
        self.min_frontier_dist = self.get_parameter('min_frontier_dist').value
        self.goal_timeout = self.get_parameter('goal_timeout').value

        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)

        map_qos = QoSProfile(depth=1,
                             durability=DurabilityPolicy.TRANSIENT_LOCAL,
                             reliability=ReliabilityPolicy.RELIABLE)
        self.create_subscription(OccupancyGrid, 'map', self.map_callback, map_qos)
        self.create_subscription(LaserScan, 'scan', self.scan_callback, qos_profile_sensor_data)

        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)

        self.map = None
        self.scan = None
        self.goal = None
        self.goal_start_time = 0.0
        self.bad_goals = []
        self.finished = False

        self.create_timer(0.1, self.control_loop)

    def map_callback(self, msg):
        self.map = msg

    def scan_callback(self, msg):
        self.scan = msg

    def get_robot_pose(self):
        try:
            t = self.tf_buffer.lookup_transform('map', self.base_frame, rclpy.time.Time())
        except Exception:
            return None
        q = t.transform.rotation
        yaw = math.atan2(2.0 * (q.w * q.z + q.x * q.y),
                         1.0 - 2.0 * (q.y * q.y + q.z * q.z))
        return t.transform.translation.x, t.transform.translation.y, yaw

    def min_range(self, from_deg, to_deg):
        # Smallest laser distance between two angles (0 deg = straight ahead)
        ranges = np.array(self.scan.ranges)
        angles = self.scan.angle_min + np.arange(len(ranges)) * self.scan.angle_increment
        angles = np.arctan2(np.sin(angles), np.cos(angles))
        mask = (angles >= math.radians(from_deg)) & (angles <= math.radians(to_deg))
        values = ranges[mask]
        values = values[np.isfinite(values) & (values > self.scan.range_min)]
        if values.size == 0:
            return 10.0
        return float(values.min())

    def find_frontier(self, rx, ry):
        info = self.map.info
        grid = np.array(self.map.data, dtype=np.int8).reshape(info.height, info.width)

        free = (grid >= 0) & (grid < 50)
        unknown = (grid == -1)

        # Free cells that touch an unknown cell
        touches_unknown = np.zeros_like(unknown)
        touches_unknown[1:, :] |= unknown[:-1, :]
        touches_unknown[:-1, :] |= unknown[1:, :]
        touches_unknown[:, 1:] |= unknown[:, :-1]
        touches_unknown[:, :-1] |= unknown[:, 1:]
        frontier = free & touches_unknown

        rows, cols = np.nonzero(frontier)
        if len(cols) == 0:
            return None

        xs = info.origin.position.x + (cols + 0.5) * info.resolution
        ys = info.origin.position.y + (rows + 0.5) * info.resolution
        dist = np.hypot(xs - rx, ys - ry)

        valid = dist > self.min_frontier_dist
        for bx, by in self.bad_goals:
            valid &= np.hypot(xs - bx, ys - by) > 0.7
        if not valid.any():
            return None

        best = np.argmin(np.where(valid, dist, np.inf))
        return float(xs[best]), float(ys[best])

    def send_cmd(self, lin, ang):
        msg = Twist()
        msg.linear.x = float(lin)
        msg.angular.z = float(ang)
        self.cmd_pub.publish(msg)

    def control_loop(self):
        if self.map is None or self.scan is None:
            return
        pose = self.get_robot_pose()
        if pose is None:
            return
        rx, ry, ryaw = pose
        now = self.get_clock().now().nanoseconds / 1e9

        # Check if current goal is done
        if self.goal is not None:
            reached = math.hypot(self.goal[0] - rx, self.goal[1] - ry) < 0.4
            timed_out = (now - self.goal_start_time) > self.goal_timeout
            if timed_out and not reached:
                self.bad_goals.append(self.goal)
                self.get_logger().warn('Goal timed out, ignoring this frontier')
            if reached or timed_out:
                self.goal = None

        # Pick a new goal
        if self.goal is None:
            self.goal = self.find_frontier(rx, ry)
            if self.goal is None:
                if not self.finished:
                    self.get_logger().info('No frontiers left, exploration finished')
                    self.finished = True
                self.send_cmd(0.0, 0.0)
                return
            self.goal_start_time = now
            self.get_logger().info('New goal: %.2f, %.2f' % self.goal)

        # Obstacle distances
        front = self.min_range(-25, 25)
        left = self.min_range(25, 90)
        right = self.min_range(-90, -25)

        # Too close: turn on the spot toward the free side
        if front < self.stop_dist:
            if left > right:
                self.send_cmd(0.0, self.max_ang)
            else:
                self.send_cmd(0.0, -self.max_ang)
            return

        # drive toward goal
        error = math.atan2(self.goal[1] - ry, self.goal[0] - rx) - ryaw
        error = math.atan2(math.sin(error), math.cos(error))
        ang = 1.5 * error
        lin = self.max_lin * max(0.0, math.cos(error))

        # Obstacle ahead: slow down and steer away
        if front < self.slow_dist:
            lin = lin * (front - self.stop_dist) / (self.slow_dist - self.stop_dist)
            if left > right:
                ang += 0.8
            else:
                ang -= 0.8

        # Stay away from side walls
        if left < 0.4:
            ang -= 0.5
        if right < 0.4:
            ang += 0.5

        ang = max(-self.max_ang, min(self.max_ang, ang))
        self.send_cmd(lin, ang)


def main():
    rclpy.init()
    node = Explorer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.send_cmd(0.0, 0.0)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()