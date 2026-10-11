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
