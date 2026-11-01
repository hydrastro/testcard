"""Cards from around the world: original drawings of the layouts of the
Soviet UEIT and 0249 charts, the EIA 1956 resolution chart, the Philips
monochrome card, a rings-and-wedges monoscope and the Chinese HDTV card.

Each layout is laid out on its original's reference raster (768x576 for
the UEIT, 600x450 for 0249, 1000x750 for the others, 1400x788 for the
HDTV card) and scaled into a box of the original's shape, centred in the
picture; the grid or background carries on to fill any wider or taller
screen. Resolution wedges and gratings are not just scaled: their line
spacing is worked out from the TV lines or MHz they stand for, at the
size drawn."""

import math

from ..raster import Raster
from ..registry import pattern
from ._common import Svg, edges, level, mix


class _Ref:
    """Coordinates on a reference raster of rw x rh, mapped into a box of
    that shape, centred in a w x h picture."""

    def __init__(self, w, h, rw, rh):
        self.rw, self.rh = rw, rh
        self.bh = min(h, w * rh / rw)
        self.bw = self.bh * rw / rh
        self.x0, self.y0 = (w - self.bw) / 2, (h - self.bh) / 2
        self.s = self.bh / rh

    def x(self, v):
        return self.x0 + v * self.s

    def y(self, v):
        return self.y0 + v * self.s

    def d(self, v):
        return v * self.s

    def rect(self, svg, x0, y0, x1, y1, fill):
        svg.rect(self.x(x0), self.y(y0), self.d(x1 - x0), self.d(y1 - y0), fill)

    def text(self, svg, x, y, s, size, fill, anchor="middle", weight="bold"):
        """Text at reference coordinates; `size` is in pixels."""
        svg.text(self.x(x), self.y(y), s, size, fill, anchor, weight)


def _bars(svg, x0, y0, x1, y1, period, fill, vertical=True):
    """Square-wave grating in a box: bars of half a period, `period` pixels
    apart, never finer than one pixel on and one off."""
    period = max(2.0, period)
    if vertical:
        x = x0
        while x + period / 2 <= x1 + 0.01:
            svg.rect(x, y0, period / 2, y1 - y0, fill)
            x += period
    else:
        y = y0
        while y + period / 2 <= y1 + 0.01:
            svg.rect(x0, y, x1 - x0, period / 2, fill)
            y += period


def _wedge(svg, x0, y0, x1, y1, lines, far, near, fill, even=False):
    """A resolution wedge from (x0, y0) to (x1, y1): `lines` dark bars
    whose period (centre to centre, pixels) goes from `far` to `near`.
    Each bar is half a period wide, so the wedge is a true grating at
    every point along it. Straight bars change the period evenly along
    the wedge; with even=True the bars bend slightly so that the TV-line
    number changes evenly instead (as on charts with evenly spaced marks)."""
    length = math.hypot(x1 - x0, y1 - y0)
    if length <= 0:
        return
    nx, ny = -(y1 - y0) / length, (x1 - x0) / length
    steps = 16 if even else 1
    ts = [i / steps for i in range(steps + 1)]
    periods = [_period(far, near, t, even) for t in ts]
    for k in range(lines):
        c = k - (lines - 1) / 2
        side_a, side_b = [], []
        for t, q in zip(ts, periods, strict=True):
            px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            side_a.append((px + nx * (c * q - q / 4), py + ny * (c * q - q / 4)))
            side_b.append((px + nx * (c * q + q / 4), py + ny * (c * q + q / 4)))
        svg.polygon(side_a + side_b[::-1], fill)


def _period(far, near, t, even=False):
    """The period at t (0..1) along a wedge from `far` to `near`."""
    if even:
        return 1 / ((1 - t) / far + t / near)
    return far + (near - far) * t


def _along(far, near, period, even=False):
    """Where (0..1) along a wedge from period `far` to `near` the period is
    `period`."""
    if far == near:
        return 0.0
    if even:
        return (1 / period - 1 / far) / (1 / near - 1 / far)
    return (far - period) / (far - near)


def _sector(svg, cx, cy, r0, r1, a0, a1, fill, steps=12):
    """An annular sector between radii r0 < r1 and angles a0 < a1 (radians,
    clockwise from 3 o'clock, as on screen)."""
    outer = [(cx + r1 * math.cos(a0 + (a1 - a0) * i / steps),
              cy + r1 * math.sin(a0 + (a1 - a0) * i / steps)) for i in range(steps + 1)]
    inner = [(cx + r0 * math.cos(a1 - (a1 - a0) * i / steps),
              cy + r0 * math.sin(a1 - (a1 - a0) * i / steps)) for i in range(steps + 1)]
    svg.polygon(outer + inner, fill)


def _fan(svg, cx, cy, r0, r1, angle, half, stripes, light, dark):
    """Radial stripes around `angle`, `half` radians either side: a fan of
    alternating light and dark sectors."""
    _sector(svg, cx, cy, r0, r1, angle - half, angle + half, light, 4)
    step = 2 * half / stripes
    for k in range(0, stripes, 2):
        a = angle - half + k * step
        _sector(svg, cx, cy, r0, r1, a, a + step, dark, 1)


def _bullseye(svg, cx, cy, r, light, dark):
    svg.circle(cx, cy, r, fill=dark)
    svg.circle(cx, cy, 0.72 * r, fill=light)
    svg.circle(cx, cy, 0.45 * r, fill=dark)
    svg.circle(cx, cy, 0.2 * r, fill=light)


def _triangle(svg, x, y, size, direction, fill):
    """A small arrowhead centred on (x, y) pointing up, down, left or right."""
    a = size / 2
    pts = {"up": [(x, y - a), (x + a, y + a), (x - a, y + a)],
           "down": [(x, y + a), (x + a, y - a), (x - a, y - a)],
           "left": [(x - a, y), (x + a, y - a), (x + a, y + a)],
           "right": [(x + a, y), (x - a, y - a), (x - a, y + a)]}[direction]
    svg.polygon(pts, fill)


