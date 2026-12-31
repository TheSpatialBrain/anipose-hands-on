# Reference: folders and options

This page lists all the files of the repository, and all the options of the two scripts that make videos.

## Folders and files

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
  ├── config.toml                         settings for Anipose
- ├── detection/                          created by show_detection.py
- │   └── cam_45810316_001258.webm        one video each time you change the camera or the first frame
  ├── docs/
  │   ├── charuco-calibration.md          calibration explained step by step
  │   ├── configuration.md                what config.toml contains
  │   ├── differences.md                  what changed since the original analysis
  │   ├── exercise-three-cameras.md       choose a board and calibrate your own cameras
  │   ├── filter-3d.md                    how the settings of the 3D filter were chosen
  │   ├── gravity.md                      how the 3D poses are aligned with the floor
  │   ├── reference.md                    this page
  │   ├── synchronisation.md              dropped frames and .pickle files
  │   ├── triangulation.md                from 2D keypoints to 3D poses, step by step
  │   ├── your-own-project.md             a complete example, from an empty folder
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
  │   ├── check_calibration.py            tell if any calibration is good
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
- **`videos`** holds the five videos of the rat, also with their `.pickle` files. They are not in this repository either: retrieve them separately. They are only needed to draw the skeleton on them, in [step 7](../README.md#7-see-the-skeleton-on-the-videos).
- **`calibration_out`**, **`pose-2d-filtered`**, **`pose-3d`** and **`pose-3d-filtered`** don't exist at first. They appear when you run Anipose, in [step 3](../README.md#3-calibrate-the-cameras), [step 4](../README.md#4-filter-the-2d-keypoints), [step 5](../README.md#5-triangulate) and [step 6](../README.md#6-filter-the-3d-keypoints).
- **`detection`** and **`skeleton`** don't exist at first either. They appear when you run `show_detection.py` and `show_skeleton.py`, with one video for each view you ask for. In the same way, **`board`** and **`pose-3d-aligned`** appear when you run `make_board.py` and `align_gravity.py`.

Git ignores all the green and red folders, so none of their content will be committed.

In the names of the files, `20211222_AM` is the session, `RF011` the rat, `00` the recording, and `005400` the number of the first frame in the full recording.

## Options of `show_detection.py`

This script draws the detection of the board on a calibration video ([step 3](../README.md#see-how-the-board-is-detected)).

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

## Options of `show_skeleton.py`

This script draws the skeleton on the videos of the rat ([step 7](../README.md#7-see-the-skeleton-on-the-videos)).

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
| `--filtered` | Use your 3D keypoints after `anipose filter-3d` ([step 6](../README.md#6-filter-the-3d-keypoints)) | off |
| `--original` | Use the 3D poses and the calibration of the paper instead of yours, so you can do this step without the others | off |

The file name gives the camera, `full`, `filtered` and `original` if you used them, and the first frame, for example `skeleton/all_full_original_000000.webm`. `--frames` and `--points` are not in the name: if you run the script again with only these changed, the earlier video is replaced.

## Options of the other scripts

- `check_sync.py`: see [step 2](../README.md#2-check-the-videos)
- `check_calibration.py`: see [Is it a good calibration?](exercise-three-cameras.md#part-6-is-it-a-good-calibration)
- `make_board.py`: see [Make your own board](charuco-calibration.md#9-make-your-own-board)
- `align_gravity.py`: see [Putting the floor horizontal](gravity.md#how-the-script-finds-the-vertical)
- `simulate_experiment.py`: see [Use Anipose for your own project](your-own-project.md#2-record)

For any of these scripts, `--help` prints its options, for example `uv run scripts/show_skeleton.py --help`.
