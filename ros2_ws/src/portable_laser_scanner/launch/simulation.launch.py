#!/usr/bin/env python3
"""Launch the full scanner simulation: Gazebo Harmonic, bridge, RViz2."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    AppendEnvironmentVariable,
    DeclareLaunchArgument,
    IncludeLaunchDescription,
)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    pkg_share = get_package_share_directory("portable_laser_scanner")
    ros_gz_sim_share = get_package_share_directory("ros_gz_sim")

    urdf_path = os.path.join(pkg_share, "urdf", "scanner.urdf.xacro")
    world_path = os.path.join(pkg_share, "worlds", "gz_world.sdf")
    rviz_path = os.path.join(pkg_share, "config", "scanner_view.rviz")
    bridge_path = os.path.join(pkg_share, "config", "gz_bridge.yaml")
    models_path = os.path.join(pkg_share, "models")

    use_rviz = LaunchConfiguration("use_rviz")
    pcd_path = LaunchConfiguration("pcd_path")

    robot_description = ParameterValue(Command(["xacro ", urdf_path]), value_type=str)

    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_gz_sim_share, "launch", "gz_sim.launch.py")
        ),
        launch_arguments={"gz_args": f"-r {world_path}"}.items(),
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "use_rviz", default_value="true", description="Start RViz2"
            ),
            DeclareLaunchArgument(
                "pcd_path",
                default_value="world_scan.pcd",
                description="Output point-cloud file",
            ),
            AppendEnvironmentVariable("GZ_SIM_RESOURCE_PATH", models_path),
            gz_sim,
            Node(
                package="robot_state_publisher",
                executable="robot_state_publisher",
                name="robot_state_publisher",
                output="screen",
                parameters=[
                    {
                        "robot_description": robot_description,
                        "use_sim_time": True,
                    }
                ],
            ),
            Node(
                package="ros_gz_sim",
                executable="create",
                name="spawn_scanner",
                output="screen",
                arguments=[
                    "-topic",
                    "robot_description",
                    "-name",
                    "motor_test_robot",
                    "-x",
                    "0.0",
                    "-y",
                    "0.0",
                    "-z",
                    "0.0",
                ],
            ),
            Node(
                package="ros_gz_bridge",
                executable="parameter_bridge",
                name="ros_gz_bridge",
                output="screen",
                parameters=[{"config_file": bridge_path}],
            ),
            Node(
                package="portable_laser_scanner",
                executable="robot_controller",
                name="robot_controller",
                output="screen",
                parameters=[{"use_sim_time": True}],
            ),
            Node(
                package="portable_laser_scanner",
                executable="scanner_to_pcd",
                name="scanner_to_pcd",
                output="screen",
                parameters=[
                    {"use_sim_time": True, "pcd_path": pcd_path}
                ],
            ),
            Node(
                package="rviz2",
                executable="rviz2",
                name="rviz2",
                output="screen",
                arguments=["-d", rviz_path],
                parameters=[{"use_sim_time": True}],
                condition=IfCondition(use_rviz),
            ),
        ]
    )
