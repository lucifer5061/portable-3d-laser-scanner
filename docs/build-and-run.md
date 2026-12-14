# Build and Run

## 1. Prerequisites

| Requirement | Notes |
|---|---|
| Ubuntu 22.04 or 24.04 | ROS 2 Humble (22.04) or Jazzy (24.04) |
| ROS 2 desktop | `ros-<distro>-desktop` |
| Gazebo Harmonic + `ros_gz` | `ros-<distro>-ros-gz` (Jazzy pairing is simplest) |
| Python 3.10+ | For the ROS 2 nodes and reconstruction |
| Arduino IDE | For the firmware |
| Open3D | Installed in a virtual environment |
| Autodesk Revit | Windows, only for the BIM stage |

```bash
# Example for ROS 2 Jazzy on Ubuntu 24.04
sudo apt update
sudo apt install ros-jazzy-desktop ros-jazzy-ros-gz
```

Source ROS 2 in every terminal:

```bash
source /opt/ros/$ROS_DISTRO/setup.bash
```

## 2. Clone and build the workspace

```bash
git clone https://github.com/<your-username>/portable-3d-laser-scanner.git
cd portable-3d-laser-scanner/ros2_ws

# Drivers used by the hardware pipeline
git clone https://github.com/Slamtec/sllidar_ros2.git src/sllidar_ros2
sudo apt install ros-$ROS_DISTRO-usb-cam

rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

Python dependencies for the nodes:

```bash
sudo apt install python3-serial
# Open3D: use a venv if your distro's packages conflict
python3 -m venv .venv && source .venv/bin/activate
pip install open3d numpy
```

> If you use a venv for the ROS 2 nodes, launch them with that interpreter or install `open3d` system-wide. The nodes only need `open3d` at save time.

## 3. Simulation

```bash
source /opt/ros/$ROS_DISTRO/setup.bash
source ros2_ws/install/setup.bash

ros2 launch portable_laser_scanner simulation.launch.py
```

What should happen:

1. Gazebo Harmonic opens the simplified lab world.
2. The scanner spawns at `(0, 0, 0)`; the 1 m tripod height is inside the URDF.
3. RViz2 shows `RobotModel`, `/scan`, and camera images.
4. `robot_controller` sweeps the stage.
5. `scanner_to_pcd` writes `world_scan.pcd` in the working directory.

If Gazebo cannot find the world, confirm `GZ_SIM_RESOURCE_PATH` includes the package's `worlds/` and `models/` directories. The launch file sets this automatically when sourced correctly.

## 4. Hardware bring-up

### 4.1 Flash the Arduino

1. Open `hardware/arduino/scanner_firmware/scanner_firmware.ino`.
2. Select **Arduino Uno** and the correct port.
3. Upload.
4. Open the serial monitor at **9600 baud** and confirm the `Angle:` lines.

### 4.2 Identify devices

```bash
ls -l /dev/serial/by-id/
v4l2-ctl --list-devices
sudo usermod -aG dialout $USER   # log out and back in
```

### 4.3 Run the pipeline

```bash
source /opt/ros/$ROS_DISTRO/setup.bash
source ros2_ws/install/setup.bash

# Terminal 1 — LiDAR
ros2 launch sllidar_ros2 sllidar_a1_launch.py \
  serial_port:=/dev/ttyUSB0 serial_baudrate:=115200 scan_mode:=Express

# Terminal 2 — vertical LiDAR frame
ros2 run tf2_ros static_transform_publisher 0 0 0 0 -1.5708 0 map laser

# Terminal 3 — cameras (optional)
ros2 launch portable_laser_scanner dual_lifecam.launch.py

# Terminal 4 — Arduino bridge
ros2 run portable_laser_scanner motor_controller --ros-args -p port:=/dev/ttyUSB1

# Terminal 5 — accumulator
ros2 run portable_laser_scanner scanner_hardware --ros-args \
  -p pcd_path:=hardware_scan.pcd -p z_offset:=0.18
```

Or:

```bash
ros2 launch portable_laser_scanner scanner_hardware.launch.py
```

Watch the topics:

```bash
ros2 topic hz /scan
ros2 topic echo /motor_angle
ros2 topic echo /scan --once
```

### 4.4 What a good scan looks like

- `/scan` at ~10 Hz.
- `/motor_angle` decreasing from about +90° to −90° (or the reverse).
- The accumulator stays idle until −85°, then records, then writes the PCD at +85°.
- `hardware_scan.pcd` opens in Open3D with visible walls and furniture.

## 5. Reconstruction

```bash
cd portable-3d-laser-scanner
python3 -m venv .venv && source .venv/bin/activate
pip install -r reconstruction/python/requirements.txt

python reconstruction/python/chair_bpa.py --input data/chair.ply
python reconstruction/python/chair_alpha_shape.py --input data/chair.ply --alpha 0.03
python reconstruction/python/indoor_reconstruct.py --input data/world_scan.pcd
```

MATLAB:

```matlab
cd reconstruction/matlab
reconstruct_volumetric("data/world_scan.pcd")
```

## 6. Revit

1. Open a new architectural project.
2. Insert → Point Cloud → import the PCD (or a converted RCP).
3. Set the work plane to a dominant wall/floor.
4. Trace walls, openings, and room boundaries.
5. Compare section/elevation views against the cloud.

## 7. Test checklist

- [ ] `ros2 topic hz /scan` shows ~10 Hz.
- [ ] TF `map → laser` exists (`ros2 run tf2_ros tf2_echo map laser`).
- [ ] `/motor_angle` changes smoothly through the sweep.
- [ ] The accumulator starts and stops at the configured angles.
- [ ] The PCD contains more than a few thousand points.
- [ ] Simulation and hardware use the same transform (apart from the Z offset).
