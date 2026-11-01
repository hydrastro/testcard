"""More cards from around the world: the RCA Indian-head card with its
portrait, the Zenith monoscope, the BBC electronic card, the Chinese
GB 2097 and UHDTV cards, the East German DFF cards, the EBU monochrome
card, the NTV7 pattern, the old Dutch chequerboard and a "please stand
by" card.

As in regional.py, round cards are laid out on their original's raster
and scaled into a box of its shape (the grid carrying on outside it);
the cards that are bands across the whole screen stretch to any width.
Gratings and wedges are computed from MHz or TV lines at the size drawn.
"""

import math
import random
from itertools import pairwise

from ..registry import pattern
from . import _portrait
from ._common import Svg, edges, level, mix
from .regional import _along, _bars, _Ref, _sector, _triangle, _wedge

_BARS = ["#ffffff", "#ffff00", "#00ffff", "#00ff00", "#ff00ff", "#ff0000", "#0000ff", "#000000"]


def _arc(svg, cx, cy, r, a0, a1, fill, width):
    """A circular arc of `width` from angle a0 to a1 (degrees, clockwise
    from 3 o'clock)."""
    _sector(svg, cx, cy, r - width / 2, r + width / 2, math.radians(a0), math.radians(a1), fill, 10)


def _grid_half(w, h, u, cx, cy, xs_half=True, ys_half=True):
    """Grid line positions every u across the picture, either through the
    centre or half a cell off it."""
    ox = 0.5 * u if xs_half else 0.0
    oy = 0.5 * u if ys_half else 0.0
    n = math.ceil(max(w, h) / u) + 2
    xs = [cx + ox + k * u for k in range(-n, n) if 0 < cx + ox + k * u < w]
    ys = [cy + oy + k * u for k in range(-n, n) if 0 < cy + oy + k * u < h]
    return xs, ys


def _grid_card(svg, w, h, u, bg, line, light, dark, lw, xs_half=True, ys_half=True):
    """Grey cells with lines, and a chequered strip from each edge of the
    picture to the first line: the frame of the PM5544-family cards."""
    svg.rect(0, 0, w, h, bg)
    xs, ys = _grid_half(w, h, u, w / 2, h / 2, xs_half, ys_half)
    if not xs or not ys:
        return xs, ys
    cols, rows = [0] + xs + [w], [0] + ys + [h]
    for i in range(len(cols) - 1):
        for j in range(len(rows) - 1):
            if i in (0, len(cols) - 2) or j in (0, len(rows) - 2):
                svg.rect(cols[i], rows[j], cols[i + 1] - cols[i], rows[j + 1] - rows[j],
                         dark if (i + j) % 2 == 0 else light)
    for x in xs:
        svg.rect(x - lw / 2, ys[0], lw, ys[-1] - ys[0], line)
    for y in ys:
        svg.rect(xs[0], y - lw / 2, xs[-1] - xs[0], lw, line)
    return xs, ys


def _chirp(svg, x0, y0, x1, y1, far, near, fill):
    """Vertical bars whose period goes from `far` at x0 to `near` at x1."""
    x = x0
    while x < x1:
        t = (x - x0) / max(1e-9, x1 - x0)
        period = max(2.0, far + (near - far) * t)
        svg.rect(x, y0, min(period / 2, x1 - x), y1 - y0, fill)
        x += period


# -- RCA Indian head --------------------------------------------------------------

