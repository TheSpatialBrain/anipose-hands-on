# Use Anipose for your own project

This page starts from an empty folder and doesn't use the data of this repository. It follows an imaginary experiment: **a mouse walks on a square floor of 30 cm, filmed by three cameras called A, B and C.** You can run it from beginning to end with simulated data, then replace them with yours.

## 1. Create the project

```bash
mkdir ~/my-experiment
cd ~/my-experiment
uv init --bare --python 3.13
uv add "anipose==1.1.24" "aniposelib==0.7.2" "opencv-contrib-python==4.13.0.92" "pandas<3" tables
```

These are the versions tested here. Newer ones may work with your data, but [read this first](differences.md#why-not-the-latest-version-of-aniposelib).

## 2. Record

- **Print a board** and check it (see [Make your own board](charuco-calibration.md#9-make-your-own-board)).
- **Film the board** with all the cameras at once, for one or two minutes (see [Filming a good calibration video](charuco-calibration.md#10-filming-a-good-calibration-video)). Then don't touch the cameras any more.
- **Film the animal.**

The cameras must be synchronised, and frame 1000 must be the same moment in all the videos. The best way is to send the same electrical signal to all of them. Record the time of each frame as well, so that you can [find the dropped frames](synchronisation.md#what-the-pickle-files-are-for).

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

## 3. Write `config.toml`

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

Change the dimensions of the board, `cam_regex` and the names of the keypoints to match your experiment. [The configuration file](configuration.md) explains the settings. All the results will be in the unit used for the board, here metres.

With `reference_point` and `axes`, Anipose puts the floor horizontal by itself, so [`align_gravity.py`](gravity.md) isn't needed. Choose the corners so that, seen from above, you turn left to go from x to y. Otherwise the z axis points down. If you don't have such points, leave these lines out.

## 4. Find the keypoints in 2D

Anipose doesn't find the keypoints itself: it needs a trained [DeepLabCut](https://github.com/DeepLabCut/DeepLabCut) or SLEAP network. **With the simulated data, skip this step.** With yours:

1. Train a network on images from all the cameras. Label the body parts, and the three corners of the floor.
2. Analyse the videos with DeepLabCut.
3. Put the `.h5` files in `session1/pose-2d/`, and give them the names of the videos: `walk-camA.h5`, `walk-camB.h5` and `walk-camC.h5`. DeepLabCut adds the name of the network to its files, which must be removed.

If DeepLabCut is installed in the same environment, `anipose analyze` can do 2 and 3 for you. Add the path of your DeepLabCut project at the top of `config.toml`: `model_folder = "/path/to/project"`. We haven't tested this command here.

## 5. Run Anipose

From the `my-experiment` folder:

```bash
uv run anipose calibrate        # session1/calibration/calibration.toml
uv run anipose filter           # session1/pose-2d-filtered/
uv run anipose triangulate      # session1/pose-3d/walk.csv
uv run anipose filter-3d        # session1/pose-3d-filtered/walk.csv
```

With the simulated data, this takes a few minutes, mostly for the calibration. Anipose processes all the sessions at once, and **skips what already exists**. To run a step again, delete its result first.

## 6. Check the result

Don't trust the result because the commands ended without an error.

1. **Is there a CSV file** in `pose-3d`? Anipose can fail and still end normally.
2. **Is the calibration good?** Look at `error` at the end of `calibration.toml`, in pixels: below 0.5 is good ([more about this](charuco-calibration.md#how-large-is-a-good-reprojection-error)). With the simulated data, it is about 0.12. For a complete check, use [`check_calibration.py`](exercise-three-cameras.md#part-6-is-it-a-good-calibration).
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

The 3D filter makes the fixed corners more precise, but the nose and the tail less, because they move quickly. This is the compromise described in [Choosing the settings of the 3D filter](filter-3d.md).

These results are better than in real life: the simulated cameras are perfect, and the large mistakes are rare and brief.
