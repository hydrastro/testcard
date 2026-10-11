"""Sharpness, resolution and scaling."""

import math

from ..raster import Raster
from ..registry import pattern
from ._common import Svg, caption, edges, level

WHITE, BLACK = (255, 255, 255), (0, 0, 0)


@pattern("zoneplate", "sharpness", "Zone plate", label=False)
def zoneplate(w, h, p, label):
    """A circular zone plate: rings whose frequency rises from the centre
    and reaches the finest a display can show (one pixel on, one off) at
    the top and bottom edges. A perfect chain shows smooth rings all the
    way out; scaling, compression or sharpening show up as extra rings,
    moire circles away from the centre, or a grey smear where detail is
    lost."""
    radius = max(1.0, h / 2)
    cx, cy = (w - 1) / 2, (h - 1) / 2
    n = 4096
    # phase = pi r^2 / (2 radius): local frequency r / (2 radius) cycles/pixel
    table = bytes(round(127.5 + 127.5 * math.cos(2 * math.pi * i / n)) for i in range(n))
    scale = n / (4 * radius)
    dx2 = [(x - cx) ** 2 for x in range(w)]
    rows = []
    for y in range(h):
        dy2 = (y - cy) ** 2
        line = bytes(table[int((d + dy2) * scale) & (n - 1)] for d in dx2)
        rgb = bytearray(3 * w)
        rgb[0::3] = rgb[1::3] = rgb[2::3] = line
        rows.append(bytes(rgb))
    svg = Svg(w, h)
    svg.set_raster(Raster(w, h, rows))
    return svg


def _star(svg, cx, cy, radius, spokes, lw):
    svg.clip_begin(f'<circle cx="{cx}" cy="{cy}" r="{radius}"/>')
    for i in range(spokes):
        a0 = 2 * math.pi * i / spokes
        a1 = a0 + math.pi / spokes
        far = radius * 1.2
        svg.polygon([(cx, cy), (cx + far * math.cos(a0), cy + far * math.sin(a0)),
                     (cx + far * math.cos(a1), cy + far * math.sin(a1))], "#000000")
    svg.clip_end()
    svg.circle(cx, cy, radius, stroke="#000000", width=lw)


@pattern("siemens-star", "sharpness", "Siemens stars", label=False)
def siemens_star(w, h, p, label):
    """A large Siemens star in the middle and a small one in each corner:
    black and white spokes that get finer towards the centre. The blurred
    grey disc at the centre shows the resolution limit: the smaller it is,
    the sharper the picture. Compare the corner stars with the centre one
    to see whether a projector or lens is sharp everywhere; elliptical or
    off-centre blur means astigmatism or a tilted lens."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#ffffff")
    lw = max(1, h / 500)
    _star(svg, w / 2, h / 2, 0.45 * h, 36, lw)
    r, m = 0.12 * h, 0.15 * h
    if w > 2 * (0.45 * h + 2 * r):
        for x in (m, w - m):
            for y in (m, h - m):
                _star(svg, x, y, r, 24, lw)
    return svg


FREQUENCIES = [0.05, 0.1, 0.2, 0.3, 0.4, 0.5]


@pattern("multiburst", "sharpness", "Multiburst", label=False)
def multiburst(w, h, p, label):
    """White and black reference flags, then six bursts of sine waves from
    0.05 to 0.5 cycles per pixel (0.5 is one pixel light, one dark). Every
    burst should have the same contrast as the flags; bursts that fade out
    show where detail is lost (scaling, chroma subsampling, analogue
    links), bursts brighter or darker than the others show sharpening or
    filtering."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, level(128))
    row = [(128, 128, 128)] * w
    for x in range(round(0.02 * w), round(0.07 * w)):
        row[x] = WHITE
    for x in range(round(0.07 * w), round(0.12 * w)):
        row[x] = BLACK
    span = 0.86 * w / len(FREQUENCIES)
    for i, f in enumerate(FREQUENCIES):
        x0 = round(0.12 * w + i * span + 0.05 * span)
        x1 = round(0.12 * w + (i + 1) * span - 0.05 * span)
        for x in range(x0, min(x1, w)):
            v = round(127.5 + 127.5 * math.cos(2 * math.pi * f * (x - x0)))
            row[x] = (v, v, v)
        size = min(h * 0.04, span * 0.25)
        svg.text((x0 + x1) / 2, h * 0.8, f"{f:g}", size, "#000000")
    y0, y1 = round(0.12 * h), round(0.72 * h)
    if y1 > y0:
        svg.image(0, y0, Raster.from_row(w, y1 - y0, row))
    svg.text(w / 2, h * 0.88, "cycles per pixel", min(h * 0.03, w * 0.03), "#303030",
             weight="normal")
    return svg


