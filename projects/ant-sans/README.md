# Ant Sans 1.200

Ant Sans is an independent OFL-licensed adaptation of DM Sans 4.004. It adds Vietnamese language coverage while preserving the original Latin design at the 9-point optical size (a UI-oriented design). Ant Sans Mono is a custom fixed-width adaptation for terminals, logs, code and technical interfaces.

## Font family

| Family | Weights | Styles | Files |
| --- | --- | --- | --- |
| Ant Sans | 100–1000 (10 steps) | upright, italic | 20 TTF + 20 WOFF2 |
| Ant Sans Mono | 400, 500, 600, 700 | upright, italic | 8 TTF + 8 WOFF2 |

The Mono cell is 640 font units (0.64 em) with zero-width combining marks. It includes a barred capital I, a footed lowercase l, a slashed zero, and basic single-line box drawing and block characters. Kerning and common programming ligatures are disabled in Mono.

The Vietnamese extension includes all 90 code points in U+1EA0–U+1EF9, accented letters, horned O/U, Đ/đ, the eight Vietnamese combining marks, and the đồng currency sign (₫). Existing source glyphs are preserved where available. New horn, hook, below dot, stacked accents and currency glyphs were built from original geometry and custom contours. Original Latin letter outlines for proportional Ant Sans are retained.

## Install (Windows / macOS / Linux)

- Windows: extract the ZIP, select the relevant TTF files, right-click and choose Install or Install for all users.
- macOS: open the TTF files with Font Book and install.
- Linux: copy the TTF files to `~/.local/share/fonts/AntSans/` and run `fc-cache -f`.
- Terminal: set the font family to **Ant Sans Mono**, normally Regular 400 or Medium 500; start at 13–15 pt. Restart the terminal if the font does not appear.
- Web/Electron: copy the `web/` directory and use `ant-sans.css`. In CSS, use `font-family: "Ant Sans", sans-serif` or `font-family: "Ant Sans Mono", monospace`. Set `font-weight` and `font-style` normally. No remote font dependency.
- Open `web/specimen.html` to preview both families in a browser. The QA folder contains a rendered specimen and test results.

## Design notes and current limits

- This initial release is a **static** font family, not a variable font. Optical size is fixed at 9 pt.
- The proportional family retains DM Sans Latin outlines; its line metrics are increased to accommodate stacked Vietnamese accents. This may change line spacing versus DM Sans.
- Mono is a geometric adaptation of proportional DM Sans, not a fully hand-redrawn coding font. Box drawing coverage is intentionally limited to basic single lines and five block glyphs. Powerline, Nerd Font icons, comprehensive pseudographics and CJK/emoji coverage require a fallback font.
- Testing uses fontTools, FreeType/HarfBuzz through Pillow, and Fontconfig in a Linux environment. Windows, macOS and real-world terminal apps should be tested before treating this as a production-grade type family.
- The Ant Sans name is used for this independent release. No trademark clearance or registry/name-availability review has been performed.

## Attribution and license

Based on DM Sans v4.004, by the DM Sans Project Authors, originally designed by Colophon Foundry and Jonny Pinhorn. Source: https://github.com/googlefonts/dm-fonts (Google Fonts distribution: https://github.com/google/fonts/tree/main/ofl/dmsans).

The original copyright notice and full SIL Open Font License v1.1 are preserved in OFL.txt and the font metadata. This adapted font is distributed under the same license. It may be bundled with software and redistributed under the OFL; it may not be sold on its own. This project is independent and is not endorsed by the original designers.

## Build from source

The build script and original upstream variable TTF files are included in `source/`. Their SHA-256 checksums are in `qa/upstream-sha256.txt`. Build with Python 3 and install the included requirements:

```sh
python -m pip install -r source/requirements.txt
python source/build.py --upstream source/upstream --output .
python source/verify.py
```

Version 1.200 • 2027-01-01
