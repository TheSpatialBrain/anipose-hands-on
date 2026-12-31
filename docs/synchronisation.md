# Synchronised videos and dropped frames

Anipose matches the cameras by frame number: it assumes that frame 1000 is the same moment in all the videos. If one camera loses a frame, all its later frames are paired with the wrong ones, and the 3D positions are wrong as soon as the animal moves.

This page explains how to find lost frames with the `.pickle` files, and how the paper dealt with them. To check the videos of this session, see [step 2 of the README](../README.md#2-check-the-videos).

## What the `.pickle` files are for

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

## How Fayat et al. 2025 dealt with dropped frames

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
