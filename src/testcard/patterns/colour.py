"""Colour patterns: reference patches, a hue sweep, and full-screen solid
colours for finding dead pixels and checking uniformity."""

import colorsys

from ..raster import Raster
from ..registry import pattern
from ._common import Svg, caption

# The 24 patches of the classic photographic colour reference chart, as
# approximate sRGB values (from published spectral measurements; they
# vary a little between sources and chart batches). Row by row.
PATCHES = [
    ("dark skin", "#735244"), ("light skin", "#c29682"), ("blue sky", "#627a9d"),
    ("foliage", "#576c43"), ("blue flower", "#8580b1"), ("bluish green", "#67bdaa"),
    ("orange", "#d67e2c"), ("purplish blue", "#505ba6"), ("moderate red", "#c15a63"),
    ("purple", "#5e3c6c"), ("yellow green", "#9dbc40"), ("orange yellow", "#e0a32e"),
    ("blue", "#383d96"), ("green", "#469449"), ("red", "#af363c"),
    ("yellow", "#e7c71f"), ("magenta", "#bb5695"), ("cyan", "#0885a1"),
    ("white", "#f3f3f2"), ("neutral 8", "#c8c8c8"), ("neutral 6.5", "#a0a0a0"),
    ("neutral 5", "#7a7a79"), ("neutral 3.5", "#555555"), ("black", "#343434"),
]


@pattern("patches24", "colour", "24 reference colour patches")
def patches24(w, h, p, label):
    """The 24 patches of the classic photographic colour chart (skin tones,
    sky, foliage, primaries, a neutral row), as approximate sRGB values.
    Compare the screen with a printed chart under daylight, or two screens
    side by side: skin tones and the neutral row show colour casts first."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#202020")
    cell = min(w / 6.6, h / (4.6 if not label else 5.3))
    s, gap = cell * 0.86, cell * 0.14
    x0 = (w - 6 * cell + gap) / 2
    y0 = (h - 4 * cell + gap) / 2 - (0.35 * cell if label else 0)
    for k, (_name, colour) in enumerate(PATCHES):
        row, col = divmod(k, 6)
        svg.rect(round(x0 + col * cell), round(y0 + row * cell), round(s), round(s), colour)
    caption(svg, p, label, w / 2, y0 + 4 * cell + 0.3 * cell, 0.4 * cell)
    return svg


@pattern("hue-sweep", "colour", "Hue sweep", label=False)
def hue_sweep(w, h, p, label):
    """Every hue from left to right, fading to white at the top and to
    black at the bottom. Look for bands, jumps or hues that bunch together
    (a gamut or colour-management problem), and for posterised steps near
    black and white."""
    columns = [tuple(round(255 * c) for c in colorsys.hsv_to_rgb(x / w, 1, 1)) for x in range(w)]
    base = bytes(c for pixel in columns for c in pixel)
    rows, half = [], max(1, h / 2)
    for y in range(h):
        if y < h / 2:                     # white -> colour
            t, toward = y / half, 255
        else:                             # colour -> black
            t, toward = 1 - (y - h / 2) / half, 0
        table = bytes(max(0, min(255, round(v * t + toward * (1 - t)))) for v in range(256))
        rows.append(base.translate(table))
    svg = Svg(w, h)
    svg.set_raster(Raster(w, h, rows))
    return svg


def _solid(name, colour, title):
    def draw(w, h, p, label):
        svg = Svg(w, h)
        svg.rect(0, 0, w, h, colour)
        return svg
    draw.__name__ = name.replace("-", "_")
    draw.__doc__ = (f"The whole screen {title}. " + {
        "black": "Lit pixels (stuck on) show as dots. Also shows backlight bleed and "
                 "glow at the edges: look in a dark room.",
        "white": "Dark pixels (dead) show as dots; dust and uneven brightness show too.",
        "grey": "Uniformity: on a good panel the whole screen is one even grey, without "
                "darker corners, clouds or coloured tints.",
    }.get(name.split("-")[1], "Pixels stuck in another colour, or with one subpixel "
                             "dead, show as dots. Also shows tints and uneven colour."))
    return pattern(name, "colour", f"Solid {title}", label=False)(draw)


for _name, _colour, _title in [
    ("solid-black", "#000000", "black"), ("solid-white", "#ffffff", "white"),
    ("solid-grey", "#808080", "grey (50%)"), ("solid-red", "#ff0000", "red"),
    ("solid-green", "#00ff00", "green"), ("solid-blue", "#0000ff", "blue"),
    ("solid-cyan", "#00ffff", "cyan"), ("solid-magenta", "#ff00ff", "magenta"),
    ("solid-yellow", "#ffff00", "yellow"),
]:
    _solid(_name, _colour, _title)
