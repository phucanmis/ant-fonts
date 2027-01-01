# Prompt for Claude Code — Ant Fonts production validation and public release

> Historical: this prompt prepared the first publication (v1.0.0 and v1.1.0). For current releases follow PUBLISH-INSTRUCTIONS.md and CHANGELOG.md.

You are the font engineering, QA and release owner for Ant Fonts. The user owns GitHub account phucanmis and wants to publish phucanmis/ant-fonts as a public repository. This ZIP is the complete proposed repository content. Ant Sans and Ant Mono are independent OFL-licensed adaptations of DM Sans 4.004 and JetBrains Mono 2.211.

## Goals

1. Test English/Vietnamese coverage, NFC/NFD, weights/styles, font metadata, geometry, font loading, CORS, fallback and browser QA. Preserve design unless a demonstrated defect requires a fix.
2. Publish the validated project to https://github.com/phucanmis/ant-fonts with an immutable tag and a single import URL like Google Fonts.
3. Return exact verified CDN URLs and copy-paste CSS for SAPVN4ALL.

## Requirements

- Preserve all original OFL 1.1 notices, original copyright, source binary provenance and attribution. Do not replace OFL with MIT.
- Ant Sans Mono is deprecated; don't expose it in current distribution.
- Keep Ant Sans static weights 100–1000 and Ant Mono variable weights 100–800 plus static TTF downloads.
- Do not expose credentials, tokens, .env files, private data or unrelated project contents. No force push. Confirm repo identity phucanmis/ant-fonts and Public visibility.
- If tag v1.0.0 already exists, inspect it and use a new version for changed assets; never move a published tag.
- Don't change design or metrics merely to silence warnings. Explain any change, preserve licenses, rebuild/compare/retest.
- Report Google Fonts-specific audit failures honestly. Do not falsely claim Google Fonts approval.

## Work plan

1. Inspect ZIP root, README.md, README-VI.md, THIRD_PARTY_NOTICES.md and PUBLISH-INSTRUCTIONS.md. Review projects/ original source/input binaries and QA evidence. Check SHA256 and actual metadata: 38 TTF (20 Ant Sans + 16 static Ant Mono + 2 variable Ant Mono) and 22 WOFF2 (20 Ant Sans static + 2 Ant Mono variable).
2. Install dependencies: python -m pip install -r requirements.txt. Run python scripts/verify_fonts.py. Test all 102 English and 143 Vietnamese codepoints, NFC/NFD HarfBuzz shaping, all tested weights, exact names, WOFF2/cmap roundtrip, fixed Ant Mono advances, CSS URLs, checksum consistency. Only regenerate integrity manifest after reviewed intentional asset changes.
3. Install Playwright and browsers (python -m pip install playwright; python -m playwright install chromium firefox webkit). Run python scripts/test_browser.py. Verify all 22 WOFF2s load through the CSS; all 36 weight/style combinations load; test Ant Mono advances, fallback with WOFF2 blocked, and screenshots. Test Windows and macOS if possible; otherwise report limits.
4. Run Fontspector googlefonts profile separately on Ant Sans static, Ant Mono static, Ant Mono variable. Review real FAIL/WARNs; distinguish release-blocking font defects from Google Fonts policy requirements. Resolve actual defects. Save reports. Optionally rebuild with python scripts/build_all.py, compare output, and use --refresh only on approved changes.
5. Clone the initialized repository, copy package contents into clone including .github/.gitignore, inspect diff, commit/push existing default branch. Do NOT publish only the ZIP or overwrite .git. Verify GitHub Font QA Actions and manually trigger Fontspector (Google Fonts audit). Do not hide failures.
6. When required rendering/coverage tests pass, create annotated tag v1.0.0 (or next unused version if needed), push tag and optionally create a release with installable font ZIP and licenses.
7. Validate HTTPS jsDelivr endpoints after tag propagation. Check actual CSS, each relative WOFF2 URL, HTTP status, signatures, MIME and CORS. Test actual browser loading from CDN, not only curl status. If CDN unavailable, document failure and propose GitHub Pages or self-hosted assets. Never assert URLs are live before verification.
8. Return repo URL, actual commit hash, tag, verified CDN links, QA status, unresolved warnings, exact tested OS/browser coverage and copy/paste CSS. Adjust snippet to actual tag. Do not submit a Google Fonts issue unless separately requested.

## Target embedding CSS

    /* SAPVN4ALL TYPOGRAPHY — Ant Sans + Ant Mono */
    @import url('https://cdn.jsdelivr.net/gh/phucanmis/ant-fonts@v1.2.1/sapvn4all.css');

    :root {
        --sapvn-font-ui: "Ant Sans", "Segoe UI", Arial, sans-serif;
        --sapvn-font-heading: "Ant Sans", "Segoe UI", Arial, sans-serif;
        --sapvn-font-code: "Ant Mono", "JetBrains Mono", Consolas, monospace;
    }

The sapvn4all.css file already declares these variables; import alone is sufficient if apps use them. Keep the one-line import interface. Use fixed release tags, not @main. Offline fallback uses same relative-path WOFF2 files.

## Final deliverable

Verified public repo, immutable release tag, actual live CDN URLs, QA report and copy/paste CSS. If authentication, mandatory tests or CDN verification are blocked, stop and clearly report what remains.
