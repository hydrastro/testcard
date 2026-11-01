"""Colour patterns: reference patches, a hue sweep, and full-screen solid
colours for finding dead pixels and checking uniformity."""

import math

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
    svg = Svg(w, h)
    # At full saturation the hue circle is piecewise linear in RGB, so seven
    # gradient stops draw it exactly; the white and black fades are linear
    # mixes too, which is what alpha blending does.
    hues = ["#ff0000", "#ffff00", "#00ff00", "#00ffff", "#0000ff", "#ff00ff", "#ff0000"]
    svg.rect(0, 0, w, h, svg.gradient([(k / 6, c) for k, c in enumerate(hues)]))
    top, bottom = h / 2, h - h / 2
    svg.rect(0, 0, w, top, svg.gradient([(0, "#ffffff", 1), (1, "#ffffff", 0)], vertical=True))
    svg.rect(0, top, w, bottom, svg.gradient([(0, "#000000", 0), (1, "#000000", 1)], vertical=True))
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


def _hue(t, s=1.0):
    """The colour at hue t (0..1) and saturation s, full brightness."""
    t = (t % 1) * 6
    k = int(t)
    f = t - k
    rgb = [(1, f, 0), (1 - f, 1, 0), (0, 1, f), (0, 1 - f, 1), (f, 0, 1), (1, 0, 1 - f)][k % 6]
    return "#" + "".join(f"{round(255 * (1 - s + s * c)):02x}" for c in rgb)


