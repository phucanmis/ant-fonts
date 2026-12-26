"""Validate Unicode, exact advances, OpenType layout, original terminal glyphs,
WOFF2 round trip and Vietnamese NFC/NFD raster equivalence."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import ImageFont
from fontTools.misc.roundTools import otRound
import json, unicodedata as ud
ROOT=Path(__file__).resolve().parent.parent
VI=set(range(0x1EA0,0x1EFA))|set(map(ord,'ĂăÂâĐđÊêÔôƠơƯưÁáÀàÃãÉéÈèÍíÌìÓóÒòÕõÚúÙùÝýỲỳĨĩŨũ'))|{0x300,0x301,0x302,0x303,0x306,0x309,0x31b,0x323,0x20ab}
TERMINAL=set(range(0x2500,0x25a0))|{0xe0a0,0xe0a1,0xe0a2,0xe0b0,0xe0b1,0xe0b2,0xe0b3}
def outline(f,n):
 g=f['glyf'][n];co,ep,fl=g.getCoordinates(f['glyf']);return ([(otRound(x),otRound(y)) for x,y in co],list(ep),[x&1 for x in fl])
def label(f):return f['name'].getBestFamilyName()
def verify(f,up,desc):
 c=f.getBestCmap();assert c==up.getBestCmap();assert VI<=set(c);assert TERMINAL<=set(c)
 assert f['post'].isFixedPitch and set(a for a,b in f['hmtx'].metrics.values())=={0,600,1200}
 assert {g:a for g,(a,b) in f['hmtx'].metrics.items()}=={g:a for g,(a,b) in up['hmtx'].metrics.items()}
 assert f['head'].unitsPerEm==1000
 assert (f['hhea'].ascent,f['hhea'].descent,f['hhea'].lineGap)==(up['hhea'].ascent,up['hhea'].descent,up['hhea'].lineGap)
 assert [r.FeatureTag for r in f['GSUB'].table.FeatureList.FeatureRecord]==[r.FeatureTag for r in up['GSUB'].table.FeatureList.FeatureRecord]
 assert [r.Feature.LookupListIndex for r in f['GSUB'].table.FeatureList.FeatureRecord]==[r.Feature.LookupListIndex for r in up['GSUB'].table.FeatureList.FeatureRecord]
 # One lookup is appended for soft-dotted letters.
 assert len(f['GSUB'].table.LookupList.Lookup)==len(up['GSUB'].table.LookupList.Lookup)+1
 for cp in TERMINAL:
  n=c[cp];assert outline(f,n)==outline(up,n),(desc,hex(cp))
 return {'case':desc,'coverage':len(c),'vietnamese':len(VI),'terminal_glyphs_preserved':len(TERMINAL),'advance_metrics':'exactly upstream','GSUB_features':'preserved'}
def drawcheck(p,weight=None):
 font=ImageFont.truetype(str(p),48)
 if weight:font.set_variation_by_axes([weight])
 expected=font.getlength('A')
 assert all(font.getlength(ch)==expected for ch in 'AbcXYZ0123ÔƠƯếễậđ|₫ '), (p,weight)
 dif=[]
 for cp in sorted(VI):
  ch=chr(cp);dec=ud.normalize('NFD',ch)
  if ch==dec:continue
  if font.getlength(ch)!=font.getlength(dec) or font.getmask(ch).size!=font.getmask(dec).size or bytes(font.getmask(ch))!=bytes(font.getmask(dec)):
   dif.append(f'U+{cp:04X}')
 return dif
reports=[]
for italic in [False,True]:
 suffix='-Italic' if italic else ''
 src=ROOT/'source/upstream'/('JetBrainsMono'+suffix+'-Variable.ttf')
 vp=ROOT/'fonts/variable'/('AntMono'+suffix+'-Variable.ttf')
 v=TTFont(vp);assert label(v)=='Ant Mono';assert v['fvar'].axes[0].minValue==100 and v['fvar'].axes[0].maxValue==800
 assert len(v['fvar'].instances)==8
 woff=TTFont(ROOT/'web'/(vp.stem+'.woff2'));assert woff.getBestCmap()==v.getBestCmap() and 'fvar' in woff
 for w in (100,150,200,300,400,500,600,700,750,800):
  f=instantiateVariableFont(TTFont(vp),{'wght':w},inplace=True)
  up=instantiateVariableFont(TTFont(src),{'wght':w},inplace=True)
  rec=verify(f,up,vp.name+f'@{w}');rec['NFC_NFD_raster_differences']=drawcheck(vp,w);reports.append(rec)
  print(rec['case'], 'OK',rec['NFC_NFD_raster_differences'],flush=True)
for p in sorted((ROOT/'fonts/static').glob('*.ttf')):
 f=TTFont(p);assert label(f)=='Ant Mono' and 'fvar' not in f
 italic=bool(f['head'].macStyle&2);w=f['OS/2'].usWeightClass
 src=ROOT/'source/upstream'/('JetBrainsMono'+('-Italic' if italic else '')+'-Variable.ttf')
 up=instantiateVariableFont(TTFont(src),{'wght':w},inplace=True)
 rec=verify(f,up,p.name)
 woff=TTFont(ROOT/'web'/(p.stem+'.woff2'));assert woff.getBestCmap()==f.getBestCmap()
 rec['NFC_NFD_raster_differences']=drawcheck(p)
 reports.append(rec);print(rec['case'],'OK',rec['NFC_NFD_raster_differences'],flush=True)
(ROOT/'qa/verification.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2))
print('TOTAL',len(reports),'cases')
