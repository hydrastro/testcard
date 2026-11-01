"""Helpers shared by the pattern modules."""

from ..svg import Svg  # noqa: F401  (re-exported for the pattern modules)


def rgb(colour):
    return tuple(int(colour[i: i + 2], 16) for i in (1, 3, 5))


def hexc(r, g, b):
    return f"#{round(r):02x}{round(g):02x}{round(b):02x}"


def mix(a, b, t):
    """Colour a..b at t (0..1), mixed per channel in sRGB values."""
    return hexc(*(x + (y - x) * t for x, y in zip(rgb(a), rgb(b), strict=True)))


def grey(v):
    """A grey at v (0..1) of full scale."""
    v = max(0.0, min(1.0, v))
    return hexc(255 * v, 255 * v, 255 * v)


def level(n):
    """A grey at code value n (0..255)."""
    return hexc(n, n, n)


def label_colour(p):
    return "#ffffff" if p.classic else p["text"]


def caption(svg, p, label, cx, cy, height, min_width=0):
    """A black box with the label in it, centred on (cx, cy)."""
    if not label:
        return
    width = max(min_width, (len(label) * 0.62 + 1.4) * height * 0.62)
    svg.rect(cx - width / 2, cy - height / 2, width, height, "#000000")
    svg.text(cx, cy, label, 0.62 * height, label_colour(p))


def grid_lines(svg, w, h, u, colour, cx, cy, width=None):
    """A square grid of size u, lined up on (cx, cy)."""
    lw = width or max(1, u / 40)
    x = cx % u
    while x <= w:
        svg.line(x, 0, x, h, colour, lw)
        x += u
    y = cy % u
    while y <= h:
        svg.line(0, y, w, y, colour, lw)
        y += u


def edges(n, total, start=0):
    """n + 1 whole-pixel boundaries splitting `total` pixels into n parts."""
    return [start + round(k * total / n) for k in range(n + 1)]
