# Ant Fonts

Ant Fonts is an independent open-font project for SAPVN4ALL, GreenDesktop, Universal Tool, GreenCapture and other services.

- **Ant Sans** — adaptation of DM Sans 4.004, designed for UI and text. 20 static TTF faces, weights 100–1000, upright and italic.
- **Ant Mono** — adaptation of JetBrains Mono 2.211, softened corners, original coding metrics, Vietnamese, contextual ligatures, box drawing and original Powerline symbols. 16 static TTF and 2 variable TTF faces, weights 100–800, upright and italic.

The deprecated Ant Sans Mono is not included in the current distribution. The original project source is retained for reproducibility.

## Embed on a website

After publishing the public repository phucanmis/ant-fonts and creating the immutable v1.1.0 tag, validate the CDN and import:

    @import url("https://cdn.jsdelivr.net/gh/phucanmis/ant-fonts@v1.1.0/sapvn4all.css");

    body { font-family: var(--sapvn-font-ui); }
    h1, h2, h3 { font-family: var(--sapvn-font-heading); }
    code, pre, .terminal { font-family: var(--sapvn-font-code); }

Or use an HTML link to fonts.css for general-purpose usage:

    <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/phucanmis/ant-fonts@v1.1.0/fonts.css">

These are **expected URLs only until the repository/tag and CDN are verified live**. Keep the URLs version-pinned. Updating requires a new release tag; never move a published tag.

For offline use, copy fonts.css, sapvn4all.css and the entire web/ directory together, keeping relative paths. The CSS defines all weights and styles, no external dependencies, and font-display: swap. Segoe UI, Arial, Consolas and generic font fallback ensure text is visible when network font downloads fail. Exact visual appearance requires the intended font to load.

## Test locally

    python -m pip install -r requirements.txt
    python scripts/verify_fonts.py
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

Run python scripts/build_all.py to rebuild into ignored .build directories and execute the original project QA without modifying committed binaries. Inspect outputs. Only after review, run python scripts/build_all.py --refresh to refresh distribution files, regenerate CSS/checksums and run release QA. A clean rebuild was executed for v1.1.0; see qa/LOCAL-VALIDATION.md.

## License

Font software and font-source materials are distributed under SIL Open Font License 1.1. See LICENSE.md, licenses/ and THIRD_PARTY_NOTICES.md. Keep original copyright notices and license texts. Ant Fonts is independent and not endorsed by Google or JetBrains. No separate permissive software license is asserted for the supplied utility scripts; choose one explicitly if desired.

## Limits

Ant Sans is static; Ant Mono also has variable fonts. The fonts are programmatic adaptations and not fully redrawn typefaces. Ant Mono preserves the original three double-cell arrows and existing Powerline symbols; it does not include full Nerd Font icons. Google Fonts evaluates originality, source format and QA; admission is not guaranteed. Public GitHub/CDN hosting is separate. Names have not received trademark clearance. Verify real browser/OS usage before general production rollout.