@pattern("rca-indian-head", "broadcast", "RCA Indian-head test pattern (with the portrait)", palette=True)
def rca_indian_head(w, h, p, label):
    """The RCA test pattern of 1939, "Indian head" and all: the most
    famous card of early American television, drawn here to the original
    layout with its portrait (a 1938 drawing, public domain, as vector
    shapes). Around it: a big circle with crosses and diagonals, dashed
    bars marked 325/575 and 50/300, the wheel with four line wedges, two
    shaded grey sectors and a bullseye marked 30, four corner circles,
    and the stepped bars at the bottom.

    The wedges converge as they near the centre: where their lines merge
    is the resolution (the numbers are hundreds of TV lines on the
    original 525-line picture); the shaded sectors and the bars show the
    grey scale and streaking; the circles the aspect ratio and the
    linearity; the corner circles the focus at the edges. The portrait
    shows, as it always did, whether a picture simply looks right. The
    label goes at the bottom left."""
    svg = Svg(w, h)
    R = _Ref(w, h, 1024, 768)
    light, dark = p["light"], p["dark"]
    X, Y, D = R.x, R.y, R.d
    cx, cy = X(511.5), Y(383.5)
    svg.rect(0, 0, w, h, light)

    def box(x0, y0, x1, y1, fill=dark):
        R.rect(svg, x0, y0, x1, y1, fill)

    def bar(x0, y0, x1, y1, width):
        svg.line(X(x0), Y(y0), X(x1), Y(y1), dark, max(1.0, D(width)))

    def taper(r0, r1, w0, w1, angle):
        """A bar along a radius of the wheel, w0 wide at r0, w1 at r1."""
        ux, uy = math.cos(angle), math.sin(angle)
        nx, ny = -uy, ux
        pts = [(cx + D(r0) * ux + nx * D(w0) / 2, cy + D(r0) * uy + ny * D(w0) / 2),
               (cx + D(r1) * ux + nx * D(w1) / 2, cy + D(r1) * uy + ny * D(w1) / 2),
               (cx + D(r1) * ux - nx * D(w1) / 2, cy + D(r1) * uy - ny * D(w1) / 2),
               (cx + D(r0) * ux - nx * D(w0) / 2, cy + D(r0) * uy - ny * D(w0) / 2)]
        svg.polygon(pts, dark)

    # the frame outside the big circle, carried on over wider screens
    lw = max(1.0, D(3.5))
    for y in (255.5, 383, 509.5):
        svg.rect(0, Y(y) - lw / 2, w, lw, dark)
    for x in (257, 383, 640, 766):
        svg.rect(X(x) - lw / 2, 0, lw, h, dark)
    x = 130.0
    while X(x) > -lw:
        svg.rect(X(x) - lw / 2, Y(255.5), lw, D(254), dark)
        svg.rect(X(1024 - x) - lw / 2, Y(255.5), lw, D(254), dark)
        x -= 127
    svg.frame(R.x0, R.y0, R.bw, R.bh, dark, max(1.0, D(2.5)))

    # corner circles
    def corner(qx, qy, inward, top):
        x, y = X(qx), Y(qy)
        svg.circle(x, y, D(105.5), fill=light, stroke=dark, width=max(1.0, D(3)))
        for k in range(4):
            a = k * math.pi / 2
            ux, uy = math.cos(a), math.sin(a)
            for r0, r1, wd in [(30.6, 53.4, 2.7), (54.4, 78.6, 3.3), (79.5, 100, 4.7)]:
                pts = [(x + D(r0) * ux - uy * D(wd) / 2, y + D(r0) * uy + ux * D(wd) / 2),
                       (x + D(r1) * ux - uy * D(wd) / 2, y + D(r1) * uy + ux * D(wd) / 2),
                       (x + D(r1) * ux + uy * D(wd) / 2, y + D(r1) * uy - ux * D(wd) / 2),
                       (x + D(r0) * ux + uy * D(wd) / 2, y + D(r0) * uy - ux * D(wd) / 2)]
                svg.polygon(pts, dark)
            for s in (-1, 1):
                for j in (1, 2):
                    a0, a1 = j * 2.4 * s, j * 7.5 * s
                    svg.line(x + D(31) * ux - uy * D(a0), y + D(31) * uy + ux * D(a0),
                             x + D(99) * ux - uy * D(a1), y + D(99) * uy + ux * D(a1), dark,
                             max(1.0, D(1.6)))
        for r in (29, 23.5, 18):
            svg.circle(x, y, D(r), stroke=dark, width=max(1.0, D(1.5)))
        svg.circle(x, y, D(13), fill=light, stroke=dark, width=max(1.0, D(1.5)))
        svg.text(x, y, "30", D(11), dark, weight="normal")
        # numbers in the quadrants facing the centre line, arcs facing the edge
        up, down = (-45, 45) if inward > 0 else (-135, 135)
        far_up, far_down = (-135, 135) if inward > 0 else (-45, 45)
        nums = [("20", 75, up), ("25", 52, up), ("30", 52, down), ("35", 75, down)]
        if not top:
            nums = [("35", 75, up), ("30", 52, up), ("25", 52, down), ("20", 75, down)]
        for n, r, a in nums:
            t = math.radians(a)
            svg.text(x + D(r) * math.cos(t), y + D(r) * math.sin(t), f"-{n}-", D(13), dark, weight="normal")
        for a in (far_up, far_down):
            for r in (52, 75):
                _arc(svg, x, y, D(r), a - 16, a + 16, dark, max(1.0, D(2.5)))

    corner(109, 107, 1, True)
    corner(915, 107, -1, True)
    corner(109, 661, 1, False)
    corner(915, 661, -1, False)

    # the big circle and what is inside it
    svg.circle(cx, cy, D(373), fill=light, stroke=dark, width=D(14))
    for a, b, c, d in [(272, 125, 404, 129), (381, 48, 385, 230), (612, 125, 752, 129), (638, 48, 642, 230),
                       (255, 143, 259, 234), (764, 143, 768, 234),
                       (176, 254, 236, 257), (277, 254, 358, 257), (666, 254, 751, 257), (781, 254, 847, 257),
                       (176, 509, 236, 512), (277, 509, 358, 512), (667, 509, 746, 512), (786, 509, 848, 512),
                       (153, 381, 242, 385), (272, 381, 312, 385), (711, 381, 752, 385), (783, 381, 871, 385),
                       (381, 538, 385, 574), (638, 538, 642, 574),
                       (255, 530, 259, 574), (255, 597, 259, 624), (764, 530, 768, 574), (764, 597, 768, 624),
                       (271.8, 637, 394.8, 641), (381.9, 628, 385.9, 719),
                       (629, 637, 752, 641), (637.9, 628, 641.9, 719)]:
        box(a, b, c, d)
    bar(258, 130, 371, 242, 7)
    bar(652.6, 242.9, 765.2, 130.3, 7)
    bar(322, 573, 371, 524.5, 8)
    bar(702, 573, 653, 524.5, 8)
    bar(257.8, 637.8, 270.7, 624.8, 6)
    bar(752.2, 624.8, 765.1, 637.8, 6)
    y = 270.0                                       # the dashed line on the left
    while y < 498:
        box(255, y, 259, min(y + 18, 498))
        y += 28
    y, size = 268.0, 18.0                           # and the shrinking dashes on the right
    while y < 500 and size > 1.5:
        box(766 - size / 2, y, 766 + size / 2, y + size)
        y += size + 9
        size *= 0.8
    for x, y, n in [(256.5, 255.5, "325"), (256.5, 510.5, "575"), (766, 255.5, "50"), (766, 510.5, "300")]:
        R.text(svg, x, y, n, D(17), dark, weight="normal")
    for x, y, bw in [(255, 578.9, 512.9), (328.5, 594.3, 366), (381, 609.5, 260.9), (420.4, 625.6, 182.2),
                     (448, 640.6, 127), (465.2, 655.6, 92.5), (480.5, 670.6, 62), (489.6, 686.6, 43.7),
                     (497.3, 701.4, 28.4), (500.9, 717.6, 21.1), (503.2, 732.6, 16.5)]:
        box(x, y, x + bw, y + 10)

    # the wheel
    svg.circle(cx, cy, D(187.25), fill=light, stroke=dark, width=D(9.5))
    for base in (-148.4, 31.6):                      # two shaded sectors
        for r1, g in [(183, 0xbb), (151, 0x88), (116, 0x44), (80, 0)]:
            _sector(svg, cx, cy, D(49), D(r1), math.radians(base), math.radians(base + 26.8),
                    mix(dark, light, g / 255), 8)
    for a in (-90, 0, 90, 180):                      # four wedges of converging lines
        t = math.radians(a)
        ux, uy = math.cos(t), math.sin(t)
        for s in (-1, 1):
            for j in range(1, 6):
                o0, o1 = s * j * 2.1, s * j * 6.3
                svg.line(cx + D(52) * ux - uy * D(o0), cy + D(52) * uy + ux * D(o0),
                         cx + D(181) * ux - uy * D(o1), cy + D(181) * uy + ux * D(o1), dark,
                         max(1.0, D(1.6)))
        for r0, r1 in [(51.5, 81.5), (83, 114), (116, 148.5), (150, 181.5)]:
            if a in (180, 90):                       # left and bottom bars thicken outwards
                taper(r0, r1, 2.9 + (r0 - 51.5) / 130 * 4, 2.9 + (r1 - 51.5) / 130 * 4, t)
            else:
                taper(r0, r1, 3, 3, t)
    for n, r, a in [("35", 146, -46), ("45", 80, -47), ("30", 86, 135), ("20", 154, 134)]:
        t = math.radians(a)
        R.text(svg, 511.5 + r * math.cos(t), 383.5 + r * math.sin(t), f"-{n}-", D(18), dark, weight="normal")
        for da in (-1, 1):
            _arc(svg, cx, cy, D(r + 22), a + da * 6 - 7, a + da * 6 + 7, dark, max(1.0, D(2.5)))
    svg.circle(cx, cy, D(50), fill=light)
    for r in (49, 44, 38.5, 33, 28, 23):
        svg.circle(cx, cy, D(r), stroke=dark, width=max(1.0, D(1.5)))
    svg.circle(cx, cy, D(13), stroke=dark, width=max(1.0, D(1.5)))
    svg.text(cx, cy, "30", D(15), dark, weight="normal")

    # the portrait, its greys mapped onto the palette
    scale = D(1) / 10
    if scale > 0:
        greys = {}
        parts = [f'<g transform="translate({X(417):.3f} {Y(21):.3f}) scale({scale:.6g})" '
                 f'shape-rendering="geometricPrecision">']
        for g, d in _portrait.shapes():
            if g not in greys:
                greys[g] = mix(dark, light, g / 255)
            parts.append(f'<path fill="{greys[g]}" d="{d}"/>')
        svg.add("".join(parts) + "</g>")

    if label:
        R.text(svg, 300, 748, label, D(16), dark)
    R.text(svg, 724, 748, f"{w}x{h}", D(13), dark, weight="normal")
    return svg


