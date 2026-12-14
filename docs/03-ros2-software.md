# 03 — ROS 2 Software

## 3.1 Role of ROS 2

ROS 2 is the middleware that connects the mechanical hardware to acquisition and visualization. It provides:

- serial communication with the Arduino,
- LiDAR and camera drivers,
- time-stamped sensor messages,
- TF transforms between sensor frames,
- topic-based data flow into the point-cloud accumulator.

The same node graph runs against Gazebo (simulation) and the physical scanner (hardware).

## 3.2 Node graph

| Node | Package | Publishes | Subscribes |
|---|---|---|---|
| `sllidar_node` | `sllidar_ros2` | `/scan` (`LaserScan`) | — |
| `motor_controller` | `portable_laser_scanner` | `/motor_angle` (`Float32`) | — |
| `usb_cam` ×2 | `usb_cam` | `/camera1/image`, `/camera2/image` (`Image`) | — |
| `scanner_hardware` | `portable_laser_scanner` | PCD file | `/scan`, `/motor_angle` |
| `robot_state_publisher` | `robot_state_publisher` | `/tf`, `/tf_static` | `/joint_states` |
| `static_transform_publisher` | `tf2_ros` | `/tf_static` | — |
| `rviz2` | `rviz2` | — | `/scan`, `/tf`, `/robot_description`, images |

In simulation:

| Node | Publishes | Subscribes |
|---|---|---|
| `robot_state_publisher` | `/tf` | `/joint_states`, `/robot_description` |
| `scanner_to_pcd` | PCD file | `/scan`, `/joint_states` |
| `robot_controller` | joint velocity command | `/joint_states` |
| `ros_gz_bridge` | bridged ROS/Gazebo topics | — |

## 3.3 Topics and message types

### Hardware

| Topic | Type | Direction |
|---|---|---|
| `/scan` | `sensor_msgs/msg/LaserScan` | LiDAR → accumulator |
| `/motor_angle` | `std_msgs/msg/Float32` | Arduino bridge → accumulator |
| `/camera1/image` | `sensor_msgs/msg/Image` | left camera → RViz |
| `/camera2/image` | `sensor_msgs/msg/Image` | right camera → RViz |
| `/tf`, `/tf_static` | `tf2_msgs/msg/TFMessage` | TF tree |

### Simulation bridge

| Gazebo topic | ROS 2 topic | Type | Direction |
|---|---|---|---|
| `/clock` | `/clock` | `rosgraph_msgs/msg/Clock` | Gazebo → ROS |
| `/scan` | `/scan` | `sensor_msgs/msg/LaserScan` | Gazebo → ROS |
| `/model/motor_test_robot/joint_state` | same | `sensor_msgs/msg/JointState` | Gazebo → ROS |
| `/camera_right/image_raw` | same | `sensor_msgs/msg/Image` | Gazebo → ROS |
| `/camera_left/image_raw` | same | `sensor_msgs/msg/Image` | Gazebo → ROS |
| `/camera_top/image_raw` | same | `sensor_msgs/msg/Image` | Gazebo → ROS |
| `/model/motor_test_robot/joint/base_to_bar/cmd_vel` | same | `std_msgs/msg/Float64` | ROS → Gazebo |
| `/tf` | `/tf` | `tf2_msgs/msg/TFMessage` | Gazebo → ROS |

## 3.4 TF tree

```
map                                (hardware only)
└── laser                          static, pitch −90°

world                              URDF root link (spawned at the origin)
└── tripod_hub                     fixed, z +1.0 m   ← tripod height
    ├── leg_1                      fixed, yaw 0°
    ├── leg_2                      fixed, yaw 120°
    ├── leg_3                      fixed, yaw 240°
    └── base_link                  fixed
        └── bar_link               revolute about Z (the scan sweep)
            ├── lidar_link         fixed, z +0.15 m, pitch 90°
            ├── lidar_shield_*     front / back / left / right / top
            ├── camera_right_link  yaw +90°
            ├── camera_left_link   yaw −90°
            └── camera_top_link    pitch −90°
```

Two separate trees are in play:

- **Simulation** — the URDF is the whole tree. Its root link is literally named `world`, so `robot_state_publisher` publishes `world → tripod_hub` directly. The 1 m tripod height lives in that joint, so the model is spawned at `z = 0` and no extra static transform is needed.
- **Hardware** — there is no URDF. A single static `map → laser` transform with a −90° pitch is enough, because `scanner_hardware.py` applies the motor angle mathematically.

## 3.5 Serial protocol (Arduino ↔ ROS)