@pattern("colour-wheel", "colour", "Colour wheel", label=False)
def colour_wheel(w, h, p, label):
    """A wheel of 72 hues, saturated at the rim and white in the centre, on
    mid grey, with the six primaries and secondaries marked. Look for
    hues that jump instead of flowing (banding, a limited colour space),
    a cast in the white centre, and whether the six marked colours look
    pure and equally bright as on a good reference screen."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#808080")
    cx, cy, r = w / 2, h / 2, 0.45 * min(w, h)
    n = 120
    for k in range(n):
        a0 = 2 * math.pi * (k - 0.5) / n - math.pi / 2
        a1 = a0 + 2 * math.pi / n * 1.05         # overlap, so no seams show
        svg.polygon([(cx, cy), (cx + r * math.cos(a0), cy + r * math.sin(a0)),
                     (cx + r * math.cos(a1), cy + r * math.sin(a1))], _hue(k / n))
    # white in the centre, fading out towards the rim
    gid = svg.uid("wheel")
    svg.add(f'<defs><radialGradient id="{gid}" gradientUnits="userSpaceOnUse" '
            f'cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}">'
            '<stop offset="0" stop-color="#ffffff"/>'
            '<stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient></defs>')
    svg.circle(cx, cy, r, fill=f"url(#{gid})")
    svg.circle(cx, cy, r, stroke="#000000", width=max(1, r / 150))
    names = ["R", "Y", "G", "C", "B", "M"]
    for k, name in enumerate(names):
        a = 2 * math.pi * k / 6 - math.pi / 2
        svg.text(cx + 1.08 * r * math.cos(a), cy + 1.08 * r * math.sin(a), name,
                 0.06 * r, "#000000")
    return svg


# The spectral locus: chromaticity (x, y) of each pure wavelength, CIE 1931
# 2-degree observer, from the CIE tables (rounded to four places).
LOCUS = [
    (380, 0.1741, 0.0050), (390, 0.1738, 0.0049), (400, 0.1733, 0.0048),
    (410, 0.1726, 0.0048), (420, 0.1714, 0.0051), (430, 0.1689, 0.0069),
    (440, 0.1644, 0.0109), (450, 0.1566, 0.0177), (460, 0.1440, 0.0297),
    (470, 0.1241, 0.0578), (475, 0.1096, 0.0868), (480, 0.0913, 0.1327),
    (485, 0.0687, 0.2007), (490, 0.0454, 0.2950), (495, 0.0235, 0.4127),
    (500, 0.0082, 0.5384), (505, 0.0039, 0.6548), (510, 0.0139, 0.7502),
    (515, 0.0389, 0.8120), (520, 0.0743, 0.8338), (525, 0.1142, 0.8262),
    (530, 0.1547, 0.8059), (535, 0.1929, 0.7816), (540, 0.2296, 0.7543),
    (545, 0.2658, 0.7243), (550, 0.3016, 0.6923), (555, 0.3373, 0.6589),
    (560, 0.3731, 0.6245), (565, 0.4087, 0.5896), (570, 0.4441, 0.5547),
    (575, 0.4788, 0.5202), (580, 0.5125, 0.4866), (585, 0.5448, 0.4544),
    (590, 0.5752, 0.4242), (595, 0.6029, 0.3965), (600, 0.6270, 0.3725),
    (605, 0.6482, 0.3514), (610, 0.6658, 0.3340), (615, 0.6801, 0.3197),
    (620, 0.6915, 0.3083), (625, 0.7006, 0.2993), (630, 0.7079, 0.2920),
    (640, 0.7190, 0.2809), (650, 0.7260, 0.2740), (660, 0.7300, 0.2700),
    (680, 0.7334, 0.2666), (700, 0.7347, 0.2653),
]


def _linear_srgb(x, y):
    X, Y, Z = x / y, 1.0, (1 - x - y) / y
    return (3.2406 * X - 1.5372 * Y - 0.4986 * Z,
            -0.9689 * X + 1.8758 * Y + 0.0415 * Z,
            0.0557 * X - 0.2040 * Y + 1.0570 * Z)


def _xy_colour(x, y):
    """A displayable colour for chromaticity (x, y): the most saturated
    colour sRGB has in its direction from the white point, at full
    brightness."""
    if y <= 0:
        return "#000000"
    lo, hi = 0.0, 1.0                # how far from D65 towards (x, y) is in gamut
    for _ in range(30):
        t = (lo + hi) / 2
        px, py = D65[0] + t * (x - D65[0]), D65[1] + t * (y - D65[1])
        if min(_linear_srgb(px, py)) >= 0:
            lo = t
        else:
            hi = t
    r, g, b = _linear_srgb(D65[0] + lo * (x - D65[0]), D65[1] + lo * (y - D65[1]))
    top = max(r, g, b) or 1
    enc = [c / top for c in (r, g, b)]
    enc = [12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055 for c in enc]
    return "#" + "".join(f"{round(255 * max(0, min(1, c))):02x}" for c in enc)


GAMUTS = [
    ("sRGB / Rec. 709", "#ffffff", [(0.64, 0.33), (0.30, 0.60), (0.15, 0.06)]),
    ("DCI-P3", "#ffff00", [(0.680, 0.320), (0.265, 0.690), (0.150, 0.060)]),
    ("Rec. 2020", "#00ffff", [(0.708, 0.292), (0.170, 0.797), (0.131, 0.046)]),
]
D65 = (0.3127, 0.3290)


@pattern("cie-1931", "colour", "CIE 1931 chromaticity diagram", label=False)
def cie_1931(w, h, p, label):
    """The CIE 1931 xy chromaticity diagram: the horseshoe of all colours
    the eye sees (pure spectral colours on its curved edge, labelled in
    nanometres), with the triangles of the sRGB / Rec. 709, DCI-P3 and
    Rec. 2020 colour spaces and the D65 white point. The fill is only an
    illustration: no screen can show the colours outside its own triangle,
    so they are drawn as the nearest colour it can show. A reference card
    for what "wide gamut" means, rather than a measurement."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#202020")
    size = min(0.92 * w / 0.85, 0.92 * h / 0.9)   # pixels per unit of x and y
    ox = (w - 0.8 * size) / 2 + 0.03 * size
    oy = (h + 0.88 * size) / 2

    def pt(x, y):
        return ox + x * size, oy - y * size

    locus = LOCUS
    wx, wy = pt(*D65)
    # the fill: triangles from the white point to (beyond) the edge, each a
    # gradient from white to the edge's colour, clipped to the horseshoe
    edge = [(x, y) for _, x, y in locus]
    first, last = edge[0], edge[-1]
    edge += [(last[0] + (first[0] - last[0]) * k / 12, last[1] + (first[1] - last[1]) * k / 12)
             for k in range(1, 13)]                 # the line of purples
    outline = " ".join(f"{pt(x, y)[0]:.2f},{pt(x, y)[1]:.2f}" for x, y in edge)
    svg.clip_begin(f'<polygon points="{outline}"/>')
    for (x0, y0), (x1, y1) in zip(edge, edge[1:] + edge[:1], strict=True):
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        ex, ey = pt(mx, my)
        gid = svg.uid("cie")
        svg.add(f'<defs><linearGradient id="{gid}" gradientUnits="userSpaceOnUse" '
                f'x1="{wx:.2f}" y1="{wy:.2f}" x2="{ex:.2f}" y2="{ey:.2f}">'
                f'<stop offset="0" stop-color="#ffffff"/>'
                f'<stop offset="1" stop-color="{_xy_colour(mx, my)}"/></linearGradient></defs>')

        def out(x, y):
            # past the edge, away from the white point, and a little to the sides
            return pt(D65[0] + 1.3 * (x - D65[0]), D65[1] + 1.3 * (y - D65[1]))
        dx, dy = (x1 - x0) * 0.3, (y1 - y0) * 0.3
        svg.polygon([(wx, wy), out(x0 - dx, y0 - dy), out(x1 + dx, y1 + dy)], f"url(#{gid})")
    svg.clip_end()
    # the axes and grid
    lw = max(1, min(w, h) / 600)
    for k in range(9):
        gx = k / 10
        svg.line(*pt(gx, 0), *pt(gx, 0.85), "#404040", lw)
        svg.text(pt(gx, 0)[0], pt(gx, 0)[1] + 0.025 * size, f"{gx:.1f}", 0.022 * size, "#a0a0a0")
    for k in range(10):
        gy = k / 10
        svg.line(*pt(0, gy), *pt(0.8, gy), "#404040", lw)
        svg.text(pt(0, gy)[0] - 0.03 * size, pt(0, gy)[1], f"{gy:.1f}", 0.022 * size, "#a0a0a0")
    # the spectral locus and its wavelengths
    svg.add('<polygon points="' + " ".join(f"{pt(x, y)[0]:.2f},{pt(x, y)[1]:.2f}" for _, x, y in locus)
            + f'" fill="none" stroke="#ffffff" stroke-width="{lw:.2f}" '
            f'shape-rendering="geometricPrecision"/>')
    for nm, x, y in locus:
        if nm in (460, 480, 490, 500, 520, 540, 560, 580, 600, 620, 700):
            # outwards from the white point
            dx, dy = x - D65[0], y - D65[1]
            d = math.hypot(dx, dy) or 1
            tx, ty = pt(x + 0.05 * dx / d, y + 0.05 * dy / d)
            svg.text(tx, ty, str(nm), 0.022 * size, "#e0e0e0", weight="normal")
    # gamut triangles
    for k, (name, colour, prim) in enumerate(GAMUTS):
        pts = " ".join(f"{pt(x, y)[0]:.2f},{pt(x, y)[1]:.2f}" for x, y in prim)
        svg.add(f'<polygon points="{pts}" fill="none" stroke="{colour}" '
                f'stroke-width="{2 * lw:.2f}" shape-rendering="geometricPrecision"/>')
        lx, ly = pt(0.5, 0.8 - 0.05 * k)
        svg.line(lx, ly, lx + 0.04 * size, ly, colour, 2 * lw)
        svg.text(lx + 0.05 * size, ly, name, 0.026 * size, "#e0e0e0", anchor="start")
    svg.circle(wx, wy, max(2, 0.006 * size), fill="#000000", stroke="#ffffff", width=lw)
    svg.text(wx + 0.035 * size, wy + 0.02 * size, "D65", 0.022 * size, "#000000")
    return svg