# -- Zenith -------------------------------------------------------------------------

@pattern("zenith", "broadcast", "Zenith-style monoscope", palette=True)
def zenith(w, h, p, label):
    """After the 1940s Zenith test pattern of Chicago's experimental
    station: two big circles, four fans of fine lines meeting at a grey
    centre disc with a channel number, and arcs crossed by a diagonal in
    two quadrants, on a screen with rounded corners. The call letters and
    the maker's logo are left out: the label takes the place of the first,
    the picture size of the second.

    The fans show the resolution (where the lines merge into grey); the
    circles and arcs the linearity and the aspect ratio; the rounded
    corners how much of the picture the screen cuts off."""
    svg = Svg(w, h)
    R = _Ref(w, h, 1000, 750)
    light, dark, D = p["light"], p["dark"], R.d
    cx, cy = w / 2, h / 2
    ground = mix(light, dark, 0.16)
    ink = mix(light, dark, 0.78)
    svg.rect(0, 0, w, h, light)
    rx = 0.08 * min(w, h)
    svg.rect(0, 0, w, h, ground, extra=f'rx="{rx:.2f}" shape-rendering="geometricPrecision"')
    svg.circle(cx, cy, D(495), stroke=ink, width=max(1.0, D(6)))
    svg.circle(cx, cy, D(371), stroke=ink, width=max(1.0, D(5)))
    for k in range(4):                              # four fans of converging lines
        a = k * math.pi / 2
        ux, uy = math.cos(a), math.sin(a)
        for j in range(-9, 10):
            o0, o1 = j * 35 / 9, j * 57 / 9
            svg.line(cx + D(112) * ux - uy * D(o0), cy + D(112) * uy + ux * D(o0),
                     cx + D(371) * ux - uy * D(o1), cy + D(371) * uy + ux * D(o1), ink, max(1.0, D(2)))
    for base in (-90, 90):                          # arcs and a diagonal in two quadrants
        for r in (160, 205, 250, 295):
            _arc(svg, cx, cy, D(r), base + 10, base + 80, ink, max(1.0, D(2.5)))
        t = math.radians(base + 45)
        svg.line(cx + D(130) * math.cos(t), cy + D(130) * math.sin(t),
                 cx + D(345) * math.cos(t), cy + D(345) * math.sin(t), ink, max(1.0, D(2.5)))
    svg.circle(cx, cy, D(112), fill=mix(light, dark, 0.42))
    svg.circle(cx, cy, D(82), fill=mix(light, dark, 0.7))
    svg.text(cx, cy, "2", D(100), light, weight="normal")
    if label:
        R.text(svg, 318, 200, label, D(46), ink)
    R.text(svg, 655, 585, f"{w}x{h}", D(30), ink)
    return svg


