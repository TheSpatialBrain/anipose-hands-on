# Putting the floor horizontal

The 3D poses made by Anipose are correct, but tilted: "up" can be any direction. This page explains why, and how [step 8 of the README](../README.md#8-put-the-floor-horizontal) corrects it.

## Why the 3D coordinates have an arbitrary orientation

Nothing in the videos tells Anipose where the floor is, or which way is up. The cameras only give positions **relative to each other**: you could turn the whole room, with the cameras and the rat in it, and all the images would stay the same.

So Anipose has to choose a frame of reference. It starts from the first camera, by order of name: the origin is close to this camera, the z axis points roughly where it looks, and the y axis roughly towards the bottom of its image. Three consequences:

- **The orientation depends on how this camera was placed.** Here, camera 02020172 looks at the rat almost horizontally, so the z axis of Anipose is about 105 degrees away from the vertical. In another experiment, it would be something else.
- **It changes a little with each calibration,** even if the cameras didn't move, because the calculation then adjusts all the cameras together. This is why the comparison scripts align the results first.
- **Distances and angles inside the body are correct anyway.** The shape of the skeleton doesn't depend on the frame of reference.

![The positions before and after the alignment](images/gravity.png)

*Side view of the whole minute. Left: coordinates of Anipose, where the floor is almost upright. Right: after this step. The peaks are the moments when the rat stands up.*

## How the script finds the vertical

The method is that of the paper (`pose_to_earth_frame`, in `pose_3d_postprocessing.py` of Romain Fayat's `imupose` repository). It uses the behaviour of the rat:

1. **Find the floor.** The rat explores the whole arena, so the positions of its snout are spread widely in two directions, along the floor, and much less in the third, the height. A calculation called principal component analysis (PCA) finds these three directions.
2. **Tell up from down.** The snout is near the floor most of the time, and sometimes high above it. So the side with the rare, distant positions is the top.
3. **Move the origin** to the lowest positions of the snout.

| Option | What it does | Default |
|---|---|---|
| (a path) | Use another CSV file made by Anipose | the poses of the session |
| `--filtered` | Use the filtered poses, and write in `pose-3d-filtered-aligned/` | off |
| `--keypoint` | Keypoint used to find the floor | `snout` |

## Limits

- **It finds the floor, not gravity.** They are the same only if the floor is level.
- **It needs an animal that explores.** If it stays in one corner, or climbs, the three directions can be wrong.
- **It is approximate on a short recording.** On this minute, the floor is still tilted by about 2.5 degrees after the alignment, or 2 cm from one side of the arena to the other: the grey points on the right of the figure go down slightly. Each time the rat stands up, its snout leaves the floor and pulls the result a little. The hind paws stay on the floor much more, so `--keypoint hindPawR` does better here. The paper used the snout, on longer recordings.
- **The x and y axes are arbitrary.** They follow the directions in which the rat moved most, so they change from one recording to the next.

For a new experiment, there is a better way: make sure that DeepLabCut also finds three fixed points of the floor, such as three corners of the arena. Anipose then turns the poses by itself, always in the same way. [Use Anipose for your own project](your-own-project.md#3-write-configtoml) shows how.
