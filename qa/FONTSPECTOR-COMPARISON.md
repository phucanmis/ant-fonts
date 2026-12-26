# Fontspector before and after, 2026-12-26

The first sections cover Ant Sans; [Ant Mono](#ant-mono) follows. "Before" is commit c1284f8 (font version 1.000). "After" is the 20 static TTFs in fonts/ant-sans/static (font version 1.100), released as project v1.1.0.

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

All 18 TTFs (16 static, 2 variable), font version 1.000 before and 1.100 after.

| Profile | FAIL before | FAIL after | WARN before | WARN after |
| --- | --- | --- | --- | --- |
| OpenType | 0 | **0** | 55 | **36** |
| Universal | 319 | **0** | 206 | **165** |
| Google Fonts | 81 | **21** | 424 | **329** |

### Rendering defects fixed

| Problem | Fix |
| --- | --- |
| The `=>` and `==>` ligatures collapsed into blobs in Medium, SemiBold and Bold Italic. Inherited from JetBrains Mono 2.211. | Point order of the ExtraBold master aligned. Thin to Regular and ExtraBold look as before. |
| 212 overlapping glyphs in the variable font had no overlap flag, which can show as white holes on macOS | Flags set |
| i-ogonek, i-dotbelow and Cyrillic і and ј kept their dot under a top accent | Dot removed before top marks |
| Marks did not attach to the dotted circle or to some ASCII letters, such as m̃ and J́ | Anchors added |
| 11 nested and 9 mirrored or rotated composites (10 in italic), mishandled by some rasterizers | Converted to direct references or plain outlines, same shapes |

Metadata: Macintosh names and redundant names removed, WWS bit set, STAT added to the static fonts and meta to all.

Advances, line metrics, character map, ligature features and all 167 terminal glyphs are unchanged. Apart from the two arrows, no glyph shape changed by more than rounding.

### Remaining FAILs (21)

| Finding | Count | Why it stays |
| --- | --- | --- |
| shape_languages | 18 | Kazakh, Uzbek, Tajik and Turkmen Cyrillic letters are missing. They need new type design and are missing upstream too. |
| canonical_filename | 2 | Google wants `AntMono[wght].ttf`. Brackets are awkward in URLs. |
| dirname_matches_nameid_1 | 1 | Google Fonts repository layout only |

### Remaining WARNs

- **Intended:** three double-width arrows, long upstream ligature names, soft hyphen, separate static fonts, fixed-width metrics table size.
- **Coverage:** no rupee sign, polytonic Greek or U+2028/2029. Adding them is new design work or changes the upstream character map.
- **Inherited drawing:** alignment, jaggy, colinear, semi-vertical and overlapping segments, contour counts, háček construction, unused glyphs.
- **Harmless:** the horn mark varies in position by weight together with its anchor, so it renders correctly. Two Medium faces have a tiny ogonek overlap below the flagging threshold.
- **Registration and Google-only:** vendor ID and subset files.

## Not tested

Fonts installed in desktop applications, and SAPVN4ALL itself. CI and CDN results are in [LOCAL-VALIDATION.md](LOCAL-VALIDATION.md).
