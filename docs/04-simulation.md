# 04 — Simulation

## 4.1 Why simulate first

Physical scanning is slow and expensive to debug: a bad transform or a mis-modelled joint can look like sensor noise. Gazebo Harmonic provides a physics-based environment where the mechanical model, TF tree, sensor configuration, and reconstruction mathematics can be validated before hardware deployment.

The simulation targets three things:

1. **URDF validation** — link geometry, joint limits, inertials, collisions.
2. **Sensor emulation** — GPU LiDAR and three cameras publishing realistic data.
3. **Control and reconstruction testing** — the same transformation code, fed by simulated joint state.

## 4.2 Kinematic model

The scanner is described in `urdf/scanner.urdf.xacro` as a tree of rigid links:

<p align="center">
  <img src="../results/figures/simulation/urdf-scanner-gazebo.jpg" alt="Scanner URDF rendered in Gazebo Harmonic" width="300">
</p>

- **world → tripod_hub** — fixed at **1.0 m**.
- **tripod legs** — three fixed links at **0°, 120°, 240°**, angled outward ~22.9° from vertical.
- **base_to_bar** — revolute about **Z**, limits ±π, effort **500 N·m**, velocity **2.199 rad/s** (~126°/s), damping 1.0, friction 1.0.
- **bar_link → lidar_link** — fixed at **z +0.15 m**, pitched **90°** so the scan plane is vertical.
- **shields** — front/back panels plus side and top covers, fixed to `bar_link`.
- **cameras** — right, left, and top, each 1280×720, 60° horizontal FoV, 30 Hz.

### Inertials

| Link | Mass | Inertia |
|---|---|---|
| `base_link` | 5.0 kg | 0.05 kg·m² isotropic |
| `bar_link` | 2.0 kg | estimated from geometry |
| each tripod leg | 1.0 kg | estimated from geometry |

## 4.3 World

`worlds/gz_world.sdf` configures:

- physics step **1 ms**, real-time factor **1.0**;
- a custom lab environment (`my_lab`) at the origin, yaw **−1.574 rad**;
- sun with diffuse intensity `(0.8, 0.8, 0.8)` and shadows;
- two furniture test objects.

| Object | X (m) | Y (m) | Z (m) | Yaw (rad) |
|---|---|---|---|---|
| Scanner | 0.000 | 0.000 | 0.000 | 0.000 |
| Office chair | 0.789 | 3.754 | 0.000 | 2.940 |
| Visitor chair | 0.615 | −2.390 | 0.000 | −2.927 |

The scanner is spawned at the origin: its 1 m tripod height is encoded in the `world → tripod_hub` joint, not in the spawn pose. The furniture ground offsets are baked into the SDF model poses (as in the thesis world file), so the table lists the spawn `z` only.

<p align="center">
  <img src="../results/figures/simulation/lab-world.jpg" alt="Custom laboratory world in Gazebo Harmonic" width="100%">
</p>

> The `my_lab` mesh and the original chair models are not redistributed. `gz_world.sdf` in this repository is a **simplified, runnable reconstruction** (room walls and box/cylinder stand-ins for the furniture). Replace them with your own models or the original meshes to reproduce the exact thesis scene.

## 4.4 Sensors

| Sensor | Type | Topic | Rate | Resolution |
|---|---|---|---|---|
| GPU LiDAR | `gpu_lidar` / `gpu_ray` | `/scan` | 10 Hz | 360 samples, 0.01 m |
| Right camera | `camera` | `/camera_right/image_raw` | 30 Hz | 1280×720 RGB |
| Left camera | `camera` | `/camera_left/image_raw` | 30 Hz | 1280×720 RGB |
| Top camera | `camera` | `/camera_top/image_raw` | 30 Hz | 1280×720 RGB |

The LiDAR spans −π to +π with a 0.1–10 m range. Each sensor sets an explicit `gz_frame_id` so TF propagation into ROS 2 is correct.

## 4.5 Joint control and state

Two Gazebo system plugins drive and report the stage:

- **Joint Controller** — accepts `std_msgs/Float64` velocity commands on
  `/model/motor_test_robot/joint/base_to_bar/cmd_vel`.
- **Joint State Publisher** — publishes position, velocity, and effort on
  `/model/motor_test_robot/joint_state`.

