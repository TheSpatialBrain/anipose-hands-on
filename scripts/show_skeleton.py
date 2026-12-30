"""Draw the 3D skeleton of the rat on the original videos.

The 3D keypoints found by "anipose triangulate" are projected back into the image of each
camera, using the calibration. If both are right, the skeleton falls on the rat in all views.
The images are cropped around the rat, unless you use --full.

Usage: uv run scripts/show_skeleton.py [--camera 45810316] [--start 1350] [--frames 300]
                                       [--full] [--points]
                                       [--filtered | --original]
"""
import argparse
import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import toml
from aniposelib.cameras import CameraGroup
from tqdm import tqdm

ROOT = Path(__file__).resolve().parent.parent
RECORDING = "20211222_AM-RF011-00-005400"
CAMERAS = ["02020172", "02020176", "45810316", "49020380", "49020382"]
FPS = 30                    # frame rate of the videos of the rat
CROP_WIDTH = 480            # width of the area shown around the rat, in px of the original image
MIN_SCORE = 0.6             # DeepLabCut points below this score are not drawn, as in config.toml
RIGHT, LEFT, MIDDLE = (0, 140, 255), (255, 170, 60), (255, 255, 255)    # colours (BGR)
YELLOW, BLACK = (60, 255, 255), (0, 0, 0)
FONT = cv2.FONT_HERSHEY_SIMPLEX


def write(image, text, position, color, size=0.6):
    "Write text with a dark outline, so that it can be read on any background."
    cv2.putText(image, text, position, FONT, size, BLACK, 4, cv2.LINE_AA)
    cv2.putText(image, text, position, FONT, size, color, 1, cv2.LINE_AA)


def side_color(*names):
    "Return the colour of a keypoint or a bone: right side, left side or middle of the body."
    sides = {name[-1] for name in names if name[-1] in "RL"}
    return {"R": RIGHT, "L": LEFT}[sides.pop()] if len(sides) == 1 else MIDDLE


def draw_skeleton(image, points, bones):
    "Draw the skeleton, given as {keypoint name: position in the image}."
    visible = {name: tuple(np.round(p).astype(int).tolist())
               for name, p in points.items() if np.isfinite(p).all()}
    for thickness, outline in ((5, True), (2, False)):
        for a, b in bones:
            if a in visible and b in visible:
                color = BLACK if outline else side_color(a, b)
                cv2.line(image, visible[a], visible[b], color, thickness, cv2.LINE_AA)
    for name, position in visible.items():
        cv2.circle(image, position, 5, BLACK, -1, cv2.LINE_AA)
        cv2.circle(image, position, 3, side_color(name), -1, cv2.LINE_AA)


def draw_legend(size, with_points):
    "Return a picture explaining the colours, for the empty place in the grid."
    image = np.full((size[1], size[0], 3), 40, dtype=np.uint8)
    lines = [("Right side", RIGHT), ("Left side", LEFT), ("Middle of the body", MIDDLE)]
    write(image, "3D skeleton, projected into each camera", (30, 60), MIDDLE)
    for i, (text, color) in enumerate(lines):
        cv2.line(image, (30, 104 + 36 * i), (70, 104 + 36 * i), color, 3, cv2.LINE_AA)
        write(image, text, (85, 110 + 36 * i), color)
    if with_points:
        cv2.circle(image, (50, 212), 6, YELLOW, 1, cv2.LINE_AA)
        write(image, "DeepLabCut, in each camera separately", (85, 218), YELLOW)
    return image


parser = argparse.ArgumentParser(description="Draw the 3D skeleton on the original videos.")
parser.add_argument("--camera", choices=["all"] + CAMERAS, default="all",
                    help="camera to show (default: %(default)s)")
parser.add_argument("--start", type=int, default=1350, help="first frame (default: %(default)s)")
parser.add_argument("--frames", type=int, default=300, help="number of frames (default: %(default)s)")
parser.add_argument("--full", action="store_true",
                    help="show the full images instead of cropping them around the rat")
parser.add_argument("--points", action="store_true", help="also draw the 2D points of DeepLabCut")
source = parser.add_mutually_exclusive_group()
source.add_argument("--filtered", action="store_true",
                    help='use the 3D keypoints after "anipose filter-3d"')
source.add_argument("--original", action="store_true",
                    help="use the results of Fayat et al. 2025 instead of yours")
args = parser.parse_args()

if args.original:
    path_pose = ROOT / "reference" / "pose-3d_fayat.csv"
    path_calibration = ROOT / "reference" / "calibration_fayat.toml"
