# Changelog

## 1.200 — 2027-01-01 (package 1.2.1)
- Latin letters about 3% narrower in running text, set per letter group and weight by source/compact.py; stems and sidebearings of broad letters are kept.
- Accents and mark anchors follow the letters. Digit widths, vertical metrics, weight classes and names are unchanged.

## 1.1.0 — 2026-12-26
- Marks now attach correctly on all ASCII letters, dotless forms and the dotted circle; ị, į and j lose their dot under top accents.
- Corrected the self-folding outline of the hook above in SemiBold and heavier weights.
- Added 23 glyphs per face, built from existing outlines (Ŝ Ǎ Ǔ Ǧ Ǩ Ȟ Ǿ Ŧ in both cases, ſ, ʻ, dotted circle, separators and two crossbar components).
- Added STAT and meta tables; corrected names, WWS flag, average width and overlap flags.
- No advance-width, vertical-metric or weight-class changes. ExtraBlack stays at 1000.
- Fontspector OpenType and Universal profiles: 0 FAIL, 0 WARN. See qa/FONTSPECTOR-COMPARISON.md in the repository root.

## 1.0.0 — 2026-12-26
- Forked DM Sans 4.004, retaining original copyright and OFL.
- Added complete Vietnamese precomposed letters, including horned vowels, hook-above, dot-below and combined tone marks, plus decomposed text support.
- Added Vietnamese đồng sign.
- Released 20 proportional static TTF/WOFF2 faces.
- Added 8 fixed-width Ant Sans Mono TTF/WOFF2 faces with distinct I/l/0 and basic terminal box drawing.
- Added offline specimen, reproducible build script, upstream binaries and automated coverage/rendering tests.
- Pre-publication fixes: flattened nested composites, set the REGULAR flag on all upright non-Bold faces, flagged the overlapping hook. No design or advance changes.
- Files under qa/ in this project record the original pre-fix build; current results are in the repository-level qa/ directory.