# -- UEIT ---------------------------------------------------------------------

_UEIT_SOFT = ["#ffffff", "#ffff6c", "#6cffff", "#6cff6c", "#ff6cff", "#ff6c6c", "#6c6cff", "#404040"]
_UEIT_FULL = ["#ffffff", "#ffff00", "#00ffff", "#00ff00", "#ff00ff", "#ff0000", "#0000ff", "#000000"]


@pattern("ueit", "broadcast", "UEIT-style card (Soviet universal chart)")
def ueit(w, h, p, label):
    """After the UEIT (УЭИТ), the universal electronic test chart of Soviet
    and Eastern Bloc television from the 1980s: a light grey grid on dark
    grey, a large disc, four corner discs with gratings, two rows of
    colour bars (the upper one desaturated, the lower one at 100%), a
    grey staircase, colour transitions, a hue ramp, and a row of
    gratings from 2 to 5 MHz.

    Check the circles for aspect ratio and the grid for geometry; the
    gratings (2, 3, 4, 5 and back, in MHz of a 625-line picture, scaled to
    this one) and the corner discs (3 and 4 MHz) show sharpness in the
    middle and at the corners; the colour transitions and the two black
    panels with their light staircases show colour registration, smearing
    and ringing. The label goes in the box at the top of the disc."""
    svg = Svg(w, h)
    R = _Ref(w, h, 768, 576)
    u = R.d(30)
    cx, cy = w / 2, h / 2
    dark, line, disc = "#505050", "#c0c0c0", "#c0c0c0"
    lw = max(1, u / 15)
    # the 4:3 layout is a 24x18 grid of 30-px cells; C and Y are in cells
    C = lambda c: cx + (c - 12) * u
    Y = lambda r: cy + (r - 9) * u

    def box(c0, r0, c1, r1, fill):
        svg.rect(C(c0), Y(r0), (c1 - c0) * u, (r1 - r0) * u, fill)

    def cells(c0, r0, c1, r1):
        box(c0, r0, c1, r1, dark)
        for c in range(math.ceil(c0), math.floor(c1) + 1):
            svg.rect(C(c) - lw / 2, Y(r0), lw, (r1 - r0) * u, line)
        for r in range(math.ceil(r0), math.floor(r1) + 1):
            svg.rect(C(c0), Y(r) - lw / 2, (c1 - c0) * u, lw, line)

    # white edge with dashes, then the grid over everything else
    svg.rect(0, 0, w, h, "#ffffff")
    nc = max(1, int((w - 1.2 * u) / u))
    nr = max(1, int((h - 1.2 * u) / u))
    gx0, gy0 = cx - nc * u / 2, cy - nr * u / 2
    k = math.floor(-gx0 / u)
    while gx0 + k * u < w:                          # top and bottom: "=" on every other cell
        x = gx0 + k * u
        if k % 2 == 0:
            for y in (0, h - gy0):
                svg.rect(x, y + 0.08 * gy0, u, 0.32 * gy0, "#000000")
                svg.rect(x, y + 0.56 * gy0, u, 0.32 * gy0, "#000000")
        k += 1
    k = math.floor(-gy0 / u)
    while gy0 + k * u < h:                          # sides: "||" on every other cell
        y = gy0 + k * u
        if k % 2 == 0:
            for x in (0, w - gx0):
                svg.rect(x + 0.08 * gx0, y, 0.32 * gx0, u, "#000000")
                svg.rect(x + 0.56 * gx0, y, 0.32 * gx0, u, "#000000")
        k += 1
    svg.rect(gx0, gy0, nc * u, nr * u, dark)
    for c in range(nc + 1):
        svg.rect(gx0 + c * u - lw / 2, gy0, lw, nr * u, line)
    for r in range(nr + 1):
        svg.rect(gx0, gy0 + r * u - lw / 2, nc * u, lw, line)

    # the big disc and the dark blocks left in it
    svg.circle(cx, cy, 8 * u, fill=disc)
    cells(7, 3, 17, 4)
    cells(9, 8, 15, 10)
    box(10, 1.5, 14, 2.5, dark)                     # label boxes
    box(10, 15.5, 14, 16.5, dark)

    # rows across the 4:3 width
    for k, col in enumerate(_UEIT_SOFT):            # desaturated colour bars
        box(3 * k, 4, 3 * k + 3, 6, col)
    box(0, 6, 1, 7, "#000000")                      # grey staircase
    for k in range(10):
        box(1 + 2 * k, 6, 3 + 2 * k, 7, level(round(0x1a + (255 - 0x1a) * k / 9)))
    box(21, 6, 24, 7, "#000000")
    svg.clip_begin(f'<circle cx="{cx}" cy="{cy}" r="{8 * u}"/>')
    for (a, b), pair in [((3, 9), ("#ff6cff", "#6cff6c")), ((9, 15), ("#ffff6c", "#6c6cff")),
                         ((15, 21), ("#ff6c6c", "#6cffff"))]:
        for k in range(round((b - a) * 2)):         # colour transitions, half-cell stripes
            box(a + k / 2, 7, a + k / 2 + 0.5, 8, pair[k % 2])
    for a, b, top in [(3, 9, True), (15, 21, False)]:
        # black panels with a light staircase rising across them (smear, ringing)
        black, grey = (9, 10) if top else (8, 9), (8, 9) if top else (9, 10)
        box(a, black[0], b, black[1], "#0c0401")
        box(a, grey[0], b, grey[1], disc)
        steps = 12
        for s in range(steps):
            x = C(a + 0.5 + (b - a - 1) * s / steps)
            y = Y(black[1] - 0.2 - 0.6 * s / steps)
            svg.rect(x, y - lw / 2, (b - a - 1) * u / steps * 0.6, max(1, lw), "#e0e0e0")
    box(4.6, 8, 4.7, 10, "#000000")                 # a thin vertical line on each side
    box(4.8, 9, 4.9, 10, "#e0e0e0")
    for c in (10, 14):                              # light dots on the centre cells
        svg.rect(C(c) - lw, Y(9) - lw, 2 * lw, 2 * lw, "#e0e0e0")
    hue = svg.gradient([(0, "#0000ff"), (0.3, "#40c0c0"), (0.5, "#00ff20"), (0.75, "#b0c000"),
                        (1, "#ff0000")])
    box(0, 10, 24, 11, hue)                         # hue ramp
    svg.clip_end()

    # gratings: 2, 3, 4, 5, 4, 3, 2 MHz of a 52 us line, over 768 px
    box(0, 11, 24, 12, "#808080")
    for a, b, mhz in [(0, 4, 2), (4, 7, 3), (7, 10, 4), (10, 14, 5), (14, 17, 4), (17, 20, 3), (20, 24, 2)]:
        period = R.bw / (mhz * 52)
        box(a, 11, b, 12, "#000000")
        _bars(svg, C(a + 0.5), Y(11), C(b), Y(12), period, "#ffffff")
        box(a, 11, a + 0.6, 12, dark)
        svg.text(C(a + 0.3), Y(11.5), str(mhz), 0.7 * u, "#ffffff", weight="normal")
    for k, col in enumerate(_UEIT_FULL):            # 100% colour bars
        box(3 * k, 12, 3 * k + 3, 14, col)
    box(0, 14, 24, 15, disc)                        # black squares
    for c in range(1, 23, 2):
        box(c, 14, c + 1, 15, "#000000")

    # corner discs: 3 and 4 MHz gratings (4 over 3 at the bottom)
    for c, r, top, bottom in [(3, 2, 3, 4), (21, 2, 3, 4), (3, 16, 4, 3), (21, 16, 4, 3)]:
        qx, qy = C(c), Y(r)
        svg.circle(qx, qy, 2 * u, fill=disc)
        for y0, y1, mhz in [(qy - u, qy - 0.45 * u, top), (qy + 0.4 * u, qy + 0.95 * u, bottom)]:
            svg.rect(qx - u, y0, 1.95 * u, y1 - y0, "#ffffff")
            _bars(svg, qx - u, y0, qx + 0.95 * u, y1, R.bw / (mhz * 52), "#000000")
            svg.text(qx - 1.35 * u, (y0 + y1) / 2, str(mhz), 0.7 * u, "#000000", weight="normal")
        svg.rect(qx - u, qy - 0.42 * u, 1.95 * u, 0.8 * u, "#000000")
        svg.rect(qx - lw / 2, qy - 0.42 * u, lw, 0.8 * u, disc)
        svg.rect(qx - u, qy - lw / 2, 1.95 * u, lw, disc)

    if label:
        svg.text(cx, Y(2), label, 0.6 * u, "#ffffff")
    svg.text(cx, Y(16), f"{w}x{h}", 0.5 * u, "#ffffff")
    return svg