The Arduino streams one line per update at **9600 baud**:

```
Angle: 45.20 | H1: NO | H2: NO
```

- `motor_controller.py` reads the port, extracts the float after `Angle:`, and publishes it as `Float32` on `/motor_angle`.
- The node sends a PWM setpoint (`25`) on startup to begin rotation.
- Serial disconnects are handled with `try/except/finally` so the port closes cleanly.

The firmware also reports encoder counts, RPM, and Hall states; extend the parser if you need them as ROS topics.

## 3.6 Sweep and recording logic

`scanner_hardware.py` implements a three-state machine:

| State | Condition | Action |
|---|---|---|
| **Idle** | angle > −85° | Wait; do not record |
| **Recording** | angle ≤ −85° | Transform and append every valid scan |
| **Complete** | angle ≥ +85° | Save `hardware_scan.pcd`, shut down |

The −85° / +85° thresholds give a 170° mechanical sweep, which together with the LiDAR's 360° field of view covers the environment with minimal blind zones.

A `KeyboardInterrupt` handler saves the partial cloud so an interrupted scan is not lost.

## 3.7 Launch order (hardware)

Start the nodes in this order so data exists before the accumulator subscribes:

1. **LiDAR** — `sllidar_a1_launch.py`
2. **Static TF** — `map → laser`, pitch −1.5708
3. **Cameras** — `dual_lifecam.launch.py` (optional)
4. **Motor bridge** — `motor_controller`
5. **Accumulator** — `scanner_hardware`

`scanner_hardware.launch.py` automates steps 1–5 for convenience. The thesis used five terminals, which makes debugging easier during bring-up.

## 3.8 Launch sequence (simulation)

`simulation.launch.py`:

1. adds `models/` to `GZ_SIM_RESOURCE_PATH`;
2. processes `scanner.urdf.xacro`;
3. starts `robot_state_publisher` with `use_sim_time`;
4. launches Gazebo Harmonic with `gz_world.sdf`;
5. spawns the scanner at the origin (the 1 m tripod height is inside the URDF) plus the test furniture;
6. starts `ros_gz_bridge`;
7. starts `robot_controller` and `scanner_to_pcd`;
8. starts RViz2 with `scanner_view.rviz`.

## 3.9 Visualization

<p align="center">
  <img src="../results/figures/simulation/rviz2-integrated-view.png" alt="RViz2: robot model, LaserScan, and camera feeds" width="100%">
</p>

RViz2 is configured with:

- **Grid** — 1 m cells, 10 × 10;
- **RobotModel** — scanner geometry from `/robot_description`;
- **LaserScan** — `/scan`, 0.01 m points, intensity colouring;
- **Image** — right, left, and top camera feeds.

The fixed frame is `world`; the default view is an orbit camera at 3.5 m.

## 3.10 Source map

| File | Purpose |
|---|---|
| [`launch/simulation.launch.py`](../ros2_ws/src/portable_laser_scanner/launch/simulation.launch.py) | Gazebo + bridge + RViz |
| [`launch/scanner_hardware.launch.py`](../ros2_ws/src/portable_laser_scanner/launch/scanner_hardware.launch.py) | Full hardware pipeline |
| [`launch/dual_lifecam.launch.py`](../ros2_ws/src/portable_laser_scanner/launch/dual_lifecam.launch.py) | Two USB cameras |
| [`launch/display.launch.py`](../ros2_ws/src/portable_laser_scanner/launch/display.launch.py) | URDF + RViz only |
| [`portable_laser_scanner/motor_controller.py`](../ros2_ws/src/portable_laser_scanner/portable_laser_scanner/motor_controller.py) | Arduino serial bridge |
| [`portable_laser_scanner/scanner_hardware.py`](../ros2_ws/src/portable_laser_scanner/portable_laser_scanner/scanner_hardware.py) | Hardware point-cloud accumulator |
| [`portable_laser_scanner/scanner_to_pcd.py`](../ros2_ws/src/portable_laser_scanner/portable_laser_scanner/scanner_to_pcd.py) | Simulation point-cloud accumulator |
| [`portable_laser_scanner/robot_controller.py`](../ros2_ws/src/portable_laser_scanner/portable_laser_scanner/robot_controller.py) | Simulated stage motion |
| [`portable_laser_scanner/motor_encoder_sim.py`](../ros2_ws/src/portable_laser_scanner/portable_laser_scanner/motor_encoder_sim.py) | Encoder/motor test bench |

> Node code was cleaned and reconstructed from the thesis appendix and chapter descriptions for release. Treat it as a reference implementation, not the exact submitted files.
