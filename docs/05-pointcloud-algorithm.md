# 05 — Point-Cloud Algorithm

## 5.1 The 2D → 3D idea

A 2D LiDAR reports ranges in a plane. Mount that plane **vertically** on a stage that rotates about **Z**, and each scan sweeps a great circle around the scanner. Recording many scans at known stage angles turns those circles into a dense 3D shell.

Two angles define every point:

- `α` — beam angle inside the LiDAR scan (from the sensor's forward axis);
- `θ` — stage rotation angle (from the world X-axis).

## 5.2 Transformation

For range `r`, the point in the world frame is:

```
x = -r · sin(α) · sin(θ)
y =  r · sin(α) · cos(θ)
z = -r · cos(α)          # simulation
z =  r · cos(α) + z_off  # hardware
```

### Where the signs come from

The LiDAR is pitched 90° in the URDF, so the sensor's local `+X` axis points along world `−Z`. The beam's local direction is `(cos α, sin α, 0)` in the scan plane; rotating it by the pitch and then by the stage yaw produces the expressions above. The negative `x` term comes from the URDF frame convention.

### Simulation vs. hardware

| Term | Simulation | Hardware |
|---|---|---|
| `z` | `−r cos α` | `r cos α + z_off` |
| `z_off` | 0.0 m (URDF encodes the mounting chain) | **0.18 m** (LiDAR optical centre above the motor axis) |
| `θ` source | Gazebo joint state | `/motor_angle` from Arduino |
| Sign of `cos α` | negative | positive |

The hardware offset compensates for the physical gap between the LiDAR's optical centre and the stage's rotation axis. Without it, horizontal surfaces appear displaced by 18 cm.

## 5.3 Geometry sketch

```
                side view (stage at θ = 0)
                        z
                        ▲
                        │        beam
                        │       ╱
                        │      ╱  α
                        │     ●───────► y
                        │   LiDAR (pitched 90°)
                        │
              ──────────┴──────────► x
                    rotation axis
```

As `θ` advances, the vertical fan rotates around the axis, tracing a cylinder. The LiDAR's own 360° field of view means a **180° mechanical sweep already covers the full sphere**; the deployed code records ±85° for margin.

## 5.4 Filtering

Before transformation, each range reading is rejected if:

- it is `NaN` or infinite;
- `r < r_min` (0.1 m);
- `r > r_max` (10.0 m in simulation; the sensor's effective range on hardware).

Only valid points are transformed and appended. No voxel downsampling is applied during acquisition — the raw cloud is preserved so downstream processing can choose its own filters.

## 5.5 Simulation accumulator

`scanner_to_pcd.py`:

1. Subscribes to `/scan` and the Gazebo joint state.
2. Stores the initial joint angle.
3. Accumulates the absolute rotation.
4. Transforms every valid range using `θ = joint position`, `z = −r cos α`.
5. When `|θ − θ₀| ≥ π`, saves `world_scan.pcd` with Open3D and exits.

The 180° threshold, combined with the 360° LiDAR FoV, produces full coverage with one mechanical half-turn.

## 5.6 Hardware accumulator

`scanner_hardware.py` implements a three-state machine:

```
             angle ≤ −85°
   ┌────────┐             ┌───────────┐            angle ≥ +85°           ┌──────────┐
   │  Idle  │────────────►│ Recording │──────────────────────────────────►│ Complete │
   └────────┘             └───────────┘                                   └──────────┘
        ▲                       │                                              │
        │                       │ KeyboardInterrupt                            │ save PCD
        └───────────────────────┴──────────────────────────────────────────────┘
```

| State | Entry condition | Behaviour |
|---|---|---|
| Idle | start-up | Ignore scans; wait for the sweep to reach the start angle |
| Recording | `angle ≤ −85°` | Transform and append every valid scan |
| Complete | `angle ≥ +85°` | Save `hardware_scan.pcd`, call `rclpy.shutdown()` |

Thresholds are ROS parameters (`start_angle_deg`, `end_angle_deg`) and can be changed without editing code.

### Why ±85° instead of ±90°

The mechanical stage approaches its limits near ±90°. Stopping at ±85° avoids pushing against the end stops, reduces vibration, and leaves the extreme beams to the LiDAR's own 360° coverage.

## 5.7 Pseudocode

```python
for scan in lidar_scans:
    theta = radians(current_stage_angle)

    for i, r in enumerate(scan.ranges):
        if not is_valid(r):
            continue

        alpha = scan.angle_min + i * scan.angle_increment
        x = -r * sin(alpha) * sin(theta)
        y =  r * sin(alpha) * cos(theta)
        z =  r * cos(alpha) + z_offset

        points.append((x, y, z))

    if angle >= end_angle:
        save_pcd(points)
        break
```

## 5.8 Output

| Property | Value |
|---|---|
| Format | PCD (ASCII or binary, Open3D default) |
| Fields | `x, y, z` |
| Frame | Scanner/world frame |
| File | `hardware_scan.pcd` or `world_scan.pcd` |
| Color | Not embedded in the acquisition node; cameras provide reference imagery |

PCD is chosen because it is native to ROS/PCL workflows and opens directly in Open3D, CloudCompare, MeshLab, and MATLAB.

## 5.9 Practical notes

- **Timestamp alignment.** The hardware node uses the latest angle for each scan. At 10 Hz and 17–21 RPM, the stage moves only a few degrees between scans, so the approximation is small. Better time synchronization would tighten it further.
- **Motor direction.** If the cloud appears mirrored, flip the sign of `θ` or swap the motor direction — the transform assumes a consistent yaw convention.
- **Angle units.** `/motor_angle` is in degrees; convert to radians before use.
- **Z offset.** Measure it for your build; 0.18 m is specific to the thesis assembly.
- **Partial scans.** The interrupt handler writes whatever has been accumulated, which is useful during bring-up.

## 5.10 Related code

- [`scanner_hardware.py`](../ros2_ws/src/portable_laser_scanner/portable_laser_scanner/scanner_hardware.py)
- [`scanner_to_pcd.py`](../ros2_ws/src/portable_laser_scanner/portable_laser_scanner/scanner_to_pcd.py)
- [`motor_controller.py`](../ros2_ws/src/portable_laser_scanner/portable_laser_scanner/motor_controller.py)
- [`robot_controller.py`](../ros2_ws/src/portable_laser_scanner/portable_laser_scanner/robot_controller.py)
