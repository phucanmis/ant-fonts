# Changelog

## 1.1.0 — 2026-12-26
- Fixed the => and ==> ligatures, which collapsed in Medium, SemiBold and Bold Italic (inherited from JetBrains Mono 2.211).
- Set overlap flags in the variable fonts, preventing white holes on macOS.
- Soft dots now disappear under top accents; marks attach to all ASCII letters and the dotted circle.
- Replaced nested and mirrored composites with direct references or plain outlines.
- Added STAT and meta tables; cleaned up names and the WWS flag.
- No changes to advances, line metrics, character map, terminal glyphs or ligature features.

## 1.0.0 — 2026-12-26
- Fork JetBrains Mono 2.211 as Ant Mono.
- Softened sharp line junctions with variable-compatible quadratic curves.
- Rounded compact dot contours, refined geometric bowl shapes.
- Preserved original Unicode, Vietnamese, contextual ligatures, box drawing, blocks and preexisting Powerline glyphs.
- Preserved original advance and line metrics.
- Release 16 static and 2 variable TTF fonts, matching WOFF2 files, offline specimen and reproducible build and QA source.
- Pre-publication fixes: set the REGULAR flag on all upright non-Bold static faces, added SemiBold to the variable STAT table. No outline or advance changes.
- Files under qa/ in this project record the original pre-fix build; current results are in the repository-level qa/ directory.
