# 08 — Results

## 8.1 Summary

The project produced four kinds of evidence:

1. a working simulation of the full scanner and pipeline;
2. real point clouds of an indoor lab;
3. reconstructed surfaces from object-level and room-scale data;
4. Revit models built from manual, simulated, and hardware data.

The consistent result across all four is that **encoder-driven rotation plus a simple 2D→3D transform is sufficient to produce usable indoor geometry** — and that the remaining errors are dominated by sensor noise, sparse sampling, and single-axis coverage rather than by the transform itself.

## 8.2 Simulation results

| Metric | Value |
|---|---|
| Physics step | 1 ms |
| Real-time factor | 1.0 |
| LiDAR rate | 10 Hz |
| Samples per scan | 360 |
| Measurements per second | 3,600 |
| Points per half-turn sweep | tens of thousands |

<p align="center">
  <img src="../results/figures/simulation/reconstructed-pointcloud.png" alt="Simulated lab point cloud" width="100%">
</p>

The simulated cloud resolves the lab walls, the office chair, and the visitor chair at their configured positions. This validates the transform, the TF tree, and the bridge timing.

## 8.3 Hardware results

The scanner was deployed in the Autonomous Systems Lab and swept ±85°.

<p align="center">
  <img src="../results/figures/hardware/lab-pointcloud.png" alt="Hardware point cloud of the lab" width="100%">
</p>

Walls, floor boundaries, doorways, and furniture are visible. Point density varies with distance and surface angle, as expected from a triangulation LiDAR.

<p align="center">
  <img src="../results/figures/hardware/lab-pointcloud-overhead.png" alt="Overhead view showing the sweep pattern" width="420">
</p>

The overhead view shows the sweep pattern: denser bands where the stage moved slowly or paused, and gaps where surfaces were occluded or non-reflective.

## 8.4 Simulation vs. hardware

<p align="center">
  <img src="../results/figures/comparisons/sim-vs-real-pointcloud.png" alt="Simulation vs hardware point cloud" width="100%">
</p>

| Aspect | Simulation | Hardware |
|---|---|---|
| Density | Uniform | Spatially variable |
| Noise | None | ~±1–3 cm, distance/reflectivity dependent |
| Completeness | Complete | Occlusions and dropouts |
| Surface response | Ideal | Glass/metal problematic; dark matte reduces range |
| Timing | Perfect clock | USB/serial latency, stepper/DC speed variation |
| Geometry | Faithful to world | Faithful to real lab, with noise |

The hardware cloud is visibly noisier, yet the room's structure is preserved. That is the key validation: the method survives contact with real sensors.

## 8.5 Reconstruction results

### Chair

<p align="center">
  <img src="../results/figures/comparisons/chair-raw-bpa-alpha.png" alt="Raw vs BPA vs Alpha Shape" width="100%">
</p>

- Raw PLY: visible gaps.
- Ball Pivoting: better continuity, residual holes.
- Alpha Shape: most complete and geometrically faithful; chosen as final.

### Indoor scan

<p align="center">
  <img src="../results/figures/comparisons/indoor-pcd-before-after.png" alt="Indoor PCD before and after" width="100%">
</p>

Open3D processing reduced gaps and connected previously separate regions. Some smoothing remains because the input cloud is sparse.

### MATLAB volumetric

<p align="center">
  <img src="../results/figures/reconstruction/matlab-voxel-reconstruction.jpg" alt="MATLAB volumetric reconstruction" width="470">
</p>

Voxel filling plus morphological closing improved continuity but over-smoothed the room. It demonstrates the trade-off: aggressive filling buys completeness at the cost of geometric sharpness.

## 8.6 Revit results

<p align="center">
  <img src="../results/figures/comparisons/revit-manual-vs-scan.png" alt="Manual, Gazebo, and hardware Revit reconstructions" width="100%">
</p>

- The manual model is clean and BIM-structured but approximate.
- The Gazebo-based reconstruction aligns cleanly and validates the method.
- The hardware-based reconstruction captures the real room, including imperfections.

Together they show a complete **scan-to-BIM** path, not just a point-cloud demo.

## 8.7 Objective check

| Objective | Status | Evidence |
|---|---|---|
| Portable, vibration-resistant platform | Achieved | Tripod build, load testing, stable scans |
| Integrated ROS-based control | Achieved | Five-node hardware pipeline, simulation pipeline |
| RGB-enhanced point clouds + reconstruction | Partially achieved | Colorized clouds and reconstruction demos; pixel-level fusion is future work |
| Structural feature detection / BIM | Achieved (manual-assisted) | Revit floor plans and 3D models from scans |

"Partially achieved" is deliberate: the thesis documents colorized point clouds and RGB fusion as a design goal, while the deployed pipeline uses cameras primarily as visual reference and performs reconstruction offline.

## 8.8 Limitations

- **Single axis** — cylindrical coverage; blind zones top and bottom.
- **No real-time color fusion** — no calibrated camera–LiDAR extrinsics in the acquisition loop.
- **Sensor noise** — RPLIDAR A1 accuracy is distance- and surface-dependent.
- **Sparse room-scale data** — reconstruction over-smooths when filling large gaps.
- **CPU-only processing** — limits mesh resolution and experiment size.
- **Offline pipeline** — no live mesh generation in ROS 2.
- **Indoor scope** — no GPS/SLAM for outdoor global referencing.

## 8.9 Takeaway

A low-cost scanner built from a 2D LiDAR, a geared motor with encoder feedback, commodity cameras, and ROS 2 can produce point clouds good enough for indoor documentation and Revit-based reconstruction. The dominant error sources are physical (sampling, noise, occlusions) rather than algorithmic, which is exactly where the future-work list points.

See [09 — Future work](09-future-work.md) for the concrete next steps.
