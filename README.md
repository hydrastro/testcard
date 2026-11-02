# testcard

**TV test cards and display test patterns, drawn at any resolution.**

![Every pattern](docs/contact-sheet.svg)

`testcard` draws 72 test cards and calibration patterns: the classic
broadcast cards (PM5544, FuBK, the RCA Indian head, Test Card F, SMPTE
RP 133, the Soviet UEIT and 0249, the EIA 1956 chart, the Zenith
monoscope, the East German DFF and Chinese GB 2097, HDTV and UHDTV
cards...), colour bars, black and white levels, gamma, ramps, zone
plate, Siemens stars, safe areas, overscan, LCD inversion patterns and
more. Every card is computed for the exact size you ask for, so lines
land on whole pixels and circles stay round, from a 320×240 handheld to
an 8K TV. Nothing is a scaled picture.

- **No dependencies**: Python 3.10+ only. SVG output and the pixel-exact
  cards (zone plate, checkerboards, noise...) need nothing else; other
  cards as PNG or PDF use `rsvg-convert` (librsvg) if installed.
- **Explains itself**: `testcard --list --long` and
  [docs/patterns.md](docs/patterns.md) tell you what each card tests and
  how to read it.
- **Themeable**: the decorative cards follow a palette, including your
  X/terminal colours (`-p xrdb`). Measurement patterns always use exact
  values.

## Install

```sh
nix run github:hydrastro/testcard -- --list      # try it
nix profile install github:hydrastro/testcard    # or install it
pipx install git+https://github.com/hydrastro/testcard
```

In a NixOS flake:

```nix
inputs.testcard.url = "github:hydrastro/testcard";
# ...
environment.systemPackages = [ inputs.testcard.packages.${pkgs.stdenv.hostPlatform.system}.default ];
# or: nixpkgs.overlays = [ inputs.testcard.overlays.default ];  then pkgs.testcard
```

Or run it from a checkout without installing: `PYTHONPATH=src python3 -m testcard`.

## Use

```sh
testcard                                # the round card at this screen's size
testcard smpte -s 1920x1080 -l nixos    # colour bars with a label
testcard zoneplate -o zone.png          # exact to the pixel, at any size
testcard levels -o cards/               # a whole group into a folder
testcard all -s 3840x2160,1366x768 -o cards/
testcard pm5544 -f svg -o - | display   # SVG on standard output
testcard pm5544 -p xrdb                 # in your terminal's colours
testcard --list --long                  # what each card is for
testcard all --show                     # all of them full screen: n, p, q
```

Show a card full screen with any image viewer, e.g. `feh -F card.png`,
`imv -f card.png` or `sxiv -f card.png`. **View at 1:1**: a viewer or
desktop that scales the image spoils the pixel patterns (that's what
`pixel-checkerboard` is there to catch).

| Option | |
|---|---|
| `PATTERN...` | names, groups (`broadcast`, `bars`, `levels`, `colour`, `geometry`, `sharpness`, `panel`) or `all`; default `pm5544` |
| `-s WxH[,WxH...]` | size(s); default: the current screen (xrandr), else 1920x1080 |
| `-l TEXT` | text for the cards' label boxes (host name, station ID...) |
| `-p NAME[,NAME...]` | `classic` (default), `dotfiles`, `amber`, `green`, `xrdb`, or a JSON file |
| `-o FILE\|DIR\|-` | one card to a file, several to a folder, `-` for SVG on stdout |
| `-f png\|svg\|pdf` | default: from the file name, else PNG |
| `--name TEMPLATE` | file names in a folder: `{pattern} {width} {height} {palette} {format}` |
| `--contact-sheet FILE` | all chosen cards, small, on one page |

### Palettes

A palette file is JSON with any of these keys (the rest come from
`classic`):

```json
{
  "bg": "#161616", "grid": "#5c5dad", "light": "#c9c925", "dark": "#000000",
  "bars": ["#c9c925", "#909737", "#5c5dad", "#802080", "#ad3737", "#202080"],
  "band": "#c9c925", "accent": "#ad3737", "text": "#c9c925",
  "corners": ["#ad3737", "#c9c925", "#5c5dad", "#909737"]
}
```

`bars` are yellow, cyan, green, magenta, red and blue, in that order.

### From Python

```python
from testcard import draw
svg = draw("siemens-star", 2560, 1440)
open("star.svg", "w").write(svg.document())
```

## The patterns

