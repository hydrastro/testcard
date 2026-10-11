"""Geometry, alignment and cropping."""

from ..registry import pattern
from ._common import Svg, caption, edges


def _lattice(w, h, rows=9):
    """Line positions for a crosshatch with square-ish cells: the first and
    last lines on the edges of the picture."""
    cols = max(2, round(rows * w / h))
    lw = max(1, round(h / 540))
    return edges(cols, w - lw), edges(rows, h - lw), lw


@pattern("crosshatch", "geometry", "Crosshatch (convergence)")
def crosshatch(w, h, p, label):
    """Thin white lines on black, with square cells and lines on all four
    edges. Lines must be straight (geometry, keystone), white without
    coloured fringes (convergence on CRTs and projectors, lateral chromatic
    aberration on lenses) and evenly spaced (linearity)."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#000000")
    xs, ys, lw = _lattice(w, h)
    for x in xs:
        svg.rect(x, 0, lw, h, "#ffffff")
    for y in ys:
        svg.rect(0, y, w, lw, "#ffffff")
    caption(svg, p, label, w / 2, h * 0.5 - (ys[1] - ys[0]) / 2, (ys[1] - ys[0]) * 0.6)
    return svg


@pattern("dots", "geometry", "Dot grid (convergence and focus)", label=False)
def dots(w, h, p, label):
    """Small white dots on black where the crosshatch lines would cross.
    Each dot should be a sharp white point everywhere on the screen: blur
    shows focus problems, coloured edges show convergence errors."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#000000")
    xs, ys, lw = _lattice(w, h)
    d = max(1, round(h / 360))
    for x in xs:
        for y in ys:
            svg.rect(min(max(0, x + lw // 2 - d // 2), w - d), min(max(0, y + lw // 2 - d // 2), h - d),
                     d, d, "#ffffff")
    return svg


@pattern("aspect", "geometry", "Aspect ratio (circles and squares)")
def aspect(w, h, p, label):
    """A large circle, a smaller one, and four squares. If the display
    stretches the picture, the circles become ovals and the squares
    rectangles: measure them with a ruler if in doubt. The thin frame
    shows where a 4:3 picture sits on a wider screen."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#000000")
    cx, cy, lw = w / 2, h / 2, max(1, round(h / 400))
    svg.circle(cx, cy, 0.45 * h, stroke="#ffffff", width=lw)
    svg.circle(cx, cy, 0.225 * h, stroke="#ffffff", width=lw)
    svg.rect(round(cx) - lw // 2, round(0.05 * h), lw, round(0.9 * h), "#808080")
    svg.rect(round(cx - 0.45 * h), round(cy) - lw // 2, round(0.9 * h), lw, "#808080")
    s, m = round(0.2 * h), round(0.04 * h)
    for x in (m, w - m - s):
        for y in (m, h - m - s):
            svg.frame(x, y, s, s, "#ffffff", lw)
    if w * 3 > h * 4:
        fw = round(h * 4 / 3)
        svg.frame((w - fw) // 2, 0, fw, h, "#404040", 1)
    caption(svg, p, label, cx, cy + 0.33 * h, 0.06 * h)
    return svg


@pattern("safe-areas", "geometry", "Safe areas (EBU R95)")
def safe_areas(w, h, p, label):
    """The safe areas of EBU R95: action safe (93%, yellow) and graphics or
    title safe (90%, green), plus, on wide pictures, the central 4:3 area
    and its graphics safe area (cyan). The red line is the edge of the
    picture. Use it to place subtitles, overlays and on-screen text where
    every TV shows them."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#202020")
    lw = max(1, round(h / 540))
    size = max(8, h * 0.022)

    def area(fx, fy, x0, wide, colour, name, corner):
        x, y = x0 + round(wide * fx), round(h * fy)
        ww, hh = wide - 2 * round(wide * fx), h - 2 * y
        svg.frame(x, y, ww, hh, colour, lw)
        tx = x + lw + size * 0.4 if corner[1] == "l" else x + ww - lw - size * 0.4
        ty = y + lw + size * 0.8 if corner[0] == "t" else y + hh - lw - size * 0.8
        svg.text(tx, ty, name, size, colour, anchor="start" if corner[1] == "l" else "end",
                 weight="normal")

    svg.frame(0, 0, w, h, "#ff3030", lw)
    area(0.035, 0.035, 0, w, "#ffd000", "action safe 93%", "tl")
    area(0.05, 0.05, 0, w, "#30d030", "graphics safe 90%", "bl")
    if w * 3 > h * 4 * 1.05:
        fw = round(h * 4 / 3)
        x0 = (w - fw) // 2
        svg.frame(x0, 0, fw, h, "#30c0d0", lw)
        area(0.05, 0.05, x0, fw, "#30c0d0", "4:3 graphics safe", "tr")
    cx, cy, c = w // 2, h // 2, round(h * 0.03)
    svg.rect(cx - c, cy, 2 * c, lw, "#ffffff")
    svg.rect(cx, cy - c, lw, 2 * c, "#ffffff")
    caption(svg, p, label, w / 2, h * 0.75, h * 0.06)
    return svg


@pattern("overscan", "geometry", "Overscan (cropping)")
def overscan(w, h, p, label):
    """Frames at 1% to 10% in from each edge, numbered on the left and
    right. The smallest number you can see on each side is how much the
    display crops there; 0 means the whole picture is visible. TVs often
    crop 2-5% ("overscan"); look for a "just scan", "screen fit" or "1:1"
    setting."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#000000")
    lw = max(1, round(h / 540))
    for k in range(11):
        x, y = round(w * k / 100), round(h * k / 100)
        svg.frame(x, y, w - 2 * x, h - 2 * y, "#ffffff" if k % 5 == 0 else "#808080", lw)
        if k < 10:
            band = w / 100
            size = min(band * 0.75, h * 0.03)
            for side in (x + band / 2 + lw / 2, w - x - band / 2 - lw / 2):
                svg.text(side, h / 2, str(k), size, "#ffff00" if k % 5 == 0 else "#c0c0c0")
    svg.text(w / 2, h * 0.42, "the first number you can see on each side",
             max(6, h * 0.025), "#ffffff", weight="normal")
    svg.text(w / 2, h * 0.47, "is the overscan (cropping) on that side, in %",
             max(6, h * 0.025), "#ffffff", weight="normal")
    caption(svg, p, label, w / 2, h * 0.6, h * 0.06)
    return svg


@pattern("border", "geometry", "Pixel border (1:1 mapping)", label=False)
def border(w, h, p, label):
    """One-pixel frames on the outermost pixels: white at the very edge, red
    2 pixels in, green 4, blue 6, with arrows pointing at the corners. All
    four lines must be visible and sharp on every side; if the white one is
    missing the display crops, if the lines are blurred or uneven it scales
    instead of mapping pixels 1:1."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#000000")
    for k, colour in enumerate(["#ffffff", "#ff0000", "#00ff00", "#0000ff"]):
        svg.frame(2 * k, 2 * k, w - 4 * k, h - 4 * k, colour, 1)
    a = max(6, round(h / 16))
    m = 12
    for sx, sy in [(1, 1), (-1, 1), (1, -1), (-1, -1)]:
        x0, y0 = (m if sx > 0 else w - m), (m if sy > 0 else h - m)
        svg.polygon([(x0, y0), (x0 + sx * a, y0), (x0, y0 + sy * a)], "#ffffff")
    size = max(6, h * 0.025)
    svg.text(w / 2, h / 2 - size, f"{w}x{h}", size * 1.6, "#ffffff")
    svg.text(w / 2, h / 2 + size, "white, red, green and blue lines on every side",
             size, "#c0c0c0", weight="normal")
    return svg


