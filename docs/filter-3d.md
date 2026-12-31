# Choosing the settings of the 3D filter

You don't need this page to run the session. It explains where the settings of [step 6](../README.md#6-filter-the-3d-keypoints) come from, and how to test such a choice when nobody knows the right answer.

## The problem

The first stage of the filter removes the points whose reprojection error is above a threshold. The original configuration file has a threshold of 0.05. But Anipose compares it with an error **in pixels**, and no point of this recording is that precise: half of them have an error above 6.7 pixels. With 0.05, every point is removed and nothing is left. The default value of Anipose is 15 pixels, but is it right for these data?

- **If the threshold is too low,** the filter removes good points, and replaces them with a straight line, which is a poor description of a moving paw.
- **If it is too high,** it removes nothing, and gross errors remain.

## The method: ask a camera that wasn't used

We don't know the true position of the keypoints, so we can't measure the error directly. The reprojection error doesn't help either: it says how well a point agrees with the cameras used to compute it, so it can't be an independent judge.

But we have five cameras, and four are enough to triangulate. So one of them can be the judge:

1. Triangulate the keypoints with **four cameras only**.
2. Filter the result with the threshold to test.
3. Compute where each 3D point should appear in the **fifth camera**.
4. Measure the distance to what DeepLabCut found in that camera, keeping only the points it was confident about (score of at least 0.9).

If the filter brings the points closer to the truth, they should also get closer to what the fifth camera saw. This was repeated five times, leaving out each camera in turn, which gives about 90,000 comparisons. This approach is called **cross-validation**.

## Result 1: the threshold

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

![Effect of the threshold and of the smoothing](images/filter_3d.png)

*Left: change in the error of the removed points, for each threshold. Right: effect of the length of the smoothing window, with a threshold of 25 pixels.*

## Result 2: the smoothing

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

## Limits of this test

- It was done on **one minute of one rat**. Other recordings may contain more gross errors, and the threshold could then be more useful.
- **DeepLabCut also makes mistakes** in the fifth camera, so the error can never reach zero. The test is good for comparing settings, not for saying how precise the 3D points are.
- With **four cameras instead of five**, the triangulation is slightly less precise than in the session.
- The **calibration** was done with all five cameras, so the fifth one isn't completely independent.
