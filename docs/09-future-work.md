# 09 — Future Work

The thesis identifies several directions, ordered here by impact-to-effort.

## 9.1 Real-time RGB–LiDAR fusion

The biggest gap between the design and the deployed system is colorization. The current pipeline exports geometry and uses cameras as visual reference.

Next steps:

- calibrate camera intrinsics and camera–LiDAR extrinsics;
- synchronize timestamps between `/scan` and image topics;
- project each 3D point into the camera image and sample RGB;
- write colored PCD/PLY directly from the ROS 2 node.

This turns the dual-camera setup into a true RGB-fusion sensor rather than a documentation aid.

## 9.2 Dual-axis scanning

The deployed scanner yaws about one axis, leaving blind zones above and below. The 2D→3D transform generalizes directly to a pitch term, so adding a second axis is mostly mechanical: add the actuator and a `pitch` joint, extend the transform with the pitch angle, and update the URDF/TF tree.

Next steps:

- add the pitch actuator and driver;
- model the joint in hardware and simulation;
- sweep pitch while yawing to cover a full sphere;
- update the transform to include the pitch angle.

## 9.3 Real-time reconstruction

Reconstruction currently runs offline in Python/MATLAB.

Next steps:

- integrate Open3D or PCL into a ROS 2 node;
- stream a voxel or mesh representation during scanning;
- publish a preview mesh on completion;
- keep the raw PCD for reproducible offline processing.

## 9.4 Better sensing and motion

| Upgrade | Expected benefit |
|---|---|
| Multi-echo or higher-grade LiDAR | Denser, less noisy clouds; longer range |
| Higher-resolution encoder | Finer angular placement |
| Dedicated stepper driver + stepper motor | Smoother, more repeatable sweeps |
| Vibration isolation | Less geometric jitter |
| Calibrated motor PID | Constant sweep velocity |

## 9.5 Automated semantic segmentation

Revit tracing is manual. A learned segmentation step could classify walls, floors, ceilings, doors, and windows directly from the cloud.

Options:

- classical RANSAC plane extraction for walls/floors;
- learned point-cloud segmentation (e.g., PointNet-style models);
- rule-based opening detection from wall gaps;
- export classified primitives to IFC/Revit.

## 9.6 Outdoor and large-scale operation

Indoor lab scanning is a controlled case. Outdoor infrastructure and heritage work need:

- weatherproof enclosure and cable management;
- GPS or SLAM-based global localization;
- multi-station registration (ICP) for large sites;
- reconstruction tuned for larger, sparser scenes;
- power autonomy (battery + inverter).

## 9.7 Software engineering

- Unit tests for the transform and state machine.
- Rosbag-based regression tests.
- CI for Python lint/format and URDF validation.
- Docker image with ROS 2, Gazebo, and Open3D pinned.
- Configurable sensor profiles (Hokuyo vs RPLIDAR, one vs two cameras).

## 9.8 Data and reproducibility

- Publish sample scans with ground-truth measurements.
- Document calibration procedures and residuals.
- Provide a small benchmark scene for reconstruction parameter tuning.
- Record the exact launch sequence and TF setup used for each result.

These would make it easier for another team to reproduce and extend the work.
