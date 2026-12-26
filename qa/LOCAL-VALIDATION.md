# Package validation — 2026-12-26

Host: Windows 11 Pro, Python 3.15, FontTools 4.61.1, Fontspector 1.9.3, Playwright.

## PASS

- 38 TTF and 22 WOFF2 load; 102 English and 143 Vietnamese test codepoints are covered.
- HarfBuzz NFC/NFD shaping equivalence for every tested weight and style.
- Ant Mono: fixed 600-unit advance; all 167 terminal glyph outlines identical to upstream.
- WOFF2 and TTF agree on cmap, advances and names; every CSS URL resolves; checksums match qa/sha256.json.
- No Vietnamese precomposed letter (U+1EA0–1EF9) exceeds the declared ascent/descent.
- Browser QA on Windows: Chromium 161, Firefox 162 and WebKit 27.2 (Playwright builds) each load all 22 WOFF2 files and all 36 weight/style combinations. Text stays visible with WOFF2 blocked.
- Both families were rebuilt from source for v1.1.0.

## Defects fixed before first publication

| Defect | Scope | Fix |
| --- | --- | --- |
| Nested composite glyphs, mishandled by some rasterizers and PDF tools | 72 Vietnamese glyphs in each Ant Sans face | Components flattened |
| fsSelection REGULAR bit unset although the legacy style name is "Regular" | Non-Bold upright static faces of both families other than Regular | Bit set |
| SemiBold (600) fell on the Medium/Bold boundary in STAT, so it had no name of its own | Ant Mono variable, upright and italic | SemiBold range 550–650 added |
| Self-overlapping hook without an overlap flag | U+0309 in Ant Sans | Flag set |
| Line-ending conversion on Windows checkouts broke checksum verification | Repository | .gitattributes added |

These fixes are commit c1284f8. Comparison with the unfixed fonts: glyph order, cmap and advances are unchanged; the largest outline difference is under 0.5 of 1000 units (component offset rounding).

## Fontspector, googlefonts profile (not a pass)

| Group | FAIL before | FAIL after |
| --- | --- | --- |
| Ant Sans static | 58 | 4 |
| Ant Mono static | 75 | 17 |
| Ant Mono variable | 14 | 4 |

Remaining FAILs, none affecting Vietnamese or English:

- Ant Sans: only the ExtraBlack style name and its weight 1000, kept on purpose.
- Ant Mono: Google Fonts file and directory naming.
- Language coverage: several Cyrillic languages in Ant Mono. Upstream also fails this check.

WARNs remain for unregistered vendor ID and outline details in both families, and for three double-width arrows and missing optional characters in Ant Mono.

Both families pass the OpenType and Universal profiles with 0 FAIL; Ant Sans also has 0 WARN. Details: [FONTSPECTOR-COMPARISON.md](FONTSPECTOR-COMPARISON.md).

## Not tested

- Installed desktop fonts in Windows, macOS or Linux applications, and SAPVN4ALL itself.
- Google Fonts acceptance and name/trademark clearance.

## After publication of v1.1.0 (commit f29e433)

- GitHub Actions run 51894673308: all 7 jobs passed. Font checks and browser QA ran on Ubuntu, Windows and macOS; Fontspector OpenType and Universal ran on Ubuntu.
- jsDelivr: both CSS files and all 22 WOFF2 files return 200 with the correct type and open CORS, and are byte-identical to the tag.
- Chromium, Firefox and WebKit on Windows loaded all 36 weight/style combinations from the CDN.