@pattern("ruler", "geometry", "Pixel rulers", label=False)
def ruler(w, h, p, label):
    """Rulers along all four edges, in pixels: a tick every 10 pixels,
    longer every 50, numbered every 100. Read off how many pixels are
    cropped, measure window or panel sizes, or check that a scaled output
    keeps its proportions."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#000000")
    size = 10 if h >= 400 else 7

    def tick(pos, length, along_x):
        colour = "#ffffff" if length > 8 else "#a0a0a0"
        if along_x:
            svg.rect(pos, 0, 1, length, colour)
            svg.rect(pos, h - length, 1, length, colour)
        else:
            svg.rect(0, pos, length, 1, colour)
            svg.rect(w - length, pos, length, 1, colour)

    for along_x, total in ((True, w), (False, h)):
        for pos in range(0, total, 10):
            length = 16 if pos % 100 == 0 else 9 if pos % 50 == 0 else 4
            tick(pos, length, along_x)
            if pos % 100 == 0 and pos:
                if along_x:
                    svg.text(pos, 16 + size, str(pos), size, "#ffff00", weight="normal")
                    svg.text(pos, h - 16 - size, str(pos), size, "#ffff00", weight="normal")
                else:
                    svg.text(18, pos, str(pos), size, "#ffff00", anchor="start", weight="normal")
                    svg.text(w - 18, pos, str(pos), size, "#ffff00", anchor="end", weight="normal")
    svg.rect(w // 2, h // 2 - 20, 1, 41, "#808080")
    svg.rect(w // 2 - 20, h // 2, 41, 1, "#808080")
    svg.text(w / 2, h / 2 + 34, f"{w}x{h}", max(10, h * 0.03), "#ffffff")
    return svg




@pattern("ball-chart", "geometry", "Ball chart (linearity)")
def ball_chart(w, h, p, label):
    """Rows of equal white circles on black, the linearity chart of CRT
    service manuals. Every circle should be round and the same size all
    over the screen: circles that grow towards one side show non-linear
    scanning (CRT) or a lens that stretches the edges (projector)."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#000000")
    rows = 7
    pitch = h / rows
    cols = max(1, round(w / pitch))
    pw = w / cols
    r = 0.42 * min(pitch, pw)
    lw = max(1, h / 540)
    for i in range(cols):
        for j in range(rows):
            x, y = (i + 0.5) * pw, (j + 0.5) * pitch
            svg.circle(x, y, r, stroke="#ffffff", width=2 * lw)
            svg.line(x - r * 0.25, y, x + r * 0.25, y, "#ffffff", lw)
            svg.line(x, y - r * 0.25, x, y + r * 0.25, "#ffffff", lw)
    caption(svg, p, label, w / 2, h / 2, pitch * 0.35)
    return svg