# -- BBC electronic card -----------------------------------------------------------------

@pattern("bbc-electronic", "bars", "BBC electronic card-style steps and bars")
def bbc_electronic(w, h, p, label):
    """After the BBC's electronic test card: a white grid on black, a
    seven-step grey scale from black to white, 100% colour bars and a row
    of reverse blocks under them.

    The grey steps show the black level, white level and gamma (each step
    distinct, none clipped or crushed); the bars the colour decoding; the
    reverse blocks under the blue, magenta and cyan bars, seen through a
    blue-only display mode, line up the colour and hue as with SMPTE bars.
    The label goes in the black band at the bottom."""
    svg = Svg(w, h)
    u = h / 12
    cx, cy = w / 2, h / 2
    svg.rect(0, 0, w, h, "#000000")
    xs, ys = _grid_half(w, h, u, cx, cy)
    lw = max(1.0, u / 40)
    for x in xs:
        svg.rect(x - lw / 2, 0, lw, h, "#ffffff")
    for y in ys:
        svg.rect(0, y - lw / 2, w, lw, "#ffffff")
    xe = edges(7, w)
    for k in range(7):
        svg.rect(xe[k], 2 * u, xe[k + 1] - xe[k], 3 * u, level(round(255 * k / 6)))
    xe = edges(8, w)
    for k, col in enumerate(_BARS):
        svg.rect(xe[k], 7 * u, xe[k + 1] - xe[k], 2 * u, col)
    reverse = ["#0000ff", "#000000", "#ff00ff", "#000000", "#00ffff", "#000000", "#c0c0c0", "#000000"]
    for k, col in enumerate(reverse):
        svg.rect(xe[k], 9 * u, xe[k + 1] - xe[k], u, col)
    svg.rect(0, 10.15 * u, w, 0.7 * u, "#000000")
    svg.text(w / 2, 10.5 * u, label or f"{w}x{h}", 0.42 * u, "#ffffff")
    return svg


# -- CCTV GB 2097 ---------------------------------------------------------------------------

@pattern("gb2097", "broadcast", "GB 2097-style round card (CCTV)")
def gb2097(w, h, p, label):
    """After the round card of Chinese television to the GB 2097
    standard, long shown by CCTV: a grey grid with a chequered edge,
    coloured corner squares and side bars, and in a white disc an orange
    band, a grating that gets finer to the right, grey steps, a black
    band with ticks, 75% colour bars and black/white transitions.

    The corner squares and the side bars show the colour at the edges and
    the overscan; the grating the sharpness (about 150 to 450 TV lines);
    the grey steps the levels; the colour bars the decoding; the
    transitions at the bottom streaking and ringing. The label goes at
    the top of the disc."""
    svg = Svg(w, h)
    R = _Ref(w, h, 1000, 750)
    X, Y, D = R.x, R.y, R.d
    u = D(56.25)
    lw = max(1.0, D(2.5))
    _grid_card(svg, w, h, u, "#808080", "#ffffff", "#ffffff", "#000000", lw)
    gx = lambda k: 21.875 + 56.25 * k             # grid lines in the reference
    gy = lambda k: 9.375 + 56.25 * k

    def cells(c0, r0, c1, r1, col):
        R.rect(svg, gx(c0) - 1.25, gy(r0) - 1.25, gx(c1) + 1.25, gy(r1) + 1.25, col)

    cells(1, 1, 3, 3, "#00a8ff")
    cells(14, 1, 16, 3, "#00dd00")
    cells(1, 10, 3, 12, "#ff30ff")
    cells(14, 10, 16, 12, "#800080")
    cells(1, 4, 2, 9, "#ffff00")
    cells(15, 4, 16, 9, "#0000c0")
    cx, cy, r = X(500), Y(375), D(336)
    svg.circle(cx, cy, r, fill="#ffffff")
    svg.clip_begin(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}"/>')
    L, Rr = cx - r - 1, cx + r + 1

    def band(y0, y1, col, a=None, b=None):
        a = L if a is None else X(a)
        b = Rr if b is None else X(b)
        svg.rect(a, Y(y0), b - a, D(y1 - y0), col)

    band(121.9, 178.1, "#ff5a00")
    band(121.9, 178.1, "#ffffff", 471.9, 528.1)
    band(178.1, 262.5, "#000000")
    _chirp(svg, X(222), Y(178.1), X(780), Y(262.5), 2 * R.bh / 150, 2 * R.bh / 450, "#ffffff")
    band(262.5, 346.9, "#000000")
    for k, v in enumerate((0.2, 0.4, 0.6, 0.8)):
        band(262.5, 346.9, level(round(255 * v)), 275 + 112.5 * k, 387.5 + 112.5 * k)
    band(262.5, 346.9, "#ffffff", 725)
    band(346.9, 403.1, "#000000")
    for k in range(18):
        svg.rect(X(gx(k)) - lw / 2, Y(346.9), lw, D(56.2), "#ffffff")
    svg.rect(L, cy - lw / 2, Rr - L, lw, "#ffffff")
    band(403.1, 571.9, "#ffffff", None, 247)
    for k, col in enumerate(["#e6e600", "#00e6e6", "#00e600", "#e600e6", "#e60000", "#0000e6"]):
        band(403.1, 571.9, col, 247 + 84.4 * k, 247 + 84.4 * (k + 1) + 0.5)
    band(403.1, 571.9, "#000000", 753.4)
    band(571.9, 628.1, "#000000")
    band(571.9, 628.1, "#ffffff", 331.2, 668.8)
    band(628.1, 750, "#ffffff")
    band(628.1, 684.4, "#000000", 359.4, 640.6)
    svg.clip_end()
    if label:
        R.text(svg, 500, 92, label, D(28), "#000000")
    R.text(svg, 500, 656, f"{w}x{h}", D(20), "#ffffff")
    return svg


