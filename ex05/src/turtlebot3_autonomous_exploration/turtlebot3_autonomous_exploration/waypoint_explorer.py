
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node

from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import (
    BasicNavigator,
    TaskResult
)


class WaypointExplorer(Node):

    def __init__(self):
        super().__init__('waypoint_explorer')

        self.navigator = BasicNavigator()

        self.waypoints = [
            (1.0, 0.0),
            (1.0, 1.0),
            (0.0, 1.0),
            (0.0, 0.0)
        ]

    def run(self):

        # Wait until Nav2 is active
        self.navigator.waitUntilNav2Active()

        for x, y in self.waypoints:

            goal = PoseStamped()
            goal.header.frame_id = 'map'
            goal.header.stamp = (
                self.navigator.get_clock().now().to_msg()
            )

            goal.pose.position.x = x
            goal.pose.position.y = y
            goal.pose.orientation.w = 1.0

            self.navigator.goToPose(goal)

            while not self.navigator.isTaskComplete():
                feedback = self.navigator.getFeedback()

                if feedback is not None:
                    self.get_logger().info(
                        f'Distance remaining: '
                        f'{feedback.distance_remaining:.2f} m'
                    )

            result = self.navigator.getResult()

            if result == TaskResult.SUCCEEDED:
                self.get_logger().info(
                    f'Reached waypoint ({x}, {y})'
                )
            else:
                self.get_logger().warning(
                    'Navigation failed'
                )


def main(args=None):

    rclpy.init(args=args)

    node = WaypointExplorer()

    node.run()

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()