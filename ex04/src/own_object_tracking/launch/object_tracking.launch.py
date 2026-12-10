from pathlib import Path

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration

from launch_ros.actions import Node

def generate_launch_description():

    share = Path(
        get_package_share_directory("own_object_tracking")
    )

    return LaunchDescription([

        DeclareLaunchArgument("rgb_topic", default_value="/camera/camera/color/image_raw"),
        DeclareLaunchArgument("depth_topic", default_value="/camera/camera/aligned_depth_to_color/image_raw"),
        DeclareLaunchArgument("camera_info_topic", default_value="/camera/camera/color/camera_info"),
        DeclareLaunchArgument("overlay_topic", default_value="~/overlay_image"),
        DeclareLaunchArgument("scene_cloud_topic", default_value="~/scene_cloud"),
        DeclareLaunchArgument("masked_cloud_topic", default_value="~/masked_cloud"),
        DeclareLaunchArgument("marker_topic", default_value="~/markers"),
        DeclareLaunchArgument("algorithm_module", default_value="workspace.scan_algorithms"),
        DeclareLaunchArgument("min_area", default_value="300"),
        DeclareLaunchArgument("kernel_size", default_value="5"),
        DeclareLaunchArgument("track_distance", default_value="0.10"),
        DeclareLaunchArgument("max_depth", default_value="1.5"),
        DeclareLaunchArgument("mask_stride", default_value="3"),
        DeclareLaunchArgument("scene_stride", default_value="8"),
        DeclareLaunchArgument("max_missed_frames", default_value="5"),
        DeclareLaunchArgument("rviz", default_value="true"),
        DeclareLaunchArgument("rviz_config", default_value=str(share / "config" / "scan_object_tracking.rviz")),

        Node(
            package="own_object_tracking",
            executable="object_tracking_node",
            name="object_tracking_node",
            output="screen",

            parameters=[{

                # Input topics
                "rgb_topic": LaunchConfiguration("rgb_topic"),
                "depth_topic": LaunchConfiguration("depth_topic"),
                "camera_info_topic": LaunchConfiguration("camera_info_topic"),

                # Output topics
                "overlay_topic": LaunchConfiguration("overlay_topic"),
                "scene_cloud_topic": LaunchConfiguration("scene_cloud_topic"),
                "masked_cloud_topic": LaunchConfiguration("masked_cloud_topic"),
                "marker_topic": LaunchConfiguration("marker_topic"),

                # Algorithm
                "algorithm_module": LaunchConfiguration("algorithm_module"),

                # Parameters
                "min_area": LaunchConfiguration("min_area"),
                "kernel_size": LaunchConfiguration("kernel_size"),
                "track_distance": LaunchConfiguration("track_distance"),
                "max_depth": LaunchConfiguration("max_depth"),
                "mask_stride": LaunchConfiguration("mask_stride"),
                "scene_stride": LaunchConfiguration("scene_stride"),
                "max_missed_frames": LaunchConfiguration("max_missed_frames"),

            }],
        ),

        Node(
            package="rviz2",
            executable="rviz2",
            name="rviz2_object_tracking",
            arguments=["-d", LaunchConfiguration("rviz_config")],
            condition=IfCondition(LaunchConfiguration("rviz")),
            output="screen",
        ),

    ])

