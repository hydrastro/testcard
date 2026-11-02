# Changelog

All notable changes are listed here. Versions follow
[Semantic Versioning](https://semver.org/).

## Unreleased

- `--show`: page through the chosen cards full screen, at this screen's
  size (`testcard all --show`): `n` or Space next, `p` or Backspace
  previous, `q` quit. Uses feh, nsxiv or sxiv.
- Python 3.10 or newer: 3.9 is past its end of life, and CI runners no
  longer provide it.
- 11 more cards: `rca-indian-head` (the 1939 RCA card with its
  portrait, stored as vector shapes and following the palette),
  `zenith` (the Zenith monoscope), `gb2097` (the CCTV round card),
  `china-uhdtv` (the Chinese 4K card, gratings up to 2160 TV lines),
  `dff-colour` and `dff-mono` (East German DFF), `ebu-mono` (the EBU
  black-and-white card), `oud-testbeeld` (the old Dutch chequerboard),
  `stand-by` (a "please stand by" glitch screen), and in the bars group
  `bbc-electronic` and `ntv7`.
- 6 more broadcast cards, from around the world: `ueit` (the Soviet
  УЭИТ universal chart), `table-0249` (the Soviet 0249 resolution chart),
  `eia-1956` (the EIA resolution chart), `pm5540` (Philips' monochrome
  round card), `ring-wedges` (rings and radial fans) and `china-hdtv`
  (the Chinese 16:9 HDTV card, with an embedded zone plate). Their
  wedges and gratings are computed from TV lines and MHz at the size
  drawn.
- PNG and PDF through rsvg-convert work for cards with embedded pixels
  at 4K and up (`--unlimited`; libxml2 refused SVG files over 10 MB, so
  e.g. `zoneplate -f pdf` failed at 3840x2160).
- 11 new cards: `rca-monoscope` (the "Indian head" layout, with a
  geometric centre instead of the portrait), `test-card-f` (the frame,
  without the photo), `smpte-rp133` (medical displays), `ball-chart`,
  `keystone`, `focus`, `wedges`, `colour-wheel`, `cie-1931`, `subpixel`
  and `viewing-angle`.
- A `--name` ending in .svg (or .pdf, .png) chooses the format; the
  gallery had PNG data in .svg files, which Firefox refused.

- The pictures in the README and docs/ are SVG made by `make gallery`
  from the code, no longer stored PNGs; a test checks they are current.
- `hue-sweep` is drawn with gradients instead of pixels.

## 1.0.0 (2026-10-11)

First release as a standalone project (previously a script in hydrastro's
dotfiles).

- 44 patterns in seven groups: round broadcast cards, colour bars, levels,
  colour, geometry, sharpness and LCD panels.
- New cards: FuBK-style, EBU bars (100% and 75%), black level, white level,
  PLUGE, greyscale, colour ramps, gamma, 24 reference patches, hue sweep,
  nine solid colours, crosshatch, dots, aspect, safe areas (EBU R95),
  overscan, pixel border, rulers, zone plate, Siemens stars, multiburst,
  checkerboard, ANSI contrast, 1-pixel checkerboard and lines, resolution
  wedges, text sizes, LCD inversion patterns and noise.
- Output as SVG, PNG or PDF; pixel-exact cards are written as PNG without
  any renderer.
- Several patterns, sizes and palettes in one run; `--name` templates;
  contact sheets.
- Palettes: classic, dotfiles, amber, green, X resources (`xrdb`), or a
  JSON file.
- `--list --long` and generated docs explain every card.
- Nix flake (package, app, overlay, dev shell, checks) and unit tests.
