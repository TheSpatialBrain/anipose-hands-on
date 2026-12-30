"""Compare 3D poses with the original ones of Fayat et al. 2025, once aligned.

Usage: uv run scripts/compare_pose.py [pose.csv] [reference.csv]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def load(path):
    "Return the keypoint names and their coordinates in mm (frames, keypoints, 3)."
    data = pd.read_csv(path)
    names = [c[:-6] for c in data.columns if c.endswith("_error")]
    xyz = [data[[f"{n}_{ax}" for ax in "xyz"]].to_numpy() for n in names]
    return names, np.stack(xyz, axis=1) * 1000


def align(source, target, n_iter=20):
    "Rotate and shift source onto target (no scaling), giving outliers less weight."
    a, b = source.reshape(-1, 3), target.reshape(-1, 3)
    ok = np.isfinite(a).all(axis=1) & np.isfinite(b).all(axis=1)
    a, b, weights = a[ok], b[ok], np.ones(ok.sum())
    for _ in range(n_iter):
        w = weights[:, None] / weights.sum()
        center_a, center_b = (a * w).sum(axis=0), (b * w).sum(axis=0)
        u, _, vt = np.linalg.svd(((a - center_a) * w).T @ (b - center_b))
        rotation = u @ np.diag([1, 1, np.sign(np.linalg.det(u @ vt))]) @ vt
        residual = np.linalg.norm((a - center_a) @ rotation + center_b - b, axis=1)
        weights = 1 / np.maximum(residual, 0.5)
    return (source - center_a) @ rotation + center_b


ROOT = Path(__file__).resolve().parent.parent
args = sys.argv[1:]
path = args[0] if args else ROOT / "pose-3d" / "20211222_AM-RF011-00-005400.csv"
path_ref = args[1] if len(args) > 1 else ROOT / "reference" / "pose-3d_fayat.csv"

names, mine = load(path)
names_ref, reference = load(path_ref)
assert names == names_ref and mine.shape == reference.shape, "The two files do not match"
distance = np.linalg.norm(align(mine, reference) - reference, axis=-1)

print("Distance between the two results (mm)")
print(f"{'keypoint':<14}{'median':>8}{'95%':>8}")
for i, name in enumerate(names):
    print(f"{name:<14}{np.nanmedian(distance[:, i]):8.2f}{np.nanpercentile(distance[:, i], 95):8.2f}")
print(f"{'all':<14}{np.nanmedian(distance):8.2f}{np.nanpercentile(distance, 95):8.2f}")
