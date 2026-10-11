"""The list of patterns. Each pattern module registers its drawing
functions with @pattern; the order of registration is the order shown by
`testcard --list`."""

import inspect
from dataclasses import dataclass
from typing import Callable

GROUPS = {
    "broadcast": "Round broadcast cards",
    "bars": "Colour bars",
    "levels": "Black, white and grey levels",
    "colour": "Colour",
    "geometry": "Geometry, cropping and alignment",
    "sharpness": "Sharpness and resolution",
    "panel": "LCD panels",
}


@dataclass(frozen=True)
class Pattern:
    name: str
    group: str
    title: str
    draw: Callable          # draw(w, h, palette, label) -> Svg
    doc: str
    palette: bool           # whether the palette changes it
    label: bool             # whether it shows --label


PATTERNS = {}


def pattern(name, group, title, palette=False, label=True):
    if group not in GROUPS:
        raise ValueError(f"unknown group {group}")

    def register(func):
        if name in PATTERNS:
            raise ValueError(f"pattern {name} registered twice")
        PATTERNS[name] = Pattern(name, group, title, func, inspect.cleandoc(func.__doc__ or ""),
                                 palette, label)
        return func
    return register


def select(words):
    """Expand pattern names, group names and "all" into patterns, in order,
    without duplicates. Raises KeyError for an unknown word."""
    from . import patterns  # noqa: F401  (registers everything)
    chosen = []
    for word in words:
        if word == "all":
            found = list(PATTERNS.values())
        elif word in GROUPS:
            found = [p for p in PATTERNS.values() if p.group == word]
        elif word in PATTERNS:
            found = [PATTERNS[word]]
        else:
            raise KeyError(word)
        chosen += [p for p in found if p not in chosen]
    return chosen
