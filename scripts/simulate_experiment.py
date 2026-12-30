"""Simulate a small experiment filmed by three cameras, to practise with Anipose.

Usage: uv run scripts/simulate_experiment.py FOLDER            create the data
       uv run scripts/simulate_experiment.py FOLDER --check    compare your result with the truth

Creates, in FOLDER/session1:
  calibration/    videos of a ChArUco board (6 x 8 squares of 20 mm, markers of 15 mm)
  pose-2d/        2D keypoints of a mouse walking on a square floor, as DeepLabCut would give
                  them: slightly imprecise, sometimes wrong, sometimes missing
and FOLDER/truth.csv, the real 3D positions. Nothing here comes from a real animal.
"""
import argparse
import sys
import warnings
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from aniposelib.boards import CharucoBoard

# About files from other people: here, the script reads nothing but its own files
warnings.filterwarnings("ignore", message=".*pickle.*")

CAMERAS = ["A", "B", "C"]
SIZE = 800, 600                                 # px
FOCAL, DISTORTION = 800, -0.1
MATRIX = np.array([[FOCAL, 0, (SIZE[0] - 1) / 2], [0, FOCAL, (SIZE[1] - 1) / 2], [0, 0, 1.0]])
DIST = np.array([DISTORTION, 0, 0, 0, 0])
KEYPOINTS = ["nose", "neck", "tail_base", "corner_origin", "corner_x", "corner_y"]
FLOOR = 0.30                                    # side of the floor, m
N_BOARD, N_FRAMES = 300, 600                    # frames, at 20 and 30 frames per second


def look_at(position, target):
    "Return the rotation and translation of a camera placed somewhere and pointed at a target."
    forward = np.subtract(target, position) / np.linalg.norm(np.subtract(target, position))
    right = np.cross(forward, [0, 0, 1])
    right /= np.linalg.norm(right)
    rotation = np.stack([right, np.cross(forward, right), forward])
    return rotation, -rotation @ position


def make_cameras():
    center = np.array([FLOOR / 2, FLOOR / 2, 0.03])
    cameras = {}
    for name, angle in zip(CAMERAS, np.radians([-90, 20, 150])):
        position = center + [0.35 * np.cos(angle), 0.35 * np.sin(angle), 0.45]
        cameras[name] = look_at(position, center)
    return cameras


def film_board(folder, cameras, rng):
    "Write one video of the moving board for each camera."
    squares, square = (6, 8), 0.020
    board = CharucoBoard(*squares, square, 0.015, 4, 50).board
    scale = 40                                  # px per square in the drawing of the board
    margin = 20
    drawing = board.generateImage((squares[0] * scale + 2 * margin, squares[1] * scale + 2 * margin),
                                  marginSize=margin)
    to_drawing = np.array([[scale / square, 0, margin - 0.5], [0, scale / square, margin - 0.5],
                           [0, 0, 1]])
    pixels = np.stack(np.meshgrid(np.arange(SIZE[0]), np.arange(SIZE[1])), axis=-1)
    rays = cv2.undistortPoints(pixels.reshape(-1, 1, 2).astype(float), MATRIX, DIST).reshape(-1, 2)
    rays = np.column_stack([rays, np.ones(len(rays))])

    time = np.linspace(0, 2 * np.pi, N_BOARD)
    phase = rng.uniform(0, 2 * np.pi, 6)
    # Slow movement: position, then tilt around x and y, then turn around z
    center = np.column_stack([FLOOR / 2 + 0.10 * np.sin(3 * time + phase[0]),
                              FLOOR / 2 + 0.10 * np.sin(4 * time + phase[1]),
                              0.05 + 0.05 * np.sin(5 * time + phase[2])])
    angles = np.column_stack([0.6 * np.sin(4 * time + phase[3]), 0.6 * np.sin(5 * time + phase[4]),
                              1.2 * np.sin(2 * time + phase[5])])
    folder.mkdir(parents=True)
    for name, (rotation, translation) in cameras.items():
        video = cv2.VideoWriter(str(folder / f"board-cam{name}.avi"),
                                cv2.VideoWriter_fourcc(*"MJPG"), 20, SIZE, False)
        for position, (tilt_x, tilt_y, turn) in zip(center, angles):
            turned = cv2.Rodrigues(np.array([0, 0, turn]))[0]
            tilted = cv2.Rodrigues(np.array([tilt_x, tilt_y, 0]))[0]
            # The pattern is on the upper side of the board, so its own z axis points down
            to_world = tilted @ turned @ np.diag([1, -1, -1])
            corner = position - to_world @ [squares[0] * square / 2, squares[1] * square / 2, 0]
            plane = np.column_stack([rotation @ to_world[:, :2], rotation @ corner + translation])
            source = rays @ (to_drawing @ np.linalg.inv(plane)).T
            source = (source[:, :2] / source[:, 2:]).reshape(SIZE[1], SIZE[0], 2).astype(np.float32)
            image = cv2.remap(drawing, source, None, cv2.INTER_AREA, borderValue=110)
            image = cv2.GaussianBlur(image, (3, 3), 0) * 0.8 + 20 + rng.normal(0, 3, image.shape)
            video.write(np.clip(image, 0, 255).astype(np.uint8))
        video.release()


