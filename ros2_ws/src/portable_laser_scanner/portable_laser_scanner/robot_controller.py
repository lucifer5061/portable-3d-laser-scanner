#!/usr/bin/env python3
"""Drive the simulated scanner stage through a smooth scan sweep.

Uses the Gazebo joint-state feedback and publishes a velocity command to the
bridged JointController topic. Velocity is ramped with a simple proportional
controller and clamped, so the stage accelerates and decelerates instead of
snapping to the target.

Adapt ``target_angle_deg`` (and add a second joint) for a dual-axis build.

Reconstructed and cleaned for release from the FYDP thesis appendix.
"""

import math

import rclpy
import rclpy.time
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64


class RobotController(Node):
    """Velocity controller for the simulated ``base_to_bar`` joint."""

    def __init__(self):
        super().__init__("robot_controller")

        self.declare_parameter("joint_name", "base_to_bar")
        self.declare_parameter(
            "joint_state_topic", "/model/motor_test_robot/joint_state"
        )
        self.declare_parameter(
            "cmd_topic",
            "/model/motor_test_robot/joint/base_to_bar/cmd_vel",
        )
        self.declare_parameter("target_angle_deg", 180.0)
        self.declare_parameter("max_velocity", 0.35)  # rad/s
        self.declare_parameter("gain", 1.5)
        self.declare_parameter("tolerance", 0.02)  # rad
        self.declare_parameter("control_rate", 50.0)

        self.joint_name = str(self.get_parameter("joint_name").value)
        self.target = math.radians(
            float(self.get_parameter("target_angle_deg").value)
        )
        self.max_velocity = float(self.get_parameter("max_velocity").value)
        self.gain = float(self.get_parameter("gain").value)
        self.tolerance = float(self.get_parameter("tolerance").value)
        rate = float(self.get_parameter("control_rate").value)

        self.position = None
        self.done = False

        self.publisher = self.create_publisher(
            Float64, str(self.get_parameter("cmd_topic").value), 10
        )
        self.create_subscription(
            JointState,
            str(self.get_parameter("joint_state_topic").value),
            self._joint_callback,
            10,
        )
        self.create_timer(1.0 / rate, self._control)

        self.get_logger().info(
            f"Sweeping {self.joint_name} to "
            f"{math.degrees(self.target):.1f} deg"
        )

    def _joint_callback(self, msg: JointState):
        if self.joint_name not in msg.name:
            return
        index = msg.name.index(self.joint_name)
        if index < len(msg.position):
            self.position = float(msg.position[index])

    def _control(self):
        if self.position is None or self.done:
            return

        error = self.target - self.position
        if abs(error) < self.tolerance:
            self.publisher.publish(Float64(data=0.0))
            self.done = True
            self.get_logger().info(
                f"Target reached at {math.degrees(self.position):.1f} deg"
            )
            return

        velocity = max(
            -self.max_velocity,
            min(self.max_velocity, self.gain * error),
        )
        self.publisher.publish(Float64(data=velocity))


def main(args=None):
    rclpy.init(args=args)
    node = RobotController()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
