"""Turn the 3D poses so that the z axis points up and the floor is at z = 0.

Usage: uv run scripts/align_gravity.py [poses.csv] [--filtered] [--keypoint snout]

Method of Fayat et al. 2025, from pose_to_earth_frame in Romain Fayat's imupose
repository (pose_3d_postprocessing.py). The rat explores a flat, horizontal floor, so
the positions of its snout are spread along the floor, and much less in height.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
NAME = "20211222_AM-RF011-00-005400.csv"


def find_axes(points):
    "Return the x, y and z axes of the floor, as the columns of a matrix."
    points = points[np.isfinite(points).all(axis=1)]
    # Ignore aberrant points, more than 50 cm away from the others
    distance = np.linalg.norm(points - np.median(points, axis=0), axis=1)
    points = points[distance < 0.5]

    # Directions in which the points are most (first) to least (last) spread
    _, _, directions = np.linalg.svd(points - points.mean(axis=0), full_matrices=False)
    x, y, z = directions

    # Which way is up? The snout is most often close to the floor, and sometimes
    # high above it: its median height is closer to the lowest values.
    low, middle, high = np.percentile(points @ z, [1, 50, 99])
    if middle - low > high - middle:
        z = -z
    # Keep a right-handed frame, otherwise the rat would become its mirror image
    if np.cross(x, y) @ z < 0:
        x, y = y, x
    return np.column_stack([x, y, z])


parser = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("poses", type=Path, nargs="?", help="CSV file made by Anipose "
                    "(default: the one of the session)")
parser.add_argument("--filtered", action="store_true",
                    help="use pose-3d-filtered/ instead of pose-3d/")
parser.add_argument("--keypoint", default="snout",
                    help="keypoint used to find the floor (default: snout)")
args = parser.parse_args()

folder = "pose-3d-filtered" if args.filtered else "pose-3d"
path = args.poses or ROOT / folder / NAME
if not path.exists():
    parser.error(f"{path} does not exist: run the previous steps first")
poses = pd.read_csv(path)
names = [c[:-6] for c in poses.columns if c.endswith("_error")]
if args.keypoint not in names:
    parser.error(f"unknown keypoint {args.keypoint}: choose one of {', '.join(names)}")


def columns(name):
    return [f"{name}_{axis}" for axis in "xyz"]


reference = poses[columns(args.keypoint)].to_numpy()
axes = find_axes(reference)
# New origin: the lowest values of the reference keypoint along each axis (1st percentile)
origin = np.nanpercentile(reference @ axes, 1, axis=0)

aligned = poses.drop(columns=[c for c in poses if c.startswith(("M_", "center_"))])
for name in names:
    aligned[columns(name)] = poses[columns(name)].to_numpy() @ axes - origin

output = path.parent.parent / f"{path.parent.name}-aligned" / path.name
output.parent.mkdir(exist_ok=True)
aligned.to_csv(output, index=False)

tilt = np.degrees(np.arccos(np.clip(axes[2, 2], -1, 1)))
print(f"The z axis of Anipose was {tilt:.0f} degrees away from the vertical.\n")
print("Height above the floor (mm)")
print(f"{'keypoint':<14}{'lowest 1%':>10}{'median':>8}{'highest 1%':>12}")
for name in names:
    low, middle, high = np.nanpercentile(aligned[f"{name}_z"] * 1000, [1, 50, 99])
    print(f"{name:<14}{low:10.0f}{middle:8.0f}{high:12.0f}")
print(f"\nSaved {output}")
