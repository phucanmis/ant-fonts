"""Generate public CSS with relative URLs; works from CDN, Pages, or local HTTP."""
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
WEIGHTS={100:'Thin',200:'ExtraLight',300:'Light',400:'Regular',500:'Medium',600:'SemiBold',700:'Bold',800:'ExtraBold',900:'Black',1000:'ExtraBlack'}
out=['/* Ant Fonts v1.2.1 | SIL Open Font License 1.1 | Ant Sans + Ant Mono */',
     '/* Full character coverage. No unicode-range subsets or remote dependencies. */']
def face(family,style,weight,path):
    assert (ROOT/path).exists(),path
    out.append('''@font-face {
  font-family: "%s";
  font-style: %s;
  font-weight: %s;
  font-display: swap;
  src: url("./%s") format("woff2");
}'''%(family,style,weight,path))
for w,s in WEIGHTS.items():
    for italic in [False,True]:
        sty='Italic' if w==400 and italic else s+('Italic' if italic else '')
        face('Ant Sans','italic' if italic else 'normal',w,'web/ant-sans/AntSans-'+sty+'.woff2')
for italic in [False,True]:
    face('Ant Mono','italic' if italic else 'normal','100 800','web/ant-mono/AntMono'+('-Italic' if italic else '')+'-Variable.woff2')
(ROOT/'fonts.css').write_text('\n\n'.join(out)+'\n',encoding='utf-8',newline='\n')
(ROOT/'sapvn4all.css').write_text('''/* SAPVN4ALL TYPOGRAPHY — Ant Sans + Ant Mono */
@import url("./fonts.css");

:root {
  --sapvn-font-ui: "Ant Sans", "Segoe UI", Arial, sans-serif;
  --sapvn-font-heading: "Ant Sans", "Segoe UI", Arial, sans-serif;
  --sapvn-font-code: "Ant Mono", "JetBrains Mono", Consolas, monospace;
}
''',encoding='utf-8',newline='\n')
print('Generated fonts.css and sapvn4all.css')
