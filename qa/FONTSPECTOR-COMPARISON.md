# Ant Sans: Fontspector before and after, 2026-12-26

"Before" is commit c1284f8 (font version 1.000). "After" is the 20 static TTFs in fonts/ant-sans/static (font version 1.100), released as project v1.1.0.

Tool: Fontspector 1.9.3, run locally on Windows with `--skip-network`. Counts are individual messages. The web version of Fontspector groups and counts messages differently, so its totals (28 FAIL and 213 WARN before, Google Fonts profile) do not match these exactly.

## Result

| Profile | FAIL before | FAIL after | WARN before | WARN after |
| --- | --- | --- | --- | --- |
| OpenType | 0 | **0** | 35 | **0** |
| Universal | 310 | **0** | 55 | **0** |
| Google Fonts | 28 | **4** | 272 | **111** |

The 4 remaining FAILs are deliberate: they reject the ExtraBlack weight, which Ant Sans keeps at 1000. This is not a Google Fonts approval.

## Rendering defects fixed

These could be seen in text.

| Finding | Problem | Fix |
| --- | --- | --- |
| shape_languages (20 FAIL) | Marks were not attached on several letters, for example Dutch J́ and j́ | Mark and mark-to-mark anchors added for all ASCII letters, dotless forms and the Vietnamese marks |
| soft_dotted (20 WARN) | ị, į and j kept their dot under a top accent | The dot is now removed before top marks |
| dotted_circle (20 WARN) | No U+25CC for showing a mark on its own | Glyph added, with anchors |
| Hook above (found while reviewing the overlap and direction findings) | The outline of U+0309 folded over itself in heavy weights | Inner edge corrected |

## Metadata and file-structure findings fixed

These do not change how normal text looks.

| Finding | Before | Fix |
| --- | --- | --- |
| no_mac_entries | 310 FAIL | Obsolete Macintosh name records removed |
| font_names, bad-names | 4 FAIL | Redundant typographic names removed from Regular, Italic, Bold and Bold Italic |
| fsselection_wws | 20 WARN | WWS bit set |
| xavgcharwidth | 14 WARN | Recalculated |
| STAT | 1 WARN | STAT table with weight and italic axes added to every face |
| overlaps_bit | 20 WARN | Overlap flags set only on glyphs whose contours really overlap |
| script_lang_tags | 20 WARN | meta table added, declaring Latin |
| separator_glyphs | 40 WARN | U+2028 and U+2029 added |
| outline_direction | 20 WARN | Reversed quote contours corrected |
| outline_colinear_vectors | 2 WARN | Zero-length and duplicate segments removed |

## Remaining FAILs (4)

| Finding | Files | Why it stays |
| --- | --- | --- |
| font_names, unsupported-style | ExtraBlack, ExtraBlackItalic | Google Fonts does not accept the style name "ExtraBlack". OpenType does. |
| weightclass, bad-value | ExtraBlack, ExtraBlackItalic | The check expects 900, but Black already uses 900. Remapping would make the two weights collide in CSS and font menus. OpenType allows 1 to 1000. |

A Google Fonts submission would need these two files left out.

## Remaining WARNs (111)

| Finding | Count | Type | Why it stays |
| --- | --- | --- | --- |
| shape_languages | 20 | Coverage | Finnish auxiliary letters Ǥǥ Ʒʒ Ǯǯ, used for Skolt Sámi, are missing. They need new type design. Vietnamese and English are not affected. |
| vendor_id | 20 | Registration | "ANT " is not registered with Microsoft. Only the owner can register it. |
| unreachable_subsetting | 20 | Google Fonts only | Refers to Google's own subset files. This project serves complete fonts. |
| outline_short_segments | 18 | Inherited drawing | Small segments in DM Sans letters such as e, æ, ß and 6. This check did not report before: it stays silent when it finds too many, and the folded hook caused that. It is not a new defect. |
| outline_alignment_miss | 17 | Inherited drawing | Points 1 to 2 units from the baseline or cap height. |
| outline_jaggy_segments | 13 | Inherited drawing | Sharp joins where bowls meet stems, mainly b, d, p, q and g. Two fewer than before. |
| outline_semi_vertical | 3 | Inherited drawing | Tapered strokes in the exclamation mark and daggers, and 1-unit slopes in some arrows. |

The four outline warnings concern shapes inherited from DM Sans, plus accented letters built from them. Compared with DM Sans instances of the same weight in Regular, Italic, Bold and Bold Italic, points moved by less than 1 of 1000 units (rounding). Redrawing them would change the design only to silence a warning.

## What changed in the design

- Advance widths, vertical metrics, weight classes and all existing character mappings are unchanged. Three kerning and Vietnamese sample strings shape identically.
- The hook above and the 24 letters that use it changed by at most 1.64% of the accent's area, from SemiBold upward. No other existing glyph changed visibly.
- 23 glyphs were added per face, all built from existing Ant Sans outlines: Ŝŝ Ǎǎ Ǔǔ Ǧǧ Ǩǩ Ȟȟ Ǿǿ Ŧŧ ſ ʻ, the dotted circle, separators and two crossbar components.
- OFL 1.1 licence text and DM Sans attribution are unchanged.

## Tests on the rebuilt files

| Test | Result |
| --- | --- |
| scripts/verify_fonts.py: 38 TTF, 22 WOFF2, coverage, HarfBuzz NFC/NFD, checksums | PASS |
| New regression checks for mark attachment, soft dots, names, STAT, WWS and meta | PASS |
| WOFF2 and TTF tables identical, all 20 faces (except head and loca, which WOFF2 rewrites) | PASS |
| Chromium 161, Firefox 162 and WebKit 27.2 on Windows 11 | PASS |

The older project script, projects/ant-sans/source/verify.py, prints "NFD MISMATCH" when Pillow has no Raqm library, because Pillow then ignores mark positioning. The previous fonts give the same count. The HarfBuzz check above is the valid one.

## Ant Mono

The reports reviewed here cover Ant Sans only, and Ant Mono's binaries are unchanged. In the same tool Ant Mono has 0 FAIL in the OpenType profile. The Universal profile still reports three FAIL types in all 18 files: Macintosh names, nested components and transformed components. Google Fonts results are in [LOCAL-VALIDATION.md](LOCAL-VALIDATION.md).

## Not tested

macOS, Linux, fonts installed in desktop applications, SAPVN4ALL, GitHub Actions and the CDN.
