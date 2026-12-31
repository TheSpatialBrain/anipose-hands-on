"""Tell if a calibration is good, whatever the number of cameras and the board.

Usage: uv run scripts/check_calibration.py FOLDER

FOLDER contains config.toml. The script looks for calibration.toml and detections.pickle,
made by "anipose calibrate", in this folder and its subfolders. It triangulates the corners
of the board, then measures the board, and compares its size with the one in config.toml.
"""
import argparse
import pickle
import sys
from pathlib import Path

import numpy as np
import toml
from aniposelib.cameras import CameraGroup

GRID = 8, 6  # the image is divided into 8 x 6 cells to see where the board has been


def triangulate(cameras, points):
    "Return the 3D corners, each from all the cameras that see it."
    # Each view gives two equations on the 3D position. Add them up in one 4 x 4 matrix per corner
    equations = np.zeros((points.shape[1], 4, 4))
    for camera, seen in zip(cameras.cameras, points):
        ok = np.isfinite(seen[:, 0])
        # Never give a missing point to the fisheye model of OpenCV: it can return a number
        x, y = np.reshape(camera.undistort_points(seen[ok]), (-1, 2)).T
        matrix = camera.get_extrinsics_mat()
        for row in (x[:, None] * matrix[2] - matrix[0], y[:, None] * matrix[2] - matrix[1]):
            equations[ok] += row[:, :, None] * row[:, None, :]
    # The solution is the direction in which the errors are smallest
    solution = np.linalg.eigh(equations)[1][:, :, 0]
    return solution[:, :3] / solution[:, 3:]


def check(path, config):
    print(f"{path}\n")
    cameras = CameraGroup.load(str(path))
    names = cameras.get_names()
    with open(path.with_name("detections.pickle"), "rb") as f:
        detections = pickle.load(f)
    across, down = config["board_size"]
    square = config["board_square_side_length"]
    n_corners = (across - 1) * (down - 1)

    # Position of each corner in each image, for the views with at least 8 corners
    frames = sorted({tuple(np.ravel(row["framenum"])) for rows in detections for row in rows})
    index = {frame: i for i, frame in enumerate(frames)}
    points = np.full((len(names), len(frames), n_corners, 2), np.nan)
    for camera, rows in zip(points, detections):
        for row in rows:
            ids = np.ravel(row["ids"]).astype(int)
            if len(ids) >= 8:
                camera[index[tuple(np.ravel(row["framenum"]))], ids] = np.reshape(row["corners"],
                                                                                 (-1, 2))
    seen = np.isfinite(points[..., 0])
    shared = seen.any(axis=2)

    flat = points.reshape(len(names), -1, 2)
    ok = np.isfinite(flat[..., 0]).sum(axis=0) >= 2
    if not ok.any():
        sys.exit("No corner was seen by two cameras at the same time.")
    corners = np.full((flat.shape[1], 3), np.nan)
    corners[ok] = triangulate(cameras, flat[:, ok])
    predicted = np.reshape(cameras.project(corners[ok]), (len(names), -1, 2))
    error = np.linalg.norm(predicted - flat[:, ok], axis=-1)

    print("Camera       views   image covered   reprojection error (px)")
    print("             of the  by the board    median     95%")
    print("             board")
    for i, camera in enumerate(cameras.cameras):
        size = np.array(camera.get_size())
        cells = np.clip((flat[i][np.isfinite(flat[i, :, 0])] / size * GRID).astype(int),
                        0, np.array(GRID) - 1)
        covered = len(np.unique(cells, axis=0)) / (GRID[0] * GRID[1])
        print(f"{names[i]:<12}{shared[i].sum():6}{covered:13.0%}"
              f"{np.nanmedian(error[i]):13.2f}{np.nanpercentile(error[i], 95):8.2f}")

    print("\nViews of the board shared by two cameras")
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            print(f"  {names[i]} and {names[j]}: {(shared[i] & shared[j]).sum()}")

    # Measure the board in 3D, in units of the configuration file
    grid = corners.reshape(len(frames), down - 1, across - 1, 3)
    sides = np.concatenate([np.linalg.norm(np.diff(grid, axis=axis), axis=-1).ravel()
                            for axis in (1, 2)])
    diagonals = np.linalg.norm(grid[:, -1, -1] - grid[:, 0, 0], axis=-1)
    true = square * np.hypot(across - 2, down - 2)
    print("\nMeasuring the board      config.toml  measured   typical error")
    for name, real, measured in (("side of a square", square, sides),
                                 ("diagonal of the corners", true, diagonals)):
        measured = measured[np.isfinite(measured)]
        if len(measured):
            print(f"  {name:<24}{real:9.5g}{np.median(measured):11.5g}"
                  f"{np.median(abs(measured - real)):13.2g}"
                  f"  ({np.median(abs(measured / real - 1)):.2%})")

    print("\nDistances between the cameras")
    centers = [-camera.get_extrinsics_mat()[:3, :3].T @ camera.get_translation()
               for camera in cameras.cameras]
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            print(f"  {names[i]} to {names[j]}: {np.linalg.norm(centers[i] - centers[j]):.4g}")
    print("\nLengths are in the unit of board_square_side_length.\n")


parser = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("folder", type=Path)
args = parser.parse_args()

settings = args.folder / "config.toml"
if not settings.exists():
    parser.error(f"there is no config.toml in {args.folder}")
paths = sorted(path for path in args.folder.rglob("calibration.toml")
               if ".venv" not in path.parts and path.with_name("detections.pickle").exists())
if not paths:
    parser.error(f"no calibration found in {args.folder}: run \"anipose calibrate\" first")
for path in paths:
    check(path, toml.load(settings)["calibration"])
