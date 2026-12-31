# From 2D keypoints to 3D poses

This page explains what Anipose does after the calibration: filtering the 2D keypoints, triangulating them, and cleaning up the result. You don't need any background in computer vision.

It follows [Calibrating cameras with a ChArUco board](charuco-calibration.md), which explains how the cameras were measured. The numbers and figures come from the recording used in this repository: one minute of rat RF011, filmed by five cameras. To run these steps yourself, follow the [README](../README.md).

## Glossary

| Term | Meaning |
|---|---|
| **2D keypoint** | The position of a body part in the image of one camera, in pixels |
| **3D pose** | The positions of all the body parts in space, at one moment |
| **Constraint** | A pair of keypoints whose distance should stay the same, such as the snout and the neck |
| **Interpolation** | Filling a gap with values estimated from those around it |
| **Median filter** | Replacing each value by the middle one of its neighbours, which ignores isolated jumps |
| **Optimisation** | Adjusting many numbers together, little by little, to find the best compromise |
| **Outlier** | A value far away from the others, usually a mistake |
| **RANSAC** | A method that finds which measurements agree, and ignores the others |
| **Reprojection error** | The distance, in pixels, between a 2D keypoint and where the 3D point would appear in that image |
| **Score** | How confident DeepLabCut is about a 2D keypoint, from 0 to 1 |
| **Triangulation** | Finding a 3D position from the directions given by several cameras |
| **Undistortion** | Correcting a position in the image for the distortion of the lens |

## 1. Overview

```mermaid
flowchart TD
    A[2D keypoints of each camera<br/>pose-2d] --> B[Filter the 2D keypoints<br/>anipose filter]
    B --> C[Correct the lens distortion]
    K[calibration.toml] --> C
    C --> D[Triangulate each keypoint<br/>in each frame, with RANSAC]
    D --> E[Optimise all the frames together]
    E --> F[3D poses<br/>pose-3d]
    F --> G[Filter the 3D poses<br/>anipose filter-3d]
```

`anipose triangulate` does the three steps in the middle.

The starting point is a list of 2D keypoints: for each camera, each frame and each body part, a position in the image and a score. DeepLabCut makes this list from each video separately, without knowing that the other cameras exist. It is often right to within a few pixels, but it also makes three kinds of mistakes:

- **small errors**, because "the neck" isn't a precise point on a furry animal
- **large errors**, for example when it takes the left paw for the right one
- **missing keypoints**, with a low score, when the body part is hidden

Everything below is about getting a good 3D pose in spite of these mistakes.

## 2. Filter the 2D keypoints

A paw can't jump across the image and come back in the next frame. If a keypoint does, it is a mistake.

For each keypoint of each camera, Anipose compares the position with the median of the 13 frames around it (`medfilt`). The position is thrown away if:

- it is more than 25 pixels away from this median (`offset_threshold`), or
- its score is below 0.25 (`score_threshold` in the `[filter]` section).

The gaps are then filled with a straight line between the frames before and after. The other positions are not changed: this filter removes jumps, it doesn't smooth.

It can't correct a mistake that lasts longer than the filter. If DeepLabCut takes the wrong paw during a whole second, the median is wrong too. The other cameras are needed for that.

## 3. From a pixel to a line

Triangulation works with straight lines: each camera says "the snout is somewhere along this line". Two things are needed to draw the line, and both come from the calibration.

1. **Correct the lens distortion.** The lens bends the light, so a pixel near the edge doesn't correspond to the direction it seems to. Anipose applies the correction to the coordinates of the keypoints. The images themselves are never changed.
2. **Place the line in space.** The focal length turns the pixel into a direction, and the position and orientation of the camera say where the line starts and which way it goes.

## 4. Find where the lines cross

In theory, the lines of all the cameras meet at the keypoint. In practice, they pass close to each other without touching, because of the small errors. So the computer looks for the point that is the best compromise between all the lines.

Two cameras are the minimum. With one, you know the direction but not the distance.

**The angle between the cameras matters.** Imagine two lines crossing at a right angle: moving one of them slightly barely moves the crossing point. If the lines are nearly parallel, the same small movement sends the crossing point far away. So two cameras next to each other give a poor estimate of the distance, while cameras placed all around the animal, or under it as in this session, complement each other.

