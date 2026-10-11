# Changelog

All notable changes are listed here. Versions follow
[Semantic Versioning](https://semver.org/).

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
