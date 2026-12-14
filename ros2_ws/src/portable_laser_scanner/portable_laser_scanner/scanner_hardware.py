#!/usr/bin/env python3
"""Accumulate a 3D point cloud from the physical scanner.

Subscribes to ``/scan`` (sensor_msgs/LaserScan) and ``/motor_angle``
(std_msgs/Float32, degrees), applies the 2D->3D transform, and writes a PCD file
when the stage completes its sweep.

Transform (hardware build):

    x = -r * sin(alpha) * sin(theta)
    y =  r * sin(alpha) * cos(theta)
    z =  r * cos(alpha) + z_offset

The 0.18 m default Z offset accounts for the vertical distance between the
LiDAR optical centre and the motor rotation axis on the thesis assembly.

Reconstructed and cleaned for release from the FYDP thesis appendix.
"""

import math
import os

import numpy as np
import open3d as o3d
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Float32


class ScannerHardware(Node):
    """Record valid LiDAR scans while the stage sweeps from start to end angle."""

    def __init__(self):
        super().__init__("scanner_hardware")

        self.declare_parameter("scan_topic", "/scan")
        self.declare_parameter("angle_topic", "/motor_angle")
        self.declare_parameter("pcd_path", "hardware_scan.pcd")
        self.declare_parameter("min_range", 0.1)
        self.declare_parameter("max_range", 12.0)
        self.declare_parameter("z_offset", 0.18)
        self.declare_parameter("start_angle_deg", -85.0)
        self.declare_parameter("end_angle_deg", 85.0)

        self.pcd_path = str(self.get_parameter("pcd_path").value)
        self.min_range = float(self.get_parameter("min_range").value)
        self.max_range = float(self.get_parameter("max_range").value)
        self.z_offset = float(self.get_parameter("z_offset").value)
        self.start_angle = float(self.get_parameter("start_angle_deg").value)
        self.end_angle = float(self.get_parameter("end_angle_deg").value)

        self.points = []
        self.angle = None
        self.recording = False
        self.saved = False

        self.create_subscription(
            Float32,
            str(self.get_parameter("angle_topic").value),
            self._angle_callback,
            10,
        )
        self.create_subscription(
            LaserScan,
            str(self.get_parameter("scan_topic").value),
            self._scan_callback,
            10,
        )

        self.get_logger().info(
            f"Waiting for stage to reach {self.start_angle:.1f} deg "
            f"(range {self.min_range}-{self.max_range} m)"
        )

    def _angle_callback(self, msg: Float32):
        self.angle = float(msg.data)

        if (
            not self.recording
            and not self.saved
            and self.angle <= self.start_angle
        ):
            self.recording = True
            self.get_logger().info(
                f"Recording started at {self.angle:.1f} deg"
            )
            return

        if self.recording and not self.saved and self.angle >= self.end_angle:
            self.get_logger().info(
                f"Recording finished at {self.angle:.1f} deg"
            )
            self._save()
            rclpy.shutdown()

    def _scan_callback(self, msg: LaserScan):
        if not self.recording or self.saved or self.angle is None:
            return

        ranges = np.asarray(msg.ranges, dtype=np.float64)
        if ranges.size == 0:
            return

        indices = np.arange(ranges.size, dtype=np.float64)
        angles = msg.angle_min + indices * msg.angle_increment

        valid = (
            np.isfinite(ranges)
            & (ranges >= self.min_range)
            & (ranges <= self.max_range)
        )
        if not np.any(valid):
            return

        r = ranges[valid]
        alpha = angles[valid]
        theta = math.radians(self.angle)

        x = -r * np.sin(alpha) * np.sin(theta)
        y = r * np.sin(alpha) * np.cos(theta)
        z = r * np.cos(alpha) + self.z_offset

        self.points.append(np.column_stack((x, y, z)))

    def _save(self):
        if self.saved:
            return
        self.saved = True
        self.recording = False

        if not self.points:
            self.get_logger().warn("No valid points were recorded; nothing saved.")
            return

        cloud = np.vstack(self.points)
        pcd = o3d.geometry.PointCloud()
        pcd.points = o3d.utility.Vector3dVector(cloud)

        directory = os.path.dirname(os.path.abspath(self.pcd_path))
        if directory:
            os.makedirs(directory, exist_ok=True)
        o3d.io.write_point_cloud(self.pcd_path, pcd)

        self.get_logger().info(
            f"Saved {cloud.shape[0]} points to {os.path.abspath(self.pcd_path)}"
        )

    def save_partial(self):
        """Save whatever has been captured (used on Ctrl+C)."""
        if self.points and not self.saved:
            self.get_logger().info("Saving partial cloud before shutdown.")
            self._save()


def main(args=None):
    rclpy.init(args=args)
    node = ScannerHardware()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.save_partial()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
