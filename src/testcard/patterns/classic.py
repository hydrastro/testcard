"""More classic full cards: original drawings of the layouts of the RCA
monoscope, BBC Test Card F and the SMPTE RP 133 medical display pattern.
No photographs or artwork: where the real card has a picture, these have
a geometric figure of their own."""

import math

from ..registry import pattern
from ._common import Svg, edges, level, mix


def _wedge(svg, x0, y0, x1, y1, lines, spread_far, spread_near, colour, lw, vertical):
    """A resolution wedge: `lines` lines that converge from (x0, y0), where
    they are spread_far apart, to (x1, y1), where they are spread_near
    apart. Where they blur together is the resolution limit."""
    for k in range(lines):
        t = k - (lines - 1) / 2
        if vertical:
            svg.line(x0 + t * spread_far, y0, x1 + t * spread_near, y1, colour, lw)
        else:
            svg.line(x0, y0 + t * spread_far, x1, y1 + t * spread_near, colour, lw)


def _emblem(svg, cx, cy, r, light, dark):
    """The centre of the monoscope: a bullseye in a ring of eight grey
    steps (instead of the real card's portrait)."""
    steps = 8
    for k in range(steps):
        a0 = 2 * math.pi * k / steps - math.pi / 2
        a1 = a0 + 2 * math.pi / steps
        pts = [(cx, cy)] + [(cx + r * math.cos(a0 + (a1 - a0) * i / 8),
                             cy + r * math.sin(a0 + (a1 - a0) * i / 8)) for i in range(9)]
        svg.polygon(pts, mix(dark, light, k / (steps - 1)))
    svg.circle(cx, cy, r * 0.62, fill=dark)
    for k, f in enumerate([0.52, 0.40, 0.28, 0.16]):
        svg.circle(cx, cy, r * f, fill=light if k % 2 == 0 else dark)
    lw = max(1, r / 60)
    svg.line(cx - r, cy, cx + r, cy, light, lw)
    svg.line(cx, cy - r, cx, cy + r, light, lw)
    svg.circle(cx, cy, r, stroke=light, width=lw)


@pattern("rca-monoscope", "broadcast", "RCA-style monoscope (Indian-head layout)", palette=True)
def rca_monoscope(w, h, p, label):
    """The layout of the 1939 RCA monoscope card, the "Indian head" of early
    American television: a big circle with concentric rings, resolution
    wedges converging on the centre from all four sides, diagonal lines,
    and four corner circles. The real card's centre is a drawing of a
    chief's head; this one has a bullseye in a ring of eight grey steps.

    Read the resolution where the wedge lines merge (the numbers are the
    TV lines they resolve on a 480-line picture, scaled to this one); the
    circles show the aspect ratio and linearity, the grey ring the
    greyscale, the corner circles the focus and resolution at the edges.
    The label goes in the box under the top wedge."""
    svg = Svg(w, h)
    light, dark = p["light"], p["dark"]
    svg.rect(0, 0, w, h, p["bg"])
    cx, cy = w / 2, h / 2
    r = 0.44 * h
    lw = max(1, h / 480)
    # diagonals from the corners to the big circle
    for fx, fy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        d = math.hypot(w / 2, h / 2)
        ux, uy = fx * (w / 2) / d, fy * (h / 2) / d
        svg.line(cx + ux * r, cy + uy * r, cx + ux * d, cy + uy * d, light, lw)
    # four corner circles with fine radial lines (edge focus)
    cr = 0.11 * h
    for fx, fy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        qx = cx + fx * (w / 2 - 1.25 * cr)
        qy = cy + fy * (h / 2 - 1.25 * cr)
        if abs(qx - cx) < r + cr:          # no room beside the big circle
            continue
        svg.circle(qx, qy, cr, fill=dark, stroke=light, width=lw)
        for k in range(24):
            a = 2 * math.pi * k / 24
            svg.line(qx + 0.25 * cr * math.cos(a), qy + 0.25 * cr * math.sin(a),
                     qx + 0.92 * cr * math.cos(a), qy + 0.92 * cr * math.sin(a), light, lw)
    # the big circle and its rings
    svg.circle(cx, cy, r, fill=mix(p["bg"], dark, 0.35), stroke=light, width=2 * lw)
    for f in (0.86, 0.72):
        svg.circle(cx, cy, r * f, stroke=light, width=lw)
    # resolution wedges: from the circle towards the centre, lines closer and closer
    scale = h / 480
    near, far = 0.22 * r, 0.95 * r
    for side in (-1, 1):
        _wedge(svg, cx + side * far, cy, cx + side * near, cy, 5, 0.06 * r, 0.012 * r,
               light, lw, vertical=False)
        _wedge(svg, cx, cy + side * far, cx, cy + side * near, 5, 0.06 * r, 0.012 * r,
               light, lw, vertical=True)
    # TV-line numbers along the wedges: above the right one, below the left
    # one, left of the top one, right of the bottom one
    size = max(1, 0.028 * h)
    for k, n in enumerate([150, 200, 250, 300]):
        t = 0.88 - 0.16 * k
        value = str(round(n * scale))
        svg.text(cx + t * r, cy - 0.1 * r, value, size, light)
        svg.text(cx - t * r, cy + 0.1 * r, value, size, light)
        svg.text(cx + 0.1 * r, cy + t * r, value, size, light, anchor="start")
        svg.text(cx - 0.1 * r, cy - t * r, value, size, light, anchor="end")
    _emblem(svg, cx, cy, 0.2 * r, light, dark)
    # label box above the emblem, size below it
    if label:
        svg.rect(cx - 0.3 * r, cy - 0.345 * r, 0.6 * r, 0.09 * r, dark)
        svg.text(cx, cy - 0.3 * r, label, 0.06 * r, p["text"])
    svg.rect(cx - 0.2 * r, cy + 0.255 * r, 0.4 * r, 0.09 * r, dark)
    svg.text(cx, cy + 0.3 * r, f"{w}x{h}", 0.06 * r, light)
    return svg


