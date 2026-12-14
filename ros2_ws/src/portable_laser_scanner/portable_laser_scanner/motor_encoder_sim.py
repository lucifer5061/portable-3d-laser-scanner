#!/usr/bin/env python3
"""Simulated motor + encoder test bench.

Publishes a JointState and an encoder count so the motor-control path can be
exercised without hardware. Enter a target RPM on stdin (0 to stop).

Reconstructed and cleaned for release from the FYDP thesis appendix.
"""

import math
import sys
import threading
import time

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Int32


class MotorEncoderSim(Node):
    """Integrate a target RPM into joint angle and encoder counts."""

    def __init__(self):
        super().__init__("motor_encoder_sim")

        self.declare_parameter("joint_name", "base_to_bar")
        self.declare_parameter("ppr", 12)
        self.declare_parameter("gear_ratio", 369.0)
        self.declare_parameter("publish_rate", 100.0)

        self.joint_name = str(self.get_parameter("joint_name").value)
        self.ppr = int(self.get_parameter("ppr").value)
        self.gear_ratio = float(self.get_parameter("gear_ratio").value)
        rate = float(self.get_parameter("publish_rate").value)

        self.counts_per_rev = self.ppr * self.gear_ratio
        self.rpm = 0.0
        self.angle = 0.0
        self.velocity = 0.0
        self.last_time = time.monotonic()

        self.joint_pub = self.create_publisher(JointState, "/joint_states", 10)
        self.count_pub = self.create_publisher(Int32, "/encoder_count", 10)
        self.create_timer(1.0 / rate, self._update)

        threading.Thread(target=self._input_loop, daemon=True).start()

        self.get_logger().info(
            "Motor encoder simulator ready. Enter RPM (0 to stop)."
        )

    def _input_loop(self):
        for line in sys.stdin:
            try:
                self.rpm = float(line.strip())
                self.get_logger().info(f"Target RPM set to {self.rpm:.2f}")
            except ValueError:
                self.get_logger().warn(f"Ignoring input: {line.strip()!r}")

    def _update(self):
        now = time.monotonic()
        dt = now - self.last_time
        self.last_time = now

        # Motor RPM -> output-shaft angular velocity (rad/s).
        self.velocity = self.rpm * 2.0 * math.pi / 60.0
        self.angle = (self.angle + self.velocity * dt) % (2.0 * math.pi)

        stamp = self.get_clock().now().to_msg()

        joint = JointState()
        joint.header.stamp = stamp
        joint.name = [self.joint_name]
        joint.position = [self.angle]
        joint.velocity = [self.velocity]
        self.joint_pub.publish(joint)

        count = Int32()
        count.data = int(self.angle / (2.0 * math.pi) * self.counts_per_rev)
        self.count_pub.publish(count)


def main(args=None):
    rclpy.init(args=args)
    node = MotorEncoderSim()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
