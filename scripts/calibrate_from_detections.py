"""Calibrate the cameras from saved board detections, without the videos.

Does the same calculation as "anipose calibrate", after the board detection.
"""
import pickle
import sys
from pathlib import Path

import toml
from aniposelib.boards import CharucoBoard
from aniposelib.cameras import CameraGroup

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "calibration_out" / "calibration.toml"
CAMERAS = ["02020172", "02020176", "45810316", "49020380", "49020382"]
IMAGE_SIZE = (1440, 1080)  # px

if OUTPUT.exists():
    sys.exit(f"{OUTPUT} already exists: delete it to calibrate again.")

config = toml.load(ROOT / "config.toml")["calibration"]
board = CharucoBoard(*config["board_size"],
                     config["board_square_side_length"], config["board_marker_length"],
                     config["board_marker_bits"], config["board_marker_dict_number"])

# Board corners found in each video, one list per camera
with open(ROOT / "reference" / "detections.pickle", "rb") as f:
    detections = pickle.load(f)

cameras = CameraGroup.from_names(CAMERAS, config["fisheye"])
for camera in cameras.cameras:
    camera.set_size(IMAGE_SIZE)

# Same settings as Anipose 1.1.24
error = cameras.calibrate_rows(detections, board, init_intrinsics=True, init_extrinsics=True,
                               max_nfev=200, n_iters=6, n_samp_iter=200, n_samp_full=1000,
                               verbose=True)
cameras.metadata["adjusted"] = False
cameras.metadata["error"] = float(error)

OUTPUT.parent.mkdir(exist_ok=True)
# Anipose skips the triangulation if this folder does not exist, even when empty
(ROOT / "calibration").mkdir(exist_ok=True)
cameras.dump(str(OUTPUT))
print(f"Saved {OUTPUT}")