@pattern("keystone", "geometry", "Keystone and alignment (projectors)")
def keystone(w, h, p, label):
    """Nested rectangles at 100%, 90%, 75% and 50% of the picture, the two
    diagonals and the centre lines. For projectors: the outer rectangle
    must be a rectangle on the wall (no keystone), touch the screen's
    edges (size and position), and the diagonals must cross exactly on
    the centre lines."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#000000")
    lw = max(1, round(h / 360))
    for f, colour in [(1.0, "#ffffff"), (0.9, "#ffff00"), (0.75, "#00ffff"), (0.5, "#ff00ff")]:
        fw, fh = round(w * f), round(h * f)
        svg.frame((w - fw) // 2, (h - fh) // 2, fw, fh, colour, lw)
    svg.line(0, 0, w, h, "#ffffff", lw)
    svg.line(w, 0, 0, h, "#ffffff", lw)
    svg.rect(w // 2 - lw // 2, 0, lw, h, "#808080")
    svg.rect(0, h // 2 - lw // 2, w, lw, "#808080")
    for f in (0.9, 0.75, 0.5):
        svg.text(w * (1 - f) / 2 + 0.02 * h, h * (1 - f) / 2 + 0.035 * h,
                 f"{round(f * 100)}%", 0.03 * h, "#ffffff", anchor="start")
    caption(svg, p, label, w / 2, h * 0.62, h * 0.05)
    return svg