@pattern("test-card-f", "broadcast", "Test Card F-style frame (no photo)", palette=True)
def test_card_f(w, h, p, label):
    """The frame of BBC Test Card F, the longest-running card in British
    television: castellations around the edge, frequency gratings on the
    left, grey steps on the right and colour patches at the top. The real
    card's photograph is replaced by a colour wheel in a square frame.

    The castellations show overscan and geometry; the gratings (finer
    downwards) the sharpness; the grey steps the levels; the wheel's
    colours and the white and black of its frame the colour balance."""
    svg = Svg(w, h)
    light, dark = p["light"], p["dark"]
    svg.rect(0, 0, w, h, p["bg"])
    u = h / 16
    # castellations along all four edges
    xs = edges(max(1, round(w / u)), w)
    ys = edges(16, h)
    for i in range(len(xs) - 1):
        for j in (0, len(ys) - 2):
            svg.rect(xs[i], ys[j], xs[i + 1] - xs[i], ys[j + 1] - ys[j], light if (i + j) % 2 else dark)
    for j in range(1, len(ys) - 2):
        for i in (0, len(xs) - 2):
            svg.rect(xs[i], ys[j], xs[i + 1] - xs[i], ys[j + 1] - ys[j], light if (i + j) % 2 else dark)
    # the picture area
    side = min(10 * u, w - 8 * u)
    if side <= 0:
        return svg
    px, py = (w - side) / 2, 3 * u
    # colour patches across the top
    bw = side / len(p["bars"])
    for k, col in enumerate(p["bars"]):
        svg.rect(px + k * bw, 1.5 * u, bw + 0.5, u, col)
    # gratings on the left: six bands, finer downwards
    gx, gw = 1.5 * u, max(1, px - 2.5 * u)
    band = side / 6
    for k in range(6):
        y = py + k * band
        svg.rect(gx, y, gw, band, dark)
        period = max(2, round(u / (0.8 + 0.9 * k)))
        x = round(gx)
        while x + period / 2 <= gx + gw:
            svg.rect(x, y, period / 2, band, light)
            x += period
    # grey steps on the right, white at the top
    rx = px + side + u
    rw = max(1, w - 1.5 * u - rx)
    for k in range(6):
        svg.rect(rx, py + k * band, rw, band + 0.5, mix(light, dark, k / 5))
    # the picture: a colour wheel in a white frame with a black inner line
    svg.rect(px, py, side, side, light)
    svg.rect(px + 0.03 * side, py + 0.03 * side, 0.94 * side, 0.94 * side, dark)
    svg.rect(px + 0.05 * side, py + 0.05 * side, 0.9 * side, 0.9 * side, p["bg"])
    wx, wy, wr = px + side / 2, py + side / 2, 0.38 * side
    n = 36
    for k in range(n):
        a0 = 2 * math.pi * k / n
        a1 = a0 + 2 * math.pi / n + 0.01
        hue = k / n
        svg.polygon([(wx, wy), (wx + wr * math.cos(a0), wy + wr * math.sin(a0)),
                     (wx + wr * math.cos(a1), wy + wr * math.sin(a1))], _hue(hue))
    svg.circle(wx, wy, wr * 0.35, fill=light)
    svg.circle(wx, wy, wr, stroke=dark, width=max(1, side / 200))
    if label:
        svg.rect(px + 0.2 * side, py + side + 0.6 * u, 0.6 * side, 0.9 * u, dark)
        svg.text(px + side / 2, py + side + 1.05 * u, label, 0.55 * u, p["text"])
    svg.text(wx, wy, f"{w}x{h}", 0.07 * side, dark)
    return svg


