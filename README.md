# Portable 3D Laser Scanner with RGB Fusion

**A low-cost, tripod-mounted 3D scanner that turns a 2D LiDAR on a motorized rotating stage into dense, colorized point clouds — built with ROS 2, Gazebo Harmonic, and Open3D.**

<p align="center">
  <img src="results/figures/hardware/lab-pointcloud.png" alt="Colorized 3D point cloud of the Autonomous Systems Lab captured by the scanner" width="100%">
  <br>
  <em>Point cloud of the Autonomous Systems Lab captured by the physical scanner.</em>
</p>

<p align="center">
  <img alt="ROS 2" src="https://img.shields.io/badge/ROS%202-Humble%20%7C%20Jazzy-22314E?logo=ros&logoColor=white">
  <img alt="Gazebo" src="https://img.shields.io/badge/Gazebo-Harmonic-orange">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="Open3D" src="https://img.shields.io/badge/Open3D-point%20clouds-1f6feb">
  <img alt="Arduino" src="https://img.shields.io/badge/Arduino-Uno%20R3-00979D?logo=arduino&logoColor=white">
  <img alt="License" src="https://img.shields.io/badge/code-MIT-green">
  <img alt="Docs" src="https://img.shields.io/badge/docs-CC%20BY%204.0-lightgrey">
</p>

---

## Overview

Commercial terrestrial laser scanners produce excellent data but cost far more than most students, small firms, and heritage teams can justify. Cheap 2D LiDARs are affordable, but on their own they only see a single plane.

This project bridges the gap with a **stationary, portable scanning platform**:

- a **2D LiDAR** is mounted vertically on a motorized rotating stage;
- as the stage sweeps, each 2D scan is placed in 3D using the **encoder angle**, building a dense point cloud;
- an **RGB camera** provides color for visual interpretation;
- a **ROS 2 pipeline** handles acquisition, synchronization, and PCD export;
- **Open3D / MATLAB** reconstruction fills gaps and produces usable surfaces;
- **Autodesk Revit** turns the scans into BIM-style architectural models.

The result is a repeatable scan-to-point-cloud-to-BIM workflow built from off-the-shelf parts.

> **Project context** — Undergraduate Final Year Design Project (FYDP), Group 06, Department of Electronics Engineering, NED University of Engineering and Technology, Batch 2022–2026. Advisor: **Dr. Riaz Un Nabi Jafri**.

---

## Key features

| | |
|---|---|
| **2D → 3D scanning** | A vertically oriented 2D LiDAR on a 369:1 geared stage sweeps ±85°, combining a 360° sensor field of view with 170° of mechanical rotation. |
| **Encoder-based positioning** | A 12 PPR incremental encoder (4,428 counts/rev after the gearbox) provides the angle used to place every scan line in 3D. |
| **RGB fusion** | Dual Microsoft LifeCam HD-3000 cameras capture synchronized color imagery for colorized point clouds and visual validation. |
| **ROS 2 pipeline** | Modular nodes for serial motor control, LiDAR ingestion, angle feedback, point-cloud accumulation, and PCD export. |
| **Digital twin in simulation** | A full URDF/Xacro model and custom lab world in **Gazebo Harmonic**, bridged to ROS 2 with `ros_gz_bridge`, validated before hardware deployment. |
| **Surface reconstruction** | Open3D Ball Pivoting and Alpha Shape reconstruction for object-level data; voxel/isosurface reconstruction in MATLAB for room-scale scans. |
| **Scan-to-BIM** | Point clouds imported into **Autodesk Revit** to produce floor plans and 3D architectural models of the Autonomous Systems Lab. |
| **Portable and low-cost** | Tripod-mounted wooden enclosure, 12 V DC drive, Arduino-class control, and commodity USB sensors. |

---

## System at a glance

| Subsystem | Implementation |
|---|---|
| Range sensor | Slamtec **RPLIDAR A1** (deployed) · Hokuyo **UTM-30LX** (design specification) |
| Rotation | **36-36ZY-1280** micro planetary DC gear motor, 369:1, 12 V, 17–21 RPM |
| Motor drive | **BTS7960** H-bridge, 43 A peak, 6–27 V, PWM + direction |
| Position feedback | 12 PPR incremental encoder + 4 Hall-effect reference sensors |
| Controller | **Arduino Uno R3** (ATmega328P) over USB serial |
| Vision | 2× **Microsoft LifeCam HD-3000**, 640×480 MJPEG @ 10 FPS (hardware build) |
| Middleware | **ROS 2** + `sllidar_ros2`, `usb_cam`, `tf2`, `ros_gz_bridge` |
| Simulation | **Gazebo Harmonic** + RViz2, custom scanner URDF and lab world |
| Reconstruction | **Open3D** (Python), **MATLAB** voxel/isosurface pipeline |
| BIM | **Autodesk Revit** (floor plan → 3D model → point-cloud reconstruction) |