# -- Chinese UHDTV ---------------------------------------------------------------------------

@pattern("china-uhdtv", "broadcast", "Chinese UHDTV-style card (16:9, 4K)")
def china_uhdtv(w, h, p, label):
    """After the Chinese 4K UHDTV test card: a 16:9 grid on grey with a
    large circle and a framed centre, line gratings from 62.5 to 2160 TV
    lines, horizontal and vertical wedges from 360 to 2160 lines,
    magenta/green chroma bursts from 9.28 to 148.5 MHz, pairs of nearly
    equal colours, 100% colour bars over a grey staircase, colour and grey
    ramps in the corners and a timing bar.

    The TV-line numbers are lines per picture height, so on a true 4K
    panel the 2160-line gratings are one pixel on, one off: if they turn
    grey or show moire the picture is being scaled. The burst frequencies
    are for 3840 pixels at 594 MHz, scaled to this width; the colour
    pairs show whether a display keeps close colours apart. The label
    goes where "UHDTV" is."""
    svg = Svg(w, h)
    R = _Ref(w, h, 1000, 562.5)
    X, Y, D = R.x, R.y, R.d
    white, black, ground = "#ffffff", "#000000", "#707070"
    lw = max(1.0, D(1.1))
    svg.rect(0, 0, w, h, ground)
    u = D(62.5)
    k = math.floor(-R.x0 / u)
    while R.x0 + k * u <= w + lw:
        svg.rect(R.x0 + k * u - lw / 2, 0, lw, h, white)
        k += 1
    k = math.floor(-R.y0 / u)
    while R.y0 + k * u <= h + lw:
        svg.rect(0, R.y0 + k * u - lw / 2, w, lw, white)
        k += 1
    svg.circle(X(500), Y(281.25), D(281), stroke=white, width=lw)
    svg.frame(X(255), Y(143), D(490), D(277), white, lw)
    svg.rect(X(375), Y(31.25) - lw / 2, D(250), lw, white)
    tvl = lambda n: 2 * R.bh / n
    mhz = lambda f: R.bw / 3840 * 594 / f
    small = D(8)

    # ramps in the corners
    ramps = [((0, 15), [(0, black), (1, "#ff0000")]), ((687.5, 15), [(0, "#00ff00"), (1, black)]),
             ((0, 515), [(0, black), (1, "#0000ff")]), ((687.5, 515), [(0, white), (1, black)])]
    for (x0, y0), stops in ramps:
        R.rect(svg, x0, y0, x0 + 312.5, y0 + 31, svg.gradient(stops))

    def grating(x, y, period, a=black, b=white, half=16):
        R.rect(svg, x - half, y - 17, x + half, y + 17, a)
        _bars(svg, X(x - half), Y(y - 17), X(x + half), Y(y + 17), period, b)

    for x, n, text in [(31, 62.5, "62.5TVL"), (94, 135, "135"), (156, 270, "270"), (219, 540, "540"),
                       (344, 1080, "1080"), (406, 2160, "2160"), (594, 1080, "1080"), (656, 2160, "2160TVL")]:
        grating(x, 93, tvl(n))
        R.text(svg, x, 118, text, small, black, weight="normal")
    R.text(svg, 500, 47, f"{w}x{h}", D(14), "#e0e0e0", weight="normal")
    R.text(svg, 500, 95, label or "UHDTV", D(20), "#e0e0e0", weight="normal")

    # wedges: 360 to 2160 lines, evenly numbered
    far, near = tvl(360), tvl(2160)
    _wedge(svg, X(970), Y(93), X(722), Y(93), 8, far, near, white, even=True)
    R.text(svg, 728, 79, "2160", small, white, weight="normal")
    R.text(svg, 948, 79, "360TVL", small, white, weight="normal")
    for n in (720, 1080, 1440, 1800):
        x = X(970) + _along(far, near, tvl(n), True) * (X(722) - X(970))
        svg.text(x, Y(107), str(n), small, white, weight="normal")
    _wedge(svg, X(812), Y(156), X(812), Y(414), 7, far, near, white, even=True)
    R.text(svg, 822, 147, "360TVL", small, white, weight="normal")
    R.text(svg, 813, 422, "2160", small, white, weight="normal")
    for n in (720, 1080, 1440, 1800):
        y = Y(156) + _along(far, near, tvl(n), True) * D(258)
        svg.text(X(826), y, str(n), small, white, anchor="start", weight="normal")

    # chroma bursts down the left, colour pairs beside them and on the right
    for k, (f, text) in enumerate([(9.28125, "9.28125MHz"), (18.5625, "18.5625"), (37.125, "37.125"),
                                   (74.25, "74.25"), (148.5, "148.5MHz")]):
        y = 156 + 62.5 * k
        R.rect(svg, 15, y - 16, 47, y + 16, "#00a050")
        _bars(svg, X(15), Y(y - 16), X(47), Y(y + 16), mhz(f), "#ff80ff")
        R.text(svg, 31, y + 23, text, D(7), black, weight="normal")
    R.rect(svg, 67, 136, 183, 178, "#b49696")
    R.rect(svg, 67, 386, 183, 428, "#c0c0c0")
    pairs = [((67, 198), "#bfbf00", "#c4c41a"), ((67, 261), "#00bf00", "#1ac01a"),
             ((67, 323), "#e00000", "#c40a0a"), ((880, 198), "#00bfbf", "#1ab8c0"),
             ((880, 261), "#bf00bf", "#b40ac0"), ((880, 323), "#0000c8", "#0a0ab4")]
    for (x, y), a, b in pairs:
        R.rect(svg, x, y, x + 53, y + 42, a)
        R.rect(svg, x + 63, y, x + 116, y + 42, b)
    R.rect(svg, 880, 386, 933, 428, black)
    x0, y0, x1, y1 = X(882), Y(136), X(931), Y(178)
    svg.frame(x0, y0, x1 - x0, y1 - y0, white, lw)
    svg.line(x0, y0, x1, y1, white, lw)
    svg.line(x1, y0, x0, y1, white, lw)
    svg.rect((x0 + x1) / 2 - lw / 2, y0, lw, y1 - y0, white)
    svg.rect(x0, (y0 + y1) / 2 - lw / 2, x1 - x0, lw, white)

    # bars, steps and the timing bar
    xe = edges(8, round(R.bw), round(R.x0))
    for k, col in enumerate(_BARS):
        svg.rect(xe[k], Y(437.5), xe[k + 1] - xe[k], D(31.25), col)
    xe = edges(16, round(R.bw), round(R.x0))
    steps = (["#c0c0c0", black, black, black] + [level(round(255 * k / 10)) for k in range(1, 11)]
             + [white, "#c0c0c0"])
    for k, col in enumerate(steps):
        svg.rect(xe[k], Y(468.75), xe[k + 1] - xe[k], D(31.25), col)
    R.rect(svg, 340, 500, 660, 531, black)
    for k in range(13):
        svg.rect(X(350 + k * 25), Y(522), lw, D(9), white)
    for k in (-1, 0, 1):
        svg.rect(X(500 + 4 * k), Y(503), lw, D(12), white)
    t = D(10)
    for x in (219, 781):
        _triangle(svg, X(x), Y(6), t, "up", white)
        _triangle(svg, X(x), Y(556), t, "down", white)
    for y in (156, 406):
        _triangle(svg, X(6), Y(y), t, "left", white)
        _triangle(svg, X(994), Y(y), t, "right", white)
    return svg


