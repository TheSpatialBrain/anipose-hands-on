"""Draw the ChArUco board described in config.toml, as a PDF to print at its real size.

Usage: uv run scripts/make_board.py [--squares 5 7] [--square 25] [--marker 18.75] [--page A4]
       uv run scripts/make_board.py --check photo.jpg    (is my printed board recognised?)
"""
import argparse
from pathlib import Path

import cv2
import numpy as np
import toml
from aniposelib.boards import CharucoBoard

ROOT = Path(__file__).resolve().parent.parent
PAGES = {"A5": (148, 210), "A4": (210, 297), "A3": (297, 420), "A2": (420, 594), "A1": (594, 841),
         "A0": (841, 1189), "Letter": (215.9, 279.4)}  # width and height, mm
MM = 72 / 25.4  # size of a millimetre in the units of a PDF


def rectangles(charuco):
    "Return the black and white rectangles to draw, in mm, as (x, y, width, height, white)."
    n_x, n_y = charuco.get_size()
    size = charuco.get_square_length()
    shapes = [(x * size, y * size, size, size, False)
              for y in range(n_y) for x in range(n_x) if (x + y) % 2 == 0]
    # Each marker is a grid of cells: 4 x 4 cells, for example, plus a black border
    n_cells = charuco.dictionary.markerSize + 2
    for number, corners in zip(charuco.board.getIds().ravel(), charuco.board.getObjPoints()):
        left, top = corners[:, 0].min(), corners[:, 1].min()
        cell = (corners[:, 0].max() - left) / n_cells
        shapes.append((left, top, cell * n_cells, cell * n_cells, False))
        pattern = cv2.aruco.generateImageMarker(charuco.dictionary, int(number), n_cells)
        for row, column in zip(*np.nonzero(pattern)):
            shapes.append((left + column * cell, top + row * cell, cell, cell, True))
    return shapes


def write_pdf(path, shapes, board_size, page, caption):
    "Write the rectangles in the middle of a page, with a 100 mm line to check the print."
    left = (page[0] - board_size[0]) / 2
    top = (page[1] - board_size[1]) / 2
    drawing = []
    for x, y, width, height, white in shapes:
        bottom = page[1] - (top + y + height)  # in a PDF, y goes up
        drawing.append(f"{int(white)} g {(left + x) * MM:.4f} {bottom * MM:.4f} "
                       f"{width * MM:.4f} {height * MM:.4f} re f")
    line = (page[0] - 100) / 2 * MM
    drawing.append(f"0 g {line:.4f} {7 * MM:.4f} {100 * MM:.4f} {0.4 * MM:.4f} re f")
    drawing.append(f"BT /F1 7 Tf {line:.4f} {9 * MM:.4f} Td ({caption}) Tj ET")
    stream = "\n".join(drawing).encode("ascii")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R /ViewerPreferences << /PrintScaling /None >> >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {page[0] * MM:.4f} {page[1] * MM:.4f}] "
         "/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>").encode("ascii"),
        b"<< /Length %d >>\nstream\n%s\nendstream" % (len(stream), stream),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    content, offsets = b"%PDF-1.4\n", []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(content))
        content += b"%d 0 obj\n%s\nendobj\n" % (number, body)
    start = len(content)
    content += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    content += b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    content += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (
        len(objects) + 1, start)
    path.write_bytes(content)


parser = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("--config", type=Path, default=ROOT / "config.toml",
                    help="configuration file to read (default: the one of this repository)")
parser.add_argument("--squares", type=int, nargs=2, metavar=("ACROSS", "DOWN"),
                    help="number of squares (default: board_size)")
parser.add_argument("--square", type=float, metavar="MM",
                    help="side of a square in mm (default: board_square_side_length)")
parser.add_argument("--marker", type=float, metavar="MM",
                    help="side of a marker in mm (default: board_marker_length, "
                         "or 75%% of --square)")
parser.add_argument("--page", choices=PAGES, default="A4")
parser.add_argument("--check", type=Path, metavar="PHOTO",
                    help="look for the board in a photo instead of drawing it")
args = parser.parse_args()

config = toml.load(args.config)["calibration"]
across, down = args.squares or config["board_size"]
square = args.square or config["board_square_side_length"] * 1000  # m to mm
marker = args.marker or (square * 0.75 if args.square else config["board_marker_length"] * 1000)
bits, n_markers = config["board_marker_bits"], config["board_marker_dict_number"]
if marker >= square:
    parser.error("the markers must be smaller than the squares")
if across * down // 2 > n_markers:
    parser.error(f"this board needs {across * down // 2} markers, but there are only {n_markers} "
                 "in the set: increase board_marker_dict_number in the configuration file")
charuco = CharucoBoard(across, down, square, marker, bits, n_markers)
n_corners = (across - 1) * (down - 1)

if args.check:
    image = cv2.imread(str(args.check))
    if image is None:
        parser.error(f"cannot read {args.check}")
    _, ids = charuco.detect_image(image)
    found = 0 if ids is None else len(ids)
    print(f"{found} of the {n_corners} corners found")
    if found < n_corners:
        print("If the board is sharp and fully visible, the settings don't match the printed board.")
else:
    page = PAGES[args.page]
    board_size = across * square, down * square
    # Leave a white border of 10 mm, and room for the caption at the bottom
    if board_size[0] > page[0] - 20 or board_size[1] > page[1] - 30:
        parser.error(f"a board of {board_size[0]:g} x {board_size[1]:g} mm does not fit on "
                     f"{args.page}: choose a larger --page or a smaller --square")
    folder = ROOT / "board"
    folder.mkdir(exist_ok=True)
    path = folder / f"charuco_{across}x{down}_{square:g}mm.pdf"
    caption = (f"{across} x {down} squares of {square:g} mm, markers of {marker:g} mm, "
               f"DICT_{bits}X{bits}_{n_markers}. This line must measure 100 mm once printed.")
    write_pdf(path, rectangles(charuco), board_size, page, caption)
    print(f"Saved {path}")
    print("Print it at 100% (no \"fit to page\"), measure the squares, then check that "
          "config.toml says:")
    print(f"board_size = [{across}, {down}]")
    print(f"board_square_side_length = {square / 1000:g}    # m")
    print(f"board_marker_length = {marker / 1000:g}    # m")