# -- 0249 -----------------------------------------------------------------------

@pattern("table-0249", "broadcast", "0249-style resolution chart (Soviet)", palette=True)
def table_0249(w, h, p, label):
    """After the Soviet resolution chart 0249 (Таблица 0249), the
    black-and-white card of Soviet television: a grid of grey cells round
    a white cross, a big circle with resolution wedges, grey scales above,
    below and beside the centre, groups of lines from 200 to 600 TV lines,
    and four corner circles with wedges in MHz.

    Read the horizontal resolution where the wedge lines merge (the
    numbers are TV lines per picture height); the line groups beside the
    circle are a quicker check of the same; the grey scales show whether
    all eight steps are distinct; the corner wedges show the sharpness at
    the corners; the circle and the cells the geometry. The cells along
    the edges (numbers and letters) and the arrowheads show how much of
    the picture is cut off. The label goes in the circle, top left."""
    svg = Svg(w, h)
    R = _Ref(w, h, 600, 450)
    light, dark, grey = p["light"], p["dark"], p["bg"]
    u = R.d(75)
    lw = max(1, R.d(3))
    svg.rect(0, 0, w, h, grey)
    R.rect(svg, 150, 75, 450, 450, light)            # the white cross
    R.rect(svg, 75, 150, 525, 300, light)
    k = math.floor(-R.x0 / u)                        # grid lines on the 75-px cells
    while R.x0 + k * u <= w + lw:
        svg.rect(R.x0 + k * u - lw / 2, 0, lw, h, dark)
        k += 1
    k = math.floor(-R.y0 / u)
    while R.y0 + k * u <= h + lw:
        svg.rect(0, R.y0 + k * u - lw / 2, w, lw, dark)
        k += 1
    for (x0, x1) in [(150, 225), (375, 450)]:        # crosses in the cells at the top of the circle
        svg.line(R.x(x0), R.y(75), R.x(x1), R.y(150), dark, lw)
        svg.line(R.x(x1), R.y(75), R.x(x0), R.y(150), dark, lw)

    # the big circle
    cx, cy, r = R.x(300), R.y(225), R.d(143)
    svg.circle(cx, cy, r, fill=light, stroke=dark, width=1.4 * lw)
    tvl = lambda n: 2 * R.bh / n                     # period of n TV lines per picture height
    size = R.d(11)
    # grey scales: above and below the centre, and down both sides
    for k in range(8):
        v = mix(light, dark, 0.1 + 0.9 * k / 7)
        R.rect(svg, 240 + k * 16.5, 108, 256.5 + k * 16.5, 132, v)
        R.rect(svg, 240 + k * 16.5, 318, 256.5 + k * 16.5, 342, v)
        R.rect(svg, 183, 168 + k * 17, 205, 185 + k * 17, v)
        R.rect(svg, 395, 168 + k * 17, 417, 185 + k * 17, v)
    for k in range(6):
        R.text(svg, 264 + k * 16.5, 98, str(k + 3), size, dark, weight="normal")
        R.text(svg, 264 + k * 16.5, 353, str(k + 3), size, dark, weight="normal")
        R.text(svg, 172, 193 + k * 17, str(k + 3), size, dark, weight="normal")
        R.text(svg, 428, 193 + k * 17, str(k + 3), size, dark, weight="normal")
    # wedges into the centre: 300 to 600 lines
    far, near = tvl(300), tvl(600)
    _wedge(svg, R.x(298), R.y(140), R.x(298), R.y(210), 8, far, near, dark)
    for n in (300, 400, 500, 600):
        y = R.y(140) + _along(far, near, tvl(n)) * R.d(70)
        svg.rect(R.x(314), y - lw / 2, R.d(8), lw, dark)
        svg.text(R.x(326), y, str(n), size, dark, anchor="start", weight="normal")
    _wedge(svg, R.x(208), R.y(225), R.x(286), R.y(225), 8, far, near, dark)
    _wedge(svg, R.x(392), R.y(225), R.x(314), R.y(225), 8, far, near, dark)
    _bullseye(svg, cx, cy, R.d(10), light, dark)
    R.rect(svg, 265, 262, 335, 270, dark)            # black bar with end ticks
    R.rect(svg, 263, 257, 266, 275, dark)
    R.rect(svg, 334, 257, 337, 275, dark)
    # line groups under the centre: 450 to 600
    for k, n in enumerate((450, 500, 550, 600)):
        a = R.x(228 + k * 36)
        _bars(svg, a, R.y(302), a + R.d(33), R.y(314), tvl(n), dark)
        R.text(svg, 244 + k * 36, 294, str(n), R.d(9.5), dark, weight="normal")
    R.text(svg, 245, 182, label or "0249", R.d(13), dark, weight="normal")

    # the side cells: three-line groups at 200 to 600 lines
    def group(x, y, n):
        period = tvl(n)
        for t in (-1, 0, 1):
            svg.rect(R.x(x) + t * period - period / 4, R.y(y), period / 2, R.d(11), dark)
        for t in (-1, 1):
            svg.rect(R.x(x) + t * R.d(28) - lw / 2, R.y(y), lw, R.d(11), dark)

    for k, n in enumerate((200, 300, 350, 400)):
        R.text(svg, 112, 166 + k * 37.5, str(n), R.d(10), dark, weight="normal")
        group(112, 177 + k * 37.5, n)
    for k, n in enumerate((450, 500, 550, 600)):
        R.text(svg, 488, 166 + k * 37.5, str(n), R.d(10), dark, weight="normal")
        group(488, 177 + k * 37.5, n)

    # bars and squares in the lower cells
    R.rect(svg, 248, 392, 352, 402, dark)
    R.rect(svg, 203, 408, 397, 418, dark)
    R.rect(svg, 182, 343, 205, 352, dark)
    R.rect(svg, 408, 343, 417, 355, dark)

    # corner circles: wedges from 3 to 6 MHz (52 us line)
    mhz = lambda f: R.bw / (f * 52)
    far, near = mhz(3), mhz(6)
    corners = [(60, 60, "h", 1), (540, 60, "v", 1), (60, 390, "v", -1), (540, 390, "h", -1)]
    for qx, qy, axis, sign in corners:
        svg.circle(R.x(qx), R.y(qy), R.d(46), fill=light, stroke=dark, width=lw)
        if axis == "h":       # top left: narrows to the right; bottom right: to the left
            a, b = (qx - 28, qx + 28) if sign > 0 else (qx + 28, qx - 28)
            _wedge(svg, R.x(a), R.y(qy), R.x(b), R.y(qy), 8, far, near, dark)
            for f in (3, 4, 5, 6):
                x = R.x(a) + _along(far, near, mhz(f)) * (R.x(b) - R.x(a))
                svg.text(x, R.y(qy - 20 * sign), str(f), R.d(9), dark, weight="normal")
        else:                 # top right: narrows downwards; bottom left: upwards
            a, b = (qy - 28, qy + 28) if sign > 0 else (qy + 28, qy - 28)
            _wedge(svg, R.x(qx), R.y(a), R.x(qx), R.y(b), 8, far, near, dark)
            for f in (3, 4, 5, 6):
                y = R.y(a) + _along(far, near, mhz(f)) * (R.y(b) - R.y(a))
                svg.text(R.x(qx + 24 * sign), y, str(f), R.d(9), dark, weight="normal")
    for bx, by in [(130, 130), (470, 130), (130, 320), (470, 320)]:
        _bullseye(svg, R.x(bx), R.y(by), R.d(8), light, dark)

    # numbers and letters round the edge, and arrowheads at the very edge
    big = R.d(15)
    for k, n in enumerate("3456"):
        R.text(svg, 187.5 + 75 * k, 20, n, big, dark, weight="normal")
        R.text(svg, 187.5 + 75 * k, 433, n, big, dark, weight="normal")
    for x, n in [(125, "2"), (475, "7")]:
        R.text(svg, x, 20, n, big, dark, weight="normal")
        R.text(svg, x, 433, n, big, dark, weight="normal")
    for y, n in [(110, "Б"), (187.5, "В"), (262.5, "Г"), (330, "Д")]:
        R.text(svg, 14, y, n, big, dark, weight="normal")
        R.text(svg, 586, y, n, big, dark, weight="normal")
    t = R.d(8)
    for x in (112, 488):
        _triangle(svg, R.x(x), R.y(5), t, "up", light)
        _triangle(svg, R.x(x), R.y(445), t, "down", light)
    for y in (88, 352):
        _triangle(svg, R.x(4), R.y(y), t, "left", light)
        _triangle(svg, R.x(596), R.y(y), t, "right", light)
    if w > R.bw + 2:          # wider screens: the size outside the 4:3 area
        svg.text(R.x0 / 2, h / 2, f"{w}x{h}", min(R.d(13), R.x0 / 9), light)
    else:
        R.text(svg, 300, 383, f"{w}x{h}", R.d(8), dark, weight="normal")
    return svg