# -- East German DFF cards --------------------------------------------------------------------

@pattern("dff-colour", "broadcast", "DFF-style colour card (East Germany)")
def dff_colour(w, h, p, label):
    """After the colour test card of the Deutscher Fernsehfunk, East
    German television: a white grid on dark grey with a chequered edge, a
    thin circle, and across the middle 75% and 25% colour bars, chroma
    gratings, a grey scale, black and white steps with ticks, a black
    band, fine gratings round a black field with three dots, a hue ramp,
    a row of black and white squares, 100% colour bars and a black box.

    The chroma gratings (1 to 4 MHz) show how much colour detail gets
    through; the 25% bars low-level colour; the black and white steps and
    squares streaking and ringing; the fine gratings (4 and 5 MHz) the
    luminance sharpness; the hue ramp smoothness and banding. The label
    goes in the black box at the bottom."""
    svg = Svg(w, h)
    R = _Ref(w, h, 1000, 750)
    D = R.d
    u = D(750 / 14)
    cx, cy = w / 2, h / 2
    lw = max(1.0, D(2.5))
    _grid_card(svg, w, h, u, "#3c3c3c", "#ffffff", "#ffffff", "#000000", lw, xs_half=False)
    C = lambda c: cx + c * u                       # columns from the centre
    Rw = lambda m: cy - 0.5 * u + m * u            # top of band m (0 = the centre band)

    def band(m0, m1, c0, c1, col):
        svg.rect(C(c0), Rw(m0), (c1 - c0) * u, (m1 - m0) * u, col)

    full = ["#ffffff", "#ffff00", "#00ffff", "#00ff00", "#ff00ff", "#ff0000", "#0000ff"]
    s75 = ["#ffffff", "#b4b400", "#00b4b4", "#00b400", "#b400b4", "#b40000", "#0000b4"]
    s25 = ["#404040", "#3c3c00", "#003c3c", "#003c00", "#3c003c", "#3c0000", "#00003c"]
    for k in range(7):
        band(-4, -3, -7 + 2 * k, -5 + 2 * k, s75[k])
        band(-3, -2, -7 + 2 * k, -5 + 2 * k, s25[k])
        band(-1, 0, -7 + 2 * k, -5 + 2 * k, level(round(255 * k / 6)))
    mhz = lambda f: R.bw / (f * 52)
    chroma = [((-7, -3), ("#0000c8", "#c8c800"), 1.0), ((-3, -1), ("#8080ff", "#ffffa0"), 2.0),
              ((-1, 1), ("#202020", "#800030"), 4.0), ((1, 3), ("#ff60c0", "#c0ffc0"), 3.0),
              ((3, 7), ("#ff4090", "#20c080"), 1.5)]
    for (c0, c1), (a, b), f in chroma:
        band(-2, -1, c0, c1, a)
        _bars(svg, C(c0), Rw(-2), C(c1), Rw(-1), mhz(f), b)
    band(0, 0.5, -7, -3, "#ffffff")                # black and white steps with ticks
    band(0.5, 1, -7, -3, "#000000")
    band(0, 0.5, 3, 7, "#000000")
    band(0.5, 1, 3, 7, "#ffffff")
    for c in (-6, -5, -4):
        svg.rect(C(c) - lw / 2, Rw(0), lw, 0.5 * u, "#000000")
    for c in (4, 5, 6):
        svg.rect(C(c) - lw / 2, Rw(0.5), lw, 0.5 * u, "#000000")
    band(1, 2, -7, 7, "#000000")
    band(2, 2.5, -7, 7, "#000000")
    for (c0, c1), f in [((-7, -5), 4.0), ((-5, -3), 5.0), ((3, 5), 5.0), ((5, 7), 4.0)]:
        _bars(svg, C(c0), Rw(2), C(c1), Rw(2.5), mhz(f), "#ffffff")
    band(2, 2.5, -3, -2, "#004000")
    band(2, 2.5, 2, 3, "#400000")
    for c in (-1, 0, 1):
        svg.rect(C(c) - lw, Rw(2.25) - lw, 2 * lw, 2 * lw, "#ffffff")
    ramp = svg.gradient([(0, "#60b000"), (0.5, "#7070ff"), (1, "#ff00ff")])
    band(2.5, 3, -7, 7, ramp)
    for k in range(14):
        band(3, 4, -7 + k, -6 + k, "#000000" if k % 2 == 0 else "#ffffff")
    band(4, 5, -7, -5, full[0])
    for k in range(1, 7):
        band(4, 5, -7 + 2 * k, -5 + 2 * k, full[k])
    band(5, 6, -3, 3, "#000000")
    svg.circle(cx, cy, D(332), stroke="#ffffff", width=lw)
    svg.text(cx, Rw(5.5), label or f"{w}x{h}", 0.42 * u, "#ffffff")
    if label:
        svg.text(cx, Rw(1.5), f"{w}x{h}", 0.36 * u, "#ffffff")
    return svg


