"""Compare a calibration with the original one of Fayat et al. 2025.

Usage: uv run scripts/compare_calibration.py [calibration.toml] [reference.toml]
"""
import sys
from pathlib import Path

import cv2
import numpy as np
import toml

ROOT = Path(__file__).resolve().parent.parent
args = sys.argv[1:]
path = Path(args[0]) if args else ROOT / "calibration_out" / "calibration.toml"
path_ref = Path(args[1]) if len(args) > 1 else ROOT / "reference" / "calibration_fayat.toml"


def load(path):
    "Return the focal length, orientation and position (mm) of each camera, by name."
    cameras = {}
    for key, cam in toml.load(path).items():
        if key != "metadata":
            rotation = cv2.Rodrigues(np.array(cam["rotation"], dtype=float))[0]
            position = -rotation.T @ np.array(cam["translation"]) * 1000
            cameras[cam["name"]] = cam["matrix"][0][0], rotation, position
    return cameras


mine, reference = load(path), load(path_ref)
names = sorted(reference)
assert sorted(mine) == names, "The two files do not hold the same cameras"

# Each calibration has its own origin and axes: rotate and shift mine onto the reference
a = np.array([mine[n][2] for n in names])
b = np.array([reference[n][2] for n in names])
u, _, vt = np.linalg.svd((a - a.mean(axis=0)).T @ (b - b.mean(axis=0)))
align = u @ np.diag([1, 1, np.sign(np.linalg.det(u @ vt))]) @ vt
distance = np.linalg.norm((a - a.mean(axis=0)) @ align + b.mean(axis=0) - b, axis=1)

print(f"{'camera':<10}{'focal (px)':>12}{'reference':>11}{'position (mm)':>15}{'angle (deg)':>13}")
for n, d in zip(names, distance):
    difference = mine[n][1] @ align @ reference[n][1].T
    angle = np.degrees(np.arccos(np.clip((np.trace(difference) - 1) / 2, -1, 1)))
    print(f"{n:<10}{mine[n][0]:12.1f}{reference[n][0]:11.1f}{d:15.1f}{angle:13.2f}")
print("Position and angle: difference from the reference, once the two are aligned")