`robot_controller.py` uses the joint state as feedback and the velocity command as output. `scanner_to_pcd.py` uses the joint position as `θ`.

## 4.6 ROS–Gazebo bridge

`config/gz_bridge.yaml` maps the Gazebo topics into ROS 2 and vice versa. The bridge is started with `expand_viewer_strings` so model namespace prefixes are stripped from TF frames.

| Gazebo | ROS 2 | Type | Direction |
|---|---|---|---|
| `/clock` | `/clock` | `rosgraph_msgs/Clock` | G → R |
| `/scan` | `/scan` | `sensor_msgs/LaserScan` | G → R |
| `/model/.../joint_state` | same | `sensor_msgs/JointState` | G → R |
| `/camera_*/image_raw` | same | `sensor_msgs/Image` | G → R |
| `/model/.../cmd_vel` | same | `std_msgs/Float64` | R → G |
| `/tf` | `/tf` | `tf2_msgs/TFMessage` | G → R |

## 4.7 Launch sequence

`simulation.launch.py` performs:

1. Set `GZ_SIM_RESOURCE_PATH` to include `models/`.
2. Process `scanner.urdf.xacro`.
3. Start `robot_state_publisher` with simulated time.
4. Launch Gazebo Harmonic with `gz_world.sdf`.
5. Spawn the scanner at `(0, 0, 0)` — the tripod is part of the URDF — plus the furniture.
6. Start `ros_gz_bridge` with the configured topic map.
7. Start `robot_controller` (sweep velocity) and `scanner_to_pcd` (accumulator).
8. Start RViz2 with `scanner_view.rviz`.

All nodes use `use_sim_time:=true`.

## 4.8 Validation

### Visual

The scanner model, shields, LiDAR, and camera mounts match the physical design. The office and visitor chairs appear at the expected positions. RViz2 shows the LiDAR ring and all three camera feeds.

### Point cloud

<p align="center">
  <img src="../results/figures/simulation/reconstructed-pointcloud.png" alt="Reconstructed simulation point cloud" width="100%">
</p>

The reconstructed cloud resolves the lab walls and both chairs at their known positions. This confirms two things:

- the 2D→3D transformation is correct;
- the joint angle from Gazebo is synchronized with the scan data.

### Performance

| Metric | Value |
|---|---|
| Physics step | 1 ms |
| Real-time factor | 1.0 |
| LiDAR rate | 10 Hz |
| Samples per scan | 360 |
| Measurements per second | 3,600 |
| Points per full sweep | tens of thousands |

## 4.9 Known gaps

- The simulation world in this repository is a simplified stand-in for the original lab mesh.
- The original simulation used a dual-axis concept; the deployed scanner and the URDF in this repository use one axis (yaw).
- Camera feeds are not used by the reconstruction node, matching the hardware pipeline.

## 4.10 Files

| File | Purpose |
|---|---|
| [`urdf/scanner.urdf.xacro`](../ros2_ws/src/portable_laser_scanner/urdf/scanner.urdf.xacro) | Full scanner model and Gazebo plugins |
| [`urdf/motor_test.urdf.xacro`](../ros2_ws/src/portable_laser_scanner/urdf/motor_test.urdf.xacro) | Minimal motor test rig |
| [`worlds/gz_world.sdf`](../ros2_ws/src/portable_laser_scanner/worlds/gz_world.sdf) | Simplified lab world |
| [`config/gz_bridge.yaml`](../ros2_ws/src/portable_laser_scanner/config/gz_bridge.yaml) | Bridge topic map |
| [`config/scanner_view.rviz`](../ros2_ws/src/portable_laser_scanner/config/scanner_view.rviz) | RViz2 layout |
| [`launch/simulation.launch.py`](../ros2_ws/src/portable_laser_scanner/launch/simulation.launch.py) | One-command simulation |
| [`portable_laser_scanner/robot_controller.py`](../ros2_ws/src/portable_laser_scanner/portable_laser_scanner/robot_controller.py) | Smooth stage motion |
| [`portable_laser_scanner/scanner_to_pcd.py`](../ros2_ws/src/portable_laser_scanner/portable_laser_scanner/scanner_to_pcd.py) | 2D→3D accumulation |