# -- EIA 1956 ---------------------------------------------------------------------

@pattern("eia-1956", "broadcast", "EIA 1956-style resolution chart", palette=True)
def eia_1956(w, h, p, label):
    """After the EIA Resolution Chart of 1956, the reference chart of
    American television cameras: a white circle on grey, a square frame of
    grey steps round converging resolution wedges (200 to 800 TV lines),
    a fine grating in the centre square, black bars above and below, and
    four corner circles with radial fans.

    Read the resolution where each wedge's lines stop being separate (the
    numbers are TV lines per picture height, on this picture's height);
    the gratings at the sides and corners are 200 lines; the grey steps
    show the tonal range; the corner fans the sharpness at the edges; the
    arrowheads and crosses at the edges the cropping. The label goes at
    the bottom."""
    svg = Svg(w, h)
    R = _Ref(w, h, 1000, 750)
    light, dark, grey = p["light"], p["dark"], p["bg"]
    lw = max(1, R.d(3))
    svg.rect(0, 0, w, h, grey)
    tvl = lambda n: 2 * R.bh / n
    size = R.d(17)
    cx, cy = R.x(500), R.y(377)
    svg.circle(cx, cy, R.d(332), fill=light)

    # grey steps round the frame
    tone = lambda k: mix(light, dark, 0.15 + 0.85 * k / 8)
    for k in range(9):
        R.rect(svg, 290 + k * 47, 120, 337 + k * 47, 165, tone(k))
        R.rect(svg, 290 + k * 47, 590, 337 + k * 47, 637, tone(8 - k))
        R.rect(svg, 243, 165 + k * 47.2, 290, 212.2 + k * 47.2, tone(k))
        R.rect(svg, 713, 165 + k * 47.2, 760, 212.2 + k * 47.2, tone(8 - k))
    for k, n in enumerate("098765432"):
        R.text(svg, 765, 188 + k * 47.2, n, R.d(15), dark, anchor="start")
    for x, n in [(320, "10"), (365, "9"), (408, "8"), (592, "4"), (640, "3"), (688, "2")]:
        R.text(svg, x, 578, n, size, dark)

    # diagonals from the frame to the centre square
    for (a, b, c, d) in [(295, 170, 430, 305), (705, 170, 570, 305),
                         (295, 585, 430, 448), (705, 585, 570, 448)]:
        svg.line(R.x(a), R.y(b), R.x(c), R.y(d), dark, lw)

    # the centre square: a fine grating and a bullseye
    R.rect(svg, 436, 313, 566, 442, light)
    _bars(svg, R.x(436), R.y(313), R.x(566), R.y(442), tvl(800), dark)
    svg.circle(cx, cy, R.d(26), fill=light)
    for f in (24, 18, 12, 6):
        svg.circle(cx, cy, R.d(f), stroke=dark, width=lw)

    # each arm: a 200-400 line wedge beside a 400-800 line wedge, from
    # the frame in to the centre square
    small = R.d(12)
    halves = [(200, 400, (200, 300, 400), -1), (400, 800, (400, 500, 600, 700, 800), 1)]
    arms = [((165, 313), True), ((590, 442), True), ((290, 436), False), ((713, 566), False)]
    for (a, b), vertical in arms:
        for n0, n1, marks, side in halves:
            far, near = tvl(n0), tvl(n1)
            off = side * (3 * far + R.d(2))                # clear of each other at the frame
            if vertical:
                _wedge(svg, cx + off, R.y(a), cx + off, R.y(b), 6, far, near, dark)
            else:
                _wedge(svg, R.x(a), cy + off, R.x(b), cy + off, 6, far, near, dark)
            for n in marks:
                if n == n1 and not vertical:           # no room beside the centre square
                    continue
                pos = a + _along(far, near, tvl(n)) * (b - a)
                if vertical:
                    x = cx + off + side * (3 * far + R.d(6))
                    svg.text(x, R.y(pos), str(n), small, dark, anchor="start" if side > 0 else "end")
                else:
                    svg.text(R.x(pos), cy + off + side * (3 * far + R.d(9)), str(n), small, dark)

    # black bars
    for (a, b, c, d) in [(408, 58, 595, 74), (345, 90, 657, 106), (345, 643, 500, 660), (408, 680, 500, 696)]:
        R.rect(svg, a, b, c, d, dark)

    # 200-line gratings at the sides and near the corners
    period = tvl(200)
    for a, b in [(0, 132), (868, 1000)]:
        R.rect(svg, a, 312, b, 445, light)
        _bars(svg, R.x(a), R.y(312), R.x(b), R.y(445), period, dark)
        R.text(svg, (a + b) / 2, 460, "200", size, light)
    for a, ty in [(192, 322), (790, 437)]:
        _bars(svg, R.x(a), R.y(335), R.x(a + 30), R.y(422), period, dark, vertical=False)
        R.text(svg, a + 15, ty, "200", size, dark)
    for a in (252, 718):
        for y0, y1, ty in [(0, 92, 105), (658, 750, 645)]:
            _bars(svg, R.x(a), R.y(y0), R.x(a + 32), R.y(y1), period, light, vertical=False)
            R.text(svg, a + 16, ty, "200", size, light)

    # corner circles with fans in four directions
    for qx, qy in [(122, 122), (878, 122), (122, 628), (878, 628)]:
        x, y = R.x(qx), R.y(qy)
        svg.circle(x, y, R.d(92), fill=grey, stroke=dark, width=lw)
        for k in range(4):
            _fan(svg, x, y, R.d(16), R.d(88), k * math.pi / 2, math.radians(12), 12, light, dark)
        for f in (32, 48, 64):
            svg.circle(x, y, R.d(f), stroke=light, width=max(1, lw / 2))
        _bullseye(svg, x, y, R.d(14), light, dark)

    # arrowheads and crosses at the edges
    t = R.d(16)
    for x in (190, 808):
        _triangle(svg, R.x(x), R.y(12), t, "up", light)
        _triangle(svg, R.x(x), R.y(738), t, "down", light)
    for y in (190, 565):
        _triangle(svg, R.x(12), R.y(y), t, "left", light)
        _triangle(svg, R.x(988), R.y(y), t, "right", light)
    for x, y in [(500, 12), (500, 740), (12, 377), (988, 377)]:
        svg.rect(R.x(x) - t / 2, R.y(y) - lw, t, 2 * lw, light)
        svg.rect(R.x(x) - lw, R.y(y) - t / 2, 2 * lw, t, light)
    R.text(svg, 470, 742, label or "RESOLUTION CHART", size, dark, anchor="end")
    R.text(svg, 530, 742, f"{w}x{h}", size, dark, anchor="start")
    return svg


