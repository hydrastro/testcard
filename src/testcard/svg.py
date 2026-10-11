"""A tiny SVG builder with just what test cards need.

Coordinates are pixels of the final image. The root element asks for
crispEdges, so axis-aligned blocks land on whole pixels without blurry
edges; round shapes (circles, wedges) ask for geometricPrecision.

IDs (clip paths, gradients) are written with a placeholder prefix and
resolved when the document is serialised, so several cards can be nested
in one contact sheet without clashing.
"""

import base64
import re

FONT = "Terminus, DejaVu Sans Mono, Liberation Mono, monospace"
_ID = "\x01"                       # placeholder for the ID prefix
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def esc(text):
    """Escape text for XML, dropping control characters XML can't hold."""
    text = _CONTROL.sub("", str(text))
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def num(v):
    """Short, stable number formatting: 12, 12.5, 12.33."""
    v = round(float(v), 2)
    if v != v or v in (float("inf"), float("-inf")):
        raise ValueError("not a finite number")
    return str(int(v)) if v == int(v) else f"{v:g}"


class Svg:
    def __init__(self, w, h):
        self.w, self.h = int(w), int(h)
        self.parts = []
        self.raster = None        # set when the whole picture is one Raster
        self._ids = 0

    # -- building blocks ---------------------------------------------------

    def add(self, markup):
        self.parts.append(markup)

    def uid(self, prefix):
        """A new ID, unique in this card and, once prefixed, in a sheet."""
        self._ids += 1
        return f"{_ID}{prefix}{self._ids}"

    def rect(self, x, y, w, h, fill, extra=""):
        if w <= 0 or h <= 0:
            return
        self.add(f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" '
                 f'fill="{fill}"{" " + extra if extra else ""}/>')

    def frame(self, x, y, w, h, colour, lw=1):
        """A rectangle outline drawn inside the box, as four filled strips,
        so 1-pixel lines stay exactly 1 pixel."""
        self.rect(x, y, w, lw, colour)
        self.rect(x, y + h - lw, w, lw, colour)
        self.rect(x, y + lw, lw, h - 2 * lw, colour)
        self.rect(x + w - lw, y + lw, lw, h - 2 * lw, colour)

    def line(self, x1, y1, x2, y2, stroke, width=1):
        self.add(f'<line x1="{num(x1)}" y1="{num(y1)}" x2="{num(x2)}" y2="{num(y2)}" '
                 f'stroke="{stroke}" stroke-width="{num(width)}"/>')

    def circle(self, cx, cy, r, fill="none", stroke="none", width=1, extra=""):
        self.add(f'<circle cx="{num(cx)}" cy="{num(cy)}" r="{num(r)}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{num(width)}" '
                 f'shape-rendering="geometricPrecision"{" " + extra if extra else ""}/>')

    def ellipse(self, cx, cy, rx, ry, fill="none", stroke="none", width=1):
        self.add(f'<ellipse cx="{num(cx)}" cy="{num(cy)}" rx="{num(rx)}" ry="{num(ry)}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="{num(width)}" '
                 f'shape-rendering="geometricPrecision"/>')

    def polygon(self, points, fill, smooth=True):
        pts = " ".join(f"{num(x)},{num(y)}" for x, y in points)
        mode = ' shape-rendering="geometricPrecision"' if smooth else ""
        self.add(f'<polygon points="{pts}" fill="{fill}"{mode}/>')

    def text(self, x, y, s, size, fill, anchor="middle", weight="bold"):
        if not str(s) or size <= 0:
            return
        self.add(f'<text x="{num(x)}" y="{num(y)}" font-family="{FONT}" '
                 f'font-weight="{weight}" font-size="{num(size)}" fill="{fill}" '
                 f'text-anchor="{anchor}" dominant-baseline="central" '
                 f'shape-rendering="geometricPrecision">{esc(s)}</text>')

    def gradient(self, stops, vertical=False):
        """A linear gradient across the shape it fills; returns the fill value.
        stops: list of (offset 0..1, colour) or (offset, colour, opacity)."""
        gid = self.uid("g")
        x2, y2 = ("0", "1") if vertical else ("1", "0")

        def stop(o, c, a=1):
            opacity = f' stop-opacity="{num(a)}"' if a != 1 else ""
            return f'<stop offset="{num(o)}" stop-color="{c}"{opacity}/>'

        self.add(f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
                 + "".join(stop(*s) for s in stops) + "</linearGradient></defs>")
        return f"url(#{gid})"

    def clip_begin(self, shape):
        """Clip what follows to shape (markup of one element, no id), until
        clip_end()."""
        cid = self.uid("c")
        self.add(f'<clipPath id="{cid}">{shape}</clipPath><g clip-path="url(#{cid})">')

    def clip_end(self):
        self.add("</g>")

    def image(self, x, y, raster):
        """Embed a Raster at 1:1, at whole-pixel coordinates."""
        data = base64.b64encode(raster.png()).decode("ascii")
        self.add(f'<image x="{int(x)}" y="{int(y)}" width="{raster.width}" '
                 f'height="{raster.height}" preserveAspectRatio="none" '
                 f'style="image-rendering:optimizeSpeed;image-rendering:pixelated" '
                 f'href="data:image/png;base64,{data}" xlink:href="data:image/png;base64,{data}"/>')

    def set_raster(self, raster):
        """The whole picture is this raster: PNG output writes it directly."""
        self.raster = raster
        self.image(0, 0, raster)

    # -- output ------------------------------------------------------------

    def body(self, prefix=""):
        return "".join(self.parts).replace(_ID, prefix)

    def nested(self, x, y, prefix):
        """This card as a nested <svg> at (x, y), for contact sheets."""
        return (f'<svg x="{num(x)}" y="{num(y)}" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" overflow="hidden">{self.body(prefix)}</svg>')

    def document(self, prefix=""):
        return ('<?xml version="1.0" encoding="UTF-8"?>\n'
                f'<svg xmlns="http://www.w3.org/2000/svg" '
                f'xmlns:xlink="http://www.w3.org/1999/xlink" version="1.1" '
                f'width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" '
                f'shape-rendering="crispEdges">{self.body(prefix)}</svg>\n')

    __str__ = document
