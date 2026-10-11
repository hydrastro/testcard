"""Patterns for LCD panels and image pipelines."""

import random

from ..raster import Raster
from ..registry import pattern
from ._common import Svg

R, G, B = (255, 0, 0), (0, 255, 0), (0, 0, 255)
C, M, Y = (0, 255, 255), (255, 0, 255), (255, 255, 0)
W, K = (255, 255, 255), (0, 0, 0)

INVERSION = [
    ("pixel checker", [[G, M], [M, G]]),
    ("columns", [[G, M]]),
    ("2-row checker", [[G, M], [G, M], [M, G], [M, G]]),
    ("2-column checker", [[G, G, M, M], [M, M, G, G]]),
    ("red / cyan", [[R, C], [C, R]]),
    ("blue / yellow", [[B, Y], [Y, B]]),
    ("RGB stripes", [[R, G, B]]),
    ("white rows", [[W], [K]]),
]


@pattern("inversion", "panel", "LCD inversion patterns", label=False)
def inversion(w, h, p, label):
    """Eight patches of fine colour patterns. LCDs drive alternate pixels
    with opposite voltages ("inversion"); when a pattern happens to match
    the panel's inversion scheme, that patch flickers, shimmers or shows
    moving lines, while the others look like steady flat grey. Some
    flicker is common on cheap panels and harmless; strong flicker in
    the first patch means the panel is also likely to flicker on ordinary
    pictures. The RGB stripes also show the subpixel layout."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#7f7f7f")
    cols, rows = 4, 2
    cell_w, cell_h = w // cols, round(h * 0.86) // rows
    pw, ph = (cell_w * 8 // 10) // 2 * 2, (cell_h * 7 // 10) // 2 * 2
    if pw < 2 or ph < 2:
        return svg
    for k, (name, tile) in enumerate(INVERSION):
        row, col = divmod(k, cols)
        x = (col * cell_w + (cell_w - pw) // 2) // 2 * 2
        y = (round(h * 0.07) + row * cell_h) // 2 * 2
        svg.image(x, y, Raster.tiled(pw, ph, tile))
        svg.text(x + pw / 2, y + ph + cell_h * 0.08, name, min(h * 0.03, cell_w * 0.09),
                 "#000000", weight="normal")
    return svg


@pattern("noise", "panel", "Colour noise", label=False)
def noise(w, h, p, label):
    """Random colour pixels (always the same ones, so images compare). The
    worst case for video compression and scalers: blocks, smearing or a
    flat colour mean the image went through lossy compression or was
    scaled; at 1:1 it should look like fine, even static."""
    rng = random.Random(5544)
    data = rng.getrandbits(24 * w * h).to_bytes(3 * w * h, "little") if w * h else b""
    rows = [data[3 * w * y: 3 * w * (y + 1)] for y in range(h)]
    svg = Svg(w, h)
    svg.set_raster(Raster(w, h, rows))
    return svg


@pattern("subpixel", "panel", "Subpixels (RGB stripes)", label=False)
def subpixel(w, h, p, label):
    """Single-pixel lines of pure red, green and blue, and white and black,
    vertical in the top half and horizontal in the bottom half. Up close
    (or with a magnifier) each line lights one subpixel column or row.
    The left blocks repeat R G B, the right blocks B G R: text looks
    sharper with subpixel smoothing set to the order whose lines look
    cleaner. Also shows whether the picture is scaled: then the lines blur
    into each other."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#000000")
    order = [("#ff0000", "#00ff00", "#0000ff"), ("#0000ff", "#00ff00", "#ff0000")]
    half_w, half_h = w // 2, h // 2
    for side, colours in enumerate(order):
        x0 = side * half_w
        for x in range(x0, x0 + half_w):
            svg.rect(x, 0, 1, half_h, colours[(x - x0) % 3])
        for y in range(half_h, h):
            k = (y - half_h) % 3
            svg.rect(x0, y, half_w, 1, colours[k])
    # a white and a black stripe through the middle, one pixel each
    for y, colour in ((half_h - 2, "#ffffff"), (half_h - 1, "#000000")):
        if 0 <= y < h:
            svg.rect(0, y, w, 1, colour)
    return svg


@pattern("viewing-angle", "panel", "Viewing angle (grey squares)", label=False)
def viewing_angle(w, h, p, label):
    """Three bands of grey (dark, middle, light), each with squares a few
    code values lighter and darker than the band. Seen straight on, every
    square is barely visible. Move your head up, down and sideways: on
    TN panels the bands change brightness and the squares vanish or
    invert towards the screen's edges; IPS and OLED panels hardly change."""
    svg = Svg(w, h)
    bands = [40, 128, 210]
    edges_y = [round(k * h / 3) for k in range(4)]
    for k, base in enumerate(bands):
        y0, y1 = edges_y[k], edges_y[k + 1]
        svg.rect(0, y0, w, y1 - y0, f"#{base:02x}{base:02x}{base:02x}")
        s = (y1 - y0) * 0.5
        for i, delta in enumerate((-8, -4, 4, 8)):
            v = max(0, min(255, base + delta))
            x = w * (i + 0.5) / 4 - s / 2
            svg.rect(round(x), round(y0 + (y1 - y0 - s) / 2), round(s), round(s),
                     f"#{v:02x}{v:02x}{v:02x}")
    return svg