| Group | Patterns |
|---|---|
| Broadcast test cards | `pm5544` `pm5544-full` `fubk` `spectrum` `grid` `rca-monoscope` `test-card-f` `smpte-rp133` `ueit` `table-0249` `eia-1956` `pm5540` `ring-wedges` `china-hdtv` `rca-indian-head` `zenith` `gb2097` `china-uhdtv` `dff-colour` `dff-mono` `ebu-mono` `oud-testbeeld` `stand-by` |
| Colour bars | `smpte` `smpte-hd` `ebu-bars` `ebu-bars-75` `bbc-electronic` `ntv7` |
| Levels | `black-level` `white-level` `pluge` `greyscale` `ramps` `gamma` |
| Colour | `patches24` `hue-sweep` `solid-black` `solid-white` `solid-grey` `solid-red` `solid-green` `solid-blue` `solid-cyan` `solid-magenta` `solid-yellow` `colour-wheel` `cie-1931` |
| Geometry | `crosshatch` `dots` `aspect` `safe-areas` `overscan` `border` `ruler` `ball-chart` `keystone` |
| Sharpness | `zoneplate` `siemens-star` `multiburst` `checkerboard` `ansi-contrast` `pixel-checkerboard` `pixel-lines` `resolution` `text` `focus` `wedges` |
| LCD panels | `inversion` `noise` `subpixel` `viewing-angle` |

Pictures and what each one is for: [docs/patterns.md](docs/patterns.md).

### A quick monitor check

1. `pixel-checkerboard`: even grey, no moiré → you're at native resolution, 1:1.
2. `border`: four coloured lines on every side → nothing is cropped.
3. `black-level` and `white-level`: nearly all patches visible → no crushed shadows or clipped highlights.
4. `gamma`: the squares vanish around 2.2 → normal sRGB response.
5. `ramps`: smooth, no bands → enough bit depth along the way.
6. `solid-*` in a dark room → dead or stuck pixels, backlight bleed.

## Vectors or pixels?

Almost every card is pure vector graphics: shapes and gradients, so the
SVG and PDF scale to any size and print sharply. Eight cards are pixel
images on purpose (and `china-hdtv` embeds a zone plate the same way), because what they test **is** individual pixels:

| Card | Why it can't be a vector |
|---|---|
| `pixel-checkerboard`, `pixel-lines`, `inversion` | alternating single pixels; a vector version gets anti-aliased into flat grey, or changes when scaled |
| `gamma` (the striped fields) | needs exactly one bright line, one dark line |
| `zoneplate`, `multiburst` | cosine waves sampled once per pixel, up to the finest detail a screen can show; SVG has no sine primitive, and approximating them with shapes would add the very artefacts they are meant to reveal |
| `noise` | random per pixel by definition |

These are still computed for the size you ask; they're never a stored
image scaled up. They're written as PNG (embedded at 1:1 in SVG and PDF).
The pictures in this README and in `docs/` are SVG files made by
`make gallery` from the same code, so there are no stored images in the
repository either: the eight pixel cards are PNG data inside their SVG.
Python's standard library is enough for that: a PNG is a small header,
the rows of pixels compressed with zlib, and a CRC32 per chunk (see
`src/testcard/raster.py`).

## About the cards

The cards are original drawings of well-known layouts and standard
geometry (SMPTE, EBU, ITU-R BT.814, EBU R95...), computed from scratch.
Wedges and gratings are drawn to the TV lines or MHz they are labelled
with, at the size asked, rather than scaled from the original.
They don't copy broadcasters' artwork: no photos, no logos. Names like
"PM5544" or "FuBK" identify the layout a card follows; the trademarks
belong to their owners.

One exception: `rca-indian-head` carries the portrait of the 1939 RCA
card, a 1938 drawing that is treated as public domain. It is stored as
vector shapes (from the grey-level trace hosted on Wikimedia Commons),
compressed in `src/testcard/patterns/_portrait.py`, so it stays sharp at
any size and takes the palette's colours like the rest of the card.
`rca-monoscope` is the same idea without the portrait.

## Develop

```sh
nix develop          # python, librsvg, ruff
make test            # unit tests
make lint            # ruff
make gallery docs    # regenerate docs/gallery, the contact sheet and docs/patterns.md
nix flake check      # tests + every card rendered through rsvg-convert
```

A new pattern is a function in `src/testcard/patterns/` decorated with
`@pattern(name, group, title)`. Its docstring becomes its documentation,
and the tests pick it up automatically (every size from 1×1 to portrait 4K,
every palette).

## License

MIT, see [LICENSE](LICENSE).
