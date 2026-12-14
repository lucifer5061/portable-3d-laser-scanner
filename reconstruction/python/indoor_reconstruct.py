#!/usr/bin/env python3
"""Clean and reconstruct a room-scale PCD scan.

Pipeline: voxel downsample -> statistical outlier removal -> normals ->
Alpha Shape -> Taubin smoothing.

Example:
    python indoor_reconstruct.py --input world_scan.pcd --alpha 0.08
"""

import argparse
import sys

import numpy as np
import open3d as o3d


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Input PCD/PLY file")
    parser.add_argument("--output", default="indoor_reconstructed.ply")
    parser.add_argument("--clean-output", default=None, help="Save cleaned cloud")
    parser.add_argument("--voxel", type=float, default=0.02)
    parser.add_argument("--alpha", type=float, default=0.08)
    parser.add_argument("--smooth-iterations", type=int, default=5)
    parser.add_argument("--no-visualize", action="store_true")
    return parser.parse_args()


def main():
    args = parse_args()

    cloud = o3d.io.read_point_cloud(args.input)
    if len(cloud.points) == 0:
        sys.exit(f"No points read from {args.input}")

    print(f"Loaded {len(cloud.points)} points")

    cloud = cloud.voxel_down_sample(args.voxel)
    cloud, _ = cloud.remove_statistical_outlier(nb_neighbors=20, std_ratio=2.0)
    print(f"After downsampling/outlier removal: {len(cloud.points)} points")

    if args.clean_output:
        o3d.io.write_point_cloud(args.clean_output, cloud)
        print(f"Saved cleaned cloud to {args.clean_output}")

    cloud.estimate_normals(
        o3d.geometry.KDTreeSearchParamHybrid(radius=0.08, max_nn=40)
    )
    cloud.orient_normals_consistent_tangent_plane(30)

    mesh = o3d.geometry.TriangleMesh.create_from_point_cloud_alpha_shape(
        cloud, args.alpha
    )
    mesh.compute_vertex_normals()

    if args.smooth_iterations > 0:
        mesh = mesh.filter_smooth_taubin(
            number_of_iterations=args.smooth_iterations
        )
        mesh.compute_vertex_normals()

    o3d.io.write_triangle_mesh(args.output, mesh)
    print(
        f"Saved mesh ({len(mesh.vertices)} vertices, "
        f"{len(mesh.triangles)} triangles) to {args.output}"
    )

    if not args.no_visualize:
        o3d.visualization.draw_geometries(
            [cloud, mesh], window_name="Indoor reconstruction"
        )


if __name__ == "__main__":
    main()
