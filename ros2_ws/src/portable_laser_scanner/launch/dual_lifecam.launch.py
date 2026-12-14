#!/usr/bin/env python3
"""Launch two Microsoft LifeCam HD-3000 cameras."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def camera_node(name, device, topic):
    return Node(
        package="usb_cam",
        executable="usb_cam_node_exe",
        name=name,
        namespace="",
        parameters=[
            {
                "video_device": device,
                "image_width": 640,
                "image_height": 480,
                "framerate": 10.0,
                "pixel_format": "mjpeg2rgb",
                "io_method": "mmap",
            }
        ],
        remappings=[("image_raw", topic)],
    )


def generate_launch_description():
    left_device = LaunchConfiguration("left_device")
    right_device = LaunchConfiguration("right_device")

    return LaunchDescription(
        [
            DeclareLaunchArgument("left_device", default_value="/dev/video2"),
            DeclareLaunchArgument("right_device", default_value="/dev/video4"),
            camera_node("camera_left", left_device, "/camera1/image"),
            camera_node("camera_right", right_device, "/camera2/image"),
        ]
    )
