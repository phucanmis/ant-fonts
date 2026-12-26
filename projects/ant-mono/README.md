# Ant Mono v1.0.0

A softly rounded coding typeface adapted independently from JetBrains Mono 2.211 under the SIL Open Font License 1.1. Pair Ant Mono with Ant Sans for a consistent application/terminal typography system.

- Original 600-unit cell (1000 UPM), line metrics, Unicode repertoire, combining marks, contextual ligatures, box drawing, blocks and original Powerline glyphs.
- Modified hundreds of outlines at the original variable masters, introducing quadratic corner rounding, circular punctuation/dot shapes and subtle geometric bowl adjustments. The upstream monospace skeleton, widths and proportions are preserved; no glyphs were imported from DM Sans.
- 16 static TTF faces (100–800, upright and italic), 2 variable TTF faces (100–800), and matching WOFF2 files.
- See `qa/verification.json`, `qa/outline-changes.json` and the specimen for verification evidence.

Install either the variable family or the static faces (not both). Select **Ant Mono** in your editor or terminal. For web/Electron, use `web/ant-mono.css` (variable WOFF2). Try `web/specimen.html` offline.

The original three double-cell arrows and zero-width marks are preserved. Fontconfig therefore reports dual-width spacing (90), as for upstream JetBrains Mono. Standard terminal characters retain the fixed 600-unit advance. Original programming ligatures are contextual alternates; enable or disable them as desired. Full Nerd Font icons are not included.

## License & attribution

Copyright 2020 The JetBrains Mono Project Authors (https://github.com/JetBrains/JetBrainsMono). Original designers: Philipp Nurullin and Konstantin Bulenkov. Licensed under SIL Open Font License 1.1; see OFL.txt. Ant Mono is an independent derivative and is not endorsed by JetBrains. Upstream: https://github.com/google/fonts/tree/main/ofl/jetbrainsmono. The upstream binaries and metadata included under source/upstream are retained unmodified.

## Reproducible build

```sh
python -m pip install -r source/requirements.txt
python source/build.py
python source/verify.py
```

## Limitations

This is an initial programmatic design adaptation, not a manually redrawn font. Linux tooling and FreeType/HarfBuzz are used for verification. Windows, macOS and specific terminal apps still require real-world testing. No trademark/name availability search has been performed. No public repository has been published.

2026-12-26 • version 1.0.0
