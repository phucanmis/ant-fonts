# Publish Ant Fonts to GitHub and jsDelivr

## 1. Repository

Create https://github.com/phucanmis/ant-fonts (Public). Initialize with a README. Do not select another font license; the package has both original OFL 1.1 notices. Choose main as default branch.

Clone the repository, copy the CONTENTS of the package inside the clone (including .github), inspect changes. Keep the existing .git directory. Do not commit this ZIP as the sole repository payload or force push.

## 2. Local QA

    python -m pip install -r requirements.txt
    python scripts/verify_fonts.py
    python -m pip install playwright
    python -m playwright install chromium firefox webkit
    python scripts/test_browser.py

Require 38 TTF and 22 WOFF2, 102 English and 143 Vietnamese test codepoints, all NFC/NFD shaping checks. Preserve Ant Mono's standard 600-unit cell and existing terminal symbols. Review browser screenshots and blocked-font fallback. See qa/verification.json.

Official Google Fonts profile audit (for a possible later Google Fonts submission):

    fontspector -p googlefonts -l warn fonts/ant-sans/static/*.ttf
    fontspector -p googlefonts -l warn fonts/ant-mono/variable/*.ttf
    fontspector -p googlefonts -l warn fonts/ant-mono/static/*.ttf

Use the manually triggered Fontspector workflow. Report any failures and distinguish actual font defects from Google-specific submission requirements. Don't suppress failures.

## 3. Git release

Use your authenticated account. Never include PATs, SSH keys or credentials in the repository. After review:

    git status
    git add .
    git diff --cached --stat
    git commit -m "Release Ant Fonts v1.1.0 with web assets and QA"
    git push origin main

Check the Font QA GitHub Actions runs, fix any validated release-blocking defects and wait for green. Then create an immutable tag:

    git tag -a v1.1.0 -m "Ant Fonts v1.1.0"
    git push origin v1.1.0

If v1.1.0 already exists, inspect it. Do not overwrite a published tag. Use a new version for changed assets. A GitHub release can optionally add an installable TTF ZIP and licenses.

## 4. CDN URL

Expected after the tag is published:

- https://cdn.jsdelivr.net/gh/phucanmis/ant-fonts@v1.1.0/fonts.css
- https://cdn.jsdelivr.net/gh/phucanmis/ant-fonts@v1.1.0/sapvn4all.css
- https://cdn.jsdelivr.net/gh/phucanmis/ant-fonts@v1.1.0/web/ant-sans/AntSans-Regular.woff2
- https://cdn.jsdelivr.net/gh/phucanmis/ant-fonts@v1.1.0/web/ant-mono/AntMono-Variable.woff2

Check HTTP 200, actual stylesheet content, WOFF2 signature, content type and CORS. Check all CSS relative URLs. Verify real browser loading of a page referencing CDN CSS; HTTP 200 alone is insufficient. Wait for CDN propagation if needed. If blocked within a network, use an alternate host or self-host; with fallback CSS text remains readable. No CDN guarantees worldwide connectivity.

## 5. SAPVN4ALL integration

Replace old Google Fonts import with:

    @import url('https://cdn.jsdelivr.net/gh/phucanmis/ant-fonts@v1.1.0/sapvn4all.css');

The file defines --sapvn-font-ui, --sapvn-font-heading and --sapvn-font-code. Put @import before normal CSS rules. For HTML, a link element is usually more efficient. Offline apps can use the same local assets.

## 6. Future Google Fonts

GitHub CDN does not require Google Fonts approval. For a formal submission, review https://googlefonts.github.io/gf-guide/onboarding.html. Existing fonts are derivative designs; originality, font-editor source format and Fontspector results may need significant additional work. Do not claim approval before actual review.