else:
    # The 3D poses only make sense with the calibration used to compute them
    path_pose = ROOT / ("pose-3d-filtered" if args.filtered else "pose-3d") / f"{RECORDING}.csv"
    path_calibration = ROOT / "calibration_out" / "calibration.toml"
names = CAMERAS if args.camera == "all" else [args.camera]
paths_video = {name: ROOT / "videos" / f"{RECORDING}_cam_{name}.avi" for name in names}

missing = [p for p in [path_pose, path_calibration, *paths_video.values()] if not p.is_file()]
if missing:
    sys.exit("Missing files:\n  " + "\n  ".join(str(p.relative_to(ROOT)) for p in missing))

# 3D keypoints, projected into the image of each camera: (cameras, frames, keypoints, 2)
pose = pd.read_csv(path_pose)
keypoints = [c[:-6] for c in pose.columns if c.endswith("_error")]
xyz = np.stack([pose[[f"{k}_{ax}" for ax in "xyz"]].to_numpy() for k in keypoints], axis=1)
if not np.isfinite(xyz).any():
    sys.exit(f"No 3D keypoint in {path_pose}")
cameras = CameraGroup.load(str(path_calibration)).subset_cameras_names(names)
projected = cameras.project(xyz.reshape(-1, 3)).reshape(len(names), len(xyz), len(keypoints), 2)

bones = toml.load(ROOT / "config.toml")["labeling"]["scheme"]
stop = min(args.start + args.frames, len(xyz))
if not 0 <= args.start < stop:
    sys.exit(f"Choose a first frame between 0 and {len(xyz) - 1}")

points_2d = {}
if args.points:
    for name in names:
        data = pd.read_hdf(ROOT / "pose-2d" / f"{RECORDING}-cam_{name}.h5")
        data = data.droplevel(0, axis=1)
        points_2d[name] = np.stack([data[k][["x", "y", "likelihood"]] for k in keypoints], axis=1)

videos = {name: cv2.VideoCapture(str(path)) for name, path in paths_video.items()}
for _ in tqdm(range(args.start), desc="Going to the first frame"):
    for video in videos.values():
        video.grab()

tile = (640, 480) if args.camera == "all" else (960, 720)
label = args.camera + ("_full" if args.full else "")
label += "_filtered" if args.filtered else "_original" if args.original else ""
path_out = ROOT / "skeleton" / f"{label}_{args.start:06d}.webm"
path_out.parent.mkdir(exist_ok=True)

writer = None
n_written = 0
for number in tqdm(range(args.start, stop), desc="Drawing the skeleton"):
    tiles = []
    for c, name in enumerate(names):
        ok, frame = videos[name].read()
        if not ok:
            break
        height, width = frame.shape[:2]

        # Part of the image to show: a window following the rat, or all of it
        left, top, scale = 0, 0, tile[0] / width
        if not args.full:
            w, h = CROP_WIDTH, CROP_WIDTH * tile[1] // tile[0]
            around = projected[c, max(0, number - 7):number + 8]
            x, y = np.nanmedian(around, axis=(0, 1))
            left = int(np.clip(x - w / 2, 0, width - w))
            top = int(np.clip(y - h / 2, 0, height - h))
            frame, scale = frame[top:top + h, left:left + w], tile[0] / w

        image = cv2.resize(frame, tile, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
        positions = (projected[c, number] - [left, top]) * scale
        draw_skeleton(image, dict(zip(keypoints, positions)), bones)
        if args.points:
            for x, y, score in points_2d[name][number]:
                if score >= MIN_SCORE:
                    center = round((x - left) * scale), round((y - top) * scale)
                    cv2.circle(image, center, 6, YELLOW, 1, cv2.LINE_AA)
        write(image, f"camera {name}   frame {number}", (12, 26), MIDDLE)
        tiles.append(image)
    if len(tiles) < len(names):
        break

    if args.camera == "all":
        tiles.append(draw_legend(tile, args.points))
        image = np.vstack([np.hstack(tiles[:3]), np.hstack(tiles[3:])])
    else:
        image = tiles[0]
    if writer is None:
        size = image.shape[1], image.shape[0]
        writer = cv2.VideoWriter(str(path_out), cv2.VideoWriter_fourcc(*"VP80"), FPS, size)
    writer.write(image)
    n_written += 1

if writer is None:
    sys.exit(f"The videos have no frame {args.start}")
writer.release()
print(f"Saved {n_written} frames in {path_out}")
