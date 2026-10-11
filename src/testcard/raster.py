"""Pixel images for patterns that must be exact to the pixel.

A vector renderer anti-aliases, so a 1-pixel checkerboard or a zone plate
drawn as SVG shapes would come out blurred or wrong. These patterns are
computed here as RGB pixels instead and written as PNG directly (or
embedded in the SVG at 1:1). Only the standard library is used: PNG is
just zlib-compressed rows with a few headers.
"""

import struct
import zlib

Colour = tuple  # (r, g, b), each 0..255


class Raster:
    """An RGB image: `rows` holds one bytes object of 3 * width per row."""

    def __init__(self, width, height, rows):
        if len(rows) != height or any(len(r) != 3 * width for r in rows):
            raise ValueError("rows do not match the size")
        self.width, self.height, self.rows = width, height, rows

    @classmethod
    def tiled(cls, width, height, tile):
        """Repeat a small tile, a list of rows of (r, g, b), over the image.
        The tile starts at the top left corner."""
        lines = []
        for tile_row in tile:
            unit = bytes(c for pixel in tile_row for c in pixel)
            reps = -(-width // len(tile_row)) if tile_row else 0
            lines.append((unit * reps)[: 3 * width])
        return cls(width, height, [lines[y % len(lines)] for y in range(height)])

    @classmethod
    def from_row(cls, width, height, row):
        """Every row the same: row is a list of (r, g, b), one per column."""
        line = bytes(c for pixel in row for c in pixel)
        return cls(width, height, [line] * height)

    def pixel(self, x, y):
        r = self.rows[y]
        return tuple(r[3 * x: 3 * x + 3])

    def png(self):
        """Encode as an 8-bit RGB PNG."""
        def chunk(kind, data):
            body = kind + data
            return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

        header = struct.pack(">IIBBBBB", self.width, self.height, 8, 2, 0, 0, 0)
        # every row starts with filter type 0 (none); zlib does the rest
        data = zlib.compress(b"".join(b"\x00" + r for r in self.rows), 6)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", data)
                + chunk(b"IEND", b""))


def read_png(data):
    """Decode a PNG written by Raster.png() (8-bit RGB, filter 0), for tests."""
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    pos, idat, width = 8, b"", 0
    while pos < len(data):
        length, kind = struct.unpack(">I4s", data[pos: pos + 8])
        body = data[pos + 8: pos + 8 + length]
        if kind == b"IHDR":
            width, height, depth, ctype = struct.unpack(">IIBB", body[:10])
            assert (depth, ctype) == (8, 2), "only 8-bit RGB"
        elif kind == b"IDAT":
            idat += body
        pos += 12 + length
    raw = zlib.decompress(idat)
    stride = 3 * width + 1
    rows = [raw[i * stride + 1: (i + 1) * stride] for i in range(height)]
    assert all(raw[i * stride] == 0 for i in range(height)), "only filter 0"
    return Raster(width, height, rows)
