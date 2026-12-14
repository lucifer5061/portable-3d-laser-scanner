#!/usr/bin/env python3
"""Alpha Shape reconstruction with Taubin smoothing.

This was the best-performing object-level method in the thesis.

Example:
    python chair_alpha_shape.py --input chair.ply --alpha 0.03
"""

import argparse
import sys

import numpy as np
import open3d as o3d


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Input PLY/PCD file")
    parser.add_argument("--output", default="chair_alpha_shape.ply")
    parser.add_argument(
        "--alpha",
        type=float,
        default=0.03,
        help="Alpha value (smaller = tighter, larger = fuller)",
    )
    parser.add_argument("--smooth-iterations", type=int, default=10)
    parser.add_argument("--no-visualize", action="store_true")
    return parser.parse_args()


def main():
    args = parse_args()

    cloud = o3d.io.read_point_cloud(args.input)
    if len(cloud.points) == 0:
        sys.exit(f"No points read from {args.input}")

    print(f"Loaded {len(cloud.points)} points")

    cloud.estimate_normals(
        o3d.geometry.KDTreeSearchParamHybrid(radius=0.03, max_nn=30)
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
            [cloud, mesh], window_name="Alpha Shape reconstruction"
        )


if __name__ == "__main__":
    main()
