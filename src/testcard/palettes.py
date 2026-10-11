"""Colour palettes.

"classic" uses the colours of the real cards. The other palettes restyle
the decorative cards (the round broadcast cards, the grids). Measurement
patterns (levels, ramps, gamma, solid colours...) always use exact values,
whatever the palette, or they would no longer measure anything.

A palette has these keys, all "#rrggbb":
  bg       background            grid     grid lines
  light    white parts           dark     black parts
  bars     6 colours: yellow, cyan, green, magenta, red, blue
  band     yellow band           accent   red block
  text     label text            corners  4 colours for the corner squares
"""

import json
import os
import re
import subprocess

HEX = re.compile(r"#[0-9a-fA-F]{6}")


class Palette(dict):
    def __init__(self, name, values):
        super().__init__(values)
        self.name = name

    @property
    def classic(self):
        return self.name == "classic"


BUILTIN = {
    "classic": dict(
        bg="#808080", grid="#ffffff", light="#ffffff", dark="#000000",
        bars=["#ffff00", "#00ffff", "#00ff00", "#ff00ff", "#ff0000", "#0000ff"],
        band="#ffff00", accent="#ff0000", text="#ffffff",
        corners=["#c00000", "#c0c000", "#00c0c0", "#00c000"]),
    "dotfiles": dict(
        bg="#161616", grid="#5c5dad", light="#c9c925", dark="#000000",
        bars=["#c9c925", "#909737", "#5c5dad", "#802080", "#ad3737", "#202080"],
        band="#c9c925", accent="#ad3737", text="#c9c925",
        corners=["#ad3737", "#c9c925", "#5c5dad", "#909737"]),
    "amber": dict(                       # an amber monochrome monitor
        bg="#2b1a00", grid="#ffb000", light="#ffc640", dark="#000000",
        bars=["#ffc640", "#e09a00", "#b07800", "#805600", "#583a00", "#3a2600"],
        band="#ffb000", accent="#7a4a00", text="#ffc640",
        corners=["#ffb000", "#b07800", "#805600", "#e09a00"]),
    "green": dict(                       # a green phosphor terminal
        bg="#002200", grid="#33ff66", light="#66ff88", dark="#000000",
        bars=["#66ff88", "#33dd55", "#22aa44", "#178033", "#0f5522", "#0a3a18"],
        band="#33ff66", accent="#0f5522", text="#66ff88",
        corners=["#33ff66", "#22aa44", "#178033", "#33dd55"]),
}


def names():
    return sorted(BUILTIN) + ["xrdb"]


def _check(name, values):
    """Fill missing keys from classic and validate every colour."""
    base = dict(BUILTIN["classic"])
    base.update(values)
    for key, value in base.items():
        colours = value if isinstance(value, list) else [value]
        if key not in BUILTIN["classic"]:
            raise ValueError(f"palette {name}: unknown key {key!r}")
        want = len(BUILTIN["classic"][key]) if isinstance(BUILTIN["classic"][key], list) else 1
        if len(colours) != want or not all(isinstance(c, str) and HEX.fullmatch(c) for c in colours):
            raise ValueError(f"palette {name}: {key} must be {want} colour(s) like #a0b0c0")
    return Palette(name, {k: (v.lower() if isinstance(v, str) else [c.lower() for c in v])
                          for k, v in base.items()})


def from_xresources(text, name="xrdb"):
    """Build a palette from X resources (the output of `xrdb -query`), so
    cards match the terminal theme."""
    found = {}
    pattern = re.compile(r"^(?:\*|[A-Za-z]+)?[.*]?(background|foreground|color\d+)\s*:\s*(\S+)",
                         re.MULTILINE)
    for key, value in pattern.findall(text):
        m = re.fullmatch(r"rgb:([0-9a-fA-F]{2})[0-9a-fA-F]*/([0-9a-fA-F]{2})[0-9a-fA-F]*"
                         r"/([0-9a-fA-F]{2})[0-9a-fA-F]*", value)
        if m:
            value = "#" + "".join(m.groups())
        if HEX.fullmatch(value):
            found.setdefault(key, value)
    c = lambda n, fallback: found.get(f"color{n}", fallback)
    bg, fg = found.get("background", "#000000"), found.get("foreground", "#ffffff")
    return _check(name, dict(
        bg=bg, grid=c(4, fg), light=fg, dark=c(0, "#000000"),
        bars=[c(3, "#ffff00"), c(6, "#00ffff"), c(2, "#00ff00"),
              c(5, "#ff00ff"), c(1, "#ff0000"), c(4, "#0000ff")],
        band=c(3, "#ffff00"), accent=c(1, "#ff0000"), text=fg,
        corners=[c(1, "#c00000"), c(3, "#c0c000"), c(6, "#00c0c0"), c(2, "#00c000")]))


def load(spec):
    """A palette by name, "xrdb" for the current X resources, or a path to a
    JSON file with any of the keys above."""
    if spec in BUILTIN:
        return _check(spec, BUILTIN[spec])
    if spec == "xrdb":
        try:
            out = subprocess.run(["xrdb", "-query"], capture_output=True, text=True,
                                 check=True).stdout
        except (OSError, subprocess.CalledProcessError) as e:
            raise ValueError(f"palette xrdb: cannot run xrdb -query ({e})") from e
        return from_xresources(out)
    if os.path.isfile(spec):
        with open(spec, encoding="utf-8") as f:
            values = json.load(f)
        if not isinstance(values, dict):
            raise ValueError(f"palette {spec}: expected a JSON object")
        return _check(os.path.splitext(os.path.basename(spec))[0], values)
    raise ValueError(f"unknown palette {spec!r}: use {', '.join(names())} or a JSON file")
