"""Writing cards as SVG, PNG or PDF.

SVG needs nothing. PNG and PDF need an SVG renderer: rsvg-convert
(librsvg) is preferred, then the cairosvg Python module, Inkscape or
ImageMagick. Cards that are a single pixel image (zone plate, noise...)
are written as PNG directly, exact to the pixel, with no renderer.
"""

import os
import shutil
import subprocess
import sys
import tempfile

FORMATS = ("png", "svg", "pdf")


class RenderError(Exception):
    pass


def _cairosvg(src, out, fmt):
    import cairosvg
    getattr(cairosvg, f"svg2{fmt}")(url=src, write_to=out)


def _attempts(src, out, fmt):
    """(name, how) pairs, best first; how is a command or a function."""
    # --unlimited: cards with embedded pixels (zone plates) pass libxml2's
    # 10 MB limit at 4K and up
    yield "rsvg-convert", ["rsvg-convert", "--unlimited", "-f", fmt, "-o", out, src]
    yield "cairosvg", _cairosvg
    yield "inkscape", ["inkscape", src, f"--export-type={fmt}", f"--export-filename={out}"]
    yield "magick", ["magick", src, out]
    yield "convert", ["convert", src, out]      # ImageMagick 6


def _available(name):
    if name != "cairosvg":
        return shutil.which(name) is not None
    try:
        import cairosvg  # noqa: F401
        return True
    except ImportError:
        return False


def renderers():
    """The renderers available here, best first."""
    return [name for name, _ in _attempts("", "", "png") if _available(name)]


def _render(svg_text, out, fmt):
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "card.svg")
        with open(src, "w", encoding="utf-8") as f:
            f.write(svg_text)
        tried = []
        for name, how in _attempts(src, out, fmt):
            if not _available(name):
                continue
            tried.append(name)
            if os.path.exists(out):
                os.remove(out)      # so an old file can't pass for a result
            try:
                if callable(how):
                    how(src, out, fmt)
                elif subprocess.run(how, capture_output=True).returncode != 0:
                    continue
            except Exception:  # noqa: BLE001  a broken renderer: try the next one
                continue
            if os.path.exists(out) and os.path.getsize(out):
                return
    hint = ("install librsvg (rsvg-convert), e.g. `nix shell nixpkgs#librsvg` or "
            "`apt install librsvg2-bin`, or use --format svg")
    raise RenderError(f"cannot write {fmt.upper()}: "
                      + (f"{', '.join(tried)} failed" if tried else "no SVG renderer found")
                      + f"; {hint}")


def write(svg, out, fmt):
    """Write card `svg` to path `out` ("-" for standard output, SVG only)."""
    if fmt not in FORMATS:
        raise RenderError(f"unknown format {fmt}")
    if out == "-":
        if fmt != "svg":
            raise RenderError("only --format svg can be written to standard output")
        sys.stdout.write(svg.document())
        return
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    if fmt == "svg":
        with open(out, "w", encoding="utf-8") as f:
            f.write(svg.document())
    elif fmt == "png" and svg.raster is not None:
        with open(out, "wb") as f:
            f.write(svg.raster.png())
    else:
        _render(svg.document(), out, fmt)