> **A note on the LiDAR.** The design chapter specifies the industrial Hokuyo UTM-30LX (0.1–30 m, 270°, ±30 mm). The prototype that was actually deployed in the lab used the lower-cost RPLIDAR A1 (0.15–12 m, 360°). Both are documented; the code targets the RPLIDAR A1 by default and is sensor-agnostic through `/scan`.

---

## How it works

<p align="center">
  <img src="results/figures/system/methodology-flowchart.png" alt="Methodology flowchart: setup, ROS control, scanning, RGB fusion, reconstruction, modelling, validation, visualization" width="430">
</p>

For every valid range measurement `r` at beam angle `α`, with the stage at rotation angle `θ`, the 3D point is:

```
x = -r · sin(α) · sin(θ)
y =  r · sin(α) · cos(θ)
z =  r · cos(α)          (+ z_offset on hardware)
```

The sign conventions come from the LiDAR's 90° pitch in the URDF and the stage's rotation about Z. The hardware node adds a **0.18 m Z-offset** for the vertical distance between the LiDAR optical centre and the motor axis.

A finite-state machine keeps the sweep clean:

1. **Idle** — wait for the stage to reach the start angle.
2. **Recording** — accumulate points for every scan between −85° and +85°.
3. **Complete** — save `hardware_scan.pcd` with Open3D and exit.

Full derivation: [`docs/05-pointcloud-algorithm.md`](docs/05-pointcloud-algorithm.md).

---

## Results

### Simulation vs. real hardware

<p align="center">
  <img src="results/figures/comparisons/sim-vs-real-pointcloud.png" alt="Side-by-side point clouds from Gazebo Harmonic and the real hardware scanner" width="100%">
</p>

The same transformation, validated first in simulation, transfers directly to the physical scanner. Real scans show the expected density variation, sensor noise, and reflectivity effects.

### Object reconstruction: raw → Ball Pivoting → Alpha Shape

<p align="center">
  <img src="results/figures/comparisons/chair-raw-bpa-alpha.png" alt="Chair point cloud, Ball Pivoting mesh, and final Alpha Shape mesh" width="100%">
</p>

Alpha Shape produced the most complete and geometrically faithful chair surface; Ball Pivoting was a useful intermediate but left gaps.

### Scan-to-BIM: manual vs. simulated vs. hardware reconstruction

<p align="center">
  <img src="results/figures/comparisons/revit-manual-vs-scan.png" alt="Manual Revit model, Gazebo-based reconstruction, and hardware-based reconstruction" width="100%">
</p>

The complete workflow runs from a hand-built Revit model, through a Gazebo-based scan, to a reconstruction generated from the physical scanner's point cloud.

More results and discussion: [`docs/08-results.md`](docs/08-results.md).

---

## Hardware

<p align="center">
  <img src="results/figures/system/hardware-assembly.jpg" alt="The scanner assembly on a survey tripod" width="330">
</p>

The scanner is built around a wooden enclosure on an adjustable survey tripod. The geared motor drives the upper plate; the LiDAR and cameras ride on the rotating assembly. The BTS7960 and Arduino live inside the enclosure, and all sensors connect to the host PC over USB.

| Component | Key specification | Role |
|---|---|---|
| 36-36ZY-1280 motor | 12 V, 369:1, 21 RPM no-load, 64 kg·cm rated, 150 kg·cm stall, 515 g | Stage rotation |
| BTS7960 driver | 6–27 V, 43 A peak, 5 V logic, PWM + direction | Motor power stage |
| Arduino Uno R3 | ATmega328P, 14 digital I/O, 6 PWM, UART | Low-level control + encoder |
| RPLIDAR A1 | 360°, 0.15–12 m, 10 Hz, 8,000 samples/s | Range sensing |
| 2× LifeCam HD-3000 | 1280×720, 30 FPS native, 68.5° FoV | RGB capture |
| Hall sensors ×4 | Digital magnetic switches | Rotation reference / limits |
| Encoder | 12 PPR incremental | Angle feedback |

Full BOM and specs: [`docs/02-hardware.md`](docs/02-hardware.md) · [`docs/BOM.md`](docs/BOM.md) · [`hardware/bom.csv`](hardware/bom.csv).

---

## Software stack

| Layer | Tools |
|---|---|
| Middleware | ROS 2 (Humble / Jazzy), `rclpy`, `tf2`, `ros_gz_bridge` |
| Drivers | `sllidar_ros2`, `usb_cam` |
| Simulation | Gazebo Harmonic, `ros_gz_sim`, RViz2 |
| Firmware | Arduino C++ (PWM, quadrature encoder, Hall sensors) |
| Point clouds | Open3D, NumPy, PCL-style PCD/PLY |
| Analysis | MATLAB (voxel grid, morphological closing, isosurface) |
| BIM | Autodesk Revit |

