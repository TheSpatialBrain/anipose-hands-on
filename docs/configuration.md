# The configuration file: `config.toml`

This page explains what `config.toml` is for, how to write one, and the choices made for this session. You don't need it to run the session: the file is ready.

## What it is for

Anipose has no buttons and almost no options on the command line. Everything it needs to know is in one text file, `config.toml`, at the root of the project: where the videos are, what the calibration board looks like, how to recognise the cameras in the file names, and how to filter and triangulate. Each `anipose` command reads it in the folder where you run it.

**For this session, the file is ready: you have nothing to change.** The settings are those of the paper.

## How to build one

It is a [TOML](https://toml.io) file: lines such as `name = value`, grouped in sections with their name in square brackets. Create it with any text editor, and only write what differs from the default values. The usual order is:

1. **The project:** `nesting` and `video_extension`.
2. **The board:** the `[calibration]` section. Copy the dimensions of your printed board.
3. **The cameras:** `cam_regex` in `[triangulation]`, a pattern that finds the name of the camera in each file name. The part in brackets is the name. Here, `'-?cam_([0-9]{8})'` finds `02020172` in `cam_02020172.avi`.
4. **The keypoints:** `constraints` in `[triangulation]`, the pairs of keypoints whose distance should stay constant.
5. **The filters:** `[filter]` and `[filter3d]`, once you have seen a first result.

The [documentation of Anipose](https://anipose.readthedocs.io/en/latest/params.html) lists the settings. [Use Anipose for your own project](your-own-project.md#3-write-configtoml) shows a short file for a new project.

## What belongs to Anipose, and what is specific to this repository

**All the settings in this file belong to Anipose.** This repository doesn't add any. Only the values are specific to it. But the documentation of Anipose is incomplete: some of the settings can only be found in [its code](https://github.com/lambdaloop/anipose/blob/master/anipose/anipose.py), where `DEFAULT_CONFIG` gives their default values.

| Section | In the documentation | Only in the code | Specific to this repository |
|---|---|---|---|
| (top of the file) | `project`, `nesting`, `video_extension` | | `nesting = 0`: the repository is itself the recording session, instead of containing several |
| `[pipeline]` | | the whole section | The names of the folders (see below) |
| `[calibration]` | all | | The dimensions of the board |
| `[filter]` | all | | The values, from the paper |
| `[filter3d]` | | the whole section | The values: `medfilt` from the paper, `offset_threshold` [chosen here](filter-3d.md) |
| `[labeling]` | `scheme` | | The keypoints. `show_skeleton.py` also reads it, to draw the skeleton |
| `[triangulation]` | `triangulate`, `cam_regex`, `optim`, `constraints`, `scale_smooth`, `scale_length`, `score_threshold` | `ransac`, `constraints_weak`, `scale_length_weak`, `reproj_error_threshold`, `n_deriv_smooth` | The pattern of the camera names, the keypoints, and the values from the paper |

- **`[pipeline]`** gives the names of the folders in which Anipose looks for its files and writes its results. It is only needed to change them. By default, the videos of the animal are in `videos-raw`, the videos of the board in `calibration`, and the result of the calibration in `calibration` too. We changed two names: `videos` is shorter, and `calibration_out` keeps the results apart from your original videos. `calibration_videos = "calibration"` is the default value, written to make things clear.
- **`triangulate`** is in the documentation, but the current version of Anipose doesn't read it: `anipose triangulate` does the triangulation whatever its value. We kept it because it was in the file of the paper.

## `fisheye = true`, without a fisheye lens?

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