@pattern("checkerboard", "sharpness", "Checkerboard", label=False)
def checkerboard(w, h, p, label):
    """Square black and white cells, eight from top to bottom, centred on
    the picture. Edges should be straight and sharp, cells square and the
    same size everywhere; dark halos next to white cells mean sharpening."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#000000")
    s = h / 8
    cx, cy = w / 2, h / 2
    nx, ny = math.ceil(cx / s) + 1, 5
    for i in range(-nx, nx):
        for j in range(-ny, ny):
            if (i + j) % 2 == 0:
                x0, x1 = round(cx + i * s), round(cx + (i + 1) * s)
                y0, y1 = round(cy + j * s), round(cy + (j + 1) * s)
                x0, x1, y0, y1 = max(0, x0), min(w, x1), max(0, y0), min(h, y1)
                svg.rect(x0, y0, x1 - x0, y1 - y0, "#ffffff")
    return svg


@pattern("ansi-contrast", "sharpness", "ANSI contrast (4x4)", label=False)
def ansi_contrast(w, h, p, label):
    """The 4x4 checkerboard of the ANSI contrast measurement: measure the
    light from the centre of each of the 8 white and 8 black rectangles
    with a meter; the ratio of the two averages is the ANSI contrast. It is
    lower than full-on/full-off contrast because light from the white areas
    spills into the black ones (projector optics, room, panel glow)."""
    svg = Svg(w, h)
    xs, ys = edges(4, w), edges(4, h)
    for i in range(4):
        for j in range(4):
            svg.rect(xs[i], ys[j], xs[i + 1] - xs[i], ys[j + 1] - ys[j],
                     "#ffffff" if (i + j) % 2 == 0 else "#000000")
    return svg


@pattern("pixel-checkerboard", "sharpness", "1-pixel checkerboard", label=False)
def pixel_checkerboard(w, h, p, label):
    """Alternating black and white pixels. At 1:1 it looks like an even,
    slightly shimmering grey; any scaling makes moire patterns, stripes or a
    blurry flat grey, so this is the quickest check that the output really
    is the panel's native resolution. Also shows inversion flicker on some
    LCDs."""
    svg = Svg(w, h)
    svg.set_raster(Raster.tiled(w, h, [[WHITE, BLACK], [BLACK, WHITE]]))
    return svg


@pattern("pixel-lines", "sharpness", "1- and 2-pixel lines", label=False)
def pixel_lines(w, h, p, label):
    """Four quadrants: vertical lines 1 pixel wide (top left), horizontal
    1-pixel lines (top right), and the same 2 pixels wide (bottom). All four
    must be crisp, with equal contrast; vertical lines that blur while
    horizontal ones stay sharp point to horizontal scaling or a poor analogue
    (VGA) signal: adjust phase/clock or use a digital input."""
    hw, hh = w // 2, h // 2
    v1 = Raster.tiled(hw, 1, [[WHITE, BLACK]]).rows[0]
    v2 = Raster.tiled(hw, 1, [[WHITE, WHITE, BLACK, BLACK]]).rows[0]
    on, off = b"\xff" * (3 * (w - hw)), b"\x00" * (3 * (w - hw))
    rows = [v1 + (on if y % 2 == 0 else off) for y in range(hh)]
    rows += [v2 + (on if (y - hh) % 4 < 2 else off) for y in range(hh, h)]
    svg = Svg(w, h)
    svg.set_raster(Raster(w, h, rows))
    return svg


@pattern("resolution", "sharpness", "Resolution wedges")
def resolution(w, h, p, label):
    """A resolution chart in the spirit of the old monoscope cards: four
    wedges of lines converging towards the centre, from wide spacing at the
    outside to 2 pixels (1 on, 1 off) at the inside, plus grey steps and
    corner circles. Follow each wedge inwards: where the lines merge into
    grey is the resolving limit in that direction."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#ffffff")
    cx, cy = w / 2, h / 2
    lw = max(1, round(h / 400))
    r0 = 0.12 * h
    n = 7
    inner = 2.0
    size = max(7, h * 0.022)

    def wedge(direction, reach):
        d_in = r0 + 0.02 * h
        if reach <= d_in + 4:
            return
        outer = max(4.0, min(h / 40, 2 * reach / (n + 2)))
        for i in range(n):
            k = i - (n - 1) / 2
            local = [(k * outer - outer / 4, reach), (k * outer + outer / 4, reach),
                     (k * inner + inner / 4, d_in), (k * inner - inner / 4, d_in)]
            pts = [{"up": (cx + u, cy - v), "down": (cx + u, cy + v),
                    "left": (cx - v, cy + u), "right": (cx + v, cy + u)}[direction]
                   for u, v in local]
            svg.polygon(pts, "#000000")
        if direction == "up":
            svg.text(cx + (n / 2 + 0.5) * outer, cy - reach + size, f"{outer:.0f} px",
                     size, "#000000", anchor="start", weight="normal")
            svg.text(cx + 4 * inner + size, cy - d_in - size, "2 px", size, "#000000",
                     anchor="start", weight="normal")

    reach_v = 0.46 * h
    reach_h = min(0.46 * h, w / 2 - 2)
    for direction, reach in [("up", reach_v), ("down", reach_v), ("left", reach_h),
                             ("right", reach_h)]:
        wedge(direction, reach)
    svg.circle(cx, cy, r0, stroke="#000000", width=lw)
    svg.text(cx, cy, label or f"{w}x{h}", min(r0 * 0.28, size * 1.4), "#000000")
    side = cx - 0.46 * h
    if side > 0.08 * w:                            # grey steps at the sides
        sw = round(min(0.05 * w, side * 0.4))
        ys = edges(6, round(0.5 * h), round(0.25 * h))
        for k in range(6):
            v = round(255 * k / 5)
            svg.rect(round(0.03 * w), ys[k], sw, ys[k + 1] - ys[k], level(v))
            svg.rect(w - round(0.03 * w) - sw, ys[k], sw, ys[k + 1] - ys[k], level(255 - v))
        for x in (0.1 * h, w - 0.1 * h):           # corner circles
            for y in (0.1 * h, h - 0.1 * h):
                svg.circle(x, y, 0.07 * h, stroke="#000000", width=lw)
    return svg