def walk():
    "Return the 3D positions of the keypoints, in metres (frames, keypoints, 3)."
    time = np.linspace(0, 2 * np.pi, N_FRAMES)
    neck = np.column_stack([FLOOR / 2 + 0.10 * np.sin(2 * time), FLOOR / 2 + 0.10 * np.sin(3 * time),
                            np.full(N_FRAMES, 0.030)])
    direction = np.gradient(neck, axis=0)
    direction /= np.linalg.norm(direction, axis=1, keepdims=True)
    # The head goes up and down; the bones keep the same length
    pitch = 0.5 * np.sin(12 * time)[:, None]
    nose = neck + 0.030 * (np.cos(pitch) * direction + np.sin(pitch) * [0, 0, 1])
    slope = np.arcsin(0.015 / 0.070)
    tail_base = neck - 0.070 * (np.cos(slope) * direction + np.sin(slope) * np.array([0, 0, 1]))
    corners = np.array([[0, 0, 0], [FLOOR, 0, 0], [0, FLOOR, 0]])
    return np.concatenate([np.stack([nose, neck, tail_base], axis=1),
                           np.tile(corners, (N_FRAMES, 1, 1))], axis=1)


def track(folder, points, cameras, rng):
    "Write the 2D keypoints of each camera, in the format of DeepLabCut."
    folder.mkdir(parents=True)
    columns = pd.MultiIndex.from_product([["simulated"], KEYPOINTS, ["x", "y", "likelihood"]],
                                         names=["scorer", "bodyparts", "coords"])
    for name, (rotation, translation) in cameras.items():
        image, _ = cv2.projectPoints(points.reshape(-1, 3), cv2.Rodrigues(rotation)[0], translation,
                                     MATRIX, DIST)
        image = image.reshape(N_FRAMES, len(KEYPOINTS), 2) + rng.normal(0, 0.7, (N_FRAMES, len(KEYPOINTS), 2))
        score = rng.uniform(0.95, 1, image.shape[:2])
        animal = np.arange(len(KEYPOINTS)) < 3
        wrong = (rng.random(score.shape) < 0.02) & animal       # confident, but in the wrong place
        image[wrong] += rng.choice([-1, 1], (wrong.sum(), 2)) * rng.uniform(40, 100, (wrong.sum(), 2))
        hidden = (rng.random(score.shape) < 0.05) & animal      # not seen: low score
        image[hidden] = rng.uniform(0, SIZE, (hidden.sum(), 2))
        score[hidden] = rng.uniform(0, 0.2, hidden.sum())
        table = np.concatenate([image, score[..., None]], axis=-1).reshape(N_FRAMES, -1)
        pd.DataFrame(table, columns=columns).to_hdf(folder / f"walk-cam{name}.h5",
                                                    key="df_with_missing", mode="w")


def check(folder):
    "Print the distance between the result of Anipose and the truth."
    truth = pd.read_csv(folder / "truth.csv")
    for step in ("pose-3d", "pose-3d-filtered"):
        path = folder / "session1" / step / "walk.csv"
        if not path.exists():
            print(f"{path} does not exist yet")
            continue
        result = pd.read_csv(path)
        print(f"{step}: distance to the true position (mm)")
        print(f"{'keypoint':<16}{'median':>8}{'95%':>8}")
        for name in KEYPOINTS:
            columns = [f"{name}_{axis}" for axis in "xyz"]
            distance = np.linalg.norm(result[columns].to_numpy() - truth[columns].to_numpy(), axis=1)
            distance = distance * 1000
            print(f"{name:<16}{np.nanmedian(distance):8.2f}{np.nanpercentile(distance, 95):8.2f}")
        print()


parser = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("folder", type=Path)
parser.add_argument("--check", action="store_true", help="compare your result with the truth")
args = parser.parse_args()

if args.check:
    if not (args.folder / "truth.csv").exists():
        parser.error(f"{args.folder} was not created by this script")
    check(args.folder)
    sys.exit()

session = args.folder / "session1"
if session.exists():
    parser.error(f"{session} already exists: choose another folder")
rng = np.random.default_rng(1)
cameras = make_cameras()
film_board(session / "calibration", cameras, rng)
points = walk()
track(session / "pose-2d", points, cameras, rng)
truth = pd.DataFrame(points.reshape(N_FRAMES, -1),
                     columns=[f"{name}_{axis}" for name in KEYPOINTS for axis in "xyz"])
truth.to_csv(args.folder / "truth.csv", index=False)
print(f"Saved {session}")