### ROS 2 topic graph (hardware)

```
[RPLIDAR A1] ── /scan ───────────────┐
                                     ▼
[Arduino] ── /dev/ttyUSB1 ── [motor_controller] ── /motor_angle ──► [scanner_hardware] ──► hardware_scan.pcd
                                                                          ▲
[LifeCam L] ── /camera1/image ─────────────────────────────────────────────┘ (visual reference)
[LifeCam R] ── /camera2/image
[tf2 static] ── map → laser (pitch −90°)
```

---

## Repository layout

```
portable-3d-laser-scanner/
├── README.md
├── LICENSE                  # MIT (code)
├── LICENSE-docs             # CC BY 4.0 (docs and figures)
├── CITATION.cff
├── CONTRIBUTORS.md
├── docs/                    # design, software, algorithms, results
├── hardware/
│   ├── bom.csv
│   ├── arduino/             # firmware for the DC motor + encoder build
│   └── diagrams/
├── ros2_ws/src/portable_laser_scanner/
│   ├── launch/              # simulation, hardware, cameras, display
│   ├── portable_laser_scanner/  # ROS 2 Python nodes
│   ├── urdf/                # scanner + motor-test models
│   ├── worlds/              # Gazebo Harmonic world
│   ├── config/              # RViz2 + ros_gz_bridge config
│   └── models/              # notes on lab/chair models
├── reconstruction/
│   ├── python/              # Open3D BPA / Alpha Shape / indoor pipeline
│   └── matlab/              # volumetric reconstruction
└── results/
    ├── figures/             # curated figures + comparisons
    └── tables/              # CSV versions of the thesis tables
```

---

## Quick start

### 1. Simulation (no hardware required)

```bash
# ROS 2 Humble or Jazzy + Gazebo Harmonic + ros_gz
# (the distro is part of the package name, e.g. ros-jazzy-ros-gz)
sudo apt install ros-$ROS_DISTRO-ros-gz

cd ros2_ws
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash

ros2 launch portable_laser_scanner simulation.launch.py
```

Gazebo opens the lab world, the scanner is spawned, and RViz2 shows the live `/scan` and robot model. The `robot_controller` node sweeps the stage; `scanner_to_pcd` writes `world_scan.pcd` when the sweep completes.

### 2. Hardware scan

```bash
# Terminal 1 — LiDAR
ros2 launch sllidar_ros2 sllidar_a1_launch.py \
  serial_port:=/dev/ttyUSB0 serial_baudrate:=115200 scan_mode:=Express

# Terminal 2 — vertical LiDAR frame
ros2 run tf2_ros static_transform_publisher 0 0 0 0 -1.5708 0 map laser

# Terminal 3 — cameras (optional, visual reference)
ros2 launch portable_laser_scanner dual_lifecam.launch.py

# Terminal 4 — Arduino bridge
ros2 run portable_laser_scanner motor_controller --ros-args -p port:=/dev/ttyUSB1

# Terminal 5 — point cloud accumulator
ros2 run portable_laser_scanner scanner_hardware --ros-args -p pcd_path:=hardware_scan.pcd
```

Or use the combined launch file:

```bash
ros2 launch portable_laser_scanner scanner_hardware.launch.py
```

> Serial devices are commonly `/dev/ttyUSB0` (LiDAR) and `/dev/ttyUSB1` (Arduino), but they can swap. Check `ls /dev/ttyUSB*` and add your user to the `dialout` group.

### 3. Reconstruction

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r reconstruction/python/requirements.txt

# Object-level: Ball Pivoting
python reconstruction/python/chair_bpa.py --input data/chair.ply

# Object-level: Alpha Shape (recommended)
python reconstruction/python/chair_alpha_shape.py --input data/chair.ply --alpha 0.03

