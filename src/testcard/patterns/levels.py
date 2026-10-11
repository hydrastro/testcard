"""Black level, white level, greyscale and gamma. These always use exact
code values, whatever the palette."""

from ..raster import Raster
from ..registry import pattern
from ._common import Svg, edges, hexc, level


def _patches(svg, w, h, values, background, number_colour, top=0.22):
    """Two rows of ten patches with their code values written under them."""
    svg.rect(0, 0, w, h, level(background))
    s = int(min(w / 12, h / 5))
    gap = max(1, round(s * 0.18))
    x0 = (w - (10 * s + 9 * gap)) // 2
    for k, v in enumerate(values):
        row, col = divmod(k, 10)
        x = x0 + col * (s + gap)
        y = round(h * top) + row * round(s * 1.6)
        svg.rect(x, y, s, s, level(v))
        svg.text(x + s / 2, y + s + 0.28 * s, str(v), 0.22 * s, number_colour, weight="normal")


@pattern("black-level", "levels", "Black level (near-black patches)", label=False)
def black_level(w, h, p, label):
    """Twenty patches at code values 1 to 20 on pure black (0). On a well
    adjusted display in a dim room you can see all of them, or all but the
    first one or two. If several are missing, the display (or the video
    output's range setting) crushes shadows: raise brightness / black level,
    or check that full and limited RGB range agree on both sides."""
    svg = Svg(w, h)
    _patches(svg, w, h, range(1, 21), 0, "#606060")
    return svg


@pattern("white-level", "levels", "White level (near-white patches)", label=False)
def white_level(w, h, p, label):
    """Twenty patches at code values 235 to 254 on pure white (255). All
    should be distinguishable from the background; if the brightest ones
    vanish, the display clips highlights: lower contrast, or check the RGB
    range. 235 is video white, so in limited range everything above it
    looks the same, which is expected there."""
    svg = Svg(w, h)
    _patches(svg, w, h, range(235, 255), 255, "#909090")
    return svg


@pattern("pluge", "levels", "PLUGE (video-range black level)", label=False)
def pluge(w, h, p, label):
    """A PLUGE in limited (video) range, after ITU-R BT.814: video black
    (16) with stripes at -2% (12), +2% (20) and +4% (25), and a peak white
    patch (235). For TVs and outputs that use limited range: set brightness
    so the -2% stripe disappears and the +2% one is just visible. On a
    full-range PC display everything is a little grey; use black-level
    instead."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, level(16))
    bw, top, bh = round(w * 0.07), round(h * 0.2), round(h * 0.6)
    gap = round(w * 0.035)
    x = round(w * 0.12)
    for v, name in [(12, "-2%"), (20, "+2%"), (25, "+4%")]:
        svg.rect(x, top, bw, bh, level(v))
        svg.text(x + bw / 2, top + bh + h * 0.04, name, h * 0.03, "#404040", weight="normal")
        x += bw + gap
    s = round(min(w * 0.3, h * 0.4))
    svg.rect(round(w * 0.62), (h - s) // 2, s, s, level(235))
    return svg


@pattern("greyscale", "levels", "Greyscale steps and ramp", label=False)
def greyscale(w, h, p, label):
    """Four bands: 11 steps (0 to 100% in 10% steps), 32 steps, a smooth
    ramp through all 256 levels, and the 32 darkest and 32 brightest levels
    one by one. The steps should be evenly spaced in brightness with no
    colour tint; the ramp should be smooth, without bands or jumps; in the
    last band, each of the dark and bright levels should be distinct."""
    svg = Svg(w, h)
    ys = edges(4, h)
    xs = edges(11, w)
    for k in range(11):                                     # 11 steps with their values
        v = round(255 * k / 10)
        svg.rect(xs[k], ys[0], xs[k + 1] - xs[k], ys[1] - ys[0], level(v))
        svg.text((xs[k] + xs[k + 1]) / 2, (ys[0] + ys[1]) / 2, f"{10 * k}%",
                 min(h * 0.04, w / 11 * 0.22), "#ffffff" if v < 128 else "#000000")
    xs = edges(32, w)
    for k in range(32):                                     # 32 steps
        svg.rect(xs[k], ys[1], xs[k + 1] - xs[k], ys[2] - ys[1], level(round(255 * k / 31)))
    xs = edges(256, w)
    for k in range(256):                                    # every level
        svg.rect(xs[k], ys[2], xs[k + 1] - xs[k], ys[3] - ys[2], level(k))
    xs = edges(64, w)
    for k in range(64):                                     # 0..31 and 224..255
        v = k if k < 32 else 192 + k
        svg.rect(xs[k], ys[3], xs[k + 1] - xs[k], ys[4] - ys[3], level(v))
    return svg


@pattern("ramps", "levels", "Colour ramps (banding)", label=False)
def ramps(w, h, p, label):
    """Red, green, blue, cyan, magenta, yellow and grey, each from 0 to 255
    in 256 steps. Visible bands mean the chain (display, scaler, colour
    management, dithering) loses precision; a ramp that stops brightening
    early means clipping; a coloured cast in the grey ramp means the white
    balance is off at some levels."""
    svg = Svg(w, h)
    ys = edges(7, h)
    xs = edges(256, w)
    for row, (mr, mg, mb) in enumerate([(1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 1, 1), (1, 0, 1),
                                        (1, 1, 0), (1, 1, 1)]):
        for k in range(256):
            svg.rect(xs[k], ys[row], xs[k + 1] - xs[k], ys[row + 1] - ys[row],
                     hexc(k * mr, k * mg, k * mb))
    return svg


GAMMAS = [1.8, 2.0, 2.2, 2.4, 2.6]


@pattern("gamma", "levels", "Gamma check", label=False)
def gamma(w, h, p, label):
    """For each gamma from 1.8 to 2.6 and for grey, red, green and blue: a
    field of alternating 1-pixel lines (full on, off: half the light) with
    a solid square of the value that gives half the light at that gamma.
    Step back or squint: the column where the square disappears into its
    lines is the display's gamma (sRGB is about 2.2). Shown at 1:1 only:
    scaling the image blends the lines and spoils the test."""
    svg = Svg(w, h)
    svg.rect(0, 0, w, h, "#000000")
    top, left = round(h * 0.1), round(w * 0.04)
    cols, rows = len(GAMMAS), 4
    cell_w, cell_h = (w - 2 * left) // cols, (h - top - round(h * 0.04)) // rows
    gap = max(2, round(min(cell_w, cell_h) * 0.06)) // 2 * 2
    pw, ph = cell_w - gap, (cell_h - gap) // 2 * 2
    if pw < 1 or ph < 2:
        return svg
    for c, g in enumerate(GAMMAS):
        svg.text(left + c * cell_w + pw / 2, top / 2, f"{g:.1f}", top * 0.4, "#a0a0a0")
    for r, (mr, mg, mb) in enumerate([(1, 1, 1), (1, 0, 0), (0, 1, 0), (0, 0, 1)]):
        on = (255 * mr, 255 * mg, 255 * mb)
        stripes = Raster.tiled(pw, ph, [[on], [(0, 0, 0)]])
        for c, g in enumerate(GAMMAS):
            x, y = left + c * cell_w, top + r * cell_h
            svg.image(x, y, stripes)
            v = 255 * 0.5 ** (1 / g)
            s = round(min(pw, ph) * 0.45)
            svg.rect(x + (pw - s) // 2, y + (ph - s) // 2, s, s, hexc(v * mr, v * mg, v * mb))
    return svg
