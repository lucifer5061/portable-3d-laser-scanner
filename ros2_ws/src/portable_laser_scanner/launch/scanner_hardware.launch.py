#!/usr/bin/env python3
"""Launch the physical scanner pipeline.

Starts the LiDAR driver, vertical static transform, dual cameras, Arduino
bridge, and point-cloud accumulator. Start each piece by hand when debugging;
this file is the convenience path.
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory("portable_laser_scanner")

    lidar_port = LaunchConfiguration("lidar_port")
    lidar_baud = LaunchConfiguration("lidar_baud")
    arduino_port = LaunchConfiguration("arduino_port")
    z_offset = LaunchConfiguration("z_offset")
    pcd_path = LaunchConfiguration("pcd_path")
    start_cameras = LaunchConfiguration("start_cameras")

    sllidar_share = get_package_share_directory("sllidar_ros2")
    sllidar_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(sllidar_share, "launch", "sllidar_a1_launch.py")
        ),
        launch_arguments={
            "serial_port": lidar_port,
            "serial_baudrate": lidar_baud,
            "scan_mode": "Express",
        }.items(),
    )

    cameras_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_share, "launch", "dual_lifecam.launch.py")
        ),
        condition=IfCondition(start_cameras),
    )

    static_tf = Node(
        package="tf2_ros",
        executable="static_transform_publisher",
        name="map_to_laser",
        arguments=["0", "0", "0", "0", "-1.5708", "0", "map", "laser"],
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument("lidar_port", default_value="/dev/ttyUSB0"),
            DeclareLaunchArgument("lidar_baud", default_value="115200"),
            DeclareLaunchArgument("arduino_port", default_value="/dev/ttyUSB1"),
            DeclareLaunchArgument("z_offset", default_value="0.18"),
            DeclareLaunchArgument("pcd_path", default_value="hardware_scan.pcd"),
            DeclareLaunchArgument("start_cameras", default_value="true"),
            sllidar_launch,
            static_tf,
            cameras_launch,
            Node(
                package="portable_laser_scanner",
                executable="motor_controller",
                name="motor_controller",
                output="screen",
                parameters=[{"port": arduino_port}],
            ),
            Node(
                package="portable_laser_scanner",
                executable="scanner_hardware",
                name="scanner_hardware",
                output="screen",
                parameters=[
                    {"z_offset": z_offset, "pcd_path": pcd_path}
                ],
            ),
        ]
    )
