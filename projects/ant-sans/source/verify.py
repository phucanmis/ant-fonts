import json, unicodedata as ud
from pathlib import Path
from PIL import ImageFont
from fontTools.ttLib import TTFont
ROOT=Path(__file__).resolve().parent.parent
VI=set(range(0x1EA0,0x1EFA))|set(map(ord,'ĂăÂâĐđÊêÔôƠơƯưÁáÀàÃãÉéÈèÍíÌìÓóÒòÕõÚúÙùÝýỲỳĨĩŨũ'))|{0x300,0x301,0x302,0x303,0x306,0x309,0x31b,0x323,0x20ab}
result=[]
for p in sorted((ROOT/'fonts').glob('*/*.ttf')):
 f=TTFont(p); cmap=f.getBestCmap();assert VI<=set(cmap)
 assert f['name'].getBestFamilyName() in ['Ant Sans','Ant Sans Mono']
 assert 'fvar' not in f
 w=TTFont(ROOT/'web'/(p.stem+'.woff2'))
 assert w.getBestCmap()==cmap
 assert w['name'].getBestFamilyName()==f['name'].getBestFamilyName()
 pil=ImageFont.truetype(str(p),48)
 mismatch=[]
 for cp in sorted(VI):
  c=chr(cp);d=ud.normalize('NFD',c)
  if c==d:continue
  if pil.getlength(c)!=pil.getlength(d) or pil.getmask(c).size!=pil.getmask(d).size or bytes(pil.getmask(c))!=bytes(pil.getmask(d)):
   mismatch.append(f'U+{cp:04X}')
 mono='Mono' in p.stem
 if mono:
  assert f['post'].isFixedPitch and set(x[0] for x in f['hmtx'].metrics.values())<={0,640}
  lengths={pil.getlength(c) for c in 'AbcXYZ0123456789ƠưỆậđ|₫ '}
  assert len(lengths)==1,lengths
 result.append({'font':str(p.relative_to(ROOT)),'coverage':f'{len(VI)}/{len(VI)}','NFC_NFD_render_mismatches':mismatch,'woff2_roundtrip':'pass','mono_fixed_cell':'pass' if mono else None})
 print(p.stem,'PASS' if not mismatch else 'NFD MISMATCH '+str(mismatch))
assert len(result)==28
(ROOT/'qa/test-results.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