@pattern("text", "sharpness", "Text sizes", label=False)
def text(w, h, p, label):
    """Sample text from 8 to 32 pixels, dark on light on the left and light
    on dark on the right. Shows font rendering (hinting, subpixel colour
    fringes, gamma of anti-aliasing) and the smallest size that is still
    comfortable at your viewing distance. On small images the sizes shrink
    to fit and the labels say the real size."""
    svg = Svg(w, h)
    sizes = [8, 9, 10, 11, 12, 14, 16, 18, 20, 24, 28, 32]
    scale = min(1.0, h * 0.94 / sum(s * 1.35 for s in sizes))
    sample = "The quick brown fox jumps over the lazy dog 0123456789"
    half = w // 2
    for x0, width, bg, fg in [(0, half, "#ffffff", "#000000"), (half, w - half, "#000000", "#ffffff")]:
        svg.rect(x0, 0, width, h, bg)
        svg.clip_begin(f'<rect x="{x0}" y="0" width="{width}" height="{h}"/>')
        y = h * 0.03
        for s in sizes:
            size = s * scale
            y += size * 0.675
            svg.text(x0 + max(4, w * 0.01), y, f"{round(size, 1):g}px {sample}", size, fg,
                     anchor="start", weight="normal")
            y += size * 0.675
        svg.clip_end()
    return svg


@pattern("focus", "sharpness", "Focus (rows of H)", label=False)
def focus(w, h, p, label):
    """The screen full of the letter H, the classic pattern for focusing CRTs
    and projector lenses: the letter has vertical and horizontal strokes
    and nothing round. Every H should be equally crisp, in the corners as
    in the centre. Large letters at the top, small ones below."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#000000")
    sizes = [h / 14, h / 20, h / 28, h / 40, h / 56]
    rows = [s for s in sizes for _ in range(2)]
    total = sum(s * 1.25 for s in rows)
    y = 0.0
    for size in rows:
        line_h = size * 1.25 * h / total          # spread over the whole height
        count = max(1, int(w / (size * 0.6)) + 1)
        svg.text(0, y + line_h / 2, "H" * count, size, "#ffffff", anchor="start",
                 weight="normal")
        y += line_h
    return svg


def _fan(svg, x0, y0, length, near, far, lines, colour, lw, vertical):
    """Lines spread `far` apart at one end and `near` apart at the other."""
    for k in range(lines):
        t = k - (lines - 1) / 2
        if vertical:
            svg.line(x0 + t * far, y0, x0 + t * near, y0 + length, colour, lw)
        else:
            svg.line(x0, y0 + t * far, x0 + length, y0 + t * near, colour, lw)


@pattern("wedges", "sharpness", "Resolution wedges")
def wedges(w, h, p, label):
    """Four fans of black lines on white that converge to one line per two
    pixels (one pixel black, one white), two horizontal and two vertical,
    with the spacing in pixels marked along them, in the style of camera
    resolution charts. Where the lines blur into grey is the resolution
    limit of the screen, or of the camera filming it; moire before that
    point means scaling or aliasing."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#ffffff")
    far = max(4, round(h / 90))
    n = 9
    size = max(1, h / 50)
    qw, qh = w / 2, h / 2
    for k, (qx, qy) in enumerate([(0, 0), (qw, 0), (0, qh), (qw, qh)]):
        vertical = k in (1, 2)
        cx, cy = qx + qw / 2, qy + qh / 2
        if vertical:
            length = 0.75 * qh
            y0 = cy - length / 2
            _fan(svg, cx, y0, length, 2, far, n, "#000000", 1, vertical=True)
            for f, px in [(0, far), (0.5, (far + 2) / 2), (1, 2)]:
                svg.text(cx + far * n / 2 + size, y0 + f * length, f"{px:g} px", size, "#000000",
                         anchor="start")
        else:
            length = 0.75 * qw
            x0 = cx - length / 2
            _fan(svg, x0, cy, length, 2, far, n, "#000000", 1, vertical=False)
            for f, px in [(0, far), (0.5, (far + 2) / 2), (1, 2)]:
                svg.text(x0 + f * length, cy - far * n / 2 - size, f"{px:g} px", size, "#000000")
    caption(svg, p, label, w / 2, h / 2, h * 0.05)
    return svg