# -- Philips monochrome ------------------------------------------------------------

@pattern("pm5540", "broadcast", "PM5540-style monochrome card", palette=True)
def pm5540(w, h, p, label):
    """After the black-and-white round card of the Philips PM5540
    generator, used by many stations before colour: a white grid on grey
    with a chequered edge, and in the circle black and white blocks, a
    grating that gets finer to the right, two rows of squares, and four
    grey steps.

    Check the circle for aspect ratio and the grid for geometry; the edge
    squares for overscan; the grating for sharpness (it runs from about
    150 to 550 TV lines, on this picture's height); the squares and the
    black/white blocks for smearing and ringing; the grey steps for
    levels. The label goes in the white block at the top."""
    svg = Svg(w, h)
    R = _Ref(w, h, 1000, 750)
    light, dark = p["light"], p["dark"]
    u = R.d(62.5)
    cx, cy = w / 2, h / 2
    lw = max(1, R.d(1.5))
    svg.rect(0, 0, w, h, p["bg"])
    xs = [cx + (k + 0.5) * u for k in range(-math.ceil(w / 2 / u) - 1, math.ceil(w / 2 / u) + 1)]
    ys = [cy + (k + 0.5) * u for k in range(-math.ceil(h / 2 / u) - 1, math.ceil(h / 2 / u) + 1)]
    xs = [x for x in xs if 0.25 * u < x < w - 0.25 * u] or [cx]
    ys = [y for y in ys if 0.25 * u < y < h - 0.25 * u] or [cy]
    # chequered edge: a strip from the image edge to the first grid line
    cols = [0] + xs + [w]
    rows = [0] + ys + [h]
    for i in range(len(cols) - 1):
        for j in (0, len(rows) - 2):
            if (i + j) % 2 == 0:
                svg.rect(cols[i], rows[j], cols[i + 1] - cols[i], rows[j + 1] - rows[j], dark)
            else:
                svg.rect(cols[i], rows[j], cols[i + 1] - cols[i], rows[j + 1] - rows[j], light)
    for j in range(1, len(rows) - 2):
        for i in (0, len(cols) - 2):
            col = dark if (i + j) % 2 == 0 else light
            svg.rect(cols[i], rows[j], cols[i + 1] - cols[i], rows[j + 1] - rows[j], col)
    for x in xs:
        svg.rect(x - lw / 2, ys[0], lw, ys[-1] - ys[0], p["grid"])
    for y in ys:
        svg.rect(xs[0], y - lw / 2, xs[-1] - xs[0], lw, p["grid"])

    r = R.d(311)
    svg.clip_begin(f'<circle cx="{cx}" cy="{cy}" r="{r}"/>')
    L, Rr = cx - r - 1, cx + r + 1

    def band(y0, y1, fill, a=None, b=None):
        a = L if a is None else a
        b = Rr if b is None else b
        svg.rect(a, R.y(y0), b - a, R.d(y1 - y0), fill)

    band(0, 750, dark)
    band(63, 125, light, cx)                        # top: white block on the right
    x = L                                           # grating, finer to the right
    lo, hi = 2 * R.bh / 150, 2 * R.bh / 550
    while x < Rr:
        t = (x - L) / (Rr - L)
        period = max(2.0, lo + (hi - lo) * t)
        svg.rect(x, R.y(187), period / 2, R.d(125), light)
        x += period
    for k in range(-6, 6):                          # two rows of squares
        a = cx + k * u
        band(312, 375, dark if k % 2 else light, a, a + u)
        band(375, 437, light if k % 2 else dark, a, a + u)
    for k, v in enumerate((0.25, 0.5, 0.75, 1.0)):  # grey steps
        band(437, 562, mix(dark, light, v), cx + (k - 2.5) * 2 * u, cx + (k - 1.5) * 2 * u)
    band(437, 562, light, cx + 3 * u, Rr)
    band(625, 688, light, L, cx)                    # bottom: white block on the left
    svg.clip_end()
    if label:
        svg.text(cx + 2.5 * u, R.y(94), label, 0.55 * u, dark)
    svg.text(cx - 2.5 * u, R.y(656), f"{w}x{h}", 0.45 * u, dark)
    return svg


