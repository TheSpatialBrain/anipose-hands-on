# anipose-hands-on

A practical session on multi-camera 3D pose reconstruction with Anipose:

- Code: <https://github.com/lambdaloop/anipose>
- Documentation: <https://anipose.readthedocs.io/en/latest/>

You will re-run the steps used in [Fayat et al. 2025](https://doi.org/10.1371/journal.pbio.3003431), starting from the original videos of a calibration board filmed by five cameras, then compare your results with the original ones:

1. **Intrinsics:** the focal length and lens distortion of each camera
2. **Extrinsics:** the position and orientation of the cameras relative to each other
3. **Triangulation:** the 3D position of 12 keypoints on a rat, over one minute of recording

No videos? You can still do most of the session: see [Without the videos](#without-the-videos).

## Documentation

You don't need to read these pages to run the session. Each step links to the one that explains it.

**To understand the ideas,** without any background in computer vision:

- [Calibrating cameras with a ChArUco board](docs/charuco-calibration.md)
- [From 2D keypoints to 3D poses](docs/triangulation.md)

**To do it with your own data:**

- [Exercise: calibrate your own three cameras](docs/exercise-three-cameras.md): choose a board, film it, and judge the result
- [Use Anipose for your own project](docs/your-own-project.md): a complete example, from an empty folder to the 3D poses
- [The configuration file](docs/configuration.md): what `config.toml` contains, and how to write one

**For the details of this session:**

- [Synchronised videos and dropped frames](docs/synchronisation.md)
- [Choosing the settings of the 3D filter](docs/filter-3d.md)
- [Putting the floor horizontal](docs/gravity.md)
- [Differences from the original pipeline](docs/differences.md), and why we don't use the latest version of aniposelib
- [Reference](docs/reference.md): all the files, and all the options of the scripts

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

The folders and the file names must be exactly these. The lines in green, starting with `+`, are what you must add:

```diff
  anipose-hands-on/
+ ├── calibration/                        <- create this folder: the board, filmed by the five cameras
+ │   ├── cam_02020172.avi
+ │   ├── cam_02020172.pickle
+ │   └── ...                             the same two files for 02020176, 45810316, 49020380 and 49020382
  ├── config.toml                         settings for Anipose
  ├── docs/                               documentation
  ├── pose-2d/                            2D keypoints found by DeepLabCut
  ├── reference/                          original results, to compare with yours
  ├── scripts/                            the scripts used below
+ └── videos/                             <- create this folder: the rat, filmed by the five cameras
+     ├── 20211222_AM-RF011-00-005400_cam_02020172.avi
+     ├── 20211222_AM-RF011-00-005400_cam_02020172.pickle
+     └── ...                             the same two files for the four other cameras
```

Each video comes with a `.pickle` file, which gives the time of each frame. The videos of the rat are only needed for [step 7](#7-see-the-skeleton-on-the-videos).

Anipose and the scripts will create other folders during the session. The [reference page](docs/reference.md#folders-and-files) lists them all.

**The settings are in `config.toml`,** which each `anipose` command reads. For this session, you have nothing to change in it. [The configuration file](docs/configuration.md) explains what it contains.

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

Don't upgrade the packages: newer versions of three of them break one of the steps (`pyproject.toml` says which, and [this page](docs/differences.md#why-not-the-latest-version-of-aniposelib) explains the most surprising case).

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

[Synchronised videos and dropped frames](docs/synchronisation.md) explains what the `.pickle` files contain, and how the paper dealt with dropped frames.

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

The video shows 300 of the 2253 frames. To see another camera or another moment, use `--camera`, `--start` and `--frames` ([all the options](docs/reference.md#options-of-show_detectionpy)).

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

Is your calibration good? See [how to judge the reprojection error](docs/charuco-calibration.md#8-is-my-calibration-good).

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

Both results start from the same 2D keypoints, so this shows that they agree, not that they are exact. The paws and the tip of the tail differ most: [this section](docs/triangulation.md#10-why-the-results-differ-slightly-from-the-original-ones) explains why. Be more careful with them than with the head, and look at the `_error` column before trusting a single point.

## 6. Filter the 3D keypoints

```bash
uv run anipose filter-3d
```

The 3D keypoints still tremble slightly from frame to frame. This filter works on each keypoint separately, in two stages:

1. **Remove the unreliable points.** A point is removed if its reprojection error is above `offset_threshold` (25 pixels), then replaced by a straight line between the points before and after it.
2. **Smooth the rest.** Each position is replaced by the median of the 19 frames around it (`medfilt`), or 0.6 seconds.

Both settings are in the `[filter3d]` section of `config.toml`. The result is written in `pose-3d-filtered/`. In these files, the `_error` columns always contain 10: Anipose overwrites them, so use those of `pose-3d/` if you need the errors.

If you triangulate again, delete the `pose-3d-filtered` folder before filtering again, otherwise Anipose keeps the old result.

These settings are a compromise, explained in [Choosing the settings of the 3D filter](docs/filter-3d.md). In short, the threshold only catches gross errors, and the smoothing also blurs some fast movements. Use the filtered poses to look at posture and slow movements, and be careful with fast ones.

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

To see the effect of the 3D filter, make the same video with `--filtered` and compare the two.

With `--points`, look for a camera where DeepLabCut is wrong or finds nothing, and see how the skeleton, which combines all the cameras, still gives a sensible position.

The video shows 300 of the 1800 frames. To see one camera in a larger picture or another moment, use `--camera`, `--start` and `--frames`. With `--original`, the script uses the results of the paper, so you can do this step without the others ([all the options](docs/reference.md#options-of-show_skeletonpy)).

## 8. Put the floor horizontal

```bash
uv run scripts/align_gravity.py
```

This last step turns the 3D poses so that the z axis points up and the floor is at z = 0. Only then can you measure how high the rat lifts its head, or compare two recordings.

It is needed because nothing in the videos tells Anipose where the floor is: the cameras only give positions relative to each other. The script finds the floor from the places visited by the snout, as in the paper.

![The positions before and after the alignment](docs/images/gravity.png)

*Side view of the whole minute. Left: coordinates of Anipose, where the floor is almost upright. Right: after this step. The peaks are the moments when the rat stands up.*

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

**The result is approximate:** on this one-minute recording, the floor is still tilted by about 2.5 degrees. [Putting the floor horizontal](docs/gravity.md) explains why, and how to do better.

## Going further

Each time, change one setting in `config.toml`, rename the `pose-3d` folder to keep your earlier result, then run `uv run anipose triangulate` and `compare_pose.py` again. Put the setting back before the next exercise.

- `scale_length = 0`: is the distance between the snout and the neck still constant over time?
- `scale_smooth = 0`: which keypoints become more jittery?
- `medfilt = 5` in the `[filter3d]` section: what happens to fast movements? Here, only `anipose filter-3d` needs to be run again, after deleting `pose-3d-filtered`.

Use `show_skeleton.py` to see the effect on the videos.

`ransac = false` isn't in this list, because [it doesn't work with `fisheye = true`](docs/configuration.md#fisheye--true-without-a-fisheye-lens).

**To practise with real cameras,** do the [exercise with three cameras](docs/exercise-three-cameras.md): you choose the board, film it, calibrate, and decide whether the result is good enough.

When you are ready to use your own videos, go to [Use Anipose for your own project](docs/your-own-project.md).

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
