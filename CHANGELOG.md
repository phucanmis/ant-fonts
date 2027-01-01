# Changelog

Package versions. The version inside each font (name ID 5) is listed separately.

## 1.2.1 (2027-01-01)

- Ant Sans 1.200: the 20 TTF and 20 WOFF2 files that v1.2.0 should have contained. Ant Mono stays at 1.100, byte for byte.
- Ant Sans 1.200 has slightly narrower Latin letters, set per letter group and weight. Accents follow their letters. Digit widths, line metrics, names and file paths are unchanged.
- New check `scripts/check_release.py`: stops a release when a font keeps the right name but an old version, or when TTF and WOFF2 differ in outlines.
- Removed the upload helper files from the repository root; the comparison picture moved to `docs/`.

## 1.2.0 (2027-01-01)

- Published incomplete: the tag contains only the upload helper files. The fonts in it are still Ant Sans 1.100, the same as in v1.1.0. The tag stays as it is; use 1.2.1.

## 1.1.0 (2026-12-26)

- Ant Sans and Ant Mono 1.100. See `projects/*/CHANGELOG.md`.