# -- rings and wedges -----------------------------------------------------------------

@pattern("ring-wedges", "broadcast", "Rings and wedges monochrome pattern", palette=True)
def ring_wedges(w, h, p, label):
    """An old black-and-white monoscope layout (circulated as a CBS
    pattern): concentric rings stepping from white through greys to black
    round a white centre, crossed by four fans of radial lines, with black
    and white bars at the sides and a thin ring round the whole picture.

    The rings show the grey scale and the circles the aspect ratio and
    linearity; the fans show the resolution (the lines merge into grey
    towards the centre: the closer to the centre they stay apart, the
    sharper the picture); the black and white side bars show streaking
    and ringing. The label goes in the white centre."""
    svg = Svg(w, h)
    R = _Ref(w, h, 1000, 750)
    light, dark = p["light"], p["dark"]
    cx, cy = w / 2, h / 2
    svg.rect(0, 0, w, h, p["bg"])
    svg.circle(cx, cy, R.d(490), stroke=light, width=max(1, R.d(10)))
    side = math.radians(13)
    for a in (0, math.pi):                          # side bars
        _sector(svg, cx, cy, R.d(365), R.d(420), a - side, a + side, light)
        _sector(svg, cx, cy, R.d(420), R.d(475), a - side, a + side, dark)
    rings = [(368, dark), (355, light), (312, mix(light, dark, 0.33)), (275, mix(light, dark, 0.47)),
             (238, mix(light, dark, 0.6)), (205, mix(light, dark, 0.67)), (183, dark)]
    for rr, col in rings:
        svg.circle(cx, cy, R.d(rr), fill=col)
    for k in range(4):                              # four fans of radial lines
        _fan(svg, cx, cy, R.d(138), R.d(355), k * math.pi / 2, math.radians(11), 30, light, dark)
    svg.circle(cx, cy, R.d(140), fill=light)
    if label:
        svg.text(cx, cy - R.d(20), label, R.d(30), dark)
    svg.text(cx, cy + R.d(25), f"{w}x{h}", R.d(22), dark)
    return svg