def _hue(t):
    """A fully saturated colour at hue t (0..1), as #rrggbb."""
    t = (t % 1) * 6
    k = int(t)
    f = t - k
    r, g, b = [(1, f, 0), (1 - f, 1, 0), (0, 1, f), (0, 1 - f, 1), (f, 0, 1), (1, 0, 1 - f)][k % 6]
    return f"#{round(255 * r):02x}{round(255 * g):02x}{round(255 * b):02x}"


def _bars(svg, x, y, size, period, vertical, low, high):
    """A square of lines `period` pixels apart, half of them `high`."""
    x, y, size = round(x), round(y), round(size)
    svg.rect(x, y, size, size, low)
    half = max(1, period // 2)
    for k in range(0, size, period):
        if vertical:
            svg.rect(x + k, y, min(half, size - k), size, high)
        else:
            svg.rect(x, y + k, size, min(half, size - k), high)


def _resolution(svg, cx, cy, s, contrast):
    """RP 133's resolution patch: lines one, two and three pixels wide,
    horizontal and vertical, at full and at low contrast."""
    lo, hi = (level(0), level(255)) if contrast else (level(122), level(133))
    cell = max(2, round(s / 3))
    x0, y0 = round(cx - 1.5 * cell), round(cy - cell)
    for k, period in enumerate((2, 4, 6)):
        _bars(svg, x0 + k * cell, y0, cell, period, True, lo, hi)
        _bars(svg, x0 + k * cell, y0 + cell, cell, period, False, lo, hi)


@pattern("smpte-rp133", "broadcast", "SMPTE RP 133-style medical display pattern", label=False)
def smpte_rp133(w, h, p, label):
    """The layout of SMPTE RP 133, the pattern radiology departments used for
    decades to check their displays: a 50% grey background with a grid,
    eleven patches from 0% to 100% in a ring, a black square with a 5% patch
    inside and a white square with a 95% patch inside, and resolution
    patches (lines one, two and three pixels wide, at full and at low
    contrast) in the centre and the four corners.

    The 5% and 95% patches must be visible inside their squares (black and
    white level); each grey patch must look different from its neighbours
    (greyscale); the resolution patches must be equally sharp in the
    corners and the centre, with the low-contrast lines still visible."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, level(128))
    u = min(w, h) / 10
    # the grid, lines on the centre
    lw = max(1, round(h / 540))
    for x in edges(10, w - lw):
        svg.rect(x, 0, lw, h, level(180))
    for y in edges(10, h - lw):
        svg.rect(0, y, w, lw, level(180))
    cx, cy = w / 2, h / 2
    # eleven grey patches round the centre, 0% at the top, clockwise
    ring = 3.2 * u
    for k in range(11):
        a = 2 * math.pi * k / 11 - math.pi / 2
        x, y = cx + ring * math.cos(a), cy + ring * math.sin(a)
        s = 0.8 * u
        x0, y0, side = round(x - s / 2), round(y - s / 2), round(s)
        svg.rect(x0 - lw, y0 - lw, side + 2 * lw, side + 2 * lw, level(90))   # so 50% shows
        svg.rect(x0, y0, side, side, level(round(255 * k / 10)))
    # black with 5%, white with 95%
    s = 1.4 * u
    svg.rect(round(cx - 1.6 * u), round(cy - s / 2), round(s), round(s), level(0))
    svg.rect(round(cx - 1.6 * u + s / 3), round(cy - s / 6), round(s / 3), round(s / 3), level(13))
    svg.rect(round(cx + 0.2 * u), round(cy - s / 2), round(s), round(s), level(255))
    svg.rect(round(cx + 0.2 * u + s / 3), round(cy - s / 6), round(s / 3), round(s / 3), level(242))
    # resolution patches: centre (above the squares) and corners
    rs = 0.9 * u
    _resolution(svg, cx, cy - 1.45 * u, rs, True)
    _resolution(svg, cx, cy + 1.45 * u, rs, False)
    m = 0.9 * u
    for x in (m, w - m):
        for y in (m, h - m):
            _resolution(svg, x, y, rs, True)
    return svg
