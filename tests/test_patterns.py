"""Every pattern at awkward sizes, with every palette: valid SVG, the right
size, finite numbers, and exact pixels where a pattern promises them."""

import math
import re
import unittest
import xml.etree.ElementTree as ET

from testcard import palettes
from testcard.raster import read_png
from testcard.registry import GROUPS, PATTERNS, select

SIZES = [(1, 1), (17, 13), (64, 36), (320, 240), (1080, 1920), (1366, 768)]
SVG = "{http://www.w3.org/2000/svg}"


def numbers(doc):
    """Every numeric attribute value in the document (ignores embedded images)."""
    doc = re.sub(r'href="data:[^"]*"', "", doc)
    return [float(v) for v in re.findall(r'(?:x|y|width|height|r|rx|ry|cx|cy|x1|x2|y1|y2|'
                                         r'stroke-width|font-size)="(-?[\d.]+)"', doc)]


class PatternTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.patterns = select(["all"])

    def test_registry(self):
        self.assertGreaterEqual(len(self.patterns), 40)
        for p in self.patterns:
            self.assertIn(p.group, GROUPS)
            self.assertRegex(p.name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
            self.assertTrue(p.doc, f"{p.name} has no documentation")
        for group in GROUPS:
            self.assertTrue(select([group]), f"group {group} is empty")

    def test_every_size(self):
        classic = palettes.load("classic")
        for p in self.patterns:
            for w, h in SIZES:
                with self.subTest(pattern=p.name, size=(w, h)):
                    svg = p.draw(w, h, classic, "label & <text>")
                    doc = svg.document()
                    root = ET.fromstring(doc.encode())
                    self.assertEqual(root.tag, SVG + "svg")
                    self.assertEqual((root.get("width"), root.get("height")), (str(w), str(h)))
                    self.assertTrue(all(math.isfinite(v) for v in numbers(doc)))
                    if svg.raster is not None:
                        self.assertEqual((svg.raster.width, svg.raster.height), (w, h))

    def test_every_palette(self):
        for name in sorted(palettes.BUILTIN):
            pal = palettes.load(name)
            for p in self.patterns:
                with self.subTest(pattern=p.name, palette=name):
                    ET.fromstring(p.draw(640, 360, pal, "x").document().encode())

    def test_deterministic(self):
        classic = palettes.load("classic")
        for p in self.patterns:
            with self.subTest(pattern=p.name):
                self.assertEqual(p.draw(200, 100, classic, "a").document(),
                                 p.draw(200, 100, classic, "a").document())

    def test_label_is_escaped(self):
        doc = PATTERNS["pm5544"].draw(640, 360, palettes.load("classic"), "<b>&\x07").document()
        self.assertIn("&lt;b&gt;&amp;", doc)
        self.assertNotIn("\x07", doc)


class PixelTests(unittest.TestCase):
    """Patterns drawn as pixels must be exact, through the PNG writer too."""

    def png(self, name, w, h):
        svg = PATTERNS[name].draw(w, h, palettes.load("classic"), "")
        self.assertIsNotNone(svg.raster)
        return read_png(svg.raster.png())

    def test_pixel_checkerboard(self):
        img = self.png("pixel-checkerboard", 33, 17)
        for x, y in [(0, 0), (1, 1), (32, 16), (5, 7)]:
            self.assertEqual(img.pixel(x, y), (255, 255, 255) if (x + y) % 2 == 0 else (0, 0, 0))
        self.assertEqual(img.pixel(1, 0), (0, 0, 0))

    def test_pixel_lines(self):
        img = self.png("pixel-lines", 40, 20)
        self.assertEqual([img.pixel(x, 0)[0] for x in range(4)], [255, 0, 255, 0])   # 1 px columns
        self.assertEqual([img.pixel(30, y)[0] for y in range(3)], [255, 0, 255])     # 1 px rows
        self.assertEqual([img.pixel(x, 15)[0] for x in range(5)], [255, 255, 0, 0, 255])
        self.assertEqual([img.pixel(30, y)[0] for y in range(10, 15)], [255, 255, 0, 0, 255])

    def test_zoneplate(self):
        img = self.png("zoneplate", 101, 101)
        self.assertEqual(img.pixel(50, 50), (255, 255, 255))      # centre: phase 0
        r, g, b = img.pixel(0, 50)
        self.assertTrue(r == g == b)

    def test_noise_is_stable(self):
        a, b = self.png("noise", 16, 8), self.png("noise", 16, 8)
        self.assertEqual(a.rows, b.rows)
        self.assertGreater(len(set(a.rows[0])), 10)


if __name__ == "__main__":
    unittest.main()
