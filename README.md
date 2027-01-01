# Ant Fonts

Ant Fonts is an independent open-font project for SAPVN4ALL, GreenDesktop, Universal Tool, GreenCapture and other services.

- **Ant Sans** — adaptation of DM Sans 4.004, designed for UI and text. 20 static TTF faces, weights 100–1000, upright and italic.
- **Ant Mono** — adaptation of JetBrains Mono 2.211, softened corners, original coding metrics, Vietnamese, contextual ligatures, box drawing and original Powerline symbols. 16 static TTF and 2 variable TTF faces, weights 100–800, upright and italic.

The deprecated Ant Sans Mono is not included in the current distribution. The original project source is retained for reproducibility.

## Version 1.2.1

Package 1.2.1 contains Ant Sans 1.200 and Ant Mono 1.100. The v1.2.0 tag was published by mistake with the old Ant Sans 1.100 files; use 1.2.1 instead. See [CHANGELOG.md](CHANGELOG.md).

Ant Sans uses slightly narrower Latin forms, with weight-specific adjustments to preserve space inside heavy letters. Diacritics and mark anchors follow the base letters. Digit widths, line metrics, family names and public paths are unchanged. Ant Mono remains at 1.100.

The distributed Ant Sans files apply `projects/ant-sans/source/compact.py` once to the cleaned 1.100 static outlines. The source builder applies the same step after cleanup. Install the updated TTFs to replace local copies. Applications bundling web fonts must also refresh their assets.

![Ant Sans 1.100 on the left, 1.200 on the right](docs/Ant-Sans-1.100-and-1.200.png)

## Embed on a website

Use the following CDN import to follow stable 1.x tags. Keep the same font family names.

    @import url("https://cdn.jsdelivr.net/gh/phucanmis/ant-fonts@1/sapvn4all.css");

    body { font-family: var(--sapvn-font-ui); }
    h1, h2, h3 { font-family: var(--sapvn-font-heading); }
    code, pre, .terminal { font-family: var(--sapvn-font-code); }

Or use an HTML link to fonts.css for general-purpose usage:

    <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/phucanmis/ant-fonts@1/fonts.css">

To pin a single release, replace `@1` with its exact tag: `@v1.2.1`. Allow time for CDN and browser caches to expire. Pushing to main alone does not update a version range. Never move a published tag.

For offline use, copy fonts.css, sapvn4all.css and the entire web/ directory together, keeping relative paths. The CSS defines all weights and styles, no external dependencies, and font-display: swap. Segoe UI, Arial, Consolas and generic font fallback ensure text is visible when network font downloads fail. Exact visual appearance requires the intended font to load.

## Test locally

    python -m pip install -r requirements.txt
    python scripts/verify_fonts.py
    python scripts/check_release.py
    python -m http.server 8000

Browse http://localhost:8000/ to preview the fonts. Browser QA:

    python -m pip install playwright
    python -m playwright install chromium firefox webkit
    python scripts/test_browser.py

GitHub Actions runs font coverage/shaping/integrity and browser QA. A separate manually triggered Fontspector Google Fonts audit reports Google-specific issues; it is not proof of Google Fonts approval.

## Layout

- fonts/: installation-ready TTFs (38 files).
- web/: 22 WOFF2s required for deployment (20 Ant Sans static, 2 Ant Mono variable).
- fonts.css: general-purpose @font-face declarations.
- sapvn4all.css: imports fonts.css and exposes SAPVN4ALL typography variables.
- projects/: preserved source, original input binaries, original QA reports and upstream licenses for both projects.
- scripts/: rebuild, verification, CSS generation and browser QA.
- qa/: release integrity manifest and actual verification results.
- licenses/: full original OFL texts; also included adjacent to web assets.
- index.html: editable type specimen, can also be hosted through GitHub Pages.
- PUBLISH-INSTRUCTIONS.md and CLAUDE-PUBLISH-PROMPT.md: release handoff.

## Build and versioning

Run python scripts/build_all.py to rebuild into ignored .build directories and execute the original project QA without modifying committed binaries. Inspect outputs. Only after review, run python scripts/build_all.py --refresh to refresh distribution files, regenerate CSS/checksums and run release QA. After a build, run python scripts/check_release.py --build .build to compare it with the distributed Ant Sans files. Font versions (name ID 5) and the package version are separate numbers; both are set in scripts/check_release.py and scripts/generate_css.py.

## License

Font software and font-source materials are distributed under SIL Open Font License 1.1. See LICENSE.md, licenses/ and THIRD_PARTY_NOTICES.md. Keep original copyright notices and license texts. Ant Fonts is independent and not endorsed by Google or JetBrains. No separate permissive software license is asserted for the supplied utility scripts; choose one explicitly if desired.

## Limits

Ant Sans is static; Ant Mono also has variable fonts. The fonts are programmatic adaptations and not fully redrawn typefaces. Ant Mono preserves the original three double-cell arrows and existing Powerline symbols; it does not include full Nerd Font icons. Google Fonts evaluates originality, source format and QA; admission is not guaranteed. Public GitHub/CDN hosting is separate. Names have not received trademark clearance. Verify real browser/OS usage before general production rollout.