def _mono_gratings(svg, w, h, edges_y, mhzs, light, dark):
    """Full-width gratings, one band per frequency (MHz of a 52 us line
    across the whole width)."""
    for (y0, y1), f in zip(pairwise(edges_y), mhzs, strict=True):
        svg.rect(0, y0 * h, w, (y1 - y0) * h, dark)
        _bars(svg, 0, y0 * h, w, y1 * h, w / (f * 52), light)


@pattern("dff-mono", "broadcast", "DFF-style monochrome card (East Germany)", palette=True)
def dff_mono(w, h, p, label):
    """After the black-and-white card of the Deutscher Fernsehfunk: five
    bands of gratings across the top half, getting finer downwards, and
    a black lower half with grey steps, a white bar, tick marks along the
    bottom and a thin circle over everything.

    The gratings (1.5 to 5.5 MHz across the line, scaled to this width)
    show the sharpness: count the bands that stay distinct. The grey steps
    show the levels; the white bar and the steps streaking and ringing on
    the black; the circle the aspect ratio. The label goes on the black,
    bottom left."""
    svg = Svg(w, h)
    light, dark = p["light"], p["dark"]
    svg.rect(0, 0, w, h, dark)
    _mono_gratings(svg, w, h, [0, 0.111, 0.222, 0.333, 0.444, 0.556], [1.5, 2.5, 3.5, 4.5, 5.5], light, dark)
    for k, v in enumerate((0.15, 0.3, 0.45, 0.6, 0.72, 0.86)):
        svg.rect(w * (0.25 + k / 12), 0.667 * h, w / 12 + 0.5, 0.111 * h, mix(dark, light, v))
    svg.rect(0.75 * w, 0.667 * h, 0.25 * w, 0.111 * h, light)
    svg.rect(0, 0.816 * h, 0.238 * w, 0.033 * h, light)
    lw = max(1.0, h / 400)
    for k in range(1, 12):
        svg.rect(w * k / 12 - lw / 2, 0.889 * h, lw, 0.111 * h, light)
    svg.circle(w / 2, 0.5 * h, 0.387 * h, stroke=light, width=lw)
    if label:
        svg.text(0.12 * w, 0.74 * h, label, 0.04 * h, light)
    svg.text(0.88 * w, 0.85 * h, f"{w}x{h}", 0.03 * h, light, weight="normal")
    return svg


@pattern("ebu-mono", "broadcast", "EBU-style monochrome card", palette=True)
def ebu_mono(w, h, p, label):
    """After the European Broadcasting Union's black-and-white test card:
    five bands of gratings from 1 to 5 MHz, a row of white and black
    fields with a thin white line, and a black field with a ten-step grey
    scale.

    The gratings show how far the sharpness reaches; the white/black
    edges and the thin line streaking, ringing and smearing; the grey
    scale the black level, gamma and white clipping. The label goes in
    the black field."""
    svg = Svg(w, h)
    light, dark = p["light"], p["dark"]
    svg.rect(0, 0, w, h, dark)
    _mono_gratings(svg, w, h, [0, 0.083, 0.186, 0.289, 0.393, 0.496], [1, 2, 3, 4, 5], light, dark)
    svg.rect(0, 0.496 * h, 0.15 * w, 0.211 * h, light)
    svg.rect(0.292 * w, 0.496 * h, max(1.0, 0.004 * w), 0.211 * h, light)
    svg.rect(0.865 * w, 0.496 * h, 0.135 * w, 0.211 * h, light)
    for k in range(9):
        svg.rect(w * (0.225 + 0.07 * k), 0.707 * h, 0.07 * w + 0.5, 0.293 * h, mix(dark, light, (k + 1) / 10))
    svg.rect(0.855 * w, 0.707 * h, 0.145 * w, 0.293 * h, light)
    svg.text(0.58 * w, 0.6 * h, label or f"{w}x{h}", 0.04 * h, light)
    return svg


# -- NTV7 ------------------------------------------------------------------------------------

