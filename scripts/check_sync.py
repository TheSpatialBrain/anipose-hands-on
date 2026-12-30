"""Check that the five calibration videos are present and line up frame by frame.

Anipose matches the cameras by frame number, so a frame lost by one camera
would shift everything after it.
"""
import sys
from pathlib import Path

import cv2
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
VIDEOS = ROOT / "calibration"

# Arrival time of each frame at the computer, in seconds, one column per camera
times = pd.read_csv(ROOT / "reference" / "timestamps.csv", index_col="frame")

missing = [cam for cam in times if not (VIDEOS / f"{cam}.avi").is_file()]
if missing:
    sys.exit(f"Missing from {VIDEOS}:\n  " + "\n  ".join(f"{cam}.avi" for cam in missing))

period = times.diff().median().median()
reference = times.median(axis=1)
print(f"Time between frames: {period * 1000:.1f} ms")

all_ok = True
for cam in times:
    video = cv2.VideoCapture(str(VIDEOS / f"{cam}.avi"))
    n_video = 0
    while video.grab():
        n_video += 1
    # Delay relative to the other cameras, in frames, smoothed over 15 frames
    delay = (times[cam] - reference) / period
    shift = delay.rolling(15, center=True, min_periods=1).median().round()
    n_shifted = int((shift != 0).sum())
    ok = n_video == len(times) and n_shifted == 0
    all_ok &= ok
    print(f"{cam}: {n_video} video frames, {len(times)} timestamps, "
          f"{n_shifted} shifted frames -> {'OK' if ok else 'PROBLEM'}")

print("ALL ALIGNED" if all_ok else "NOT ALIGNED")
sys.exit(not all_ok)
