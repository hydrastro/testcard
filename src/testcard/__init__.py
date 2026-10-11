"""testcard: TV test cards and display test patterns, drawn at any resolution.

    >>> from testcard import draw
    >>> svg = draw("pm5544", 1920, 1080, label="hello")
    >>> svg.document()[:5]
    '<?xml'
"""

__version__ = "1.0.0"


def draw(name, width, height, palette="classic", label=""):
    """Draw one pattern and return it as an Svg (see testcard.svg)."""
    from . import palettes
    from .registry import select
    (pattern,) = select([name])
    return pattern.draw(width, height, palettes.load(palette), label)
