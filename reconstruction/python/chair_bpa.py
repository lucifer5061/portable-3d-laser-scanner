#!/usr/bin/env python3
"""Ball Pivoting reconstruction for an object-level point cloud.

Example:
    python chair_bpa.py --input chair.ply --output chair_bpa.ply

Requires Open3D. The thesis used this as an intermediate step before Alpha
Shape; expect some residual holes.
"""

import argparse
import sys

import numpy as np
import open3d as o3d


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Input PLY/PCD file")
    parser.add_argument("--output", default="chair_bpa.ply", help="Output mesh")
    parser.add_argument(
        "--voxel", type=float, default=0.005, help="Voxel size for downsampling"
    )
    parser.add_argument(
        "--radii",
        type=float,
        nargs="+",
        default=[0.005, 0.01, 0.02],
        help="Ball radii (metres)",
    )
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

    cloud.estimate_normals(
        o3d.geometry.KDTreeSearchParamHybrid(
            radius=max(args.radii) * 2.0, max_nn=30
        )
    )
    cloud.orient_normals_consistent_tangent_plane(30)

    mesh = o3d.geometry.TriangleMesh.create_from_point_cloud_ball_pivoting(
        cloud, o3d.utility.DoubleVector(args.radii)
    )
    mesh.compute_vertex_normals()

    o3d.io.write_triangle_mesh(args.output, mesh)
    print(f"Saved mesh with {len(mesh.triangles)} triangles to {args.output}")

    if not args.no_visualize:
        o3d.visualization.draw_geometries(
            [cloud, mesh], window_name="Ball Pivoting reconstruction"
        )


if __name__ == "__main__":
    main()
