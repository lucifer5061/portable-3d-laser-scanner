# 01 — System Overview

## 1.1 Background

Accurate 3D spatial documentation is increasingly important in civil engineering, architecture, industrial inspection, and heritage preservation. Traditional methods — hand measurements, total stations, and analogue survey tools — are economical for small jobs but struggle with speed, repeatability, and complex geometry.

Terrestrial laser scanners solve this, but commercial systems are expensive and usually out of reach for students, small practices, and conservation teams. Low-cost alternatives built around 2D LiDAR often produce incomplete point clouds, provide no color, and require manual post-processing.

This project builds a **portable, stationary 3D scanner** that addresses those gaps using off-the-shelf components.

## 1.2 Problem statement

How can a 2D LiDAR, a geared motor, an encoder, and an RGB camera be combined into a portable scanner that produces dense, colorized, and structurally meaningful 3D point clouds at low cost?

Sub-problems:

1. **Mechanical stability** — the sensor payload must rotate smoothly without vibration that would distort geometry.
2. **Angle accuracy** — every 2D scan line must be placed at the correct 3D orientation.
3. **Data integration** — LiDAR, camera, and motor feedback must be time-aligned and synchronized.
4. **Completeness** — raw scans contain gaps; reconstruction must fill them without destroying geometry.
5. **Usability** — the output must be usable in downstream tools such as Revit and Open3D.

## 1.3 Objectives

| # | Objective | Delivered as |
|---|---|---|
| 1 | Design a portable, vibration-resistant scanning platform | Tripod-mounted wooden enclosure, 369:1 geared drive, rigid sensor mounting |
| 2 | Integrate sensors and actuators under ROS-based control | ROS 2 nodes for serial motor control, LiDAR, cameras, transforms, and point-cloud generation |
| 3 | Generate RGB-enhanced point clouds and reconstruct surfaces | Dual cameras for color reference, Open3D Ball Pivoting / Alpha Shape, MATLAB volumetric reconstruction |
| 4 | Detect and represent structural features | Revit floor plans and 3D models produced from manual, simulated, and hardware point-cloud data |

## 1.4 Methodology

<p align="center">
  <img src="../results/figures/system/methodology-flowchart.png" alt="Methodology flowchart" width="420">
</p>

1. **Setup and initialization** — mount the scanner on a tripod, connect LiDAR, cameras, Arduino, and power.
2. **ROS-based control and synchronization** — start the LiDAR driver, static transform, camera nodes, motor bridge, and accumulator.
3. **3D scanning** — rotate the stage through ±85° while recording 2D scans.
4. **RGB fusion** — capture synchronized imagery for colorization and visual validation.
5. **Surface reconstruction** — process the raw cloud in Open3D or MATLAB to close gaps and build surfaces.
6. **Modelling** — import point clouds into Revit for floor plans and architectural models.
7. **Validation** — compare simulated, hardware, and manually modelled results.
8. **Visualization** — inspect the final point clouds and models in RViz2, Open3D, MATLAB, and Revit.

## 1.5 System architecture

```mermaid
flowchart LR
    subgraph Sensing
        L[2D LiDAR<br/>RPLIDAR A1]
        C1[Left camera]
        C2[Right camera]
    end

    subgraph Motion
        M[DC gear motor<br/>369:1]
        E[Encoder + Hall sensors]
        D[BTS7960 driver]
        A[Arduino Uno R3]
    end

    subgraph Compute["Host PC — ROS 2"]
        N1[LiDAR driver]
        N2[motor_controller]
        N3[scanner_hardware]
        N4[dual camera nodes]
        TF[static TF + RViz2]
    end

    L -->|/scan| N1 --> N3
    A <-->|USB serial| N2
    E --> A
    A --> D --> M
    N2 -->|/motor_angle| N3
    C1 --> N4
    C2 --> N4
    N4 --> TF
    N3 -->|hardware_scan.pcd| P[(Point cloud)]
    P --> R[Open3D / MATLAB]
    P --> V[Autodesk Revit]
```

The same transformation and state machine are implemented twice:

- **Simulation** — `scanner_to_pcd.py` consumes `/scan` and joint state from Gazebo.
- **Hardware** — `scanner_hardware.py` consumes `/scan` and `/motor_angle` from the Arduino bridge.

This shared structure is what makes the simulation a meaningful pre-deployment validation rather than a separate demo.

## 1.6 Design principles

- **Low cost and repairability** — commodity sensors, Arduino-class control, 3D-printable/wooden mounts.
- **Deterministic motion** — geared DC motor with encoder rather than open-loop rotation.
- **Sensor-agnostic software** — anything publishing `sensor_msgs/LaserScan` can feed the pipeline.
- **Validate in simulation first** — URDF, transforms, and reconstruction logic are exercised in Gazebo Harmonic before touching hardware.
- **Honest outputs** — raw scans are exported unchanged; reconstruction is a separate, documented step.

## 1.7 Scope and project constraints

- Indoor, lab-scale environments (roughly 5–10 m rooms).
- Static scan positions; no mobile mapping or SLAM.
- Single rotation axis in the deployed prototype.
- Offline reconstruction on CPU-only hardware.
- The design specifies a Hokuyo UTM-30LX; the deployed build uses an RPLIDAR A1.

## 1.8 Where to go next

- Hardware details: [02 — Hardware](02-hardware.md)
- ROS 2 graph and launch order: [03 — ROS 2 software](03-ros2-software.md)
- Simulation model: [04 — Simulation](04-simulation.md)
- Point-cloud mathematics: [05 — Point-cloud algorithm](05-pointcloud-algorithm.md)
