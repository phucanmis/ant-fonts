"""Release QA: coverage, HarfBuzz shaping, metrics, WOFF2, CSS and integrity."""
import argparse, hashlib, io, json, re, unicodedata as ud
from pathlib import Path
from fontTools.ttLib import TTFont
import uharfbuzz as hb
ROOT=Path(__file__).resolve().parent.parent
VI=set(range(0x1EA0,0x1EFA))|set(map(ord,'ĂăÂâĐđÊêÔôƠơƯưÁáÀàÃãÉéÈèÍíÌìÓóÒòÕõÚúÙùÝýỲỳĨĩŨũ'))|{0x300,0x301,0x302,0x303,0x306,0x309,0x31b,0x323,0x20ab}
EN=set(range(0x20,0x7F))|set(map(ord,'‘’“”–—…'))
TERM=set(range(0x2500,0x25a0))|{0xe0a0,0xe0a1,0xe0a2,0xe0b0,0xe0b1,0xe0b2,0xe0b3}
SAMPLE='Cộng hòa xã hội chủ nghĩa Việt Nam. Tiếng Việt đầy đủ: Ấ Ầ Ẩ Ẫ Ậ Ắ Ằ Ẳ Ẵ Ặ Ớ Ờ Ở Ỡ Ợ. Giá: 123.456 ₫ — The quick brown fox jumps over the lazy dog. 0123456789.'
def data(p,f):
    if p.suffix=='.ttf':return p.read_bytes()
    b=io.BytesIO();f.flavor=None;f.save(b);return b.getvalue()
def glyph_shape(font,s):
    buf=hb.Buffer();buf.add_str(s);buf.guess_segment_properties();hb.shape(font,buf)
    return [(i.codepoint,p.x_advance,p.y_advance,p.x_offset,p.y_offset) for i,p in zip(buf.glyph_infos,buf.glyph_positions)]
def name_id2(f):return f['name'].getDebugName(2)
def inspect(p):
    f=TTFont(p);name=f['name'].getDebugName(16);mono=name=='Ant Mono'
    assert name in ('Ant Sans','Ant Mono'), (p,name)
    cmap=f.getBestCmap()
    missing=(VI|EN|(TERM if mono else set()))-set(cmap)
    assert not missing,(p,'Missing codepoints',[f'U+{i:04X}' for i in sorted(missing)])
    raw=data(p,f);font=hb.Font(hb.Face(raw));hb.ot_font_set_funcs(font)
    weights=[100,200,300,400,500,600,700,800] if 'fvar' in f else [f['OS/2'].usWeightClass]
    if 'fvar' in f:
        a=next(a for a in f['fvar'].axes if a.axisTag=='wght');assert (a.minValue,a.maxValue)==(100,800)
        # Every named weight must also exist in STAT (used by OS font menus).
        stat=f['STAT'].table;ai=next(i for i,x in enumerate(stat.DesignAxisRecord.Axis) if x.AxisTag=='wght')
        named={x.NominalValue if x.Format==2 else x.Value for x in stat.AxisValueArray.AxisValue if x.Format in (1,2,3) and x.AxisIndex==ai}
        assert {i.coordinates['wght'] for i in f['fvar'].instances}==named==set(weights),(p,'STAT/fvar mismatch',named)
    assert bool(f['OS/2'].fsSelection&64)==(name_id2(f)=='Regular'),(p,'fsSelection REGULAR bit mismatch')
    if not mono:
        gl=f['glyf']
        nested=[g for g in f.getGlyphOrder() if gl[g].isComposite() and any(gl[c.glyphName].isComposite() for c in gl[g].components)]
        assert not nested,(p,'nested composites',nested)
    for w in weights:
        if 'fvar' in f:font.set_variations({'wght':float(w)})
        # Ignore cluster offsets: they naturally differ between NFC and NFD.
        for cp in sorted(VI):
            s=chr(cp);d=ud.normalize('NFD',s)
            if s!=d:assert glyph_shape(font,s)==glyph_shape(font,d),(p,w,f'U+{cp:04X}','NFC/NFD mismatch')
        assert all(g[0]!=0 for g in glyph_shape(font,SAMPLE)),(p,w,'notdef in sample')
        if mono:
            assert f['post'].isFixedPitch
            assert {a for a,b in f['hmtx'].metrics.values()}<={0,600,1200}
            assert sum(g[1] for g in glyph_shape(font,'i'*10))==sum(g[1] for g in glyph_shape(font,'W'*10))==6000
    rec={'file':p.relative_to(ROOT).as_posix(),'family':name,'cmap':len(cmap),'english_test_codepoints':len(EN),'vietnamese_test_codepoints':len(VI),'terminal_codepoints':len(TERM) if mono else 0,'weights_checked':weights,'result':'PASS'}
    return rec,f
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--update-manifest',action='store_true');a=ap.parse_args()
    ttf=list(sorted((ROOT/'fonts').rglob('*.ttf')));woff=list(sorted((ROOT/'web').rglob('*.woff2')))
    assert len(ttf)==38 and len(woff)==22,(len(ttf),len(woff))
    reports=[];fonts={}
    for p in ttf+woff:
        rec,f=inspect(p);reports.append(rec);fonts[(p.stem,p.suffix)]=f;print(p.name,rec['result'],flush=True)
    for p in woff:
        a_font=fonts[(p.stem,'.ttf')];b_font=fonts[(p.stem,'.woff2')]
        assert a_font.getBestCmap()==b_font.getBestCmap()
        assert a_font['hmtx'].metrics==b_font['hmtx'].metrics
        assert a_font['name'].getDebugName(16)==b_font['name'].getDebugName(16)
    css=(ROOT/'fonts.css').read_text();paths=re.findall(r'url\("\./([^"]+)"\)',css)
    assert len(paths)==22 and len(set(paths))==22 and all((ROOT/p).exists() for p in paths)
    assert {str(p.relative_to(ROOT)).replace('\\','/') for p in woff}==set(paths)
    files=ttf+woff+[ROOT/'fonts.css',ROOT/'sapvn4all.css']+list((ROOT/'licenses').glob('*.txt'))+list((ROOT/'web').rglob('OFL.txt'))
    expected={p.relative_to(ROOT).as_posix():sha(p) for p in files}
    manifest=ROOT/'qa/sha256.json'
    if a.update_manifest:manifest.write_text(json.dumps(expected,indent=2,sort_keys=True)+'\n',encoding='utf-8',newline='\n')
    else:assert json.loads(manifest.read_text())==expected,'Artifact integrity changed. Inspect intentional edits and regenerate manifest.'
    report={'ttf':len(ttf),'woff2':len(woff),'english':len(EN),'vietnamese':len(VI),'families':['Ant Sans','Ant Mono'],'status':'PASS','fonts':reports}
    (ROOT/'qa/verification.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')
    print('PASS:',len(ttf),'TTF,',len(woff),'WOFF2,',len(EN),'English test code points,',len(VI),'Vietnamese test code points.')
if __name__=='__main__':main()
