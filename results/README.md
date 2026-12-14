# Results and Figures

Curated figures extracted from the FYDP thesis and used throughout this repository. Only the figures that carry the project's story are included.

## System

| Figure | Source | Description |
|---|---|---|
| [`system/hardware-assembly.jpg`](figures/system/hardware-assembly.jpg) | Fig. 3.16 | Complete scanner on the survey tripod |
| [`system/methodology-flowchart.png`](figures/system/methodology-flowchart.png) | Fig. 1.1 | End-to-end methodology |

## Simulation

| Figure | Source | Description |
|---|---|---|
| [`simulation/urdf-scanner-gazebo.jpg`](figures/simulation/urdf-scanner-gazebo.jpg) | Fig. 5.1 | Scanner URDF in Gazebo Harmonic |
| [`simulation/lab-world.jpg`](figures/simulation/lab-world.jpg) | Fig. 5.2 | Custom laboratory world |
| [`simulation/rviz2-integrated-view.png`](figures/simulation/rviz2-integrated-view.png) | Fig. 5.5 | RViz2 with robot model, scan, and cameras |
| [`simulation/reconstructed-pointcloud.png`](figures/simulation/reconstructed-pointcloud.png) | Fig. 5.9 | Reconstructed simulation point cloud |

## Hardware

| Figure | Source | Description |
|---|---|---|
| [`hardware/lab-pointcloud.png`](figures/hardware/lab-pointcloud.png) | Fig. 6.2 | Real lab point cloud |
| [`hardware/lab-pointcloud-overhead.png`](figures/hardware/lab-pointcloud-overhead.png) | Fig. 6.4 | Overhead view of the sweep pattern |
| [`hardware/motor-performance-curve.jpg`](figures/hardware/motor-performance-curve.jpg) | Fig. 3.6 | PWM vs RPM under load |

## Reconstruction

| Figure | Source | Description |
|---|---|---|
| [`reconstruction/chair-raw-pointcloud.jpg`](figures/reconstruction/chair-raw-pointcloud.jpg) | Fig. 7.2 | Raw chair PLY |
| [`reconstruction/chair-ball-pivoting.jpg`](figures/reconstruction/chair-ball-pivoting.jpg) | Fig. 7.3 | Ball Pivoting mesh |
| [`reconstruction/chair-alpha-shape.jpg`](figures/reconstruction/chair-alpha-shape.jpg) | Fig. 7.4 | Alpha Shape mesh (final) |
| [`reconstruction/indoor-pcd-raw.jpg`](figures/reconstruction/indoor-pcd-raw.jpg) | Fig. 7.5(a) | Raw indoor PCD |
| [`reconstruction/indoor-pcd-reconstructed.jpg`](figures/reconstruction/indoor-pcd-reconstructed.jpg) | Fig. 7.5(b) | Reconstructed indoor PCD |
| [`reconstruction/matlab-voxel-reconstruction.jpg`](figures/reconstruction/matlab-voxel-reconstruction.jpg) | Fig. 7.8(a) | MATLAB volumetric reconstruction |

## Revit / BIM

| Figure | Source | Description |
|---|---|---|
| [`revit/floor-plan.jpg`](figures/revit/floor-plan.jpg) | Fig. 8.1 | Floor plan of the Autonomous Systems Lab |
| [`revit/revit-3d-model.jpg`](figures/revit/revit-3d-model.jpg) | Fig. 8.2 | 3D architectural model |
| [`revit/raw-pointcloud-revit.jpg`](figures/revit/raw-pointcloud-revit.jpg) | Fig. 8.12 | Raw hardware cloud in Revit |
| [`revit/colored-pointcloud-revit.jpg`](figures/revit/colored-pointcloud-revit.jpg) | Fig. 8.13 | Colored hardware cloud in Revit |
| [`revit/final-reconstruction.jpg`](figures/revit/final-reconstruction.jpg) | Fig. 8.15 | Final hardware-based Revit reconstruction |
| [`revit/manual-revit-model.jpg`](figures/revit/manual-revit-model.jpg) | Fig. 8.16(a) | Manual model |
| [`revit/gazebo-based-reconstruction.jpg`](figures/revit/gazebo-based-reconstruction.jpg) | Fig. 8.16(b) | Gazebo-based reconstruction |
| [`revit/hardware-based-reconstruction.jpg`](figures/revit/hardware-based-reconstruction.jpg) | Fig. 8.16(c) | Hardware-based reconstruction |

## Comparisons

| Figure | Built from | Description |
|---|---|---|
| [`comparisons/sim-vs-real-pointcloud.png`](figures/comparisons/sim-vs-real-pointcloud.png) | Figs. 5.9 + 6.2 | Simulation vs real hardware |
| [`comparisons/chair-raw-bpa-alpha.png`](figures/comparisons/chair-raw-bpa-alpha.png) | Figs. 7.2–7.4 | Raw → Ball Pivoting → Alpha Shape |
| [`comparisons/indoor-pcd-before-after.png`](figures/comparisons/indoor-pcd-before-after.png) | Figs. 7.5(a)/(b) | Before vs after Open3D |
| [`comparisons/revit-manual-vs-scan.png`](figures/comparisons/revit-manual-vs-scan.png) | Figs. 8.16(a)–(c) | Manual vs simulated vs hardware BIM |

## Notes

- Figures are reproduced from the thesis for project documentation. See [`LICENSE-docs`](../LICENSE-docs) (CC BY 4.0) and the attribution note in the README.
- Revit and MATLAB screenshots were lightly cropped to remove application chrome; no image content was altered otherwise.
- Point-cloud datasets themselves are not included. See [build-and-run](../docs/build-and-run.md) for how to regenerate them.

## Tables

CSV versions of the hardware and simulation tables are in [`tables/`](tables/).
