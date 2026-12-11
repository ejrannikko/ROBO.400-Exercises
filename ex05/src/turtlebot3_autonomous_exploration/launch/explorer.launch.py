from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    # Parameters
    explorer = Node(
        package='turtlebot3_autonomous_exploration',
        executable='explorer',
        output='screen',
        parameters=[{
            'use_sim_time': True,
            'base_frame': 'base_footprint',
            'max_lin': 0.22,
            'max_ang': 1.0,
            'stop_dist': 0.50,
            'slow_dist': 0.5,
            'min_frontier_dist': 0.5,
            'goal_timeout': 40.0,
        }])

    return LaunchDescription([explorer])