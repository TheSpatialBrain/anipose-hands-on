# Exercise: calibrate your own three cameras

In the main session, the board was chosen and filmed for you. Here, you do everything yourself: **choose a board that suits your cameras, film it, calibrate, and decide whether the result is good enough.**

At the end, you will be able to answer these questions for any set-up:

- Which board do I need, and why?
- How should I film it?
- Can I trust this calibration?

**You need**

- three cameras fixed around a space where an animal or an object could move, all looking at the same place
- their recording software, able to film with the three cameras at the same time
- a printer, a ruler, and something flat and rigid to stick the board on
- this repository, [installed](../README.md#1-install)

If you haven't read it yet, start with [Calibrating cameras with a ChArUco board](charuco-calibration.md).

**No cameras?** Do parts 1 and 2 with the imaginary set-ups, then [use the simulated videos](#without-cameras) for parts 5 and 6.

## Part 1. Measure your field of view

The choice of the board depends on one number: **how many millimetres one pixel covers**, at the place where the animal will be.

1. Put a ruler in the middle of the scene, facing the first camera, and take a picture.
2. Open the picture in any image editor, and read the positions of two marks of the ruler, for example 0 and 200 mm. Calculate the distance between them in pixels.
3. Divide: `mm per pixel = distance in mm / distance in pixels`.
4. Multiply by the width and the height of the image to get the field of view.
5. Do the same at the **far side** of the scene, where each pixel covers more.
6. Repeat for the two other cameras.

| | Camera A | Camera B | Camera C |
|---|---|---|---|
| Image size (px) | | | |
| mm per pixel, in the middle | | | |
| Field of view, in the middle (mm) | | | |
| mm per pixel, at the far side | | | |

> **Question 1.** Why is the value different at the far side? Which of the six values will decide the smallest size of the squares?

<details>
<summary>Answer</summary>

The further an object is, the smaller it looks, so each pixel covers more millimetres. The **largest** of the six values decides: it is the place and the camera where the board looks smallest. If the board can be read there, it can be read everywhere.

</details>

## Part 2. Choose the board

Three rules, in this order.

### Rule 1: the squares must be large enough to be read

Inside each marker, the computer has to tell apart black and white cells. In a board with 4 × 4 markers, a cell is only an eighth of a square wide.

We tested this on simulated images of a 5 × 7 board, with the board detection of Anipose:

| Size of a square, facing the camera | Corners found, sharp image | Corners found, slightly blurred image |
|---:|---:|---:|
| 16 px | 0% | 0% |
| 20 px | 84% | 0% |
| 25 px | 100% | 37% |
| 30 px | 100% | 73% |
| **40 px** | **100%** | **100%** |
| 60 px | 100% | 100% |

*Board tilted by 20 degrees, 25 images per line. With a tilt of 45 degrees, the results are the same or a little lower.*

Real images are always a little blurred, because the board moves. So the rule is **at least 40 pixels per square**:

> smallest square (mm) = 40 × the largest mm per pixel

### Rule 2: the board must be easy to move in the scene

Aim for a board whose long side is **between a third and a half of the height of the image**.

- **If it is smaller,** it can work very well, but you need more time to visit the whole image.
- **If it is larger,** you can't tilt and move it freely, and it hides the scene from the other cameras.

This is a practical rule, not a strict one. The board must also fit in the scene, and in your hands.

### Rule 3: choose the number of squares

Divide the size of the board by the size of a square. Take two different numbers, such as 5 × 7 or 6 × 8, and at most 100 squares in total, since there are 50 different markers and one square in two has one. If you have a choice, prefer fewer, larger squares.

### Practise on imaginary set-ups

> **Question 2.** Find a board for each of these three set-ups. "Far side" gives the size of one pixel where the scene is furthest from the cameras.
>
> | | Image (px) | Field of view, in the middle | Far side |
> |---|---|---|---|
> | A. A mouse's head, held still | 1280 × 1024 | 100 × 80 mm | 0.09 mm/px |
> | B. A rat in a 40 cm arena | 1440 × 1080 | 600 × 450 mm | 0.55 mm/px |
> | C. A person in a room | 1920 × 1080 | 4 × 2.25 m | 2.5 mm/px |

<details>
<summary>Answer</summary>

There are several good answers. Here is one for each.

| | Smallest square (40 px) | Long side of the board (a third to a half of the height) | A good choice | Page |
|---|---:|---:|---|---|
| A | 3.6 mm | 27 to 40 mm | 5 × 7 squares of 5 mm (25 × 35 mm) | A5 |
| B | 22 mm | 150 to 225 mm | 5 × 7 squares of 25 mm (125 × 175 mm) | A4 |
| C | 100 mm | 750 to 1125 mm | 5 × 7 squares of 110 mm (550 × 770 mm) | A1, from a print shop |

- **A** needs a good printer: with squares of 5 mm, the cells of the markers are only 0.6 mm wide. Check the print with a magnifying glass.
- **B** is close to the set-up of this repository, and so is the board.
- **C** shows that an office printer isn't always enough. A board of A4 size would have squares of 25 mm, which is 10 pixels at the far side: it would never be detected.

</details>

> **Question 3.** Now choose the board for your own cameras. Write down the numbers of squares, the size of the squares, and the size of a square in pixels at the far side.

### Draw it and check it

```bash
uv run scripts/make_board.py --squares 5 7 --square 25
```

Replace the values with yours, and add `--page A3` for a larger sheet (`A5` to `A0`). [Make your own board](charuco-calibration.md#9-make-your-own-board) gives the details. Then:

1. Print at 100%, and check that the line at the bottom measures 100 mm.
2. **Measure the squares** with the ruler. Measure several at once, then divide.
3. Stick the sheet on the rigid support.
4. **Put the board at the far side of the scene, take a picture with each camera,** and check that it is recognised:

```bash
uv run scripts/make_board.py --squares 5 7 --square 25 --check photo.jpg
```

If all the corners are found in the three pictures, your board is right. If not, go back to rule 1. Check the light and the focus as well. It is much better to find out now than after filming.

## Part 3. Prepare the project

```bash
mkdir ~/calibration-exercise
cd ~/calibration-exercise
uv init --bare --python 3.13
uv add "anipose==1.1.24" "aniposelib==0.7.2" "opencv-contrib-python==4.13.0.92" "pandas<3" tables
```

Create `config.toml` in this folder, with **the size that you measured**, in metres:

```toml
nesting = 1
video_extension = "avi"                 # or "mp4", depending on your cameras

[calibration]
board_type = "charuco"
board_size = [5, 7]                     # squares across and down
board_square_side_length = 0.025        # m, measured with the ruler
board_marker_length = 0.01875           # m, 75% of the square with make_board.py
board_marker_bits = 4
board_marker_dict_number = 50
fisheye = false

[triangulation]
cam_regex = '-cam([A-Z])'               # finds A in board-camA.avi
```

## Part 4. Film the board

### First, a very short trial

Film for 10 seconds, and check:

- **The three videos have the same number of frames.** Otherwise the cameras aren't in step, and the calibration can't work.
- **The board is sharp** when it moves. If not, shorten the exposure time and add light.
- **The names are right:** `board-camA.avi`, `board-camB.avi` and `board-camC.avi`.

To count the frames, from the `calibration-exercise` folder and with your videos in `session1/calibration`:

```bash
uv run python -c "
import cv2, glob
for f in sorted(glob.glob('session1/calibration/*.avi')):
    print(f, int(cv2.VideoCapture(f).get(cv2.CAP_PROP_FRAME_COUNT)), 'frames')"
```

> [!IMPORTANT]
> **The three cameras must take their images at the same moment.** The best is an electrical signal sent to all of them. If your cameras can't receive one, turn a light on and off at the beginning, cut the videos so that they all start with it, and keep the board still for a second in each position. The result will be less precise.

### Then the real one, twice

Fix the zoom, the focus and the cameras. From now on, nothing must move except the board.

Film for one to two minutes:

1. Start in the middle, with the board visible by the three cameras.
2. **Tilt it** slowly in all directions.
3. Visit the whole volume: near and far, high and low, left and right.
4. Go to the **edges and corners of the image of each camera**. Part of the board can go out of the image.
5. Come back often to places where at least two cameras see it.

**Then film a second time in the same way,** without touching the cameras. You will use it to check the first one. Put the trial aside, and arrange the videos like this:

```
calibration-exercise/
├── config.toml
├── session1/
│   └── calibration/
│       ├── board-camA.avi
│       ├── board-camB.avi
│       └── board-camC.avi
└── session2/
    └── calibration/
        ├── board-camA.avi
        ├── board-camB.avi
        └── board-camC.avi
```

> **Question 4.** Is it a problem if your fingers hide some of the squares?

<details>
<summary>Answer</summary>

No, as long as most markers stay visible. Each corner is identified by the markers next to it, so the visible ones can still be used. See [Why it works when part of the board is hidden](charuco-calibration.md#6-why-it-works-when-part-of-the-board-is-hidden).

</details>

## Part 5. Calibrate

From the `calibration-exercise` folder:

```bash
uv run anipose calibrate
```

This calibrates the two sessions, one after the other. Finding the board in the videos takes most of the time. The results are `calibration.toml` and `detections.pickle`, in each `calibration` folder.

## Part 6. Is it a good calibration?

This script summarises what you need to know. Run it from the `anipose-hands-on` folder:

```bash
uv run scripts/check_calibration.py ~/calibration-exercise
```

For each session, it prints something like this (here with the [simulated videos](#without-cameras)):

```
Camera       views   image covered   reprojection error (px)
             of the  by the board    median     95%
             board
A              282          56%         0.09    0.42
B              264          60%         0.11    0.48
C              257          60%         0.11    0.46

Views of the board shared by two cameras
  A and B: 252
  A and C: 239
  B and C: 221

Measuring the board      config.toml  measured   typical error
  side of a square             0.02   0.019999      5.9e-05  (0.29%)
  diagonal of the corners   0.14422    0.14422        7e-05  (0.05%)

Distances between the cameras
  A to B: 0.5746
  A to C: 0.6071
  B to C: 0.6359

Lengths are in the unit of board_square_side_length.
```

| What to look at | Good sign | If not |
|---|---|---|
| **Views of the board** | Hundreds for each camera | The board is too small, too blurred, or not the one described in `config.toml` |
| **Image covered by the board** | Above 50%, and above all the part where the animal will be | Film again, and go to the edges |
| **Reprojection error, median** | Below 0.5 px | Cameras out of step, wrong `board_size`, or a board that isn't flat |
| **Views shared by two cameras** | Each camera shares many views with at least one other | Film where the cameras see the same place |
| **Measured size of the board** | Typical error below 1% | Same causes as for the reprojection error |
| **Distances between the cameras** | The same in the two sessions, within 1 to 2 mm for a scene of 50 cm | One of the two films is not good enough, or a camera has moved |

The limits are only indications. What matters is the precision you need: [How large is a good reprojection error?](charuco-calibration.md#how-large-is-a-good-reprojection-error) explains how to convert pixels into millimetres.

> **Question 5.** Convert the median reprojection error of each camera into millimetres, with the values of part 1. Is it small compared with the movements you would like to measure?

> **Question 6.** Measure the distance between two of your cameras with a ruler, from lens to lens, and compare with the result. Why can't you expect them to agree to the millimetre?

<details>
<summary>Answer</summary>

The calibration gives the position of the optical centre of each camera, a point inside the lens that you can't see or touch. A difference of one or two centimetres is normal. A difference of 10% or more on a distance of 50 cm is not: check the size of the squares in `config.toml`.

</details>

## Part 7. Make it fail on purpose

This is the best way to recognise the problems when they happen.

### A wrong size of the board

In `config.toml`, multiply `board_square_side_length` and `board_marker_length` by 1.2, as if you hadn't measured the printed board. Delete the two `calibration.toml` files, but keep the `detections.pickle` files, so that this takes less than a minute. Calibrate and check again.

> **Question 7.** Which numbers have changed? Would you have noticed the mistake without a ruler?

<details>
<summary>Answer</summary>

All the distances between the cameras are 20% longer, but **the reprojection error is the same**, and the board still seems to have the right size, since it is compared with the wrong value of `config.toml`.

The images can't reveal this mistake: a scene 20% larger, filmed from 20% further away, gives exactly the same images. Only a measurement in the real world can. This is why you must measure the printed board, and check a known distance.

</details>

Put the right values back afterwards.

### A board that stays in one place

Film a third session, `session3`, keeping the board in the middle: tilt it, but move it by less than 10 cm. Calibrate and check.

> **Question 8.** Is the reprojection error higher than in the first session? Does it mean that this calibration is as good?

<details>
<summary>Answer</summary>

The reprojection error is usually just as low, or even lower, because the middle of the image is the easiest part. But the calibration is less good where the board has never been.

We simulated this with three perfect cameras. With a board that stayed within 8 cm, the reprojection error was the same as with a board moved everywhere (0.13 px). But the 3D positions were 2 to 3 times less precise, and about 6 times less at the worst places. The only visible sign was the part of the image covered by the board: 25%, instead of 74%.

**A low reprojection error is necessary, but it isn't enough.** Always look at the coverage too.

</details>

### Cameras out of step

> **Question 9.** What would happen if camera B started two frames after the others?

<details>
<summary>Answer</summary>

Anipose would combine images taken at different moments, while the board was moving. We tried it with the simulated videos, by shifting camera B by two frames:

| | In step | Camera B two frames late |
|---|---:|---:|
| Reprojection error, median | 0.1 px | 5 to 9 px |
| Typical error on the side of a square | 0.3% | 7% |
| Distance between A and B | 57 cm | 85 cm |

Anipose doesn't stop, and doesn't print any warning. This time, the reprojection error does reveal the problem, **in all the cameras** and not only in the one that is late.

</details>

## To hand in

1. The table of part 1, and the calculation that led to your board
2. A picture of the board, with the size that you measured
3. The result of `check_calibration.py` for your two sessions
4. A short conclusion: **would you use this calibration for an experiment? What would you improve?**

## Without cameras

Create the videos of an imaginary set-up, from the `anipose-hands-on` folder:

```bash
uv run scripts/simulate_experiment.py ~/calibration-exercise
```

They show a board of 6 × 8 squares of 20 mm, with markers of 15 mm, filmed by three cameras. Do part 3, with these dimensions in `config.toml`, then go to part 5. There is only one session, so you can't compare two films. The `pose-2d` folder and `truth.csv` are for [another exercise](your-own-project.md).

## What next?

Your cameras are ready to film an animal. [Use Anipose for your own project](your-own-project.md) continues from here.
