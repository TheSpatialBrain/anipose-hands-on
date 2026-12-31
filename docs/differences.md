# Differences from the original pipeline

- **Dropped frames:** the original pipeline first repaired the 2D keypoints of frames dropped by a camera. None were dropped in the minute used here, so this step is left out (see [how it worked](synchronisation.md#how-fayat-et-al-2025-dealt-with-dropped-frames)).
- **3D median filter:** the threshold is 25 pixels instead of the 0.05 of the original configuration file, which removes every point with the current version of Anipose (see [how it was chosen](filter-3d.md)). The original 3D poses in `reference/` are not filtered, so `compare_pose.py` compares them with `pose-3d/`.
- **Alignment with the floor:** same method, but on one minute instead of whole recordings. The x and y axes can point in other directions than with the original code.
- **Versions:** the board detection and the optimisation have changed since the original analysis, which explains the small differences you see.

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
