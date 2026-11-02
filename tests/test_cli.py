"""The command line: file naming, formats, errors, palettes."""

import contextlib
import io
import json
import os
import shutil
import tempfile
import unittest

from testcard import cli, palettes
from testcard.raster import read_png

HAVE_RENDERER = bool(shutil.which("rsvg-convert"))


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = cli.main(list(argv))
        except SystemExit as e:
            code = e.code
    return code, out.getvalue(), err.getvalue()


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def path(self, *parts):
        return os.path.join(self.tmp, *parts)

    def test_list(self):
        code, out, _ = run("--list")
        self.assertEqual(code, 0)
        for name in ("pm5544", "zoneplate", "pluge", "solid-red"):
            self.assertIn(name, out)
        code, out, _ = run("--list", "--long")
        self.assertIn("ANSI contrast", out)

    def test_svg_to_stdout(self):
        code, out, _ = run("grid", "-s", "320x200", "-o", "-")
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("<?xml"))
        self.assertIn('width="320" height="200"', out)

    def test_one_svg_file(self):
        target = self.path("card.svg")
        code, out, _ = run("smpte", "-s", "100x50", "-o", target)
        self.assertEqual((code, out.strip()), (0, target))
        with open(target, encoding="utf-8") as f:
            self.assertIn("<svg", f.read())

    def test_raster_png_needs_no_renderer(self):
        target = self.path("z.png")
        code, _, _ = run("zoneplate", "-s", "64x48", "-o", target)
        self.assertEqual(code, 0)
        with open(target, "rb") as f:
            img = read_png(f.read())
        self.assertEqual((img.width, img.height), (64, 48))

    def test_many_into_folder(self):
        code, out, _ = run("levels", "-s", "64x36,32x18", "-f", "svg", "-o", self.path("out"))
        self.assertEqual(code, 0)
        names = sorted(os.listdir(self.path("out")))
        self.assertIn("gamma-64x36.svg", names)
        self.assertIn("pluge-32x18.svg", names)
        self.assertEqual(len(names), 2 * 6)

    def test_name_template_chooses_the_format(self):
        code, _, _ = run("smpte", "dots", "-s", "64x36", "--name", "{pattern}.svg", "-o", self.tmp)
        self.assertEqual(code, 0)
        with open(os.path.join(self.tmp, "smpte.svg"), "rb") as f:
            self.assertTrue(f.read(5) in (b"<?xml", b"<svg "))
        code, _, err = run("smpte", "dots", "-s", "64x36", "-f", "png", "--name", "{pattern}.svg",
                           "-o", self.tmp)
        self.assertEqual(code, 2)
        self.assertIn("--name ends in .svg", err)

    def test_palette_suffix_only_where_it_matters(self):
        code, _, _ = run("grid", "black-level", "-s", "40x30", "-p", "classic,dotfiles", "-f", "svg",
                         "-o", self.path("o"))
        self.assertEqual(code, 0)
        self.assertEqual(sorted(os.listdir(self.path("o"))),
                         ["black-level-40x30.svg", "grid-40x30-dotfiles.svg", "grid-40x30.svg"])

    def test_errors(self):
        code, _, err = run("pm5545")
        self.assertEqual(code, 2)
        self.assertIn("did you mean pm5544", err)
        self.assertEqual(run("grid", "-s", "12")[0], 2)
        self.assertEqual(run("grid", "-s", "0x10")[0], 2)
        self.assertEqual(run("grid", "-p", "nope")[0], 2)
        self.assertEqual(run("grid", "smpte", "-o", self.path("x.png"))[0], 2)

    def test_palette_file_and_xresources(self):
        target = self.path("mine.json")
        with open(target, "w") as f:
            json.dump({"bg": "#102030", "bars": ["#111111"] * 6}, f)
        pal = palettes.load(target)
        self.assertEqual((pal.name, pal["bg"], pal["grid"]), ("mine", "#102030", "#ffffff"))
        with open(target, "w") as f:
            json.dump({"bg": "red"}, f)
        with self.assertRaises(ValueError):
            palettes.load(target)
        pal = palettes.from_xresources("*.background: #161616\nURxvt.color1: #ad3737\n"
                                       "*color4: rgb:5c5c/5d5d/adad\n")
        self.assertEqual((pal["bg"], pal["accent"], pal["grid"]), ("#161616", "#ad3737", "#5c5dad"))

    def test_contact_sheet(self):
        target = self.path("sheet.svg")
        code, _, _ = run("bars", "-s", "80x45", "--contact-sheet", target)
        self.assertEqual(code, 0)
        with open(target, encoding="utf-8") as f:
            doc = f.read()
        from testcard.registry import select
        self.assertEqual(doc.count("<svg"), 1 + len(select(["bars"])))

    def test_markdown_lists_everything(self):
        code, out, _ = run("--markdown")
        self.assertEqual(code, 0)
        from testcard.registry import PATTERNS
        for name in PATTERNS:
            self.assertIn(f"`{name}`", out)

    @unittest.skipUnless(HAVE_RENDERER, "rsvg-convert not installed")
    def test_png_and_pdf_through_renderer(self):
        png, pdf = self.path("a.png"), self.path("a.pdf")
        self.assertEqual(run("pm5544", "-s", "160x90", "-o", png)[0], 0)
        with open(png, "rb") as f:
            self.assertEqual(f.read(8), b"\x89PNG\r\n\x1a\n")
        self.assertEqual(run("pm5544", "-s", "160x90", "-o", pdf)[0], 0)
        with open(pdf, "rb") as f:
            self.assertEqual(f.read(5), b"%PDF-")

    @unittest.skipUnless(HAVE_RENDERER, "rsvg-convert not installed")
    def test_show_pages_the_cards_in_order(self):
        # a fake feh that records what it was asked to show
        bindir, log = self.path("bin"), self.path("feh.log")
        os.mkdir(bindir)
        with open(os.path.join(bindir, "feh"), "w", encoding="utf-8") as f:
            f.write(f"#!/bin/sh\nfor a; do echo \"$a\"; done > {log}\n")
        os.chmod(os.path.join(bindir, "feh"), 0o755)
        path = os.environ["PATH"]
        os.environ["PATH"] = bindir + os.pathsep + path
        self.addCleanup(os.environ.__setitem__, "PATH", path)
        code, _, err = run("bars", "-s", "64x36", "--show")
        self.assertEqual(code, 0, err)
        with open(log, encoding="utf-8") as f:
            shown = [a for a in f.read().split("\n") if a.endswith(".png")]
        from testcard.registry import select
        names = [p.name for p in select(["bars"])]
        self.assertEqual([os.path.basename(a)[4:-4] for a in shown], names)
        self.assertIn("--fullscreen", open(log, encoding="utf-8").read())

    def test_show_refuses_output(self):
        self.assertEqual(run("bars", "--show", "-o", self.path("x"))[0], 2)


if __name__ == "__main__":
    unittest.main()
