"""Colour bars."""

from ..registry import pattern
from ._common import Svg, caption, edges, grey, mix


@pattern("smpte", "bars", "SMPTE colour bars (SD)", palette=True)
def smpte(w, h, p, label):
    """The SMPTE ECR 1-1978 bars of NTSC days: seven 75% bars, a row of
    reversed blue bars, and at the bottom -I, white, +Q and a PLUGE
    (black, blacker than black, a little above black).

    On a TV with a blue-only mode, the blue bars and the reversed row
    match when colour and tint are right. The PLUGE strips at the bottom
    right set brightness: the left one should vanish into black, the right
    one stay just visible."""
    svg, bw = Svg(w, h), w / 7
    classic = p.classic
    top = (["#c0c0c0", "#c0c000", "#00c0c0", "#00c000", "#c000c0", "#c00000", "#0000c0"] if classic
           else [p["light"]] + p["bars"])
    for k, col in enumerate(top):
        svg.rect(k * bw, 0, bw + 0.5, h * 2 / 3, col)
    mid = [top[6], "#131313", top[4], "#131313", top[2], "#131313", top[0]]
    for k, col in enumerate(mid):
        svg.rect(k * bw, h * 2 / 3, bw + 0.5, h / 12, col)
    y, hh = h * 3 / 4, h / 4
    low = ([("#00214c", 1.25), ("#ffffff", 1.25), ("#32006a", 1.25), ("#131313", 1.25)] if classic
           else [(p["grid"], 1.25), (p["light"], 1.25), (p["accent"], 1.25), ("#131313", 1.25)])
    low += [("#090909", 1 / 3), ("#131313", 1 / 3), ("#1d1d1d", 1 / 3), ("#131313", 1)]
    x = 0
    for col, f in low:
        svg.rect(x, y, f * bw + 0.5, hh, col)
        x += f * bw
    caption(svg, p, label, w / 2, h / 3, h / 14, 6 * h / 14)
    return svg


@pattern("smpte-hd", "bars", "HD colour bars (RP 219 / ARIB)", palette=True)
def smpte_hd(w, h, p, label):
    """The HD bars of SMPTE RP 219 / ARIB STD-B28: 75% bars between 40%
    grey sides; then 100% cyan, 75% white and 100% blue; then yellow, a
    ramp from black to white and red; and a bottom row with a white block
    and a PLUGE (-2%, 0, +2%, +4%) next to black.

    The ramp shows banding and clipping; the PLUGE sets brightness (-2%
    and 0 should merge, +2% just visible)."""
    svg = Svg(w, h)
    classic = p.classic
    d = w / 8                                         # the side columns
    c = (w - 2 * d) / 7                               # one bar
    xs = lambda *fr: [round(d + f * c) for f in fr]
    bars = (["#bfbfbf", "#bfbf00", "#00bfbf", "#00bf00", "#bf00bf", "#bf0000", "#0000bf"] if classic
            else [grey(.75)] + p["bars"])
    y1, y2, y3 = round(h * 7 / 12), round(h * 8 / 12), round(h * 9 / 12)
    L, Rx = round(d), round(w - d)
    # pattern 1: 40% grey, the seven 75% bars, 40% grey
    svg.rect(0, 0, L, y1, grey(.4))
    svg.rect(Rx, 0, w - Rx, y1, grey(.4))
    for k, col in enumerate(bars):
        a, b = xs(k, k + 1)
        svg.rect(a, 0, b - a, y1, col)
    # pattern 2: 100% cyan, 75% white, 100% blue
    svg.rect(0, y1, L, y2 - y1, "#00ffff" if classic else p["bars"][1])
    svg.rect(L, y1, Rx - L, y2 - y1, grey(.75))
    svg.rect(Rx, y1, w - Rx, y2 - y1, "#0000ff" if classic else p["bars"][5])
    # pattern 3: 100% yellow, black, a ramp to white, white, 100% red
    svg.rect(0, y2, L, y3 - y2, "#ffff00" if classic else p["bars"][0])
    a, b, e = xs(0, 1, 6)
    svg.rect(a, y2, b - a, y3 - y2, grey(0))
    steps = max(1, e - b)
    for i in range(steps):
        svg.rect(b + i, y2, 1, y3 - y2, grey(i / max(1, steps - 1)))
    svg.rect(e, y2, Rx - e, y3 - y2, grey(1))
    svg.rect(Rx, y2, w - Rx, y3 - y2, "#ff0000" if classic else p["bars"][4])
    # pattern 4: 15% grey, black, white, black, PLUGE, black, 15% grey
    svg.rect(0, y3, L, h - y3, grey(.15))
    svg.rect(Rx, y3, w - Rx, h - y3, grey(.15))
    parts = [(1.5, 0), (2, 1), (5 / 6, 0), (1 / 3, -.02), (1 / 3, 0), (1 / 3, .02), (1 / 3, 0),
             (1 / 3, .04), (1, 0)]
    f = 0
    for width, v in parts:
        a, b = xs(f, f + width)
        svg.rect(a, y3, b - a, h - y3, grey(v))
        f += width
    caption(svg, p, label, w / 2, y1 / 2, h / 14, 6 * h / 14)
    return svg


def _ebu(w, h, p, label, level):
    svg = Svg(w, h)
    v = round(255 * level)
    colours = ["#ffffff"] + [mix("#000000", c, v / 255) for c in
                             ["#ffff00", "#00ffff", "#00ff00", "#ff00ff", "#ff0000", "#0000ff"]]
    colours.append("#000000")
    xs = edges(8, w)
    for k, col in enumerate(colours):
        svg.rect(xs[k], 0, xs[k + 1] - xs[k], h, col)
    caption(svg, p, label, w / 2, h * 0.85, h / 14, 6 * h / 14)
    return svg


@pattern("ebu-bars", "bars", "EBU colour bars 100%")
def ebu_bars(w, h, p, label):
    """Eight full-height bars, white, yellow, cyan, green, magenta, red,
    blue, black, at 100% (EBU 100/0/100/0). Each bar has a different mix of
    red, green and blue, so a channel that is missing, swapped or clipped
    shows at once. With the display's blue-only mode, bars 1, 3, 5 and 7
    must be equally bright and 2, 4, 6 and 8 black."""
    return _ebu(w, h, p, label, 1.0)


@pattern("ebu-bars-75", "bars", "EBU colour bars 75%")
def ebu_bars_75(w, h, p, label):
    """The same eight bars with the colours at 75% and white at 100% (EBU
    100/0/75/0), the version broadcasters send, since 100% colours exceed
    what analogue transmission could carry."""
    return _ebu(w, h, p, label, 0.75)


