# Calibrating cameras with a ChArUco board

This page explains what camera calibration is, why it is done with a strange-looking chessboard, and why it still works when part of the board is hidden. You don't need any background in computer vision.

The numbers and examples come from the session in this repository: five cameras filming one board. To run the calibration yourself, follow the [README](../README.md).

## Glossary

| Term | Meaning |
|---|---|
| **ArUco marker** | A black square with a pattern of cells that gives it a number |
| **Bundle adjustment** | Adjusting all the cameras and board positions together to reduce the reprojection error |
| **ChArUco board** | A chessboard with an ArUco marker in each white square |
| **Extrinsics** | The position and orientation of a camera |
| **Focal length** | How much a camera magnifies, in pixels |
| **Intrinsics** | The properties of the camera itself: focal length, distortion, optical centre |
| **Lens distortion** | The way a lens bends straight lines |
| **Occlusion** | When something hides part of what the camera should see |
| **Reprojection error** | The distance, in pixels, between where a point is found and where the calibration predicts it |
| **Triangulation** | Finding a 3D position from the directions given by several cameras |

## 1. Why calibrate?

A photo is flat. When a camera takes a picture of a rat's nose, it records *in which direction* the nose is, but not *how far away*. A small object nearby and a large one far away can look exactly the same.

With two cameras, the distance can be recovered. Each camera gives a direction, which you can imagine as a straight line leaving the camera. The nose is where the two lines cross. This is **triangulation**, and it is also how your two eyes help you judge distances.

To draw these lines, you need to know two things precisely:

- how each camera turns a direction into a position in its image
- where each camera is, and which way it points

**Calibration is how you measure both.** Every 3D position computed afterwards depends on it: if the calibration is wrong, the lines cross in the wrong place.

## 2. What calibration measures

### Intrinsics: what is inside the camera

The intrinsics describe the camera itself. They stay the same when you move it, as long as you don't touch the zoom, the focus or the image size.

- **The focal length** says how much the camera magnifies. It is given in pixels. Camera 02020172 has a focal length of about 1026 pixels, so a 25 mm square seen from 600 mm away is about 1026 × 25 / 600 ≈ 43 pixels wide.
- **The lens distortion** says how much the lens bends straight lines. This is easy to see with wide-angle lenses, where the edge of a table looks curved.
- **The optical centre** is the point of the image that the camera looks straight at.

In this session, Anipose estimates one focal length and one distortion value for each camera, and assumes that the optical centre is the middle of the image.

### Extrinsics: where the camera is

The extrinsics describe the place of each camera in the room: its **position** (3 numbers) and its **orientation** (3 numbers). They change as soon as a camera moves, even slightly.

There is no "true" origin in the room, so the calibration chooses its own. Two calibrations of the same cameras can therefore contain very different numbers and still agree perfectly. This is why `compare_calibration.py` aligns them before comparing.

## 3. The principle: film something you already know

How do you measure a camera from its own videos? You film an object whose shape you know exactly, then work backwards.

Suppose you know that two points are exactly 25 mm apart on a flat board. You can see where they appear in the image. Only some combinations of focal length, distortion and board position could have produced that picture. One picture isn't enough to decide: a board that looks large may be close, or the camera may have a long focal length. But if you tilt and move the board, each new view rules out more combinations, until only one explains all the pictures.

So calibration needs a long list of pairs:

> *this* known point on the board ↔ *this* position in the image

Each pair is a clue. **Everything that follows is about collecting many reliable pairs.** Keep this in mind, because it is also the reason why a hidden part doesn't matter much.

