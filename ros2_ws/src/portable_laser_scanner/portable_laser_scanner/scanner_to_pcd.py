#!/usr/bin/env python3
"""Accumulate a 3D point cloud from the Gazebo simulation.

Subscribes to the bridged ``/scan`` and the ``base_to_bar`` joint state,
applies the simulation transform, and saves ``world_scan.pcd`` after the stage
has rotated 180 degrees (enough, with a 360 degree LiDAR, to cover the scene).

Transform (simulation):

    x = -r * sin(alpha) * sin(theta)
    y =  r * sin(alpha) * cos(theta)
    z = -r * cos(alpha)

Reconstructed and cleaned for release from the FYDP thesis appendix.
"""

import math
import os

import numpy as np
import open3d as o3d
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import JointState, LaserScan


class ScannerToPcd(Node):
    """Fuse 2D scans with joint angles into a PCD file."""

    def __init__(self):
        super().__init__("scanner_to_pcd")

        self.declare_parameter("scan_topic", "/scan")
        self.declare_parameter("joint_topic", "/model/motor_test_robot/joint_state")
        self.declare_parameter("joint_name", "base_to_bar")
        self.declare_parameter("pcd_path", "world_scan.pcd")
        self.declare_parameter("min_range", 0.1)
        self.declare_parameter("max_range", 10.0)
        self.declare_parameter("sweep_rad", math.pi)

        self.pcd_path = str(self.get_parameter("pcd_path").value)
        self.joint_name = str(self.get_parameter("joint_name").value)
        self.min_range = float(self.get_parameter("min_range").value)
        self.max_range = float(self.get_parameter("max_range").value)
        self.sweep = float(self.get_parameter("sweep_rad").value)

        self.points = []
        self.theta = None
        self.theta_start = None
        self.saved = False

        self.create_subscription(
            JointState,
            str(self.get_parameter("joint_topic").value),
            self._joint_callback,
            10,
        )
        self.create_subscription(
            LaserScan,
            str(self.get_parameter("scan_topic").value),
            self._scan_callback,
            10,
        )

        self.get_logger().info(
            f"Waiting for joint '{self.joint_name}' and /scan data"
        )

    def _joint_callback(self, msg: JointState):
        if self.joint_name not in msg.name:
            return
        index = msg.name.index(self.joint_name)
        if index >= len(msg.position):
            return

        self.theta = float(msg.position[index])
        if self.theta_start is None:
            self.theta_start = self.theta
            self.get_logger().info(
                f"Start angle {math.degrees(self.theta_start):.1f} deg"
            )
            return

        if not self.saved and abs(self.theta - self.theta_start) >= self.sweep:
            self.get_logger().info(
                f"Sweep complete at {math.degrees(self.theta):.1f} deg"
            )
            self._save()
            rclpy.shutdown()

    def _scan_callback(self, msg: LaserScan):
        if self.theta is None or self.saved:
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
        theta = self.theta

        x = -r * np.sin(alpha) * np.sin(theta)
        y = r * np.sin(alpha) * np.cos(theta)
        z = -r * np.cos(alpha)

        self.points.append(np.column_stack((x, y, z)))

    def _save(self):
        if self.saved:
            return
        self.saved = True

        if not self.points:
            self.get_logger().warn("No points accumulated; nothing saved.")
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


def main(args=None):
    rclpy.init(args=args)
    node = ScannerToPcd()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