@pattern("ntv7", "bars", "NTV7-style test pattern (Malaysia)")
def ntv7(w, h, p, label):
    """After the test pattern of the Malaysian channel NTV7 (the logo
    left out): grey steps and black fields with a white line and a
    magenta pulse, a row of colour transitions and a grating that gets
    finer to the right, a green to magenta ramp, 100% colour bars,
    black and white fields with thin lines, a red band and a grey band.

    The grating shows the sharpness (where it turns grey); the thin lines
    and the black/white edges ringing and streaking; the magenta pulse
    and the colour transitions colour smearing and delay between colour
    and brightness; the ramp smoothness and banding; the red band the
    colour saturation. The label goes in the grey band."""
    svg = Svg(w, h)
    H = lambda f: f * h
    W = lambda f: f * w

    def cols(y0, y1, spec):
        for a, b, col in spec:
            svg.rect(W(a), H(y0), W(b - a), H(y1 - y0), col)

    pulse = svg.gradient([(0, "#000000"), (0.25, "#c040c0"), (0.5, "#ff80ff"), (0.75, "#c040c0"),
                          (1, "#000000")])
    top = [(0, 0.218, "#ffffff"), (0.218, 0.292, "#000000"), (0.292, 0.300, "#ffffff"),
           (0.300, 0.383, "#000000"), (0.383, 0.440, pulse), (0.440, 0.572, "#000000"),
           (0.572, 0.647, "#808080"), (0.647, 0.728, "#a0a0a0"), (0.728, 0.802, "#c0c0c0"),
           (0.802, 0.885, "#d8d8d8"), (0.885, 1, "#ffffff")]
    cols(0, 0.114, top)
    cols(0.239, 0.376, top)
    svg.rect(0, H(0.114), w, H(0.125), "#000000")   # colour transitions, narrowing
    x, width, k = 0.0, 0.040, 0
    seq = ["#ff66ff", "#00b050", "#808080", "#ffffff", "#ff66ff", "#00ff40"]
    while x + width < 0.34:
        svg.rect(W(x), H(0.114), W(width), H(0.125), seq[k % len(seq)])
        x += width * 1.35
        width = max(0.006, width * 0.82)
        k += 1
    _chirp(svg, W(0.34), H(0.114), w, H(0.239), w / 40, 2, "#ffffff")
    cols(0.376, 0.5, [(0, 1, svg.gradient([(0, "#00b050"), (1, "#ff66ff")]))])
    xe = edges(8, w)
    for k, col in enumerate(_BARS):
        svg.rect(xe[k], H(0.5), xe[k + 1] - xe[k], H(0.126), col)
    cols(0.626, 0.752, [(0, 0.373, "#000000"), (0.373, 0.765, "#ffffff"), (0.765, 1, "#000000")])
    thin = max(1.0, W(0.005))
    svg.rect(W(0.177), H(0.626), thin, H(0.126), "#ffffff")
    svg.rect(W(0.565), H(0.626), thin, H(0.126), "#000000")
    cols(0.752, 0.877, [(0, 1, "#ff0000")])
    cols(0.877, 1, [(0, 1, "#808080")])
    svg.text(w / 2, H(0.94), label or f"{w}x{h}", H(0.045), "#ffffff")
    return svg


# -- the old Dutch chequerboard ------------------------------------------------------------------

@pattern("oud-testbeeld", "broadcast", "Old Dutch chequerboard card", label=False)
def oud_testbeeld(w, h, p, label):
    """After the old Dutch test card ("oud testbeeld"): a chequerboard of
    four greys, light rows of light grey and white between dark rows of
    black and grey, with eight blocks of saturated colour in the middle:
    green and magenta, blue and yellow, each beside its complement.

    The squares show the geometry and the overscan (every edge square
    should be whole and equal); the grey pairs the levels near black and
    near white; the complementary colour pairs side by side colour
    bleeding and registration, and the colour decoding."""
    svg = Svg(w, h)
    u = h / 10
    cx = w / 2
    n = math.ceil(w / 2 / u) + 1
    light = ["#c0c0c0", "#ffffff"]
    dark = ["#000000", "#808080"]
    for r in range(10):
        for c in range(-n, n + 1):
            col = (light if r % 2 == 0 else dark)[c % 2]
            svg.rect(cx + (c - 0.5) * u, r * u, u, u, col)
    blocks = [("#00ff80", "#ff0080"), ("#ff0080", "#00ff80"), ("#0000ff", "#ffff00"), ("#ffff00", "#0000ff")]
    for k, (a, b) in enumerate(blocks):
        svg.rect(cx - 3.5 * u, (3 + k) * u, 3 * u, u, a)
        svg.rect(cx - 0.5 * u, (3 + k) * u, 4 * u, u, b)
    return svg


# -- please stand by -------------------------------------------------------------------------

@pattern("stand-by", "broadcast", '"Please stand by" glitch card', palette=True)
def stand_by(w, h, p, label):
    """The "technical difficulties" screen: colour bars torn into strips
    that slip sideways, blocks of digital break-up, and a black band with
    the message, PLEASE STAND BY unless a label is given. Not a
    measurement card: for a screen that should say the picture is off on
    purpose. The tearing is the same every time for the same size."""
    svg = Svg(w, h)
    rng = random.Random(1939)
    bars = [p["light"]] + list(p["bars"]) + [p["dark"]]
    n = len(bars)
    svg.rect(0, 0, w, h, p["dark"])
    y = 0.0
    while y < h:
        sh = h * rng.choice([0.012, 0.02, 0.035, 0.06, 0.09])
        shift = 0.0 if rng.random() < 0.45 else w * rng.uniform(-0.12, 0.12)
        for k in range(-1, n + 1):
            x0 = k * w / n + shift
            svg.rect(x0, y, w / n + 0.5, sh, bars[k % n])
        y += sh
    for _ in range(70):                             # break-up blocks
        bw, bh = w * rng.uniform(0.01, 0.08), h * rng.uniform(0.005, 0.04)
        svg.rect(rng.uniform(-0.02, 1) * w, rng.uniform(0, 1) * h, bw, bh, rng.choice(bars))
    text = label or "PLEASE STAND BY"
    band = 0.16 * h
    svg.rect(0, (h - band) / 2, w, band, p["dark"])
    for _ in range(12):
        bw = w * rng.uniform(0.02, 0.12)
        svg.rect(rng.uniform(0, 1) * w, (h - band) / 2 - h * 0.01, bw, h * 0.01, rng.choice(bars))
    size = min(0.085 * h, 1.45 * w / max(1, len(text) + 2))
    svg.text(w / 2, h / 2, text, size, p["light"])
    return svg
