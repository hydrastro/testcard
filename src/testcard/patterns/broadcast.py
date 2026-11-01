"""The round broadcast test cards: original drawings of the classic
layouts, computed for the exact size asked."""

import math
from itertools import pairwise

from ..registry import pattern
from ._common import Svg, grey, grid_lines, label_colour, mix


@pattern("pm5544", "broadcast", "PM5544-style round card", palette=True)
def pm5544(w, h, p, label):
    """The round card of the Philips PM5544 generator, the one most people
    picture as "the test card": a grid, a big circle, castellations, colour
    bars, a grating, grey steps and the yellow/red/yellow band.

    Check that the circle is round (aspect ratio), that the grid lines are
    straight and evenly spaced (geometry), that the edge squares are all
    visible (overscan) and that the grating is distinct (sharpness).
    The label goes in the box at the top; the size is shown at the bottom."""
    svg, u = Svg(w, h), h / 14            # 14 grid squares from top to bottom
    cx, cy, r = w / 2, h / 2, 0.527 * h   # the circle is a bit taller than the picture
    svg.rect(0, 0, w, h, p["bg"])
    # black and white squares along the edges
    x0, y0 = cx % u - u, cy % u - u
    cols = [x0 + k * u for k in range(int((w - x0) / u) + 2)]
    rows = [y0 + k * u for k in range(int((h - y0) / u) + 2)]
    for a, x in enumerate(cols):
        for b, y in enumerate(rows):
            if x < u * 0.5 or y < u * 0.5 or x + u > w - u * 0.5 or y + u > h - u * 0.5:
                svg.rect(x, y, u, u, p["light"] if (a + b) % 2 else p["dark"])
    grid_lines(svg, w, h, u, p["grid"], cx, cy)
    # four small circles in the corners, each with a coloured square
    for k, (fx, fy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        qx, qy = cx + fx * (w / 2 - 3 * u), cy + fy * (h / 2 - 2.5 * u)
        svg.circle(qx, qy, 1.45 * u, stroke=p["grid"], width=max(1, u / 40))
        svg.rect(qx - u / 2, qy - u / 2, u, u, p["corners"][k])
    # everything inside the big circle, clipped to it
    svg.clip_begin(f'<circle cx="{cx}" cy="{cy}" r="{r}"/>')
    L, R = cx - r, 2 * r
    svg.rect(L, 0, R, h, p["bg"])
    svg.rect(L, 1 * u, R, 2 * u, p["light"])                       # top white band
    svg.rect(cx - 2.5 * u, 1.5 * u, 5 * u, u, p["dark"])           # label box
    n = math.ceil((cx - 0.25 * u - L) / (0.5 * u))                 # castellations,
    for k in range(-n, n + 1):                                     # black at the centre
        svg.rect(cx - 0.25 * u + k * 0.5 * u, 3 * u, 0.5 * u, u,
                 p["dark"] if k % 2 == 0 else p["light"])
    bw = 2 * r * 0.84 / 6                                          # colour bars
    for k, col in enumerate(p["bars"]):
        svg.rect(cx - 3 * bw + k * bw, 4 * u, bw + 0.5, 2 * u, col)
    svg.rect(L, 4 * u, cx - 3 * bw - L, 2 * u, p["bars"][0])
    svg.rect(cx + 3 * bw, 4 * u, L + R - cx - 3 * bw, 2 * u, p["bars"][-1])
    svg.rect(L, 6 * u, R, u, p["dark"])                            # black band with ticks
    t = cx - 12 * 0.5 * u
    while t <= cx + 12 * 0.5 * u + 1:
        svg.line(t, 6 * u, t, 6.35 * u, p["light"], max(1, u / 25))
        t += 0.5 * u
    svg.line(L, 6.5 * u, L + R, 6.5 * u, p["light"], max(1, u / 25))
    sx = cx - 3 * bw                                               # gratings, finer to the right
    gw = 6 * bw / 5
    svg.rect(L, 7 * u, R, 1.5 * u, p["dark"])
    for g, period in enumerate([u / 2.5, u / 4, u / 6, u / 9, u / 13]):
        x = sx + g * gw
        while x < sx + (g + 1) * gw - period / 2:
            svg.rect(x, 7 * u, period / 2, 1.5 * u, p["light"])
            x += period
    svg.rect(L, 8.5 * u, sx - L, u, p["dark"])                     # grey steps, black to white
    svg.rect(sx + 6 * bw, 8.5 * u, L + R - sx - 6 * bw, u, p["light"])
    for k in range(6):
        svg.rect(sx + k * bw, 8.5 * u, bw + 0.5, u, mix(p["dark"], p["light"], k / 5))
    svg.rect(L, 9.5 * u, R, u, p["light"])                         # white band
    svg.rect(cx - 2.5 * u, 9.5 * u, 5 * u, u, p["dark"])           # second label box
    svg.rect(L, 10.5 * u, R, 1.5 * u, p["band"])                   # yellow / red / yellow
    svg.rect(cx - 0.75 * u, 10.5 * u, 1.5 * u, 1.5 * u, p["accent"])
    svg.clip_end()
    svg.line(cx, 5.5 * u, cx, 8.5 * u, p["light"], max(1, u / 18))  # centre cross
    svg.line(cx - u, 7 * u, cx + u, 7 * u, p["light"], max(1, u / 18))
    svg.circle(cx, cy, r, stroke=p["grid"], width=max(1, u / 40))
    if label:
        svg.text(cx, 2 * u, label, 0.62 * u, p["text"])
    svg.text(cx, 10 * u, f"{w}x{h}", 0.5 * u, p["text"])
    return svg


@pattern("pm5544-full", "broadcast", "PM5544-style card, detailed", palette=True)
def pm5544_full(w, h, p, label):
    """The detailed version of the round card: a 15-row grid with a
    chequered border, corner ellipses, line gratings at the sides (1 and
    2 px on the left, 3 and 4 px on the right, scaled from 768 lines), and
    inside the ellipse castellations, colour bars, grey steps and the
    yellow/red/yellow band. The number of columns follows the picture's
    shape (20 on 16:9), so everything keeps its proportions."""
    svg = Svg(w, h)
    rows = 15
    cols = max(14, 2 * round(10 * (w / h) / (16 / 9)))
    X = lambda k: round(k * w / cols)                  # column and row edges, on whole
    Y = lambda r: round(r * h / rows)                  # pixels so blocks stay crisp
    c0 = cols // 2                                     # centre column edge
    lw = max(1, round(h / 768))                        # line width
    light, dark, bg = p["light"], p["dark"], p["bg"]
    svg.rect(0, 0, w, h, bg)
    for r in range(rows):                              # chequered border
        for c in range(cols):
            if r in (0, rows - 1) or c in (0, cols - 1):
                svg.rect(X(c), Y(r), X(c + 1) - X(c), Y(r + 1) - Y(r),
                         light if (r + c) % 2 == 0 else dark)
    for c in range(1, cols):                           # grid lines inside the border
        svg.rect(X(c), Y(1), lw, Y(rows - 1) - Y(1), p["grid"])
    for r in range(1, rows):
        svg.rect(X(1), Y(r), X(cols - 1) - X(1), lw, p["grid"])
    for k, (c, r) in enumerate([(2, 2), (cols - 3, 2), (2, rows - 3), (cols - 3, rows - 3)]):
        svg.rect(X(c) + lw, Y(r) + lw, X(c + 1) - X(c) - lw, Y(r + 1) - Y(r) - lw, p["corners"][k])
        ex, ey = (X(c) + X(c + 1)) / 2, (Y(r) + Y(r + 1)) / 2
        svg.ellipse(ex, ey, 1.5 * w / cols, 1.5 * h / rows, stroke=p["grid"], width=lw)
    gc = c0 - 7                                        # columns between the border and the ellipse
    if gc >= 1:
        for (r, period, left) in [(5, 1, True), (8, 2, True), (5, 3, False), (8, 4, False)]:
            sw = max(1, round(period * h / 768))
            x0 = X(1) if left else X(cols - 1 - gc)
            x1 = X(1 + gc) if left else X(cols - 1)
            svg.rect(x0, Y(r), x1 - x0, Y(r + 2) - Y(r), dark)
            x = x0 + sw
            while x < x1:
                svg.rect(x, Y(r), min(sw, x1 - x), Y(r + 2) - Y(r), light)
                x += 2 * sw
    cx, cy, rx, ry = w / 2, h / 2, 6 * w / cols, h / 2
    svg.clip_begin(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/>')
    L, R = round(cx - rx) - 1, round(cx + rx) + 1

    def band(r0, r1, col, a=L, b=R):
        svg.rect(a, Y(r0), b - a, Y(r1) - Y(r0), col)

    band(0, rows, bg)
    band(1, 2, light, X(c0 - 3), X(c0 + 3))                                 # top white block
    band(2, 3, light)
    band(2, 3, dark, X(c0 - 2), X(c0 + 2))                                  # label box
    band(3, 4, bg)
    band(3, 4, dark, X(c0 - 5), X(c0 - 3))
    band(3, 4, light, X(c0 - 3), X(c0 + 3))
    band(3, 4, dark, X(c0 + 3), X(c0 + 5))
    band(4, 6, dark)                                                         # castellations
    for c in range(c0 - 5, c0 + 6, 2):
        band(4, 6, light, X(c), X(c + 1))
    edges = [L, X(c0 - 4), X(c0 - 2), X(c0), X(c0 + 2), X(c0 + 4), R]       # colour bars
    for k, col in enumerate(p["bars"]):
        band(6, 8, col, edges[k], edges[k + 1])
    band(8, 9, dark)                                                         # black band
    band(9, 11, dark, L, X(c0 - 3))                                          # grey steps
    band(9, 11, light, X(c0 + 3), R)
    for k, v in enumerate([0x4b, 0x64, 0x80, 0x96, 0xc0, 0xdc]):
        band(9, 11, mix(dark, light, v / 255), X(c0 - 3 + k), X(c0 - 2 + k))
    band(11, 12, light)
    band(11, 12, dark, X(c0 - 2), X(c0 + 2))                                # second box
    band(12, 14, p["band"], X(c0 - 4), X(c0 - 1))                           # yellow / red / yellow
    band(12, 14, p["accent"], X(c0 - 1), X(c0 + 1))
    band(12, 14, p["band"], X(c0 + 1), X(c0 + 4))
    svg.clip_end()
    svg.ellipse(cx, cy, rx, ry, stroke=p["grid"], width=lw)
    if label:
        svg.text(cx, (Y(2) + Y(3)) / 2, label, 0.6 * h / rows, label_colour(p))
    svg.text(cx, (Y(11) + Y(12)) / 2, f"{w}x{h}", 0.5 * h / rows, label_colour(p))
    return svg


@pattern("fubk", "broadcast", "FuBK-style round card", palette=True)
def fubk(w, h, p, label):
    """After the German FuBK card: a white grid on grey and a big circle
    holding 75% colour bars, a five-step grey staircase, a black band with
    a white pulse (for ringing and streaking), the centre cross, square
    gratings at five frequencies (scaled from 576 lines), the label, a
    black-to-white step and red/green/blue blocks.

    Streaks to the right of the white pulse or of the black/white step
    point to a poor cable, scaler or sharpening filter."""
    svg, u = Svg(w, h), h / 14
    cx, cy, r = w / 2, h / 2, 6.6 * u
    lw = max(1, u / 20)
    svg.rect(0, 0, w, h, p["bg"])
    grid_lines(svg, w, h, u, p["grid"], cx, cy, lw)
    svg.clip_begin(f'<circle cx="{cx}" cy="{cy}" r="{r}"/>')
    L, R = cx - r, 2 * r

    def band(y0, y1, col, a=L, b=L + R):
        svg.rect(a, y0 * u, b - a, (y1 - y0) * u, col)

    bars = (["#bfbfbf", "#bfbf00", "#00bfbf", "#00bf00", "#bf00bf", "#bf0000", "#0000bf", "#000000"]
            if p.classic else [p["light"]] + p["bars"] + [p["dark"]])
    def spread(y0, y1, colours):
        """Equal blocks across the circle's width at the lower edge y1, so
        none hides behind the curve; the end colours fill the rest."""
        half = math.sqrt(max(0.0, r * r - (cy - y1 * u) ** 2))
        n = len(colours)
        band(y0, y1, colours[0], L, cx)
        band(y0, y1, colours[-1], cx, L + R)
        for k, col in enumerate(colours):
            band(y0, y1, col, cx - half + k * 2 * half / n, cx - half + (k + 1) * 2 * half / n + 0.5)

    spread(0, 3, bars)                                            # 75% colour bars
    spread(3, 5, [mix(p["dark"], p["light"], k / 4) for k in range(5)])   # grey staircase
    band(5, 6, p["dark"])                                         # white pulse on black
    band(5.2, 5.8, p["light"], cx - u, cx + u)
    band(6, 8, p["bg"])                                           # centre
    band(8, 10, p["dark"])                                        # gratings
    gx0, gw = cx - 0.8 * r, 1.6 * r / 5
    for g, period in enumerate([10, 8, 6, 4, 3]):
        period = max(2, period * h / 576)
        x = gx0 + g * gw + 0.05 * gw
        while x + period / 2 <= gx0 + (g + 1) * gw - 0.05 * gw:
            svg.rect(x, 8 * u, period / 2, 2 * u, p["light"])
            x += period
    band(10, 11, p["light"])                                      # label row
    band(10, 11, p["dark"], cx - 3 * u, cx + 3 * u)
    band(11, 12, p["dark"], L, cx)                                # black / white step
    band(11, 12, p["light"], cx, L + R)
    rgb = ["#bf0000", "#00bf00", "#0000bf"] if p.classic else [p["accent"], p["bars"][2], p["bars"][5]]
    for k, col in enumerate(rgb):
        band(12, 14, col, L + k * R / 3, L + (k + 1) * R / 3 + 0.5)
    svg.clip_end()
    svg.line(cx, 6 * u, cx, 8 * u, p["light"], max(1, u / 18))    # centre cross
    svg.line(cx - u, cy, cx + u, cy, p["light"], max(1, u / 18))
    svg.circle(cx, cy, r, stroke=p["grid"], width=lw)
    svg.text(cx, 10.5 * u, label or f"{w}x{h}", 0.55 * u, label_colour(p))
    return svg


@pattern("spectrum", "broadcast", "Spectrum round card", palette=True)
def spectrum(w, h, p, label):
    """The colourful round card on a black grid, the one from "technical
    difficulties" screens: numbered steps 1-7, a full spectrum, colour
    blocks, gratings that get finer towards the edges, a grey ramp and grey
    steps, and blue / red / green at the bottom."""
    svg = Svg(w, h)
    classic = p.classic
    black, white = "#000000", ("#ffffff" if classic else p["light"])
    line = "#ffffff" if classic else p["grid"]
    u = h / 13                                        # grid square
    cx, cy, r = w / 2, h / 2, 0.445 * h
    Y = lambda f: f * h                               # heights as fractions of h
    X = lambda f: cx + f * h                          # widths around the centre, in h
    lw = max(1, u / 22)
    svg.rect(0, 0, w, h, black)
    x0, y0 = cx % u - u, cy % u - u                   # white blocks along the edges
    cols = [x0 + k * u for k in range(int((w - x0) / u) + 2)]
    rows = [y0 + k * u for k in range(int((h - y0) / u) + 2)]
    for a, x in enumerate(cols):
        for b, y in enumerate(rows):
            cut = x < 0 or y < 0 or x + u > w or y + u > h
            if cut and (a + b) % 2:
                svg.rect(x, y, u, u, white)
    grid_lines(svg, w, h, u, line, cx, cy)

    rainbow = svg.gradient([(0, "#e01c1c"), (.10, "#e83010"), (.20, "#ffd200"), (.30, "#ffee00"),
                            (.40, "#20a040"), (.52, "#10b0a0"), (.62, "#30b8f0"), (.70, "#1060c0"),
                            (.80, "#2a1470"), (.90, "#8a2a8a"), (1, "#e0207a")])
    ramp = svg.gradient([(0, "#000000"), (1, "#ffffff")])
    svg.clip_begin(f'<circle cx="{cx}" cy="{cy}" r="{r}"/>')
    L, R = cx - r, 2 * r

    def band(f0, f1, col):
        svg.rect(L, Y(f0), R, Y(f1) - Y(f0), col)

    def box(a, b, f0, f1, col):
        svg.rect(X(a), Y(f0), X(b) - X(a), Y(f1) - Y(f0), col)

    band(0, 1, white)                                 # the circle's white ground
    box(-0.155, 0.155, 0.096, 0.167, black)           # top label box
    band(0.170, 0.240, black)                         # greys above the numbers
    for k, v in enumerate([.55, .60, .55, .33, .55, .60, .55]):
        box(-0.224 + k * 0.064, -0.160 + k * 0.064, 0.170, 0.240, grey(v))
    band(0.240, 0.320, "#c4c4c4")                     # numbered boxes 1 to 7
    for k in range(7):
        c = (k - 3) * 0.110
        box(c - 0.0365, c + 0.0365, 0.240, 0.320, black)
        svg.text(X(c), Y(0.280), str(k + 1), 0.030 * h, "#ffffff")
    band(0.320, 0.390, rainbow)                       # the spectrum
    edges = [-1, -0.300, -0.143, -0.037, 0.045, 0.158, 0.306, 1]   # colour blocks
    for (a, b), col in zip(pairwise(edges), ["#ffee00", "#8c8cc8", "#50b048", black,
                                             "#d0508c", "#e01c1c", "#4a2a8a"], strict=True):
        box(a, b, 0.390, 0.460, col)
    band(0.460, 0.535, black)                         # black band, the grid shows through
    gx = cx % u
    while gx < w:
        if L < gx < L + R:
            svg.line(gx, Y(0.460), gx, Y(0.535), line, lw)
        gx += u
    svg.line(L, Y(0.497), L + R, Y(0.497), line, lw)
    band(0.535, 0.643, black)                         # gratings: coarse to fine
    zones = [(-0.38, -0.31, 0.012), (-0.31, -0.24, 0.0095), (-0.24, -0.17, 0.0075),
             (-0.17, -0.10, 0.006), (-0.10, -0.037, 0.0048),
             (0.048, 0.16, 0.0036), (0.16, 0.28, 0.0029), (0.28, 0.40, 0.0023)]
    for a, b, period in zones:
        period = max(period, 2 / h)                   # never finer than 1 px on, 1 px off
        x = a
        while x + period / 2 <= b:
            box(x, x + period / 2, 0.535, 0.643, "#ffffff")
            x += period
    x = -0.037                                        # centre: fine lines under a black block
    while x + 0.002 <= 0.048:
        box(x, x + 0.002, 0.605, 0.643, "#ffffff")
        x += max(0.004, 2 / h)
    band(0.643, 0.680, ramp)                          # grey ramp
    steps = ["#2a2020", "#4a3c3c", "#6e6464", "#8e8686", "#c8c4c4", "#e8e8e8"]
    for k, col in enumerate(steps):                   # grey steps
        a = -1 if k == 0 else -0.41 + k * 0.82 / 6
        b = 1 if k == 5 else -0.41 + (k + 1) * 0.82 / 6
        box(a, b, 0.680, 0.752, col)
    band(0.752, 0.830, white)                         # bottom label box
    box(-0.227, 0.225, 0.752, 0.830, black)
    box(-1, -0.037, 0.830, 1, "#0090d8")              # blue, red, green
    box(-0.037, 0.037, 0.830, 1, "#d82020")
    box(0.037, 1, 0.830, 1, "#00903a")
    svg.clip_end()
    svg.line(cx, Y(0.390), cx, Y(0.535), "#ffffff", max(1, u / 30))   # centre cross
    svg.line(cx - 0.4 * u, Y(0.497), cx + 0.4 * u, Y(0.497), "#ffffff", max(1, u / 30))
    if label:
        svg.text(cx, Y(0.1315), label, 0.040 * h, label_colour(p))
    svg.text(cx, Y(0.791), f"{w}x{h}", 0.034 * h, label_colour(p))
    return svg


@pattern("grid", "broadcast", "Grid with circles", palette=True)
def grid(w, h, p, label):
    """A square grid on black with a centre circle and four corner circles:
    a quiet card for geometry (straight lines, round circles) that is easy
    on the eyes as a screensaver."""
    svg = Svg(w, h)
    u = h / 17
    cx, cy = w / 2, h / 2
    svg.rect(0, 0, w, h, "#000000")
    grid_lines(svg, w, h, u, p["grid"], cx, cy)
    sw = max(1, u / 30)
    svg.circle(cx, cy, 5 * u, stroke=p["grid"], width=sw)
    for fx in (-1, 1):
        for fy in (-1, 1):
            svg.circle(cx + fx * (w / 2 - 3 * u), cy + fy * (h / 2 - 3 * u), 3 * u,
                       stroke=p["grid"], width=sw)
    if label:
        svg.text(cx, cy, label, 0.9 * u, label_colour(p))
    return svg