### One bad camera spoils everything

The best compromise works well when all the errors are small. It fails when one camera is completely wrong, because it tries to please that camera too.

![One wrong camera moves the result](images/triangulation_outlier.png)

*A real frame (number 155), seen from the side. Squares: cameras. Lines: directions in which each camera sees the snout. For the camera under the floor, DeepLabCut found the snout in the wrong place.*

Four lines meet at the same point. The fifth goes somewhere else, and including it moves the result by 20 cm.

### RANSAC: find the cameras that agree

You can see the mistake on the figure at a glance. [RANSAC](https://en.wikipedia.org/wiki/Random_sample_consensus) is a way for the computer to see it too: try several groups of cameras, and keep the one that agrees best.

In Anipose, this is done for each keypoint in each frame:

1. Keypoints with a score below 0.6 are ignored (`score_threshold` in the `[triangulation]` section).
2. The computer triangulates with different groups of cameras: all of them, then smaller groups, down to two cameras.
3. For each group, it measures the reprojection error: it projects the 3D point back into the images, and compares with the 2D keypoints.
4. It keeps the group with the smallest error. As soon as one is below 0.5 pixel, it stops there.

Two lines almost always pass closer to each other than five, so small groups usually win. In this recording, **RANSAC keeps only two cameras for 96% of the points**. This is excellent for avoiding mistakes, but it wastes the information of the other three cameras, and the chosen pair changes from one frame to the next. The result is reliable but shaky. This is why there is another step.

## 5. Optimise all the frames together

So far, each keypoint in each frame was computed alone, as if the others didn't exist. But we know more than that about a rat:

- **It moves continuously.** Between two frames, or 33 ms, a paw can't travel far.
- **Its bones don't stretch.** The distance between the snout and the neck is about the same in all the frames.

The optimisation starts from the result of RANSAC, then moves all the points of all the frames a little, again and again, to reduce three things at once:

| What should be small | Setting | Value here |
|---|---|---|
| The distance to the 2D keypoints of **all** the cameras | `reproj_error_threshold` | 3 pixels |
| The jerkiness of the movement | `scale_smooth` | 2 |
| The changes in length of the bones listed in `constraints` | `scale_length` | 10 |

It is a negotiation: the smoothest movement would ignore the images, and the best fit to the images would be shaky. The settings say how much weight each side has.

**What about the wrong cameras,** since all of them are used again? Up to `reproj_error_threshold`, an error counts in full. Beyond it, it counts less and less. So a camera that is wrong by 700 pixels still pulls a little, but it can't win against the four others.

![Effect of the optimisation](images/optimisation.png)

*Five seconds of the recording. Orange: each frame alone. Blue: after the optimisation.*

After the optimisation, the trembling has mostly gone and the distance between the snout and the neck is constant. You don't have to measure the bones yourself: Anipose starts from their median length, and adjusts it with the rest.

> [!NOTE]
> **A constraint is a hypothesis.** With these settings, the distances listed in `constraints` hardly vary at all (less than 1 mm). This is reasonable between the ears. It is less so between the neck and the middle of the back, since a spine bends. Don't use these poses to measure how much the back stretches: you would only find the hypothesis again.

The paws have no such constraint here. They are only in `constraints_weak`, whose weight is 0 (`scale_length_weak`). They are therefore the keypoints that depend most on what the cameras see.

## 6. Read the result

The file in `pose-3d/` has one row per frame and, for each keypoint:

| Column | Meaning |
|---|---|
| `snout_x`, `snout_y`, `snout_z` | Position, in the unit used for the board in `config.toml` (metres here) |
| `snout_error` | Reprojection error, in pixels: average over the cameras |
| `snout_ncams` | Number of cameras with a good enough score |
| `snout_score` | Lowest score among these cameras |

- **A position is always given,** even when no camera saw the keypoint (`_ncams` is 0): it then comes from the frames before and after, and from the other keypoints. Leave these points out if you need real measurements. There are 21 of them here, out of 21,600.
- **`_ncams` is not the number of cameras kept by RANSAC,** since the optimisation uses them all.
- **A large `_error` means that the cameras disagree.** This happens when one of them is wrong, and the 3D point can still be right.

### How large should the error be?

Half of the points have an error above 6.7 pixels. This is much more than for the corners of the board (0.2 pixels). The calibration isn't the cause: the difference is that a corner of a chessboard is a precise point, whereas the middle of a rat's back isn't. Each camera sees a different side of it, and DeepLabCut points at the middle of what it sees.

In this arena, one pixel is about half a millimetre at the place of the rat, so an error of 5 pixels is 2 to 3 mm. [The calibration guide](charuco-calibration.md#how-large-is-a-good-reprojection-error) explains how to convert one into the other.

## 7. Filter the 3D poses

`anipose filter-3d` is the last step. It removes the points whose reprojection error is too large, fills the gaps with straight lines, then smooths the movement with a median filter. It is optional, and it can do harm if the settings are too strict. See [how its settings were tested](filter-3d.md).

## 8. Which way is up?

The 3D poses are correct, but they are placed in a frame of reference chosen by the computer. "Up" can be any direction. Distances and angles between body parts are not affected, but heights and directions in the room make no sense yet. [Putting the floor horizontal](gravity.md) explains why, and how to correct it.

## 9. What can go wrong

| What you see | Likely cause | What to do |
|---|---|---|
| All the keypoints have a large error, including the easy ones | Cameras out of step, a camera that moved after the calibration, or a bad calibration | Check the synchronisation, then the calibration |
| One keypoint is often wrong | DeepLabCut confuses it with something else | Label more images of these situations, and train again |
| Left and right swap from time to time | DeepLabCut confuses the two sides in one camera | Same thing; RANSAC helps if the other cameras are right |
| The movement is too smooth, and fast movements are cut | `scale_smooth` or the 3D filter is too strong | Reduce `scale_smooth` or `medfilt` |
| A keypoint seems to be pulled by its neighbour | A constraint between two points whose distance does change | Remove it from `constraints` |
| All the distances are wrong by the same factor | Wrong size of the squares in `config.toml` | Measure the printed board, correct the value, calibrate again |

The best check is always to draw the 3D points on the original videos (`show_skeleton.py`). If the skeleton stays on the animal in all the views, the whole chain works.

## 10. Why the results differ slightly from the original ones

In [step 5 of the README](../README.md#5-triangulate), you compare your 3D poses with the original ones: they are typically 0.2 mm apart. Which keypoints differ most, and why? Look at the two columns separately, because they don't have the same cause.

- **The median is the same for all the keypoints,** about 0.2 mm. This small shift mostly comes from your new calibration: with the original calibration file, the same calculation gives a median of 0.09 mm.
- **The largest differences (95% column) are for the paws and the tip of the tail:** 3.5 to 4.5 mm, against 1 to 2 mm for the head and the trunk. The new calibration isn't the cause, since they remain almost the same with the original file. They appear where the cameras disagree. With the original calibration file, among the points with the largest reprojection errors (the top 10%), 16% are more than 3 mm away from the original, against 1% of the points with the smallest errors (the lowest quarter).

When the cameras agree, there is only one possible position, and any version of the software finds it. When they don't, several positions are almost as good as each other, and a small difference in the calculation is enough to choose another one. The paws and the tip of the tail are more exposed to this: they are small, move fast, are often hidden from one or two cameras, and look like each other. The paws also have no bone of constant length to hold them (they are only in `constraints_weak`, whose weight is 0).

In practice, be more careful with the position of the paws than with that of the head, and look at the `_error` column before trusting a single point.

## To go further

- Karashchuk et al. (2021), *Anipose*, [10.1016/j.celrep.2021.109730](https://doi.org/10.1016/j.celrep.2021.109730): the method, tested on several animals
- [Anipose documentation](https://anipose.readthedocs.io/en/latest/), and its [list of settings](https://anipose.readthedocs.io/en/latest/params.html)
- Fischler and Bolles (1981), *Random sample consensus*, [10.1145/358669.358692](https://doi.org/10.1145/358669.358692): the original RANSAC
