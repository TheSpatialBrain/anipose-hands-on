"""Check that the five videos are present and line up frame by frame.

Anipose matches the cameras by frame number, so a frame lost by one camera
would shift everything after it.

Usage: uv run scripts/check_sync.py calibration     the calibration videos
       uv run scripts/check_sync.py videos          the videos of the rat
"""
import argparse
import pickle
import sys
from pathlib import Path

import cv2
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CAMERAS = ["02020172", "02020176", "45810316", "49020380", "49020382"]


def load_pickle(path):
    "Return the arrival time of each frame, from a file written during the recording."
    with open(path, "rb") as f:
        data = pickle.load(f)
    # The file also holds two values about the whole video
    return pd.Series([t for key, t in data.items() if key not in ("framerate", "loss")])


parser = argparse.ArgumentParser(description="Check that the five videos line up.")
parser.add_argument("folder", choices=["calibration", "videos"],
                    help="calibration: the videos of the board; videos: the videos of the rat")
folder = parser.parse_args().folder

prefix = "cam_" if folder == "calibration" else "20211222_AM-RF011-00-005400_cam_"
paths_video = {name: ROOT / folder / f"{prefix}{name}.avi" for name in CAMERAS}
paths_time = {name: path.with_suffix(".pickle") for name, path in paths_video.items()}

needed = list(paths_video.values())
if folder == "videos":
    needed += paths_time.values()
missing = [p for p in needed if not p.is_file()]
if missing:
    sys.exit("Missing files:\n  " + "\n  ".join(str(p.relative_to(ROOT)) for p in missing))

# Arrival time of each frame at the computer, in seconds, one column per camera
if folder == "calibration":
    times = pd.read_csv(ROOT / "reference" / "timestamps.csv", index_col="frame")
    times.columns = [c.removeprefix("cam_") for c in times]
else:
    times = pd.DataFrame({name: load_pickle(path) for name, path in paths_time.items()})

period = times.diff().median().median()
reference = times.median(axis=1)
print(f"Time between frames: {period * 1000:.1f} ms")

all_ok = True
for name in CAMERAS:
    video = cv2.VideoCapture(str(paths_video[name]))
    n_video = 0
    while video.grab():
        n_video += 1
    n_times = times[name].count()
    # Delay relative to the other cameras, in frames, smoothed over 15 frames
    delay = (times[name] - reference).dropna() / period
    shift = delay.rolling(15, center=True, min_periods=1).median().round()
    shifted = shift.index[shift != 0]
    ok = n_video == n_times == len(times) and len(shifted) == 0
    all_ok &= ok
    print(f"cam_{name}: {n_video} video frames, {n_times} timestamps, {len(shifted)} shifted frames"
          + (f" from frame {shifted[0]}" if len(shifted) else "") + f" -> {'OK' if ok else 'PROBLEM'}")

print("ALL ALIGNED" if all_ok else "NOT ALIGNED")
sys.exit(not all_ok)
