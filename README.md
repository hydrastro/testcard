# testcard

**TV test cards and display test patterns, drawn at any resolution.**

![Every pattern](docs/contact-sheet.png)

`testcard` draws 44 test cards and calibration patterns: the round
broadcast cards, colour bars, black and white levels, gamma, ramps, zone
plate, Siemens stars, safe areas, overscan, LCD inversion patterns and
more. Every card is computed for the exact size you ask for, so lines
land on whole pixels and circles stay round, from a 320×240 handheld to
an 8K TV. Nothing is a scaled picture.

- **No dependencies**: Python 3.9+ only. SVG output and the pixel-exact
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
| Round broadcast cards | `pm5544` `pm5544-full` `fubk` `spectrum` `grid` |
| Colour bars | `smpte` `smpte-hd` `ebu-bars` `ebu-bars-75` |
| Levels | `black-level` `white-level` `pluge` `greyscale` `ramps` `gamma` |
| Colour | `patches24` `hue-sweep` `solid-black` `solid-white` `solid-grey` `solid-red` `solid-green` `solid-blue` `solid-cyan` `solid-magenta` `solid-yellow` |
| Geometry | `crosshatch` `dots` `aspect` `safe-areas` `overscan` `border` `ruler` |
| Sharpness | `zoneplate` `siemens-star` `multiburst` `checkerboard` `ansi-contrast` `pixel-checkerboard` `pixel-lines` `resolution` `text` |
| LCD panels | `inversion` `noise` |

Pictures and what each one is for: [docs/patterns.md](docs/patterns.md).

### A quick monitor check

1. `pixel-checkerboard`: even grey, no moiré → you're at native resolution, 1:1.
2. `border`: four coloured lines on every side → nothing is cropped.
3. `black-level` and `white-level`: nearly all patches visible → no crushed shadows or clipped highlights.
4. `gamma`: the squares vanish around 2.2 → normal sRGB response.
5. `ramps`: smooth, no bands → enough bit depth along the way.
6. `solid-*` in a dark room → dead or stuck pixels, backlight bleed.

## About the cards

The cards are original drawings of well-known layouts and standard
geometry (SMPTE, EBU, ITU-R BT.814, EBU R95...), computed from scratch.
They don't copy broadcasters' artwork: no photos, no logos. Names like
"PM5544" or "FuBK" identify the layout a card follows; the trademarks
belong to their owners.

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