# -- Chinese HDTV ---------------------------------------------------------------------

def _zone_quadrant(width, height):
    """A zone plate centred on the top left corner, reaching one pixel on,
    one off at the far corner."""
    n = 4096
    table = bytes(round(127.5 + 127.5 * math.cos(2 * math.pi * i / n)) for i in range(n))
    diag = max(1.0, math.hypot(width, height))
    scale = n / (4 * diag)          # phase pi r^2 / (2 diag): frequency r / (2 diag)
    dx2 = [x * x for x in range(width)]
    rows = []
    for y in range(height):
        dy2 = y * y
        line = bytes(table[int((d + dy2) * scale) & (n - 1)] for d in dx2)
        rgb = bytearray(3 * width)
        rgb[0::3] = rgb[1::3] = rgb[2::3] = line
        rows.append(bytes(rgb))
    return Raster(width, height, rows)


@pattern("china-hdtv", "broadcast", "Chinese HDTV-style card (16:9)")
def china_hdtv(w, h, p, label):
    """After the Chinese national HDTV test card: a 16:9 grid of white
    lines on grey with a large circle, a zone plate filling the centre,
    multiburst patches from 2 to 30 MHz, horizontal and vertical wedges in
    TV lines, chroma gratings (blue/yellow and red/cyan), 100% colour bars
    over a grey staircase, colour and skin-tone patches, edge transitions
    and a timing bar.

    The zone plate shows the finest detail and any scaling or moire; the
    multiburst numbers are MHz of 1080-line HD (74.25 MHz sampling),
    scaled to this picture; the wedges are TV lines per picture height;
    the chroma gratings show the colour resolution (4:2:2 and 4:2:0 blur
    the fine ones); the black/colour patches with a thin line show
    colour bleeding and delay. The label goes where "HDTV" is."""
    svg = Svg(w, h)
    R = _Ref(w, h, 1400, 788)
    lw = max(1, R.d(2))
    white, black = "#ffffff", "#000000"
    svg.rect(0, 0, w, h, "#808080")
    u = R.d(87.5)
    k = math.floor(-R.x0 / u)                       # the grid, carried over the whole picture
    while R.x0 + k * u <= w + lw:
        svg.rect(R.x0 + k * u - lw / 2, 0, lw, h, white)
        k += 1
    u = R.d(788 / 9)
    k = math.floor(-R.y0 / u)
    while R.y0 + k * u <= h + lw:
        svg.rect(0, R.y0 + k * u - lw / 2, w, lw, white)
        k += 1
    svg.circle(R.x(700), R.y(394), R.d(392), stroke=white, width=lw)
    size = R.d(18)
    mhz = lambda f: R.bw / 1920 * 74.25 / f        # period in pixels of f MHz
    tvl = lambda n: 2 * R.bh / n

    # top corners: a grey ramp and low-saturation colours
    R.rect(svg, 5, 44, 432, 65, svg.gradient([(0, black), (1, white)]))
    R.rect(svg, 5, 22, 432, 42, svg.gradient([(0, "#787a6e"), (0.5, "#80787f"), (1, "#7a7c86")]))
    soft = ["#7c8888", "#887c88", "#88887c", "#887c7c", "#7c887c", "#7c7c88"]
    for k, col in enumerate(soft):
        R.rect(svg, 968 + k * 71, 22, 1039 + k * 71, 42, col)
        R.rect(svg, 968 + k * 71, 44, 1039 + k * 71, 65, soft[(k + 3) % 6])

    # multiburst patches
    def burst(x, y, f, colours=(black, white), text=True):
        R.rect(svg, x - 20, y - 18, x + 20, y + 18, colours[0])
        _bars(svg, R.x(x - 20), R.y(y - 18), R.x(x + 20), R.y(y + 18), mhz(f), colours[1])
        if text:
            R.text(svg, x, y + 34, f"{f:.1f}", R.d(16), black, weight="normal")

    for x, f in [(43, 2.0), (131, 5.0), (218, 10.0), (306, 15.0), (481, 18.0), (568, 21.0),
                 (831, 24.0), (918, 27.0)]:
        burst(x, 128, f)
    burst(306, 216, 30.0)
    R.text(svg, 700, 68, f"{w}x{h}", R.d(19), black, weight="normal")
    R.rect(svg, 612, 44, 788, 46, white)
    R.text(svg, 700, 131, label or "HDTV", R.d(44), black)

    # wedges: horizontal at the top right, vertical at the right
    far, near = tvl(380), tvl(1080)
    _wedge(svg, R.x(1358), R.y(133), R.x(1005), R.y(133), 8, far, near, white, even=True)
    for n in (380, 580, 780, 980):
        x = R.x(1358) + _along(far, near, tvl(n), True) * (R.x(1005) - R.x(1358))
        svg.text(x, R.y(104), str(n), size, white, weight="normal")
    far = tvl(280)
    _wedge(svg, R.x(1137), R.y(218), R.x(1137), R.y(570), 7, far, near, white, even=True)
    for n in (280, 380, 580, 780, 980, 1080):
        y = R.y(218) + _along(far, near, tvl(n), True) * R.d(352)
        if n == 280:
            R.text(svg, 1137, 203, "280TVL", size, white, weight="normal")
        elif n == 1080:
            R.text(svg, 1137, 590, "1080", size, white, weight="normal")
        else:
            svg.text(R.x(1170), y, str(n), size, white, anchor="start", weight="normal")

    # the zone plate
    zx, zy = round(R.x(360)), round(R.y(203))
    zw, zh = round(R.x(1043)) - zx, round(R.y(587)) - zy
    if zw >= 1 and zh >= 1:
        svg.image(zx, zy, _zone_quadrant(zw, zh))

    # patches on the left: skin tone, then colour edges with a thin line
    R.rect(svg, 95, 190, 255, 247, "#f9b38f")
    for y, col in [(278, "#0000ff"), (453, "#ff0000")]:
        R.rect(svg, 95, y, 175, y + 57, black)
        R.rect(svg, 175, y, 255, y + 57, col)
        R.rect(svg, 128, y, 132, y + 57, col)
    R.rect(svg, 95, 365, 175, 422, black)
    R.rect(svg, 175, 365, 255, 422, white)
    R.rect(svg, 131, 365, 135, 422, white)
    R.rect(svg, 216, 365, 220, 422, black)
    R.rect(svg, 95, 541, 147, 598, "#ffff00")
    R.rect(svg, 147, 541, 205, 598, "#ff0000")
    R.rect(svg, 205, 541, 257, 598, "#ffff00")
    # patches on the right: diagonals and colours
    svg.line(R.x(1240), R.y(192), R.x(1297), R.y(245), white, lw)
    svg.line(R.x(1240), R.y(598), R.x(1297), R.y(543), white, lw)
    for (x, y), col in zip([(1232, 278), (1320, 278), (1232, 365), (1320, 365), (1232, 453), (1320, 453)],
                           ["#00a080", "#ff6080", "#808000", "#8080ff", "#a07800", "#6080ff"], strict=True):
        R.rect(svg, x, y, x + 73, y + 57, col)

    # bottom: chroma gratings, colour bars, grey steps
    for k, f in enumerate((1.0, 2.5, 5.0, 7.5)):
        burst(43 + 87.5 * k, 652, f, ("#0000ff", "#ffff00"))
        burst(1094 + 87.5 * k, 652, f, ("#ff0000", "#00ffff"))
    for k, f in enumerate((10.0, 12.5, 15.0, 17.5, 20.0)):
        burst(43 + 87.5 * k, 730, f, ("#0000ff", "#ffff00"), text=False)
        burst(1006 + 87.5 * k, 730, f, ("#ff0000", "#00ffff"), text=False)
    xs = edges(8, round(R.d(700)), round(R.x(350)))
    for k, col in enumerate([white, "#ffff00", "#00ffff", "#00ff00", "#ff00ff", "#ff0000", "#0000ff", black]):
        svg.rect(xs[k], R.y(630), xs[k + 1] - xs[k], R.d(27), col)
    xs = edges(12, round(R.d(526)), round(R.x(437)))
    for k in range(12):
        v = 0 if k in (0, 11) else k / 10
        svg.rect(xs[k], R.y(657), xs[k + 1] - xs[k], R.d(26), level(round(255 * v)))
    R.rect(svg, 477, 700, 923, 745, black)          # timing bar
    for k in range(9):
        x = R.x(483 + k * 54.5)
        svg.rect(x, R.y(700), lw, R.d(28 if k == 0 else 12), white)
    for k in range(6):                              # colour steps along the bottom edge
        t = k / 5
        R.rect(svg, 5 + k * 87, 752, 92 + k * 87, 770, mix("#ffff00", "#0000ff", t))
        R.rect(svg, 875 + k * 87, 752, 962 + k * 87, 770, mix("#00ffff", "#ff0000", t))

    # arrowheads at the edges
    t = R.d(16)
    for x in (307, 1093):
        _triangle(svg, R.x(x), R.y(9), t, "up", white)
        _triangle(svg, R.x(x), R.y(779), t, "down", white)
    for y in (218, 568):
        _triangle(svg, R.x(9), R.y(y), t, "left", white)
        _triangle(svg, R.x(1391), R.y(y), t, "right", white)
    return svg
