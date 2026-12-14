#!/usr/bin/env python3
"""Bridge between the Arduino motor controller and ROS 2.

The Arduino streams lines such as:

    Angle: 45.20 | H1: NO | H2: NO

This node sends a PWM setpoint on startup, parses the angle, and publishes it
as ``std_msgs/Float32`` on ``/motor_angle`` for the point-cloud accumulator.

Reconstructed and cleaned for release from the FYDP thesis appendix.
"""

import re
import threading
import time

import rclpy
import serial
from rclpy.node import Node
from std_msgs.msg import Float32

ANGLE_PATTERN = re.compile(r"Angle:\s*(-?\d+(?:\.\d+)?)")


class MotorController(Node):
    """Serial bridge: Arduino angle stream -> ROS 2 topic."""

    def __init__(self):
        super().__init__("motor_controller")

        self.declare_parameter("port", "/dev/ttyUSB1")
        self.declare_parameter("baudrate", 9600)
        self.declare_parameter("pwm", 25)
        self.declare_parameter("publish_rate", 100.0)
        self.declare_parameter("angle_topic", "/motor_angle")

        self.port = self.get_parameter("port").value
        self.baudrate = int(self.get_parameter("baudrate").value)
        self.pwm = int(self.get_parameter("pwm").value)
        publish_rate = float(self.get_parameter("publish_rate").value)

        self.angle = None
        self._lock = threading.Lock()
        self._running = True

        self.publisher = self.create_publisher(
            Float32, self.get_parameter("angle_topic").value, 10
        )

        try:
            self.serial_port = serial.Serial(
                self.port, self.baudrate, timeout=1.0
            )
        except serial.SerialException as exc:
            raise RuntimeError(
                f"Cannot open serial port {self.port}: {exc}. "
                "Check the device name and dialout permissions."
            ) from exc

        # Opening the port resets the Uno; wait for the bootloader.
        time.sleep(2.0)
        self.serial_port.reset_input_buffer()
        self.serial_port.write(f"{self.pwm}\n".encode("ascii"))
        self.get_logger().info(
            f"Opened {self.port} at {self.baudrate} bps; sent PWM {self.pwm}"
        )

        self._reader = threading.Thread(target=self._read_loop, daemon=True)
        self._reader.start()

        self.create_timer(1.0 / publish_rate, self._publish_angle)

    def _read_loop(self):
        """Read and parse lines until shutdown."""
        while self._running and rclpy.ok():
            try:
                raw = self.serial_port.readline()
            except (serial.SerialException, OSError):
                break
            if not raw:
                continue
            line = raw.decode("ascii", errors="ignore").strip()
            if not line:
                continue
            match = ANGLE_PATTERN.search(line)
            if match:
                with self._lock:
                    self.angle = float(match.group(1))

    def _publish_angle(self):
        with self._lock:
            angle = self.angle
        if angle is None:
            return
        msg = Float32()
        msg.data = angle
        self.publisher.publish(msg)

    def destroy_node(self):
        self._running = False
        try:
            if hasattr(self, "serial_port") and self.serial_port.is_open:
                self.serial_port.write(b"0\n")
                self.serial_port.close()
        except (serial.SerialException, OSError):
            pass
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = MotorController()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    except RuntimeError as exc:
        print(exc)
    finally:
        if node is not None:
            node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
