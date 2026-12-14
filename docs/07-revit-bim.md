# 07 — Revit / BIM

## 7.1 Why Revit

Autodesk Revit is a Building Information Modelling environment where walls, floors, doors, windows, and rooms carry both geometry and semantic information. Unlike a pure drawing tool, it supports:

- 2D floor plans and 3D models in the same file;
- point-cloud import and snapping;
- architectural elements with real-world dimensions.

For this project, Revit is the bridge between raw scans and a **scan-to-BIM** deliverable.

## 7.2 The three-stage workflow

1. **Manual model** — draw the Autonomous Systems Lab floor plan in Revit and extrude it into a 3D architectural model.
2. **Simulation-based reconstruction** — recreate the lab in Gazebo, scan it in simulation, and import the resulting PCD into Revit.
3. **Hardware-based reconstruction** — scan the real lab, import the hardware PCD, and reconstruct the actual space.

This gives three representations of the same room, each with a different purpose:

| Representation | Strength | Limitation |
|---|---|---|
| Manual Revit model | Clean, structured, BIM-ready | Approximate; not survey-accurate |
| Gazebo reconstruction | Complete, noise-free geometry | Idealized world, not the real lab |
| Hardware reconstruction | Real geometry and real imperfections | Noise, occlusion, sparse regions |

## 7.3 Manual floor plan

<p align="center">
  <img src="../results/figures/revit/floor-plan.jpg" alt="Revit floor plan of the Autonomous Systems Lab" width="620">
</p>

The plan captures the lab's outer walls, openings, and main room proportions. Dimensions were taken from the physical space and used to constrain the model.

## 7.4 3D architectural model

<p align="center">
  <img src="../results/figures/revit/revit-3d-model.jpg" alt="3D Revit model of the lab" width="620">
</p>

Walls are extruded to height, windows and doors are cut as openings, and floors/ceilings close the volume. The result is a clean architectural shell suitable for visualization and downstream BIM work.

## 7.5 Gazebo-based reconstruction

The lab was rebuilt as a Gazebo world, scanned with the simulated scanner, and the resulting point cloud was imported into Revit.

<p align="center">
  <img src="../results/figures/comparisons/revit-manual-vs-scan.png" alt="Manual, Gazebo, and hardware reconstructions side by side" width="100%">
</p>

Because the simulated scan is noise-free and complete, the imported cloud aligns cleanly with the Revit geometry. Wall planes, window openings, and the gate/door positions can be traced directly.

## 7.6 Hardware-based reconstruction

<p align="center">
  <img src="../results/figures/revit/raw-pointcloud-revit.jpg" alt="Raw hardware point cloud imported into Revit" width="600">
</p>

The raw hardware scan is noisier and less dense than the simulated cloud, but the room's major planes and openings are still visible.

<p align="center">
  <img src="../results/figures/revit/colored-pointcloud-revit.jpg" alt="Colored hardware point cloud in Revit" width="600">
</p>

Color improves interpretability: furniture, wall surfaces, and floor regions are easier to distinguish, which speeds up tracing.

<p align="center">
  <img src="../results/figures/revit/final-reconstruction.jpg" alt="Final Revit reconstruction from hardware point cloud" width="600">
</p>

The final model uses the hardware cloud as the geometric reference. Walls, windows, and the gate/door are aligned to the scanned surfaces, producing a BIM-style model of the **actual** lab rather than an idealized version.

## 7.7 Alignment workflow

1. Import the PCD into Revit and orient it to the project north.
2. Set the work plane to a dominant wall or floor.
3. Trace wall centerlines and openings.
4. Extrude walls and cut openings.
5. Check section and elevation views against the cloud.
6. Adjust element positions where the scan and model disagree.

Scan-to-BIM is iterative: the cloud constrains the model, and the model reveals where the cloud is incomplete.

## 7.8 Comparison

| Criterion | Manual | Gazebo-based | Hardware-based |
|---|---|---|---|
| Geometric accuracy | Approximate | High (virtual truth) | High where scanned |
| Completeness | Complete (designed) | Complete | Gaps from occlusion |
| Noise | None | None | LiDAR noise, reflectivity |
| BIM structure | Fully authored | Traced from clean cloud | Traced from noisy cloud |
| Effort | High (manual drawing) | Medium | Medium–high (cleanup) |
| Purpose | Design/documentation | Method validation | As-built documentation |

## 7.9 What this demonstrates

The three models form an end-to-end pipeline:

```
manual BIM  →  simulated scan  →  hardware scan  →  as-built BIM
```

Each stage adds realism and each stage adds noise. The workflow shows that a low-cost scanner can produce geometry good enough to drive a Revit reconstruction of an indoor space, while also showing why clean simulation is valuable for validating the method before deployment.

## 7.10 Files and figures

- Figures: [`results/figures/revit/`](../results/figures/revit/)
- Comparison: [`results/figures/comparisons/revit-manual-vs-scan.png`](../results/figures/comparisons/revit-manual-vs-scan.png)
- Revit models (`.rvt`) are not redistributed; the figures document the results.
