# 06 — Point-Cloud Reconstruction

## 6.1 Why reconstruct

Raw scans are incomplete. Occlusions, sparse sampling, reflective surfaces, and the scanner's single viewpoint leave holes. Reconstruction estimates a surface through the points so the model is usable for visualization, measurement, and BIM.

Two environments were used:

- **Python / Open3D** in an Anaconda environment (`open3d_env`) for object-level and room-scale data.
- **MATLAB** for a volumetric comparison on the room-scale scan.

## 6.2 Data formats

| Format | Used for | Why |
|---|---|---|
| PLY | Chair object | Convenient for object-level meshing and visualization |
| PCD | Indoor scan | Native to LiDAR/ROS workflows |

Both datasets contained gaps before processing.

## 6.3 Object-level: chair

### Raw cloud

<p align="center">
  <img src="../results/figures/reconstruction/chair-raw-pointcloud.jpg" alt="Raw chair point cloud" width="430">
</p>

The raw PLY has visible gaps, especially around the seat and arms, but it is a compact single object — a good reconstruction test case.

### Ball Pivoting (intermediate)

<p align="center">
  <img src="../results/figures/reconstruction/chair-ball-pivoting.jpg" alt="Ball Pivoting reconstruction" width="430">
</p>

Steps:

1. Estimate normals and orient them consistently.
2. Downsample so point spacing is uniform.
3. Run Ball Pivoting with several radii.
4. Keep the mesh that best connects the surface.

BPA improved continuity but left broken regions and small holes. It is presented as an **intermediate** result, not the final model.

### Alpha Shape (final)

<p align="center">
  <img src="../results/figures/reconstruction/chair-alpha-shape.jpg" alt="Alpha Shape reconstruction" width="430">
</p>

Alpha Shape produced the cleanest, most complete chair:

1. Reload the cloud and estimate normals.
2. Generate the mesh with a tuned `alpha`.
3. Compute vertex normals.
4. Apply Taubin smoothing.

The `alpha` parameter controls how tightly the surface follows the points: too small and the mesh fragments; too large and it overfills. A value around **0.03** worked well for this dataset.

### Comparison

<p align="center">
  <img src="../results/figures/comparisons/chair-raw-bpa-alpha.png" alt="Raw vs Ball Pivoting vs Alpha Shape" width="100%">
</p>

| Method | Completeness | Geometric fidelity | Verdict |
|---|---|---|---|
| Raw | Low | High (where present) | Baseline |
| Ball Pivoting | Medium | Medium | Useful intermediate |
| Alpha Shape | High | High | **Best final surface** |

## 6.4 Room-scale: indoor PCD

<p align="center">
  <img src="../results/figures/comparisons/indoor-pcd-before-after.png" alt="Indoor PCD before and after Open3D reconstruction" width="100%">
</p>

The raw indoor scan has large gaps, uneven density, and disconnected regions. The Open3D pipeline:

1. Loads the PCD.
2. Voxel-downsamples to uniform spacing.
3. Removes statistical outliers.
4. Estimates and orients normals.
5. Builds an Alpha Shape surface.
6. Saves the mesh and visualizes it.

The result is visibly more continuous and easier to interpret, though some smoothing and simplification remain because the source cloud is sparse. Reconstruction quality is limited by input density, not only by the algorithm.

## 6.5 MATLAB volumetric comparison

<p align="center">
  <img src="../results/figures/reconstruction/matlab-voxel-reconstruction.jpg" alt="MATLAB volumetric reconstruction" width="470">
</p>

MATLAB was used as an independent test on the room-scale `world_scan.pcd`:

1. Load and display the raw cloud with `pcshow`.
2. Convert to a voxel grid.
3. Apply morphological closing to bridge nearby regions.
4. Smooth the volume.
5. Extract an isosurface and render it with `patch`.

This filled gaps but produced an **overly smooth, "blobby"** model. Fine detail was lost and some surfaces merged. It is a useful demonstration of the completeness-vs-fidelity trade-off, not a better reconstruction than Alpha Shape.

## 6.6 Method comparison

| Aspect | Open3D Ball Pivoting | Open3D Alpha Shape | MATLAB voxel/isosurface |
|---|---|---|---|
| Best scale | Object | Object / small room | Room |
| Completeness | Medium | High | High |
| Fidelity | Medium | High | Low (over-smoothed) |
| Parameters | Pivot radii | `alpha` | Voxel size, closing radius, smoothing |
| Output | Triangle mesh | Triangle mesh | Isosurface patch |
| Verdict | Intermediate | **Best overall** | Useful comparison |

## 6.7 Practical parameter guidance

| Parameter | Effect | Starting point |
|---|---|---|
| `voxel_size` | Downsampling / density | 0.01–0.03 m indoors |
| `nb_neighbors`, `std_ratio` | Outlier removal | 20, 2.0 |
| `radius` (normal estimation) | Normal smoothness | 2–3 × voxel size |
| `radii` (BPA) | Surface detail | 0.005, 0.01, 0.02 m |
| `alpha` (Alpha Shape) | Tightness of fit | 0.02–0.05 for furniture |
| MATLAB voxel size | Volume resolution | 0.05–0.1 m |

Tune on a small crop before running the full cloud.

## 6.8 Computational constraints

No dedicated GPU was available. All reconstruction ran on CPU in Anaconda/Python and MATLAB. Room-scale data is memory- and time-intensive; the chair worked well because it is compact. This is a practical reminder that reconstruction quality depends as much on compute and input density as on the algorithm.

## 6.9 Scripts

| Script | Purpose |
|---|---|
| [`reconstruction/python/chair_bpa.py`](../reconstruction/python/chair_bpa.py) | Ball Pivoting on a PLY |
| [`reconstruction/python/chair_alpha_shape.py`](../reconstruction/python/chair_alpha_shape.py) | Alpha Shape + Taubin smoothing |
| [`reconstruction/python/indoor_reconstruct.py`](../reconstruction/python/indoor_reconstruct.py) | Room-scale PCD cleanup + mesh |
| [`reconstruction/matlab/reconstruct_volumetric.m`](../reconstruction/matlab/reconstruct_volumetric.m) | Voxel/isosurface comparison |
| [`reconstruction/python/requirements.txt`](../reconstruction/python/requirements.txt) | Python dependencies |

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r reconstruction/python/requirements.txt

python reconstruction/python/chair_alpha_shape.py --input chair.ply --alpha 0.03
python reconstruction/python/indoor_reconstruct.py --input world_scan.pcd
```
