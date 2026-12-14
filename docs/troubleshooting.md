# Troubleshooting

## Serial and permissions

**`Permission denied: '/dev/ttyUSB0'`**

```bash
sudo usermod -aG dialout $USER
# log out and back in, or run: newgrp dialout
```

**LiDAR and Arduino swapped ports**

They can enumerate in either order. Use stable paths:

```bash
ls -l /dev/serial/by-id/
```

Then pass `serial_port:=/dev/serial/by-id/usb-...` or add udev rules.

**`/motor_angle` never appears**

- Confirm the Arduino is streaming `Angle:` lines at 9600 baud in the serial monitor.
- Check the port in `motor_controller` matches the Arduino.
- Only one process can open a serial port at a time — close the Arduino serial monitor before launching the node.

## LiDAR

**No `/scan` topic**

- Confirm `sllidar_ros2` is built and sourced.
- Try the default baud rate (115200) and `scan_mode:=Standard` if Express fails.
- Check the USB adapter is recognized: `dmesg | tail`.

**Scan rate lower than 10 Hz**

USB bandwidth or the adapter may be marginal. Use a powered hub and close other camera streams.

## TF and frames

**`Could not transform laser to map`**

Start the static transform:

```bash
ros2 run tf2_ros static_transform_publisher 0 0 0 0 -1.5708 0 map laser
```

**Point cloud is mirrored or rotated**

- Flip the sign of the stage angle in the node, or reverse the motor direction.
- Confirm the LiDAR is pitched −90° about the correct axis.
- Verify `map → laser` uses `0 0 0 0 -1.5708 0`. The positional CLI order is `x y z yaw pitch roll`, so this is zero yaw, −90° pitch, zero roll.

**Cloud is displaced vertically by ~18 cm**

Set `z_offset:=0.18` for the hardware node. The simulation uses 0 because the URDF already encodes the mounting height.

## Point-cloud output

**`hardware_scan.pcd` is empty or tiny**

- The state machine may never have crossed −85°. Echo `/motor_angle` and check the sign and range.
- `r_min`/`r_max` may be filtering everything. Inspect a single scan.
- The PCD is written on completion or `Ctrl+C`; check the working directory.

**Open3D cannot open the PCD**

- Confirm the file is not zero bytes.
- Use `open3d.io.read_point_cloud(path)` and print `len(pcd.points)`.
- If the node wrote an ASCII PCD, CloudCompare/MeshLab can also open it.

**Open3D window does not open over SSH**

Set `--no-visualize` where supported, or run on a machine with a display. Saving the mesh still works headless.

## Gazebo / simulation

**Gazebo opens but no robot**

- Check the spawn service logs; the entity may have failed due to a URDF error.
- Validate the xacro: `xacro urdf/scanner.urdf.xacro > /tmp/scanner.urdf`.
- Confirm `GZ_SIM_RESOURCE_PATH` includes `models/`.

**No `/scan` in simulation**

- Confirm the `ros_gz_bridge` node started and the topic map includes `/scan`.
- Check `gz topic -l` for the Gazebo-side topic.
- Ensure the LiDAR plugin is attached to the correct link.

**`use_sim_time` warnings**

Set `use_sim_time:=true` for all nodes, and make sure `/clock` is bridged. A node started before Gazebo may hold a stale clock.

**RViz shows nothing**

- Fixed frame `world` must exist.
- Add `RobotModel` and confirm `/robot_description` is published.
- Check the display's topic names match the bridge output.

## Build issues

**`colcon build` cannot find a package**

```bash
rosdep install --from-paths src --ignore-src -r -y
source /opt/ros/$ROS_DISTRO/setup.bash
```

**Python module not found at runtime**

Re-source `install/setup.bash` after building. If using a venv, install the same dependencies in it.

**`usb_cam` not found**

```bash
sudo apt install ros-$ROS_DISTRO-usb-cam
```

## Reconstruction

**Alpha Shape produces fragments**

Increase `alpha` (e.g., 0.03 → 0.05) or downsample less aggressively.

**Mesh is a blob**

The cloud is too sparse or `alpha`/voxel size is too large. Crop to a smaller region and retune.

**MATLAB runs out of memory**

Increase the voxel size (coarser grid) or crop the cloud before `pcshow`/`isosurface`.

## Still stuck?

Open an issue with:

- ROS distro and Gazebo version,
- the exact command,
- relevant log output,
- a screenshot of RViz/Gazebo if visual.
