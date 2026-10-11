"""The pictures in docs/ are what the code draws today (run `make gallery docs`)."""

import base64
import contextlib
import hashlib
import io
import os
import re
import shutil
import tempfile
import unittest

from testcard import cli
from testcard.raster import read_png
from testcard.registry import PATTERNS

DOCS = os.path.join(os.path.dirname(__file__), "..", "docs")


def normalized(svg):
    """The SVG with embedded PNGs replaced by a digest of their pixels:
    zlib versions compress the same pixels to different bytes."""
    def pixels(m):
        raster = read_png(base64.b64decode(m.group(1)))
        digest = hashlib.sha256(repr((raster.width, raster.height, raster.rows)).encode()).hexdigest()
        return f"png-pixels:{digest}"
    return re.sub(rb"data:image/png;base64,([A-Za-z0-9+/=]+)",
                  lambda m: pixels(m).encode(), svg)


def quiet(*argv):
    with contextlib.redirect_stdout(io.StringIO()):
        return cli.main(list(argv))


@unittest.skipUnless(os.path.isdir(DOCS), "no docs/ next to the tests")
class GalleryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def same(self, made, stored):
        with open(stored, "rb") as f:
            self.assertTrue(f.read(100).lstrip().startswith((b"<?xml", b"<svg")),
                            f"{os.path.relpath(stored)} is not an SVG file")
        with open(made, "rb") as a, open(stored, "rb") as b:
            self.assertTrue(normalized(a.read()) == normalized(b.read()),
                            f"{os.path.relpath(stored)} is out of date: run `make gallery docs`")

    def test_gallery(self):
        quiet("all", "-s", "480x270", "-f", "svg", "--name", "{pattern}.{format}", "-o", self.tmp)
        stored = sorted(f for f in os.listdir(os.path.join(DOCS, "gallery")))
        self.assertEqual(stored, sorted(f"{name}.svg" for name in PATTERNS))
        for name in stored:
            with self.subTest(name):
                self.same(os.path.join(self.tmp, name), os.path.join(DOCS, "gallery", name))

    def test_contact_sheet(self):
        sheet = os.path.join(self.tmp, "sheet.svg")
        quiet("all", "-s", "320x180", "--columns", "8", "--contact-sheet", sheet)
        self.same(sheet, os.path.join(DOCS, "contact-sheet.svg"))

    def test_patterns_md(self):
        with open(os.path.join(DOCS, "patterns.md"), encoding="utf-8") as f:
            self.assertEqual(f.read(), cli.markdown(), "docs/patterns.md is out of date")


if __name__ == "__main__":
    unittest.main()