This method, with a flat pattern shown at different angles, was published by [Zhang (2000)](https://doi.org/10.1109/34.888718) and is still the usual way to calibrate a camera.

## 4. What is a ChArUco board?

The name is a contraction of **ch**essboard and **ArUco**. It combines two patterns, each making up for the weakness of the other.

![A chessboard plus ArUco markers makes a ChArUco board](images/board.png)

*Blue dots: the 24 inner corners, which are the points used for the calibration.*

### The chessboard is precise but anonymous

Where four squares meet, black and white change sharply in both directions. The position of such a corner can be measured very precisely, to a fraction of a pixel.

The trouble is that all the corners look the same. If you see one of them alone, you can't tell which one it is. The computer has to find the whole grid and count, so the usual method needs to see all the corners.

### ArUco markers have a name but are less precise

An [ArUco marker](https://doi.org/10.1016/j.patcog.2014.01.005) is a small black square with a pattern of white cells inside, a bit like a very simple QR code. Each pattern is a different number, so when the computer reads marker 7, it knows that it is marker 7, and also which way up it is.

But the corners of a marker can't be measured as precisely as those of a chessboard.

### Together: precise corners, each with a name

A ChArUco board has a marker in each white square. **The markers say which part of the board you are looking at, and the chessboard corners give the precise measurement.**

The board of this session has:

| | |
|---|---|
| Squares | 5 × 7, each 25 mm wide |
| Markers | 17, numbered 0 to 16, each 18.75 mm wide |
| Inner corners | 4 × 6 = 24, numbered 0 to 23 |
| Marker pattern | 4 × 4 cells, from a set of 50 (`DICT_4X4_50`) |

In that set, any two markers differ by at least 4 of their 16 cells, whichever way they are turned. So if one cell is misread, one marker can't be mistaken for another.

These values are in the `[calibration]` section of [`config.toml`](../config.toml). They must match the printed board exactly, otherwise the computer looks for the wrong board.

## 5. How the board is detected

Here is what happens in each frame of the video. The pictures below come from a simulated scene, processed by the same functions as in `anipose calibrate`.

![The four steps of the detection](images/detection_steps.png)

1. **Take the image,** in black and white. A hand hides part of the board.
2. **Find four-sided shapes.** The image is split into dark and light areas, and the outlines with four sides are kept (in purple). There are many false candidates: the plain black squares, and pieces of the board between the fingers.
3. **Read the markers.** Each candidate is straightened, as if seen from the front, divided into cells, and its pattern is looked up in the list of known markers. Shapes that match nothing are dropped. Here, 12 of the 17 markers are read.
4. **Locate the corners.** The computer knows the drawing of the board, so it knows where each chessboard corner is relative to the markers around it. This gives an approximate position, which it then refines by looking for the exact point where black and white cross. Here, 15 of the 24 corners are found.

The result for this frame is a list such as "corner 0 is at this position, corner 1 at that one…". These are the pairs that the calibration needs.

To see this on the real videos, run:

```bash
uv run scripts/show_detection.py
```

## 6. Why it works when part of the board is hidden

Here is the same hand in front of a plain chessboard and a ChArUco board.

![With a hidden part, the chessboard is lost but not the ChArUco board](images/hidden_board.png)

With the chessboard, most corners are still visible, yet the computer finds **none**. With the ChArUco board, it finds **15 of the 24**. There are three reasons for this.

### Reason 1: each corner has its own name

Imagine a street where the houses have no numbers. To find "the ninth house", you must see the street from its beginning and count. If a truck hides a few houses, you are lost. Now give each house a number: you can recognise house 9 even if you see nothing else.

The chessboard is the street without numbers. If its edge is hidden, the visible corners could be in several places on the board, and nothing tells which. On a ChArUco board, the markers are the house numbers. **What is hidden doesn't prevent you from recognising what is visible.**

### Reason 2: each corner only needs its neighbours

A corner isn't found from the whole board, only from what is just around it. Each inner corner touches two white squares, so it has two neighbouring markers. The rule is simple:

> A corner is used only if **both** of its neighbouring markers were read.

![Which corners are kept, and why](images/corner_rule.png)

You can check it on the drawing: each blue corner has two orange markers next to it, and each red one has at least one missing. The damage stays local. Hiding a marker removes the corners that touch it, and no others.

Three of the red corners, just next to the fingers, are in fact visible. They could have been measured, but one of their two markers couldn't be read. The method prefers to **lose a good point rather than risk a wrong one**. A missing point costs almost nothing, whereas a point with the wrong name would mislead the calculation.

### Reason 3: the calibration doesn't need a complete board

Remember that the calibration wants a list of pairs (known point ↔ position in the image). Nothing says that they must come from a complete board. Fifteen reliable pairs are fifteen good clues.

A little counting shows why this is enough. In each frame, the position and orientation of the board are unknown, which makes **6 unknown numbers**. Each corner gives **2 measurements**, its horizontal and vertical position in the image.

| Corners seen | Measurements | Unknowns for the board | Measurements to spare |
|---:|---:|---:|---:|
| 24 (whole board) | 48 | 6 | 42 |
| 15 (this example) | 30 | 6 | 24 |
| 9 | 18 | 6 | 12 |

The measurements to spare are what informs us about the camera, and they also average out small detection errors. A partial view brings fewer of them than a full one, but still more than it costs. No single view is enough, whole or partial: what matters is to have many, at different angles. Here, there are about a thousand or more per camera.

Views with very few corners are too fragile, so they are left out: Anipose needs at least 9 corners in a view for its first estimate of the focal length, and at least 8 to position the cameras.

### Partial views are even useful

In the real videos of this session, the board was found 5,733 times in total, all cameras included. **In 1,479 of these, about one in four, some of the corners were missing.** A plain chessboard would probably have lost most of them.

They matter for two more reasons:

- **The edges of the image.** Lens distortion is strongest there. To put corners close to the edge, part of the board often has to leave the image.
- **Several cameras at once.** When cameras surround the board, they rarely all see it completely. With numbered corners, one camera can see the left side and another the right side, and both still know how the board is placed.

### When it does fail

- Fewer than two neighbouring markers are readable, for example when the board is almost entirely hidden or seen nearly edge-on.
- The image is blurred, because the board moved too fast.
- A bright reflection wipes out the markers.
- The markers are too small in the image for their cells to be told apart.
- The settings don't match the printed board.

## 7. From detected corners to calibrated cameras

```mermaid
flowchart TD
    A[Videos of the board] --> B[Detect the corners in each frame]
    B --> C[First estimate of the intrinsics<br/>each camera separately]
    C --> D[Position of the board<br/>as seen by each camera]
    D --> E[First estimate of the extrinsics<br/>from frames shared by several cameras]
    E --> F[Bundle adjustment<br/>refine everything together]
    F --> G[calibration.toml]
```

**A first estimate of each camera.** From the many views of the board, Anipose estimates the focal length of each camera on its own.

**Linking the cameras.** If two cameras see the board in the same frame, the board acts as a bridge. If we know how the board is placed in front of camera A, and how the same board is placed in front of camera B, we can work out where A is relative to B. Not all the cameras need to see the board at once: if A is linked to B, and B to C, then A is linked to C. This only works if frame 1000 is the same moment in all the videos, which is what `check_sync.py` verifies.

**Refining everything together.** The first estimates are rough. The last step, called **bundle adjustment**, adjusts all the numbers at once (intrinsics, extrinsics and positions of the board) to reduce the **reprojection error**:

![The reprojection error](images/reprojection.png)

Take a corner of the board, use the current calibration to predict where it should appear in the image, and compare with where it was really found. The distance between the two, in pixels, is the reprojection error. The computer changes the numbers a little, checks whether the errors decrease over all the corners, and starts again until they stop decreasing. Corners with an unusually large error are left out, since they are probably detection mistakes.

**Where do the millimetres come from?** Only from the size of the squares that you give in `config.toml`. If the printed squares are in fact 2% larger than you say, every distance you measure later will be 2% too small, and nothing in the errors will warn you.

## 8. Is my calibration good?

- **Look at the reprojection error.** For this session, half of the corners are within about 0.2 pixels of their predicted position. Is it good? See [below](#how-large-is-a-good-reprojection-error).
- **Measure something you know.** This is a better test, because it is in real units. After calibration, the 25 mm squares of the board were measured at 24.999 mm (median), and its 146 mm diagonal was typically wrong by less than 0.3 mm.
- **Look at where the board has been.** A calibration is only reliable where it has seen the board.

![Where the corners were found in the image of each camera](images/coverage.png)

*All the corners found in the real videos. Each frame is the full image of one camera.*

Large parts of each image were never reached by the board. The lens distortion there is extrapolated, not measured. This isn't a problem if the animal never goes there, but it shows what to improve next time.

A low reprojection error isn't enough by itself: a calibration made from a few similar views can have a very low error and still be wrong elsewhere.

### How large is a good reprojection error?

The error is in **pixels**, so it doesn't mean anything until you know how large a pixel is on your animal. That depends on the field of view: the larger the scene, the more millimetres each pixel covers.

To convert, multiply by the distance and divide by the focal length:

> error in mm = error in pixels × distance to the camera (mm) / focal length (pixels)

For example, camera 02020172 has a focal length of 1026 pixels, and the rat is typically 660 mm away. One pixel is then 660 / 1026 ≈ 0.65 mm. The same camera would give very different results in other set-ups:

| Scene | Distance | Size of 1 pixel | An error of 0.2 pixels is |
|---|---:|---:|---:|
| A mouse in a small box | 200 mm | 0.19 mm | 0.04 mm |
| **This arena, 70 × 70 × 70 cm** | **660 mm** | **0.65 mm** | **0.13 mm** |
| A person in a room | 4 m | 3.9 mm | 0.8 mm |

So the same 0.2 pixels can be very precise or not, depending on what you film.

Here are the values for the five cameras of this session. The image width is measured at the distance of the rat: it is close to the size of the arena.

| Camera | Image width at the rat | Size of 1 pixel | Error of the corners, median | 95% are below |
|---|---:|---:|---:|---:|
| 02020172 | 93 cm | 0.65 mm | 0.25 px = 0.12 mm | 1.3 px = 0.40 mm |
| 02020176 | 74 cm | 0.51 mm | 0.21 px = 0.10 mm | 1.0 px = 0.38 mm |
| 45810316 | 69 cm | 0.48 mm | 0.12 px = 0.07 mm | 0.4 px = 0.24 mm |
| 49020380 | 89 cm | 0.62 mm | 0.26 px = 0.11 mm | 1.3 px = 0.44 mm |
| 49020382 | 66 cm | 0.46 mm | 0.19 px = 0.08 mm | 0.9 px = 0.30 mm |

*The errors in mm use the distance of the board in each frame. It was often closer to the cameras than the rat, so they are a little smaller than the two other columns suggest.*

**Are these values good? Yes, for three reasons.**

1. **In pixels,** they are low. A common rule of thumb is that an average error below 0.5 pixels is good, and that above 1 pixel something should be improved. This rule doesn't depend on the field of view, because it says how well the corners were found and how well the model of the camera describes them.
2. **In millimetres,** about 0.1 mm is tiny compared with a rat, whose snout and neck are about 40 mm apart.
3. **Compared with the rest of the pipeline,** it is negligible. This is the comparison that matters. The keypoints found by DeepLabCut on the rat are typically 5 pixels, or 2.7 mm, away from the 3D result. That is about 25 times more. A better calibration would not make the 3D poses noticeably better, whereas better 2D keypoints would.

To judge your own calibration, ask the same question: **converted to millimetres, is the error small compared with the movements you want to measure, and with the precision of your keypoints?**

If the error is too high, the usual causes are cameras out of step, a wrong board description in `config.toml`, a board that isn't flat, and blurred images.

> [!NOTE]
> The error also depends on how it is calculated. Here, each corner is triangulated from all the cameras that see it, then compared with where each of them found it. The value written by Anipose at the end of `calibration.toml` (`error`, about 0.16) first averages the cameras for each corner, then takes the median, so it is slightly different. Only compare values obtained in the same way.

To get all these numbers for your own calibration, use `check_calibration.py`: see [Is it a good calibration?](exercise-three-cameras.md#part-6-is-it-a-good-calibration)

## 9. Make your own board

### Choose its size

This is the short version. The [exercise with three cameras](exercise-three-cameras.md#part-2-choose-the-board) goes through it step by step, with examples.

- **The squares** must be large enough for the cells of the markers to be told apart in the image. With 4 × 4 cells, plan for squares at least 40 pixels wide where the board is furthest from the cameras. In our tests, 25 pixels were enough on perfectly sharp images, but not on slightly blurred ones. The width in pixels is `focal length × square size / distance` (both in the same unit). In this session, it is about 43 pixels at 600 mm.
- **The board** should fill a good part of the image, but stay easy to tilt and turn in the space where the animal will be.
- **The numbers of squares** in the two directions should be different, such as 5 × 7, so that the board has a clear orientation.

### Draw it

```bash
uv run scripts/make_board.py
```

This reads the `[calibration]` section of [`config.toml`](../config.toml) and draws the board of this session, at its real size, in `board/charuco_5x7_25mm.pdf`. For another board, for example 6 × 8 squares of 20 mm:

```bash
uv run scripts/make_board.py --squares 6 8 --square 20
```

| Option | What it does | Default |
|---|---|---|
| `--squares` | Number of squares across and down | as in `config.toml` |
| `--square` | Side of a square, in mm | as in `config.toml` |
| `--marker` | Side of a marker, in mm. It must be smaller than a square | as in `config.toml`, or 75% of `--square` |
| `--page` | `A5`, `A4`, `A3`, `A2`, `A1`, `A0` or `Letter` | `A4` |
| `--config` | Another configuration file to read, such as the one of your own project | the one of this repository |
| `--check` | Look for the board in a photo, instead of drawing it | |

The script then prints the three lines to copy in your `config.toml`.

`anipose draw-calibration` is meant to do the same, but it doesn't work with the versions used here: it stops with the message `'CharucoBoard' object has no attribute 'draw'`.

### Or use the calib.io generator

[calib.io has an online generator](https://calib.io/pages/camera-calibration-pattern-generator) of calibration boards, which also makes a PDF. Choose the ChArUco type, then copy the numbers of squares, the size of the squares, the size of the markers and the type of marker (the "dictionary") in `config.toml`.

**Check that Anipose recognises it before you film anything.** The arrangement of the markers can differ from one generator to another, and Anipose only knows the one of OpenCV. Take a photo of the printed board, or a screenshot of the PDF, and run:

```bash
uv run scripts/make_board.py --check photo.jpg
```

It should find all the corners (24 of 24 for the board of this session). If it finds none on a sharp photo, the settings don't match the board.

### Print it

1. Print at **100%**, without "fit to page". The PDF made by the script has a line at the bottom which must measure 100 mm.
2. **Measure several squares with a ruler,** or better, measure a whole row and divide. Write the real size in `config.toml`: it sets the scale of everything you measure later.
3. Stick the sheet on something rigid and flat, such as a sheet of glass or aluminium. You can also order a printed board from a specialised company.

## 10. Filming a good calibration video

**The board**
- See [Make your own board](#9-make-your-own-board) to draw and print it.
- Stick it on something flat and rigid. A sheet of paper that bends breaks the assumption that the board is flat.
- Avoid shiny paper, and keep a white border around the pattern.

**The movement**
- Move slowly, or pause often, to avoid blur.
- **Tilt the board** in all directions. If it always faces the camera, the focal length and the distance can't be told apart.
- Cover the whole space where the animal will be, near and far, and the **edges of each image**. It doesn't matter if part of the board goes out of the image.
- Show the board to several cameras at the same time, as often as you can.
- Don't worry about your fingers on the board, as long as most markers stay visible.

**The cameras**
- Fix the zoom and the focus before you start, and don't touch them afterwards.
- Use a short exposure time and good lighting.
- Check that the cameras are synchronised.
- If a camera moves, even slightly, calibrate again. It is good practice to film the board before each session, as was done for this dataset.

## To go further

- [From 2D keypoints to 3D poses](triangulation.md), the next steps
- [OpenCV tutorial on ChArUco boards](https://docs.opencv.org/4.x/df/d4a/tutorial_charuco_detection.html), with code
- [Anipose documentation](https://anipose.readthedocs.io/en/latest/), including the calibration settings
- Zhang (2000), *A flexible new technique for camera calibration*, [10.1109/34.888718](https://doi.org/10.1109/34.888718)
- Garrido-Jurado et al. (2014), *Automatic generation and detection of highly reliable fiducial markers under occlusion*, [10.1016/j.patcog.2014.01.005](https://doi.org/10.1016/j.patcog.2014.01.005)
- Karashchuk et al. (2021), *Anipose*, [10.1016/j.celrep.2021.109730](https://doi.org/10.1016/j.celrep.2021.109730)
