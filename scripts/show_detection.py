"""Make a video showing how the ChArUco board is detected in a calibration video.

Left: the camera image. Right: a drawing of the board, showing which parts are found.
Orange squares: the markers. Each has its own pattern, which gives its place on the board.
Coloured dots: the chessboard corners, located from the markers around them. A corner has
the same colour on both sides. These are the points used for the calibration.

Usage: uv run scripts/show_detection.py [--camera 45810316] [--start 1258] [--frames 300]
"""
import argparse
import sys
from pathlib import Path

import cv2
import numpy as np
import toml
from aniposelib.boards import CharucoBoard
from tqdm import tqdm

ROOT = Path(__file__).resolve().parent.parent
CAMERAS = ["02020172", "02020176", "45810316", "49020380", "49020382"]
FPS = 15            # frame rate of the calibration videos
WIDTH = 960         # width of the camera image in the output video, in px
SQUARE = 90         # size of the squares in the drawing of the board, in px
MARGIN = 45         # white margin around the drawing, in px
ORANGE, WHITE, BLACK = (0, 140, 255), (255, 255, 255), (0, 0, 0)
FONT = cv2.FONT_HERSHEY_SIMPLEX


def write(image, text, position, color, size=0.6):
    "Write text with a dark outline, so that it can be read on any background."
    cv2.putText(image, text, position, FONT, size, BLACK, 4, cv2.LINE_AA)
    cv2.putText(image, text, position, FONT, size, color, 1, cv2.LINE_AA)


def corner_color(i, n):
    "Return a colour (BGR) for corner i of n, along the rainbow."
    hsv = np.uint8([[[int(160 * i / (n - 1)), 255, 255]]])
    return tuple(int(c) for c in cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)[0, 0])


def draw_points(image, markers, corners, n_corners, radius):
    "Draw markers and corners, both given as {number: position in the image}."
    for outline in markers.values():
        cv2.polylines(image, [np.round(outline).astype(np.int32)], True, ORANGE, 2, cv2.LINE_AA)
    for i, position in corners.items():
        x, y = np.round(position).astype(int)
        cv2.circle(image, (x, y), radius + 2, BLACK, -1, cv2.LINE_AA)
        cv2.circle(image, (x, y), radius, corner_color(i, n_corners), -1, cv2.LINE_AA)


def draw_frame(frame, board):
    "Detect the board in a frame, and return the picture with the number of points found."
    # The same two functions as in "anipose calibrate"
    markers, marker_ids = board.detect_markers(frame)
    corners, corner_ids = board.detect_image(frame)
    n_corners = board.total_size

    # Left: the camera image
    scale = WIDTH / frame.shape[1]
    left = cv2.resize(frame, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    found_markers = {int(i): np.reshape(m, (4, 2)) * scale
                     for i, m in zip(np.ravel(marker_ids), markers)}
    found_corners = {int(i): np.ravel(c) * scale for i, c in zip(np.ravel(corner_ids), corners)}
    draw_points(left, found_markers, found_corners, n_corners, radius=4)

    # Right: the drawing of the board, faded, with the same points
    n_x, n_y = board.get_size()
    drawing = board.board.generateImage((n_x * SQUARE, n_y * SQUARE))
    drawing = cv2.cvtColor(drawing // 3 + 170, cv2.COLOR_GRAY2BGR)
    to_px = SQUARE / board.get_square_length()
    model_markers = dict(zip(np.ravel(board.board.getIds()).tolist(), board.board.getObjPoints()))
    model_corners = board.board.getChessboardCorners()
    draw_points(drawing,
                {i: model_markers[i][:, :2] * to_px for i in found_markers if i in model_markers},
                {i: model_corners[i][:2] * to_px for i in found_corners}, n_corners, radius=9)
    for i in found_corners:
        x, y = np.round(model_corners[i][:2] * to_px).astype(int)
        write(drawing, str(i), (x + 12, y - 12), WHITE)

    right = np.full((left.shape[0], drawing.shape[1] + 2 * MARGIN, 3), 255, dtype=np.uint8)
    top = (right.shape[0] - drawing.shape[0]) // 2
    right[top:top + drawing.shape[0], MARGIN:-MARGIN] = drawing
    return np.hstack([left, right]), len(found_markers), len(found_corners)


parser = argparse.ArgumentParser(description="Show the ChArUco detection in a calibration video.")
parser.add_argument("--camera", choices=CAMERAS, default="45810316",
                    help="camera to show (default: %(default)s)")
parser.add_argument("--start", type=int, default=1258, help="first frame (default: %(default)s)")
parser.add_argument("--frames", type=int, default=300, help="number of frames (default: %(default)s)")
args = parser.parse_args()

path_in = ROOT / "calibration" / f"cam_{args.camera}.avi"
if not path_in.is_file():
    sys.exit(f"Missing video: {path_in}")
path_out = ROOT / "detection" / f"cam_{args.camera}_{args.start:06d}.webm"
path_out.parent.mkdir(exist_ok=True)

config = toml.load(ROOT / "config.toml")["calibration"]
board = CharucoBoard(*config["board_size"],
                     config["board_square_side_length"], config["board_marker_length"],
                     config["board_marker_bits"], config["board_marker_dict_number"])

video = cv2.VideoCapture(str(path_in))
for _ in tqdm(range(args.start), desc="Going to the first frame"):
    video.grab()

writer = None
n_frames = n_found = 0
for number in tqdm(range(args.start, args.start + args.frames), desc="Detecting the board"):
    ok, frame = video.read()
    if not ok:
        break
    image, n_markers, n_corners = draw_frame(frame, board)
    write(image, f"camera {args.camera}   frame {number}", (15, 30), WHITE)
    write(image, f"{n_markers}/{len(board.board.getIds())} markers", (15, 58), ORANGE)
    write(image, f"{n_corners}/{board.total_size} corners", (15, 86), WHITE)
    if writer is None:
        size = image.shape[1], image.shape[0]
        writer = cv2.VideoWriter(str(path_out), cv2.VideoWriter_fourcc(*"VP80"), FPS, size)
    writer.write(image)
    n_frames += 1
    n_found += n_corners > 0

if writer is None:
    sys.exit(f"No frame to read from frame {args.start}")
writer.release()
print(f"Board found in {n_found} of {n_frames} frames\nSaved {path_out}")
