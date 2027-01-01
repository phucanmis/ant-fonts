"""Stop a release whose files have the right family name but old contents.
--build DIR also compares a fresh scripts/build_all.py output with the distributed Ant Sans files."""
import argparse, re
from pathlib import Path
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
ROOT=Path(__file__).resolve().parent.parent
PACKAGE='1.2.1'
# Version inside the fonts (name ID 5), separate from the package version.
FONTS={'Ant Sans':('1.200',40),'Ant Mono':('1.100',20)}
# Advances of the approved Regular cut: letters are narrower than 1.100, digits are not.
REGULAR={'a':532,'m':846,'n':558,'o':576,'D':644,'zero':656}
SKIP={'head','DSIG','FFTM'}
def outlines(f):
    gs=f.getGlyphSet();r={}
    for n in f.getGlyphOrder():
        pen=DecomposingRecordingPen(gs);gs[n].draw(pen);r[n]=pen.value
    return r
def same(a,b,what):
    """Equal meaning, not equal bytes: compression and timestamps may differ."""
    assert a.getGlyphOrder()==b.getGlyphOrder(),(what,'glyph order')
    assert a.getBestCmap()==b.getBestCmap(),(what,'cmap')
    assert a['hmtx'].metrics==b['hmtx'].metrics,(what,'advances')
    assert outlines(a)==outlines(b),(what,'outlines')
    names=lambda f:sorted((r.platformID,r.langID,r.nameID,r.toUnicode()) for r in f['name'].names)
    assert names(a)==names(b),(what,'names')
    for t in ('GPOS','GSUB','GDEF','OS/2','hhea','post','STAT','fvar'):
        assert (t in a)==(t in b),(what,t)
        if t in a and a.getTableData(t)!=b.getTableData(t):
            # Offsets can be packed differently: compare the decoded tables.
            assert dump(a,t)==dump(b,t),(what,t)
def dump(f,t):
    import io
    s=io.StringIO();f.saveXML(s,tables=[t],writeVersion=False);return s.getvalue()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--build',type=Path);a=ap.parse_args()
    seen={k:0 for k in FONTS};ttf={};n=0
    for p in sorted([*(ROOT/'fonts').rglob('*.ttf'),*(ROOT/'web').rglob('*.woff2')]):
        f=TTFont(p);family=f['name'].getBestFamilyName();want=FONTS[family][0];seen[family]+=1
        found=f['name'].getDebugName(5)
        assert found=='Version '+want,f'{p.name}: {found}, expected Version {want}. Old file?'
        assert abs(f['head'].fontRevision-float(want))<.001,(p.name,'head.fontRevision',f['head'].fontRevision)
        if p.suffix=='.ttf':ttf[p.stem]=p
        else:same(TTFont(ttf[p.stem]),f,p.name);n+=1
    assert seen=={k:v[1] for k,v in FONTS.items()},seen
    f=TTFont(ttf['AntSans-Regular']);got={g:f['hmtx'][g][0] for g in REGULAR}
    assert got==REGULAR,('AntSans-Regular advances',got)
    css=(ROOT/'fonts.css').read_text(encoding='utf-8')
    assert f'Ant Fonts v{PACKAGE} ' in css,'fonts.css names another package version'
    for doc in ('README.md','README-VI.md','PUBLISH-INSTRUCTIONS.md'):
        pinned=set(re.findall(r'ant-fonts@v([0-9.]+[0-9])/',(ROOT/doc).read_text(encoding='utf-8')))
        assert pinned<={PACKAGE},(doc,pinned)
    print('PASS: versions, advances, CSS and',n,'WOFF2 against their TTF')
    if a.build:
        built=sorted((a.build/'ant-sans/fonts/AntSans').glob('*.ttf'));assert len(built)==20,len(built)
        for p in built:same(TTFont(p),TTFont(ttf[p.stem]),'build '+p.stem)
        print('PASS: 20 built Ant Sans fonts match the distributed ones')
if __name__=='__main__':main()
