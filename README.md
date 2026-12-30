# anipose-hands-on

A practical session on multi-camera 3D pose reconstruction with Anipose:

- Code: <https://github.com/lambdaloop/anipose>
- Documentation: <https://anipose.readthedocs.io/en/latest/>

You will re-run the steps used in [Fayat et al. 2025](https://doi.org/10.1371/journal.pbio.3003431), starting from the original videos of a calibration board filmed by five cameras, then compare your results with the original ones:

1. **Intrinsics:** the focal length and lens distortion of each camera
2. **Extrinsics:** the position and orientation of the cameras relative to each other
3. **Triangulation:** the 3D position of 12 keypoints on a rat, over one minute of recording

Two guides explain the ideas behind these steps, without assuming any background in computer vision:

- [Calibrating cameras with a ChArUco board](docs/charuco-calibration.md)
- [From 2D keypoints to 3D poses](docs/triangulation.md)

Do you want to use Anipose for your own experiment? The [last section](#use-anipose-for-your-own-project) shows a complete example, from an empty folder to the 3D poses.

## Before you start: the videos

> [!IMPORTANT]
> The five calibration videos (800–900 MB each, over 4 GB in total) are **not in this repository**.
> The five videos of the rat are not in it either.
>
> **Download link: _to be added_** (10 videos and their 10 `.pickle` files)
>
> Until the link is available, get them from the organisers. Create a folder called `calibration` **inside** your copy of the `anipose-hands-on` repository, and put them there with their `.pickle` files.
> Put the videos of the rat in a folder called `videos` in the same way.
> Git ignores these two folders, so the videos will never be committed.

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
- ├── board/                              created by make_board.py
- │   └── charuco_5x7_25mm.pdf            the calibration board, ready to print
- ├── calibration_out/                    created by "anipose calibrate"
- │   ├── calibration.toml                your calibration: intrinsics and extrinsics of the cameras
- │   └── detections.pickle               corners of the board found in the videos
  ├── config.toml                         settings for Anipose, explained below
- ├── detection/                          created by show_detection.py
- │   └── cam_45810316_001258.webm        one video each time you change the camera or the first frame
  ├── docs/
  │   ├── charuco-calibration.md          calibration explained step by step
  │   ├── triangulation.md                from 2D keypoints to 3D poses, step by step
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
- ├── pose-3d-aligned/                    created by align_gravity.py
- │   └── 20211222_AM-RF011-00-005400.csv your 3D poses, with the floor horizontal
- ├── pose-3d-filtered/                   created by "anipose filter-3d"
- │   └── 20211222_AM-RF011-00-005400.csv your 3D poses, filtered
  ├── pyproject.toml                      Python packages needed
  ├── reference/                          original results, to compare with yours
  ├── scripts/
  │   ├── align_gravity.py                turn the 3D poses so that z points up
  │   ├── calibrate_from_detections.py    calibrate without the videos
  │   ├── check_sync.py                   check that the videos line up frame by frame
  │   ├── compare_calibration.py          compare your calibration with the original
  │   ├── compare_pose.py                 compare your 3D poses with the original
  │   ├── make_board.py                   draw a calibration board to print
  │   ├── show_detection.py               video of the board detection
  │   ├── show_skeleton.py                video of the skeleton drawn on the rat
  │   └── simulate_experiment.py          make a small experiment to practise with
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
- **`detection`** and **`skeleton`** don't exist at first either. They appear when you run `show_detection.py` and `show_skeleton.py`, with one video for each view you ask for. In the same way, **`board`** and **`pose-3d-aligned`** appear when you run `make_board.py` and `align_gravity.py`.

Git ignores all the green and red folders, so none of their content will be committed.

In the names of the files, `20211222_AM` is the session, `RF011` the rat, `00` the recording, and `005400` the number of the first frame in the full recording.

No videos? You can still do the session: see [Without the videos](#without-the-videos).

## The configuration file: `config.toml`

### What it is for

Anipose has no buttons and almost no options on the command line. Everything it needs to know is in one text file, `config.toml`, at the root of the project: where the videos are, what the calibration board looks like, how to recognise the cameras in the file names, and how to filter and triangulate. Each `anipose` command reads it in the folder where you run it.

**For this session, the file is ready: you have nothing to change.** The settings are those of the paper.

### How to build one

It is a [TOML](https://toml.io) file: lines such as `name = value`, grouped in sections with their name in square brackets. Create it with any text editor, and only write what differs from the default values. The usual order is:

1. **The project:** `nesting` and `video_extension`.
2. **The board:** the `[calibration]` section. Copy the dimensions of your printed board.
3. **The cameras:** `cam_regex` in `[triangulation]`, a pattern that finds the name of the camera in each file name. The part in brackets is the name. Here, `'-?cam_([0-9]{8})'` finds `02020172` in `cam_02020172.avi`.
4. **The keypoints:** `constraints` in `[triangulation]`, the pairs of keypoints whose distance should stay constant.
5. **The filters:** `[filter]` and `[filter3d]`, once you have seen a first result.

The [documentation of Anipose](https://anipose.readthedocs.io/en/latest/params.html) lists the settings. The [last section](#use-anipose-for-your-own-project) shows a short file for a new project.

### What belongs to Anipose, and what is specific to this repository

**All the settings in this file belong to Anipose.** This repository doesn't add any. Only the values are specific to it. But the documentation of Anipose is incomplete: some of the settings can only be found in [its code](https://github.com/lambdaloop/anipose/blob/master/anipose/anipose.py), where `DEFAULT_CONFIG` gives their default values.

| Section | In the documentation | Only in the code | Specific to this repository |
|---|---|---|---|
| (top of the file) | `project`, `nesting`, `video_extension` | | `nesting = 0`: the repository is itself the recording session, instead of containing several |
| `[pipeline]` | | the whole section | The names of the folders (see below) |
| `[calibration]` | all | | The dimensions of the board |
| `[filter]` | all | | The values, from the paper |
| `[filter3d]` | | the whole section | The values: `medfilt` from the paper, `offset_threshold` [chosen here](#choosing-the-settings-of-the-3d-filter) |
| `[labeling]` | `scheme` | | The keypoints. `show_skeleton.py` also reads it, to draw the skeleton |
| `[triangulation]` | `triangulate`, `cam_regex`, `optim`, `constraints`, `scale_smooth`, `scale_length`, `score_threshold` | `ransac`, `constraints_weak`, `scale_length_weak`, `reproj_error_threshold`, `n_deriv_smooth` | The pattern of the camera names, the keypoints, and the values from the paper |

- **`[pipeline]`** gives the names of the folders in which Anipose looks for its files and writes its results. It is only needed to change them. By default, the videos of the animal are in `videos-raw`, the videos of the board in `calibration`, and the result of the calibration in `calibration` too. We changed two names: `videos` is shorter, and `calibration_out` keeps the results apart from your original videos. `calibration_videos = "calibration"` is the default value, written to make things clear.
- **`triangulate`** is in the documentation, but the current version of Anipose doesn't read it: `anipose triangulate` does the triangulation whatever its value. We kept it because it was in the file of the paper.

### `fisheye = true`, without a fisheye lens?

The cameras of this session don't have fisheye lenses. In Anipose, `fisheye` doesn't describe the lens: it chooses **the formula used to describe its distortion**.

- **`fisheye = false`** (the default) starts from an ideal camera that keeps straight lines straight, then adds a correction which grows with the distance to the centre of the image. It suits most lenses.
- **`fisheye = true`** starts from the angle at which the light enters the lens. It was made for very wide lenses, but it also works for ordinary ones.

In both cases, Anipose adjusts a single number for the distortion. With only one, the second formula describes these lenses better far from the centre. They are fairly wide: from one corner of the image to the other, they see 90 to 100 degrees.

We calibrated the cameras with each formula on one half of the calibration videos, and measured the error on the other half:

| Error of the board corners (px) | `fisheye = true` | `fisheye = false` |
|---|---:|---:|
| All corners: median | 0.21 | 0.23 |
| All corners: 95% are below | 1.0 | 1.4 |
| Far from the centre (over 500 px): median | 0.9 | 1.8 |
| Far from the centre (over 500 px): 95% are below | 2.0 | 7.8 |

**So `true` is the better choice here, but it changes little for the rat,** which is rarely in the corners. With `false`, the final 3D poses move by 0.2 mm (median), and 95% of the points by less than 1.3 mm. For your own cameras, start with `false`, and try `true` if the errors are large near the edges. To compare them, calibrate again after each change.

> [!WARNING]
> **With `fisheye = true`, keep `ransac = true`.** When a keypoint is missing, the fisheye function of OpenCV can return the position (−1000000, −1000000) instead of "missing", and Anipose then uses it as if it were real. RANSAC avoids the problem, because it only uses the cameras that see the keypoint. Without it, some positions of the front paws in this recording were wrong by more than 1 metre.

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

Don't upgrade the packages: newer versions of three of them break one of the steps (`pyproject.toml` says which, and [this section](#why-not-the-latest-version-of-aniposelib) explains the most surprising case).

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

[From 2D keypoints to 3D poses](docs/triangulation.md) explains these steps, with examples from this recording.

This takes from 2 to 15 minutes depending on your computer. You can ignore the long `NumbaWarning` and `TypingError` messages.

**Expected:** the file `pose-3d/20211222_AM-RF011-00-005400.csv`. Check that it exists, because Anipose can fail here and still end normally. For each keypoint it holds the position (`_x`, `_y`, `_z`, in metres), the reprojection error (`_error`, in pixels), and the number of cameras used (`_ncams`).

Compare it with the original 3D poses:

```bash
uv run scripts/compare_pose.py
```

**Expected:** a median distance of about 0.2 mm, and 95% of the points within about 3 mm.

Both results start from the same 2D keypoints, so this shows that they agree, not that they are exact.

**Which keypoints differ most, and why?** Look at the two columns separately, because they don't have the same cause.

- **The median is the same for all the keypoints,** about 0.2 mm. This small shift mostly comes from your new calibration: with the original calibration file, the same calculation gives a median of 0.09 mm.
- **The largest differences (95% column) are for the paws and the tip of the tail:** 3.5 to 4.5 mm, against 1 to 2 mm for the head and the trunk. The new calibration isn't the cause, since they remain almost the same with the original file. They appear where the cameras disagree. With the original calibration file, among the points with the largest reprojection errors (the top 10%), 16% are more than 3 mm away from the original, against 1% of the points with the smallest errors (the lowest quarter).

When the cameras agree, there is only one possible position, and any version of the software finds it. When they don't, several positions are almost as good as each other, and a small difference in the calculation is enough to choose another one. The paws and the tip of the tail are more exposed to this: they are small, move fast, are often hidden from one or two cameras, and look like each other. The paws also have no bone of constant length to hold them (they are only in `constraints_weak`, whose weight is 0).

In practice, be more careful with the position of the paws than with that of the head, and look at the `_error` column before trusting a single point.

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

## 8. Put the floor horizontal

```bash
uv run scripts/align_gravity.py
```

This last step turns the 3D poses so that the z axis points up and the floor is at z = 0. Only then can you measure how high the rat lifts its head, or compare two recordings.

### Why the 3D coordinates have an arbitrary orientation

Nothing in the videos tells Anipose where the floor is, or which way is up. The cameras only give positions **relative to each other**: you could turn the whole room, with the cameras and the rat in it, and all the images would stay the same.

So Anipose has to choose a frame of reference. It starts from the first camera, by order of name: the origin is close to this camera, the z axis points roughly where it looks, and the y axis roughly towards the bottom of its image. Three consequences:

- **The orientation depends on how this camera was placed.** Here, camera 02020172 looks at the rat almost horizontally, so the z axis of Anipose is about 105 degrees away from the vertical. In another experiment, it would be something else.
- **It changes a little with each calibration,** even if the cameras didn't move, because the calculation then adjusts all the cameras together. This is why the comparison scripts align the results first.
- **Distances and angles inside the body are correct anyway.** The shape of the skeleton doesn't depend on the frame of reference.

![The positions before and after the alignment](docs/images/gravity.png)

*Side view of the whole minute. Left: coordinates of Anipose, where the floor is almost upright. Right: after this step. The peaks are the moments when the rat stands up.*

### How the script finds the vertical

The method is that of the paper (`pose_to_earth_frame`, in `pose_3d_postprocessing.py` of Romain Fayat's `imupose` repository). It uses the behaviour of the rat:

1. **Find the floor.** The rat explores the whole arena, so the positions of its snout are spread widely in two directions, along the floor, and much less in the third, the height. A calculation called principal component analysis (PCA) finds these three directions.
2. **Tell up from down.** The snout is near the floor most of the time, and sometimes high above it. So the side with the rare, distant positions is the top.
3. **Move the origin** to the lowest positions of the snout.

**Expected:** something close to this. The paws are close to 0, and the snout reaches about 15 cm.

```
The z axis of Anipose was 106 degrees away from the vertical.

Height above the floor (mm)
keypoint       lowest 1%  median  highest 1%
snout                  0      25         149
...
hindPawR               1       8          27
hindPawL              -5       7          27
```

The result is in `pose-3d-aligned/`, or in `pose-3d-filtered-aligned/` with the option `--filtered`, which uses the filtered poses.

### Limits

- **It finds the floor, not gravity.** They are the same only if the floor is level.
- **It needs an animal that explores.** If it stays in one corner, or climbs, the three directions can be wrong.
- **It is approximate on a short recording.** On this minute, the floor is still tilted by about 2.5 degrees after the alignment, or 2 cm from one side of the arena to the other: the grey points on the right of the figure go down slightly. Each time the rat stands up, its snout leaves the floor and pulls the result a little. The hind paws stay on the floor much more, so `--keypoint hindPawR` does better here. The paper used the snout, on longer recordings.
- **The x and y axes are arbitrary.** They follow the directions in which the rat moved most, so they change from one recording to the next.

For a new experiment, there is a better way: make sure that DeepLabCut also finds three fixed points of the floor, such as three corners of the arena. Anipose then turns the poses by itself, always in the same way. The [last section](#use-anipose-for-your-own-project) shows how.

## Going further

Each time, change one setting in `config.toml`, rename the `pose-3d` folder to keep your earlier result, then run `uv run anipose triangulate` and `compare_pose.py` again. Put the setting back before the next exercise.

- `scale_length = 0`: is the distance between the snout and the neck still constant over time?
- `scale_smooth = 0`: which keypoints become more jittery?
- `medfilt = 5` in the `[filter3d]` section: what happens to fast movements? Here, only `anipose filter-3d` needs to be run again, after deleting `pose-3d-filtered`.

Use `show_skeleton.py` to see the effect on the videos.

`ransac = false` isn't in this list, because [it doesn't work with `fisheye = true`](#fisheye--true-without-a-fisheye-lens).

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

## Why not the latest version of aniposelib?

`aniposelib` is the library that does the calculations of Anipose. The latest version on PyPI is 0.8.0 (May 2026), but this session uses 0.7.2.

**With 0.8.0, `anipose triangulate` fails on this recording,** with this message in the middle of the output:

```
ValueError: Need at least one array to stack.
```

Anipose then ends normally, without creating the CSV file, because it catches this kind of error and goes on to the next recording.

**The cause is a keypoint that no camera sees.** This is rare, but it happens for 21 of the 21,600 points of this recording. For such a point, RANSAC has no camera to work with, and asks for a triangulation with an empty list of cameras:

- **In 0.7.2,** this is done with NumPy, which accepts an empty list. The result is "missing", as it should be, and the optimisation fills the gap later.
- **In 0.8.0,** the triangulation was rewritten with another library, JAX, which can process many points at once. Its function `jnp.stack` refuses an empty list and stops everything.

The part of RANSAC that asks for this empty triangulation is the same in the two versions: it was already there, but had no consequence. One missing point is enough to stop the whole recording, so another dataset can work with 0.8.0 if every keypoint is always seen by at least one camera. This is probably why the problem wasn't noticed.

The session doesn't need anything new from 0.8.0, so we stay with 0.7.2. The 1.x versions being developed on GitHub are a complete rewrite, and we haven't tested them.

## Differences from the original pipeline

- **Dropped frames:** the original pipeline first repaired the 2D keypoints of frames dropped by a camera. None were dropped in the minute used here, so this step is left out (see [how it worked](#how-fayat-et-al-2025-dealt-with-dropped-frames)).
- **3D median filter:** the threshold is 25 pixels instead of the 0.05 of the original configuration file, which removes every point with the current version of Anipose (see [how it was chosen](#choosing-the-settings-of-the-3d-filter)). The original 3D poses in `reference/` are not filtered, so `compare_pose.py` compares them with `pose-3d/`.
- **Alignment with the floor:** same method, but on one minute instead of whole recordings. The x and y axes can point in other directions than with the original code.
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

## Use Anipose for your own project

This section starts from an empty folder and doesn't use the data of this repository. It follows an imaginary experiment: **a mouse walks on a square floor of 30 cm, filmed by three cameras called A, B and C.** You can run it from beginning to end with simulated data, then replace them with yours.

### 1. Create the project

```bash
mkdir ~/my-experiment
cd ~/my-experiment
uv init --bare --python 3.13
uv add "anipose==1.1.24" "aniposelib==0.7.2" "opencv-contrib-python==4.13.0.92" "pandas<3" tables
```

These are the versions tested here. Newer ones may work with your data, but [read this first](#why-not-the-latest-version-of-aniposelib).

### 2. Record

- **Print a board** and check it (see [Make your own board](docs/charuco-calibration.md#9-make-your-own-board)).
- **Film the board** with all the cameras at once, for one or two minutes (see [Filming a good calibration video](docs/charuco-calibration.md#10-filming-a-good-calibration-video)). Then don't touch the cameras any more.
- **Film the animal.**

The cameras must be synchronised, and frame 1000 must be the same moment in all the videos. The best way is to send the same electrical signal to all of them. Record the time of each frame as well, so that you can [find the dropped frames](#what-the-pickle-files-are-for).

Put the videos in one folder per session, with the name of the camera in each file name:

```
my-experiment/
├── config.toml
└── session1/
    ├── calibration/
    │   ├── board-camA.avi
    │   ├── board-camB.avi
    │   └── board-camC.avi
    └── videos-raw/
        ├── walk-camA.avi
        ├── walk-camB.avi
        └── walk-camC.avi
```

These are the default names of Anipose, so `config.toml` doesn't need a `[pipeline]` section. The file names must be identical apart from the camera: this is how Anipose knows that the three videos go together.

**No videos yet?** Simulate them, from the `anipose-hands-on` folder:

```bash
uv run scripts/simulate_experiment.py ~/my-experiment
```

This creates `session1` with three videos of a moving board, and the 2D keypoints that DeepLabCut would give for the mouse, with small errors, large mistakes and missing points. It doesn't create the videos of the mouse, which are not needed after step 4. The true positions are in `truth.csv`, to check the result at the end.

### 3. Write `config.toml`

Create this file in `my-experiment`:

```toml
nesting = 1                             # the sessions are one level below this file
video_extension = "avi"

[calibration]
board_type = "charuco"
board_size = [6, 8]                     # squares across and down
board_square_side_length = 0.020        # m, measured on the printed board
board_marker_length = 0.015             # m
board_marker_bits = 4
board_marker_dict_number = 50
fisheye = false

[filter]
enabled = true

[filter3d]
enabled = true

[triangulation]
cam_regex = '-cam([A-Z])'               # finds A in walk-camA.avi
ransac = true
optim = true
score_threshold = 0.6
constraints = [["nose", "neck"], ["neck", "tail_base"]]

# Where the floor is: three of its corners, found by DeepLabCut like the other keypoints
reference_point = "corner_origin"       # this one becomes (0, 0, 0)
axes = [
  ["x", "corner_origin", "corner_x"],   # the x axis goes from corner_origin to corner_x
  ["y", "corner_origin", "corner_y"],
]
```

Change the dimensions of the board, `cam_regex` and the names of the keypoints to match your experiment. All the results will be in the unit used for the board, here metres.

With `reference_point` and `axes`, Anipose puts the floor horizontal by itself, so `align_gravity.py` isn't needed. Choose the corners so that, seen from above, you turn left to go from x to y. Otherwise the z axis points down. If you don't have such points, leave these lines out.

### 4. Find the keypoints in 2D

Anipose doesn't find the keypoints itself: it needs a trained [DeepLabCut](https://github.com/DeepLabCut/DeepLabCut) or SLEAP network. **With the simulated data, skip this step.** With yours:

1. Train a network on images from all the cameras. Label the body parts, and the three corners of the floor.
2. Analyse the videos with DeepLabCut.
3. Put the `.h5` files in `session1/pose-2d/`, and give them the names of the videos: `walk-camA.h5`, `walk-camB.h5` and `walk-camC.h5`. DeepLabCut adds the name of the network to its files, which must be removed.

If DeepLabCut is installed in the same environment, `anipose analyze` can do 2 and 3 for you. Add the path of your DeepLabCut project at the top of `config.toml`: `model_folder = "/path/to/project"`. We haven't tested this command here.

### 5. Run Anipose

From the `my-experiment` folder:

```bash
uv run anipose calibrate        # session1/calibration/calibration.toml
uv run anipose filter           # session1/pose-2d-filtered/
uv run anipose triangulate      # session1/pose-3d/walk.csv
uv run anipose filter-3d        # session1/pose-3d-filtered/walk.csv
```

With the simulated data, this takes a few minutes, mostly for the calibration. Anipose processes all the sessions at once, and **skips what already exists**. To run a step again, delete its result first.

### 6. Check the result

Don't trust the result because the commands ended without an error.

1. **Is there a CSV file** in `pose-3d`? Anipose can fail and still end normally.
2. **Is the calibration good?** Look at `error` at the end of `calibration.toml`, in pixels: below 0.5 is good ([more about this](docs/charuco-calibration.md#how-large-is-a-good-reprojection-error)). With the simulated data, it is about 0.12.
3. **Do the 3D points agree with the cameras?** Look at the `_error` columns in `pose-3d/walk.csv`.
4. **Are known distances right?** Measure something you know, such as the side of the floor.

With the simulated data, you can also compare with the truth, from the `anipose-hands-on` folder:

```bash
uv run scripts/simulate_experiment.py ~/my-experiment --check
```

**Expected:** something close to this.

```
pose-3d: distance to the true position (mm)
keypoint          median     95%
nose                0.33    0.61
neck                0.32    0.59
tail_base           0.34    0.62
corner_origin       0.31    0.56
corner_x            0.34    0.62
corner_y            0.35    0.60

pose-3d-filtered: distance to the true position (mm)
keypoint          median     95%
nose                0.49    2.14
neck                0.29    0.86
tail_base           0.33    2.25
corner_origin       0.16    0.28
corner_x            0.25    0.41
corner_y            0.25    0.36
```

The 3D filter makes the fixed corners more precise, but the nose and the tail less, because they move quickly. This is the compromise described in [Choosing the settings of the 3D filter](#choosing-the-settings-of-the-3d-filter).

These results are better than in real life: the simulated cameras are perfect, and the large mistakes are rare and brief.
