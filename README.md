# anipose-hands-on

A practical session on multi-camera 3D pose reconstruction with [Anipose](https://github.com/lambdaloop/anipose).

You will re-run the steps used in [Fayat et al. 2025](https://doi.org/10.1371/journal.pbio.3003431), starting from the original videos of a calibration board filmed by five cameras, then compare your results with the original ones:

1. **Intrinsics:** the focal length and lens distortion of each camera
2. **Extrinsics:** the position and orientation of the cameras relative to each other
3. **Triangulation:** the 3D position of 12 keypoints on a rat, over one minute of recording

## Before you start: the videos

> [!IMPORTANT]
> The five calibration videos (800–900 MB each, over 4 GB in total) are **not in this repository**.
> Get them from the organisers, create a folder called `calibration` **inside** your copy of the `anipose-hands-on` repository, and put them there with their `.pickle` files.
> Git ignores this folder, so the videos will never be committed.

The folders and the file names must be exactly these:

- **Green lines, starting with `+`:** the folders you must create, with files to retrieve separately.
- **Red lines, starting with `-`:** the folders created by Anipose and the scripts during the session. You don't have them at first.
- **Other lines:** what is already in the repository.

```diff
  anipose-hands-on/
+ ├── calibration/                        <- create this folder: videos to retrieve separately
+ │   ├── cam_02020172.avi
+ │   ├── cam_02020172.pickle
+ │   ├── cam_02020176.avi
+ │   ├── cam_02020176.pickle
+ │   ├── cam_45810316.avi
+ │   ├── cam_45810316.pickle
+ │   ├── cam_49020380.avi
+ │   ├── cam_49020380.pickle
+ │   ├── cam_49020382.avi
+ │   └── cam_49020382.pickle
- ├── calibration_out/                    created by "anipose calibrate"
- │   ├── calibration.toml                your calibration: intrinsics and extrinsics of the cameras
- │   └── detections.pickle               corners of the board found in the videos
  ├── config.toml                         settings for Anipose
- ├── detection/                          created by show_detection.py
- │   └── cam_45810316_001258.webm        one video each time you change the camera or the first frame
  ├── docs/
  │   ├── charuco-calibration.md          calibration explained step by step
  │   └── images/                         figures of the documentation
  ├── pose-2d/                            2D keypoints found by DeepLabCut, one file per camera
  │   ├── 20211222_AM-RF011-00-005400-cam_02020172.h5
  │   ├── 20211222_AM-RF011-00-005400-cam_02020176.h5
  │   ├── 20211222_AM-RF011-00-005400-cam_45810316.h5
  │   ├── 20211222_AM-RF011-00-005400-cam_49020380.h5
  │   └── 20211222_AM-RF011-00-005400-cam_49020382.h5
- ├── pose-2d-filtered/                   created by "anipose filter", one file per camera
- │   ├── 20211222_AM-RF011-00-005400-cam_02020172.h5
- │   ├── 20211222_AM-RF011-00-005400-cam_02020176.h5
- │   ├── 20211222_AM-RF011-00-005400-cam_45810316.h5
- │   ├── 20211222_AM-RF011-00-005400-cam_49020380.h5
- │   └── 20211222_AM-RF011-00-005400-cam_49020382.h5
- ├── pose-3d/                            created by "anipose triangulate"
- │   └── 20211222_AM-RF011-00-005400.csv your 3D poses
- ├── pose-3d-filtered/                   created by "anipose filter-3d"
- │   └── 20211222_AM-RF011-00-005400.csv your 3D poses, filtered
  ├── pyproject.toml                      Python packages needed
  ├── reference/                          original results, to compare with yours
  ├── scripts/
  │   ├── calibrate_from_detections.py    calibrate without the videos
  │   ├── check_sync.py                   check that the videos line up frame by frame
  │   ├── compare_calibration.py          compare your calibration with the original
  │   ├── compare_pose.py                 compare your 3D poses with the original
  │   ├── show_detection.py               video of the board detection
  │   └── show_skeleton.py                video of the skeleton drawn on the rat
- ├── skeleton/                           created by show_skeleton.py
- │   └── all_001350.webm                 one video each time you change the view
  ├── uv.lock                             exact version of every package
+ └── videos/                             <- create this folder: videos to retrieve separately
+     ├── 20211222_AM-RF011-00-005400_cam_02020172.avi
+     ├── 20211222_AM-RF011-00-005400_cam_02020172.pickle
+     ├── 20211222_AM-RF011-00-005400_cam_02020176.avi
+     ├── 20211222_AM-RF011-00-005400_cam_02020176.pickle
+     ├── 20211222_AM-RF011-00-005400_cam_45810316.avi
+     ├── 20211222_AM-RF011-00-005400_cam_45810316.pickle
+     ├── 20211222_AM-RF011-00-005400_cam_49020380.avi
+     ├── 20211222_AM-RF011-00-005400_cam_49020380.pickle
+     ├── 20211222_AM-RF011-00-005400_cam_49020382.avi
+     └── 20211222_AM-RF011-00-005400_cam_49020382.pickle
```

- **`calibration`** holds the five videos of the board, each with a `.pickle` file giving the time of each frame. They are not in this repository: retrieve them separately.
- **`videos`** holds the five videos of the rat, also with their `.pickle` files. They are not in this repository either: retrieve them separately. They are only needed to draw the skeleton on them, in [step 7](#7-see-the-skeleton-on-the-videos).
- **`calibration_out`**, **`pose-2d-filtered`**, **`pose-3d`** and **`pose-3d-filtered`** don't exist at first. They appear when you run Anipose, in [step 3](#3-calibrate-the-cameras), [step 4](#4-filter-the-2d-keypoints), [step 5](#5-triangulate) and [step 6](#6-filter-the-3d-keypoints).
- **`detection`** and **`skeleton`** don't exist at first either. They appear when you run `show_detection.py` and `show_skeleton.py`, with one video for each view you ask for.

Git ignores all the green and red folders, so none of their content will be committed.

In the names of the files, `20211222_AM` is the session, `RF011` the rat, `00` the recording, and `005400` the number of the first frame in the full recording.

No videos? You can still do the session: see [Without the videos](#without-the-videos).

## 1. Install

The commands are for Linux. The session uses [uv](https://docs.astral.sh/uv/) to manage Python and its packages. If you don't have it, [install it](https://docs.astral.sh/uv/getting-started/installation/) first:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then get the repository and install the packages:

```bash
git clone https://github.com/TheSpatialBrain/anipose-hands-on.git
cd anipose-hands-on
uv sync
```

`uv sync` creates an environment in the `.venv` folder, with the exact versions listed in `uv.lock`. It also downloads Python 3.13 if you don't have it.

Run all the following commands from the `anipose-hands-on` folder. `uv run` makes them use this environment, so there is nothing to activate.

Don't upgrade the packages: newer versions of three of them break one of the steps (`pyproject.toml` says which).

## 2. Check the videos

```bash
uv run scripts/check_sync.py calibration
```

Anipose matches the cameras by frame number: it assumes that frame 1000 is the same moment in all five videos. If one camera had lost a frame, all its later frames would be paired with the wrong ones. This script counts the frames of each video, and uses the `.pickle` files to check that the cameras stay in step. It reads the videos in full, so it takes a while.

**Expected:** 2253 video frames for each camera, and `ALL ALIGNED` on the last line.

The script checks one set of videos at a time, and you must say which one:

| Command | Videos checked | Frames expected |
|---|---|---|
| `uv run scripts/check_sync.py calibration` | the board, in `calibration/` | 2253 |
| `uv run scripts/check_sync.py videos` | the rat, in `videos/` | 1800 |

You will need the second command in [step 7](#7-see-the-skeleton-on-the-videos).

### What the `.pickle` files are for

A video doesn't tell you if a frame is missing: the frames before and after the gap simply follow each other. To find out, you need to know **when** each frame was taken. This is what the `.pickle` files record.

There is one per video, written by the recording software. It is a Python dictionary, with one entry per frame: the frame number, and the time at which the frame reached the computer, in seconds since 1 January 1970. To see what is inside:

```bash
uv run python -c "import pickle, pprint; pprint.pp(pickle.load(open('calibration/cam_02020172.pickle', 'rb')))"
```

```
{0: 1640166346.5389917,
 1: 1640166346.5880573,
 2: 1640166346.655175,
 ...
 2252: 1640166496.7958786,
 'framerate': 14.994321029781675,
 'loss': 7747}
```

- **The times** should follow each other regularly: every 67 ms for the calibration videos (15 frames per second), and every 33 ms for the videos of the rat (30 frames per second). A gap twice as long suggests that a frame was lost.
- **`framerate`** is the average number of frames per second.
- **`loss`** is the number of frames expected minus the number received. It is only meaningful when the recording ran to its planned end. For the videos of the rat, it is 0: the 1800 frames are all there. For the calibration, the software was set for 10,000 frames but the recording was stopped after 2253, so 7747 is not a real loss.

A long gap isn't always a lost frame. Sometimes a frame is only recorded late, and the next one arrives on time. This is why `check_sync.py` compares the five cameras with each other: after a real loss, one camera stays one frame behind the others until the end.

> [!WARNING]
> Opening a `.pickle` file can run code hidden in it. Only open files from people you trust.

### How Fayat et al. 2025 dealt with dropped frames

A camera sometimes loses a frame: the image is never saved. The strategy was to lose as few as possible, then find and repair the remaining ones.

**During the recording** (described in the [paper](https://doi.org/10.1371/journal.pbio.3003431))

1. **One signal for all the cameras.** An Arduino board sent a pulse 30 times per second, and each pulse made the five cameras take an image at the same time. The pulses were also recorded with the data of the motion sensor (IMU) worn by the rat, which gives a complete list of the images that should exist.
2. **Short videos.** Frames were lost more and more often as a recording went on. So the pulses were sent in chunks of one minute (1800 frames), with a pause of 3 seconds in between, and each chunk was saved in a separate file. Losses fell to 0.023% of the frames, or 0.39 per chunk on average. Another advantage is that a lost frame can only shift the end of its own chunk, not the rest of the recording.

**After the recording** (from the code in Romain Fayat's `imupose` repository)

3. **Find the missing frames.** For each video, the times in the `.pickle` file are compared with perfectly regular ones. A sudden delay of about one frame marks a missing frame (`find_missing_frames.py`).
4. **Put the cameras back in step.** A table is made with one row per pulse, giving the frame number in each video, or −1 if the frame is missing (`synchro.py`). Chunks with more frames than pulses are discarded.
5. **Fill the gaps.** An empty row is added to the 2D keypoints where a frame is missing, and filled by interpolation from the frames around it (`interpolate_pose_2d.py`). The five cameras then have the same number of rows, and the triangulation can start.

Here is a real example, from another minute of the same recording (chunk `001800`). Cameras 02020176 and 49020380 both lost a frame, so from there on their frame numbers are one behind the others. The table keeps the right frames together:

| Pulse | 02020172 | 02020176 | 45810316 | 49020380 | 49020382 |
|---:|---:|---:|---:|---:|---:|
| 69 | 68 | 68 | 68 | 68 | 68 |
| 70 | 69 | 69 | 69 | 69 | 69 |
| 71 | 70 | **−1** | 70 | **−1** | 70 |
| 72 | 71 | **70** | 71 | **70** | 71 |
| 73 | 72 | **71** | 72 | **71** | 72 |

The interpolation is only an estimate, but it is a small one: in this recording, no camera ever lost two frames in a row, and one frame lasts 33 ms.

**In this session, steps 3 to 5 are not needed**, because none of the videos you use has a missing frame. `check_sync.py` lets you confirm this.

## 3. Calibrate the cameras

New to calibration? Read [Calibrating cameras with a ChArUco board](docs/charuco-calibration.md) first. It explains the principle, the board, and why hiding part of it is not a problem.

### See how the board is detected

```bash
uv run scripts/show_detection.py
```

This makes a 20-second video, `detection/cam_45810316_001258.webm`, which you can open in a web browser or in VLC:

- **On the left,** the camera image. The markers found are outlined in orange, and the coloured dots are the chessboard corners.
- **On the right,** a drawing of the board, showing which parts were found. Each corner has the same colour on both sides.

Look for frames where the board is partly hidden or out of the image. With a plain chessboard, the detection usually needs all the corners. With a ChArUco board, each marker gives its place on the board, so the visible corners can still be used.

**Only a short clip is made by default:** 300 of the 2253 frames, or 20 seconds of the 150-second recording. For the whole recording:

```bash
uv run scripts/show_detection.py --start 0 --frames 2253
```

| Option | What it does | Default |
|---|---|---|
| `--camera` | Camera to show: `02020172`, `02020176`, `45810316`, `49020380` or `49020382` | `45810316` |
| `--start` | First frame, from 0 to 2252. There are 15 frames per second, so 20 seconds in is `--start 300` | `1258` |
| `--frames` | Number of frames to show | `300` |

For example, 10 seconds from another camera:

```bash
uv run scripts/show_detection.py --camera 02020172 --start 880 --frames 150
```

The file name gives the camera and the first frame, here `detection/cam_02020172_000880.webm`. If you run the script again with the same camera and first frame, the earlier video is replaced.

### Run the calibration

```bash
uv run anipose calibrate
```

Anipose does three things:

- It finds the **ChArUco board** in each video. This is a chessboard with a small marker in each white square, so every corner can be identified even when part of the board is hidden. Its dimensions are in the `[calibration]` section of `config.toml`.
- It estimates the **intrinsics** of each camera from the many views of the board.
- It estimates the **extrinsics** from the frames where several cameras see the board at once, then refines everything together to reduce the reprojection error (*bundle adjustment*).

The result is `calibration_out/calibration.toml`. Open it: for each camera, `matrix` and `distortions` are the intrinsics, `rotation` and `translation` the extrinsics.

Compare it with the original calibration:

```bash
uv run scripts/compare_calibration.py
```

**Expected:** something close to this.

```
camera      focal (px)  reference  position (mm)  angle (deg)
02020172        1026.1     1025.4            0.9         0.20
02020176        1012.7     1009.4            0.6         0.15
45810316        1224.3     1227.4            2.1         0.17
49020380        1198.4     1202.7            1.6         0.18
49020382        1208.1     1205.6            0.6         0.16
```

The rotations and translations in the two files look different because each calibration has its own origin and axes. The script aligns them before comparing.

To calibrate again, delete `calibration_out/calibration.toml` first, otherwise Anipose skips this step without saying so. Keep `calibration_out/detections.pickle`, which saves you from searching the videos for the board again.

> [!NOTE]
> **Two runs never give exactly the same values.** To save time, Anipose refines the calibration on a sample of the board corners, partly chosen at random. The differences are negligible: over 8 runs from the same detections, the focal lengths changed by less than 0.1 pixel and the camera positions by less than 0.1 mm.

### Without the videos

The board corners already found in the videos are in `reference/detections.pickle`. This command replaces steps 2 and 3, and does the same calculation from there (`show_detection.py` needs the videos):

```bash
uv run scripts/calibrate_from_detections.py
```

Then run `compare_calibration.py` as above. The script also creates an empty `calibration` folder, because Anipose skips the triangulation without it.

## 4. Filter the 2D keypoints

You now have calibrated cameras. The next steps use them on a real recording: one minute of rat RF011, filmed by the same five cameras.

DeepLabCut was run on the video of each camera separately, to find 12 keypoints on the rat: snout, ears, neck, paws, spine and tail. The results are in `pose-2d/`, with **one file per camera**. For each frame, they give the position of each keypoint in the image of that camera, in pixels, and a confidence score. They come from the original network, so you don't need a GPU.

```bash
uv run anipose filter
```

This replaces sudden jumps, using a median filter, and writes the result in `pose-2d-filtered/`. You can ignore the `FutureWarning` and `PickleSecurityWarning` messages.

## 5. Triangulate

```bash
uv run anipose triangulate
```

- **Undistortion:** Anipose corrects the 2D points for the lens distortion. The videos themselves are never undistorted.
- **RANSAC triangulation:** for each keypoint in each frame, it looks for the set of cameras that agree best.
- **Optimisation:** it adjusts all the 3D points together so that they fit the images, move smoothly and keep the bone lengths constant. The settings are in the `[triangulation]` section of `config.toml`.

This takes from 2 to 15 minutes depending on your computer. You can ignore the long `NumbaWarning` and `TypingError` messages.

**Expected:** the file `pose-3d/20211222_AM-RF011-00-005400.csv`. Check that it exists, because Anipose can fail here and still end normally. For each keypoint it holds the position (`_x`, `_y`, `_z`, in metres), the reprojection error (`_error`, in pixels), and the number of cameras used (`_ncams`).

Compare it with the original 3D poses:

```bash
uv run scripts/compare_pose.py
```

**Expected:** a median distance of about 0.2 mm, and 95% of the points within about 3 mm. Which keypoints differ most, and why?

Both results start from the same 2D keypoints, so this shows that they agree, not that they are exact.

## 6. Filter the 3D keypoints

```bash
uv run anipose filter-3d
```

The 3D keypoints still tremble slightly from frame to frame. This last filter of the paper works on each keypoint separately, in two stages:

1. **Remove the unreliable points.** A point is removed if its reprojection error is above `offset_threshold` (25 pixels), then replaced by a straight line between the points before and after it.
2. **Smooth the rest.** Each position is replaced by the median of the 19 frames around it (`medfilt`), or 0.6 seconds.

Both settings are in the `[filter3d]` section of `config.toml`. The result is written in `pose-3d-filtered/`. In these files, the `_error` columns always contain 10: Anipose overwrites them, so use those of `pose-3d/` if you need the errors.

If you triangulate again, delete the `pose-3d-filtered` folder before filtering again, otherwise Anipose keeps the old result.

These settings are a compromise, explained in [Choosing the settings of the 3D filter](#choosing-the-settings-of-the-3d-filter). In short, the threshold only catches gross errors, and the smoothing also blurs some fast movements. Use the filtered poses to look at posture and slow movements, and be careful with fast ones.

## 7. See the skeleton on the videos

This step needs the five videos of the rat, with their `.pickle` files, in the `videos` folder. First check that they are complete and that no camera lost a frame:

```bash
uv run scripts/check_sync.py videos
```

**Expected:** 1800 video frames for each camera, and `ALL ALIGNED` on the last line. Then draw the skeleton:

```bash
uv run scripts/show_skeleton.py
```

The script takes your 3D keypoints and uses your calibration in the other direction: instead of going from the images to 3D, it computes where each 3D point should appear in the image of each camera. It then draws the skeleton there. **If the calibration and the triangulation are right, the skeleton falls on the rat in all five views at once.**

The result is `skeleton/all_001350.webm`, which you can open in a web browser or in VLC. The right side of the rat is in orange, the left side in blue.

**The images are cropped around the rat,** and the view follows it. To see the full images of the cameras instead:

```bash
uv run scripts/show_skeleton.py --full
```

To compare the skeleton with what DeepLabCut found in each camera:

```bash
uv run scripts/show_skeleton.py --points
```

To see the effect of the last filter, make the same video with `--filtered` and compare the two.

With `--points`, look for a camera where DeepLabCut is wrong or finds nothing, and see how the skeleton, which combines all the cameras, still gives a sensible position.

**Only a short clip is made by default:** 300 of the 1800 frames, or 10 seconds of the one-minute recording. For the whole minute:

```bash
uv run scripts/show_skeleton.py --start 0 --frames 1800
```

| Option | What it does | Default |
|---|---|---|
| `--camera` | Camera to show, in a larger picture, or `all` for the five together | `all` |
| `--start` | First frame, from 0 to 1799. There are 30 frames per second, so 20 seconds in is `--start 600` | `1350` |
| `--frames` | Number of frames to show | `300` |
| `--full` | Show the full images instead of cropping them around the rat | off: cropped |
| `--points` | Add the 2D keypoints of DeepLabCut, as yellow circles | off |
| `--filtered` | Use your 3D keypoints after `anipose filter-3d` ([step 6](#6-filter-the-3d-keypoints)) | off |
| `--original` | Use the 3D poses and the calibration of the paper instead of yours, so you can do this step without the others | off |

The file name gives the camera, `full`, `filtered` and `original` if you used them, and the first frame, for example `skeleton/all_full_original_000000.webm`. `--frames` and `--points` are not in the name: if you run the script again with only these changed, the earlier video is replaced.

## Going further

Each time, change one setting in `config.toml`, rename the `pose-3d` folder to keep your earlier result, then run `uv run anipose triangulate` and `compare_pose.py` again. Put the setting back before the next exercise.

- `ransac = false`: what happens to the paws?
- `scale_length = 0`: is the distance between the snout and the neck still constant over time?
- `scale_smooth = 0`: which keypoints become more jittery?
- `medfilt = 5` in the `[filter3d]` section: what happens to fast movements? Here, only `anipose filter-3d` needs to be run again, after deleting `pose-3d-filtered`.

Use `show_skeleton.py` to see the effect on the videos.

## Choosing the settings of the 3D filter

You don't need this section to run the session. It explains where the settings of [step 6](#6-filter-the-3d-keypoints) come from, and how to test such a choice when nobody knows the right answer.

### The problem

The first stage of the filter removes the points whose reprojection error is above a threshold. The original configuration file has a threshold of 0.05. But Anipose compares it with an error **in pixels**, and no point of this recording is that precise: half of them have an error above 6.7 pixels. With 0.05, every point is removed and nothing is left. The default value of Anipose is 15 pixels, but is it right for these data?

- **If the threshold is too low,** the filter removes good points, and replaces them with a straight line, which is a poor description of a moving paw.
- **If it is too high,** it removes nothing, and gross errors remain.

### The method: ask a camera that wasn't used

We don't know the true position of the keypoints, so we can't measure the error directly. The reprojection error doesn't help either: it says how well a point agrees with the cameras used to compute it, so it can't be an independent judge.

But we have five cameras, and four are enough to triangulate. So one of them can be the judge:

1. Triangulate the keypoints with **four cameras only**.
2. Filter the result with the threshold to test.
3. Compute where each 3D point should appear in the **fifth camera**.
4. Measure the distance to what DeepLabCut found in that camera, keeping only the points it was confident about (score of at least 0.9).

If the filter brings the points closer to the truth, they should also get closer to what the fifth camera saw. This was repeated five times, leaving out each camera in turn, which gives about 90,000 comparisons. This approach is called **cross-validation**.

### Result 1: the threshold

What matters is what happens to the points that the filter removes. Are they better or worse once replaced?

| Threshold (px) | Points removed | Error before (px) | Error after (px) | Change (95% interval) | Cameras where it helps |
|---:|---:|---:|---:|---:|---:|
| 10 | 27.3% | 14.0 | 25.0 | +11.0 (7.1 to 15.3) | 0 of 5 |
| 12 | 18.4% | 15.1 | 21.2 | +6.2 (3.7 to 9.3) | 0 of 5 |
| 15 (default) | 9.1% | 16.4 | 18.0 | +1.6 (0.7 to 2.5) | 0 of 5 |
| 20 | 3.6% | 19.5 | 19.4 | −0.1 (−1.1 to 0.9) | 2 of 5 |
| **25 (chosen)** | **1.8%** | **21.2** | **21.1** | **−0.2 (−1.6 to 1.6)** | **2 of 5** |
| 30 | 1.3% | 22.5 | 21.8 | −0.7 (−2.3 to 0.9) | 3 of 5 |
| 40 | 0.9% | 23.3 | 22.5 | −0.8 (−2.4 to 1.2) | 4 of 5 |

*Points removed: with the five cameras, as in the session. Errors: mean distance in the camera left out, for the removed points only.*

- **Up to 15 pixels, the filter does harm.** The removed points get worse in all five cameras. Many of them had a large error but were still more useful than a straight line.
- **From 20 pixels upwards, there is no clear effect.** The intervals include zero, and the cameras don't agree with each other.

**So no threshold clearly improves these data.** We chose 25 pixels because it is within the safe range, removes few points, and is the value already used for the 2D filter. It never has to fill a gap longer than one second (30 frames). It is a safety net, in case a recording contains gross errors.

![Effect of the threshold and of the smoothing](docs/images/filter_3d.png)

*Left: change in the error of the removed points, for each threshold. Right: effect of the length of the smoothing window, with a threshold of 25 pixels.*

### Result 2: the smoothing

The second stage replaces each position by the median of the frames around it. We kept the 19 frames of the original configuration, and used the same test to see what this costs:

| Window (`medfilt`) | Duration | Trembling (mm) | Error in the camera left out (px, median) |
|---:|---:|---:|---:|
| no smoothing | – | 0.65 | 7.3 |
| 5 frames | 0.17 s | 0.58 | 7.3 |
| 9 frames | 0.30 s | 0.51 | 7.4 |
| 13 frames | 0.43 s | 0.45 | 7.7 |
| **19 frames (original)** | **0.63 s** | **0.41** | **8.0** |

*Trembling: median change of speed of the keypoints from one frame to the next.*

The longer the window, the smoother the movement, but the further it gets from what the fifth camera saw. Some of what is removed isn't noise: it is real movement, shorter than the window. If you study fast movements, a window of 5 to 9 frames is a better compromise.

### Limits of this test

- It was done on **one minute of one rat**. Other recordings may contain more gross errors, and the threshold could then be more useful.
- **DeepLabCut also makes mistakes** in the fifth camera, so the error can never reach zero. The test is good for comparing settings, not for saying how precise the 3D points are.
- With **four cameras instead of five**, the triangulation is slightly less precise than in the session.
- The **calibration** was done with all five cameras, so the fifth one isn't completely independent.

## Differences from the original pipeline

- **Dropped frames:** the original pipeline first repaired the 2D keypoints of frames dropped by a camera. None were dropped in the minute used here, so this step is left out (see [how it worked](#how-fayat-et-al-2025-dealt-with-dropped-frames)).
- **3D median filter:** the threshold is 25 pixels instead of the 0.05 of the original configuration file, which removes every point with the current version of Anipose (see [how it was chosen](#choosing-the-settings-of-the-3d-filter)). The original 3D poses in `reference/` are not filtered, so `compare_pose.py` compares them with `pose-3d/`.
- **Versions:** the board detection and the optimisation have changed since the original analysis, which explains the small differences you see.

## Data

All the data come from the session of 22 December 2021 (`20211222_AM`). The keypoints are from rat RF011, recording 00, frames 5400 to 7199.

| File | Content |
|---|---|
| `pose-2d/*.h5` | 2D keypoints from DeepLabCut, 1800 frames at 30 Hz |
| `reference/calibration_fayat.toml` | original calibration |
| `reference/pose-3d_fayat.csv` | original 3D poses |
| `reference/calibration_rerun.toml` | calibration re-run from the videos in December 2026 |
| `reference/detections.pickle` | board corners found during that re-run |

## Credits

The configuration and the original analysis are by Romain Fayat (repositories `imupose`, `anipose_vs_imu` and `camera_calibration_intrinsic`).

- Fayat et al. 2025, *PLOS Biology*, [10.1371/journal.pbio.3003431](https://doi.org/10.1371/journal.pbio.3003431)
- Karashchuk et al. 2021, *Cell Reports*, [10.1016/j.celrep.2021.109730](https://doi.org/10.1016/j.celrep.2021.109730) (Anipose)