# Room-scale PCD cleanup + reconstruction
python reconstruction/python/indoor_reconstruct.py --input data/room.pcd
```

Sample scans are **not** included in this repository; point the scripts at your own `.ply` / `.pcd` files.

### 4. Arduino firmware

Open [`hardware/arduino/scanner_firmware/scanner_firmware.ino`](hardware/arduino/scanner_firmware/scanner_firmware.ino) in the Arduino IDE, select **Arduino Uno**, and upload. The firmware accepts a PWM setpoint over serial and streams angle/encoder/Hall status back at 9600 baud.

---

## Documentation

| Document | Contents |
|---|---|
| [01 — System overview](docs/01-system-overview.md) | Problem, objectives, architecture, methodology |
| [02 — Hardware](docs/02-hardware.md) | Component selection, specs, mechanical design |
| [03 — ROS 2 software](docs/03-ros2-software.md) | Nodes, topics, TF tree, launch order |
| [04 — Simulation](docs/04-simulation.md) | Gazebo Harmonic, URDF, plugins, bridge, validation |
| [05 — Point-cloud algorithm](docs/05-pointcloud-algorithm.md) | Math, state machine, filtering, PCD export |
| [06 — Reconstruction](docs/06-reconstruction.md) | Open3D BPA, Alpha Shape, MATLAB voxel method |
| [07 — Revit / BIM](docs/07-revit-bim.md) | Manual model, simulated scan, hardware scan |
| [08 — Results](docs/08-results.md) | Simulation vs hardware, reconstruction, limitations |
| [09 — Future work](docs/09-future-work.md) | Real-time fusion, second axis, ML segmentation |
| [BOM](docs/BOM.md) · [Wiring](docs/wiring.md) | Component list and reference wiring |
| [Build & run](docs/build-and-run.md) · [Troubleshooting](docs/troubleshooting.md) | Setup recipes and fixes |
| [Publishing](docs/publishing.md) | Push this folder to GitHub |

---

## Honest limitations

- **Single rotation axis.** The deployed scanner sweeps one axis, producing a cylindrical field of view with blind zones near the top and bottom. Adding a second (pitch) axis is the main mechanical upgrade described in the future-work notes.
- **No real-time colorization.** The hardware pipeline exports geometry; camera feeds are visual reference. Pixel-level RGB–LiDAR fusion remains future work.
- **Sensor noise and reflectivity.** The RPLIDAR A1 is rated at roughly ±1–3 cm depending on distance and surface. Glass and polished metal can drop returns; dark matte surfaces reduce range.
- **CPU-only reconstruction.** Room-scale reconstruction without a GPU produces smoother, less detailed surfaces. Alpha Shape worked best on compact objects; volumetric filling over-smoothed the room.
- **Offline processing.** Reconstruction is performed in Python/MATLAB after acquisition, not inside the ROS 2 graph.
- **Lab-scale validation.** Results cover indoor spaces; outdoor operation would need weatherproofing and global localization.

These are discussed in [`docs/08-results.md`](docs/08-results.md) and [`docs/09-future-work.md`](docs/09-future-work.md).

---

## Team

| Name | Seat | Contributions |
|---|---|---|
| **Syed Muhammad Shaheer Hashmi** | EL-22090 | Motor/driver/encoder selection and load testing; mechanical assembly; point-cloud reconstruction in Python/Open3D and MATLAB (BPA, Alpha Shape, volumetric). |
| **Arham Zafar** | EL-22093 | Hardware integration and validation; sensor mounting and wiring; vision system upgrade; final assembly; lab deployment. |
| **Syed Ahmed Zulfiqar** | EL-22110 | ROS 2 setup and Arduino–ROS serial control; LiDAR/camera interfacing; URDF/Xacro, Gazebo Harmonic simulation, launch files; real-world scanning. |
| **Ahmed Zaheer** | EL-22310 | ROS configuration and visualization; Revit floor plan, 3D lab model, Gazebo environment, and point-cloud-based reconstruction. |

**Advisor:** Dr. Riaz Un Nabi Jafri, Associate Professor, Department of Electronics Engineering, NED University of Engineering and Technology.

See [`CONTRIBUTORS.md`](CONTRIBUTORS.md) for the full contribution statement.

---

## Citation

If you reference this project, please cite the thesis:

```bibtex
@thesis{hashmi2026portable3d,
  title  = {Design and Implementation of a Portable 3D Laser Scanning System with RGB Fusion},
  author = {Hashmi, Syed Muhammad Shaheer and Zafar, Arham and Zulfiqar, Syed Ahmed and Zaheer, Ahmed},
  school = {NED University of Engineering and Technology},
  year   = {2026},
  type   = {Undergraduate Final Year Project Report},
  note   = {Department of Electronics Engineering, Group 06}
}
```

A machine-readable [`CITATION.cff`](CITATION.cff) is included.

---

## License

- **Source code** (ROS 2 package, firmware, reconstruction scripts): [MIT](LICENSE).
- **Documentation and figures**: [CC BY 4.0](LICENSE-docs).

The original thesis text and figures remain the work of the authors and NED University. Figures are reproduced here for project documentation with attribution.

---

## Acknowledgements

This project was carried out in the **Autonomous Systems Lab**, Department of Electronics Engineering, NED University of Engineering and Technology. The authors thank Dr. Riaz Un Nabi Jafri for supervision, and the department and lab staff for equipment, space, and support.
