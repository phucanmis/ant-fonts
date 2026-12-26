"""Release QA: coverage, HarfBuzz shaping, metrics, WOFF2, CSS and integrity."""
import argparse, hashlib, io, json, re, unicodedata as ud
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.areaPen import AreaPen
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
# Base plus marks that must be positioned by GPOS and must not keep a soft dot.
ATTACH=['J\u0301','j\u0301','J\u0303','j\u0303','M\u0303','m\u0303','J\u0307\u0303','j\u0307\u0303','i\u0323\u0301','i\u0323\u0300','i\u0323\u0303','\u012f\u0309','j\u0309','m\u0323','x\u0309','\u25cc\u0301','\u25cc\u0323','\u25cc\u0309']
def check_sans(p,f,font):
    """Regression checks for the Fontspector findings fixed in Ant Sans 1.100."""
    names=f['name'].names;os2=f['OS/2'];w=os2.usWeightClass
    assert all(r.platformID==3 for r in names),(p,'Macintosh name records')
    assert (f['name'].getDebugName(16) is None)==(w in (400,700)),(p,'redundant or missing name ID 16')
    assert os2.fsSelection&(1<<8),(p,'WWS bit')
    widths=[a for a,_ in f['hmtx'].metrics.values() if a]
    assert abs(os2.xAvgCharWidth-sum(widths)/len(widths))<=1,(p,'xAvgCharWidth')
    assert [a.AxisTag for a in f['STAT'].table.DesignAxisRecord.Axis]==['wght','ital'],(p,'STAT axes')
    assert [v.Value for v in f['STAT'].table.AxisValueArray.AxisValue]==[w,int(bool(os2.fsSelection&1))],(p,'STAT values')
    assert set(f['meta'].data)=={'dlng','slng'},(p,'meta')
    order=f.getGlyphOrder()
    for s in ATTACH:
        shaped=glyph_shape(font,s)
        assert not {order[g[0]] for g in shaped}&{'i','j','iogonek','uni1ECB','.notdef'},(p,ascii(s),'dot kept or glyph missing')
        assert len(shaped)>1 and all(g[3] or g[4] for g in shaped[1:]),(p,ascii(s),'mark not attached')
MONO_ATTACH=['J\u0301','m\u0303','i\u0323\u0301','\u012f\u0301','\u0456\u0301','\u0458\u0301','\u25cc\u0301','\u25cc\u0323']
def ink(glyphs,n):
    pen=AreaPen(glyphs);glyphs[n].draw(pen);return abs(pen.value)
def check_mono(p,f):
    """Regression checks for the Ant Mono 1.100 repairs that need no shaping."""
    assert all(r.platformID==3 for r in f['name'].names),(p,'Macintosh name records')
    assert f['OS/2'].fsSelection&(1<<8) and 'STAT' in f and 'meta' in f,(p,'WWS, STAT or meta')
    gl=f['glyf']
    for g in f.getGlyphOrder():
        if gl[g].isComposite():
            assert not any(hasattr(c,'transform') or gl[c.glyphName].isComposite() for c in gl[g].components),(p,g,'nested or transformed component')
    if 'fvar' in f:
        # The arrows must grow steadily with weight, never collapse between masters.
        for n in ('equal_greater.liga','equal_equal_greater.liga'):
            a=[ink(f.getGlyphSet(location={'wght':w}),n) for w in range(100,801,100)]
            assert a==sorted(a),(p,n,'broken interpolation',a)
def check_mono_marks(p,f,font):
    order=f.getGlyphOrder()
    for s in MONO_ATTACH:
        shaped=glyph_shape(font,s)
        assert not {order[g[0]] for g in shaped}&{'i','j','iogonek','uni1ECB','uni0456','uni0458','.notdef'},(p,ascii(s),'dot kept or glyph missing')
        assert len(shaped)>1 and all(g[3] or g[4] for g in shaped[1:]),(p,ascii(s),'mark not attached',shaped)
def inspect(p):
    f=TTFont(p);name=f['name'].getBestFamilyName();mono=name=='Ant Mono'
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
        check_sans(p,f,font)
    if mono:check_mono(p,f)
    for w in weights:
        if 'fvar' in f:font.set_variations({'wght':float(w)})
        # Ignore cluster offsets: they naturally differ between NFC and NFD.
        for cp in sorted(VI):
            s=chr(cp);d=ud.normalize('NFD',s)
            if s!=d:assert glyph_shape(font,s)==glyph_shape(font,d),(p,w,f'U+{cp:04X}','NFC/NFD mismatch')
        assert all(g[0]!=0 for g in glyph_shape(font,SAMPLE)),(p,w,'notdef in sample')
        if mono:
            assert f['post'].isFixedPitch
            check_mono_marks(p,f,font)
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
        assert a_font['name'].getBestFamilyName()==b_font['name'].getBestFamilyName()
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
