#!/usr/bin/env python3
"""Build static Ant Sans and Ant Sans Mono from DM Sans v4.004 (OFL)."""
import copy, argparse, hashlib, json, unicodedata as ud
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib.tables import otTables
from fontTools.otlLib.builder import buildLookup, buildLigatureSubstSubtable
from fontTools.misc.roundTools import otRound

WEIGHTS={100:'Thin',200:'ExtraLight',300:'Light',400:'Regular',500:'Medium',600:'SemiBold',700:'Bold',800:'ExtraBold',900:'Black',1000:'ExtraBlack'}
MARKS={0x300:'gravecomb',0x301:'acutecomb',0x302:'uni0302',0x303:'tildecomb',0x306:'uni0306',0x309:'uni0309',0x31b:'uni031B',0x323:'uni0323'}
VI=set(range(0x1EA0,0x1EFA))|set(map(ord,'ĂăÂâĐđÊêÔôƠơƯưÁáÀàÃãÉéÈèÍíÌìÓóÒòÕõÚúÙùÝýỲỳĨĩŨũ'))|set(MARKS)|{0x20AB}
def bounds(f,n):
    g=f['glyf'][n];g.recalcBounds(f['glyf'])
    return tuple(getattr(g,a,0) for a in ('xMin','yMin','xMax','yMax'))
def save_glyph(f,n,g,aw=None,cp=None):
    gly=f['glyf']
    if n not in gly.glyphs:
        f.setGlyphOrder(f.getGlyphOrder()+[n])
    gly[n]=g
    g.recalcBounds(gly)
    f['hmtx'][n]=(int(aw if aw is not None else f['hmtx'][n][0]),getattr(g,'xMin',0))
    if cp is not None:
        for table in f['cmap'].tables:
            if table.isUnicode():table.cmap[cp]=n
    return n
def comp(f,n,parts,aw,cp=None):
    pen=TTGlyphPen(f['glyf'])
    for glyph,x,y,sx,sy in parts:pen.addComponent(glyph,(sx,0,0,sy,otRound(x),otRound(y)))
    g=pen.glyph()
    if g.isComposite():g.components[0].flags|=0x0400 # OVERLAP_COMPOUND
    return save_glyph(f,n,g,aw,cp)
def rect(p,x0,y0,x1,y1):
    p.moveTo((x0,y0));p.lineTo((x0,y1));p.lineTo((x1,y1));p.lineTo((x1,y0));p.closePath()
def markshape(f,w,italic):
    dotw=bounds(f,'dotaccent')[2]-bounds(f,'dotaccent')[0]
    t=round(20+(w-100)*0.090) # hook stroke, consistent with accent weight
    W=round(138+(w-100)*0.055); H=round(144+(w-100)*0.048)
    p=TTGlyphPen(None); q=TransformPen(p,(1,0,0.138 if italic else 0,1,0,0))
    # open hook, drawn with a curved shoulder and descending terminal
    q.moveTo((0,H-t*0.78));q.qCurveTo((3,H),(W*.5,H));q.qCurveTo((W,H),(W,H*.63));q.qCurveTo((W,H*.40),(W*.5+t*.22,H*.24));q.lineTo((W*.5+t*.22,0));q.lineTo((W*.5-t*.67,0));q.lineTo((W*.5-t*.67,H*.36));q.qCurveTo((W-t,H*.52),(W-t,H*.65));q.qCurveTo((W-t,H-t),(W*.48,H-t));q.qCurveTo((t*.85,H-t),(t*.82,H-t*1.02));q.closePath()
    hook=p.glyph();hook.flags[0]|=0x40 # OVERLAP_SIMPLE
    save_glyph(f,'uni0309',hook,0,0x309)
    # Below-dot from original dot accent, normalized to zero origin.
    x,y,xx,yy=bounds(f,'dotaccent')
    comp(f,'uni0323',[('dotaccent',-x,-y,1,1)],0,0x323)
    # Horn: rounded upward sweep, custom outline aligned to the letter shoulder.
    H=round(145+(w-100)*.022); W=round(145+(w-100)*.040); T=round(17+(w-100)*.075)
    p=TTGlyphPen(None);q=TransformPen(p,(1,0,.12 if italic else 0,1,0,0))
    q.moveTo((0,0));q.lineTo((0,T));q.qCurveTo((W-T,T),(W-T,H));q.lineTo((W,H));q.qCurveTo((W,0),(0,0));q.closePath()
    save_glyph(f,'uni031B',p.glyph(),0,0x31b)

def add_vietnamese(f,w,italic):
    markshape(f,w,italic)
    cmap=f.getBestCmap()
    generated={}
    def b(n):return bounds(f,n)
    # Horned letters; overlap the upper-right shoulder without leaving a gap.
    for ch in 'oOuU':
        base=cmap[ord(ch)];x0,y0,x1,y1=b(base);upper=ch.isupper()
        hn='uni%04X'%({'o':0x1a1,'O':0x1a0,'u':0x1b0,'U':0x1af}[ch])
        hw=b('uni031B')[2]; hh=b('uni031B')[3]
        # o's shoulder turns inward at its top; u's right stem extends to the top.
        attach_x=x1-round((x1-x0)*(.15 if ch.lower()=='o' else .10))
        attach_y=y1-round((y1-y0)*(.20 if ch.lower()=='o' else .095))
        hx=attach_x;hy=attach_y
        aw=max(f['hmtx'][base][0],hx+hw+round(22+w*.015))
        cp=int(hn[3:],16)
        comp(f,hn,[(base,0,0,1,1),('uni031B',hx,hy,1,1)],aw,cp)
        generated[hn]=base
    cmap=f.getBestCmap()
    for cp in sorted(VI-set(MARKS)-{0x20AB}):
        if cp in cmap:continue
        ch=chr(cp); decomp=ud.normalize('NFD',ch)
        basech=decomp[0]; codes=[ord(c) for c in decomp[1:]]
        if not codes or ord(basech) not in cmap:raise ValueError(ch)
        tone=next(c for c in codes if c not in (0x302,0x306,0x31b))
        shape=next((c for c in codes if c in (0x302,0x306,0x31b)),None)
        # Preserve base shapes and their existing accent placements.
        base=cmap[ord(basech)]
        shaped=ud.normalize('NFC',basech+(chr(shape) if shape else ''))
        stem=cmap[ord(shaped)] if len(shaped)==1 and ord(shaped) in cmap else base
        if basech=='i' and tone!=0x323:stem='dotlessi'
        bx0,by0,bx1,by1=b(base)
        sx0,sy0,sx1,sy1=b(stem)
        center=(bx0+bx1)/2
        if italic:
            # use upper part of italic base for top marks, lower part for below mark
            center+=35 if tone!=0x323 else -32
        if basech=='i' and tone!=0x323: center=(sx0+sx1)/2+(28 if italic else 0)
        aw=f['hmtx'][base][0] if basech=='i' else f['hmtx'][stem][0]
        if tone==0x323:
            mark='uni0323';mx0,my0,mx1,my1=b(mark)
            scale=.88 if w>=800 else .93
            # y has descender; dot belongs under the junction, not under its tail.
            target_y=-65 if basech.lower()=='y' else min(-62,by0-48)
            if basech.lower()=='y':center=bx0+(bx1-bx0)*.72
            px=center-(mx0+mx1)*scale/2
            py=target_y-my1*scale
            parts=[(stem,0,0,1,1),(mark,px,py,scale,scale)]
        else:
            mark=MARKS[tone]
            if basech.isupper() and mark+'.case' in f['glyf']:mark+='.case'
            mx0,my0,mx1,my1=b(mark)
            scale=1.
            target_y=by1+45
            if shape in (0x302,0x306):
                scale=.70 if tone in (0x300,0x301,0x303) else .78
                target_y=sy1+34
                # Lift marks above the circumflex/breve; subtly bias the strokes.
                if tone==0x301:center+=26
                if tone==0x300:center-=24
            elif shape==0x31b:
                # tone follows the main letter, not the right-side horn.
                target_y=by1+42
            elif basech=='i':target_y=sy1+46
            if tone==0x309:scale=.88 if shape else 1.
            px=center-(mx0+mx1)*scale/2;py=target_y-my0*scale
            parts=[(stem,0,0,1,1),(mark,px,py,scale,scale)]
        name='uni%04X'%cp
        comp(f,name,parts,aw,cp)
        generated[name]=base
        cmap=f.getBestCmap()
    # Vietnamese đồng currency: d with original stroke and a baseline bar.
    if 0x20AB not in cmap:
        base=cmap[0x111];x0,y0,x1,y1=b(base);p=TTGlyphPen(None)
        thickness=round(14+(w-100)*.075)
        rect(p,x0,-100-thickness,x1,-100)
        save_glyph(f,'ant.dongbar',p.glyph(),0)
        comp(f,'uni20AB',[(base,0,0,1,1),('ant.dongbar',0,0,1,1)],f['hmtx'][base][0],0x20AB)
        generated['uni20AB']=base
    # Canonically decomposed and partially composed sequences: ccmp ligatures.
    cmap=f.getBestCmap()
    repl={}
    for cp in VI-set(MARKS)-{0x20AB}:
        d=ud.normalize('NFD',chr(cp))
        if len(d)>1 and all(ord(c) in cmap for c in d):
            repl[tuple(cmap[ord(c)] for c in d)]=cmap[cp]
            if len(d)>2:
                for j in range(2,len(d)):
                    x=ud.normalize('NFC',d[:j])
                    if len(x)==1 and ord(x) in cmap:
                        repl[tuple(cmap[ord(c)] for c in x+d[j:])]=cmap[cp]
    if repl:
        table=f['GSUB'].table
        lookup=buildLookup([buildLigatureSubstSubtable(repl)])
        idx=len(table.LookupList.Lookup); table.LookupList.Lookup.append(lookup);table.LookupList.LookupCount+=1
        for r in table.FeatureList.FeatureRecord:
            if r.FeatureTag=='ccmp':
                r.Feature.LookupListIndex.insert(0,idx);r.Feature.LookupCount+=1
    # Class kerning inheritance for the new precomposed letters.
    for lookup in f['GPOS'].table.LookupList.Lookup:
        if lookup.LookupType!=2:continue
        for sub in lookup.SubTable:
            if sub.Format==2:
                c1=sub.ClassDef1.classDefs;c2=sub.ClassDef2.classDefs
                coverage=set(sub.Coverage.glyphs)
                for name,base in generated.items():
                    if base in coverage:
                        coverage.add(name)
                        if base in c1:c1[name]=c1[base]
                    if base in c2:c2[name]=c2[base]
                sub.Coverage.glyphs=sorted(coverage,key=f.getGlyphID)
    # Register new combining marks with GDEF (if present).
    if 'GDEF' in f and f['GDEF'].table.GlyphClassDef:
        for code in MARKS:
            f['GDEF'].table.GlyphClassDef.classDefs[cmap[code]]=3

def flatten_components(f):
    """Replace nested composites by direct references to their leaf outlines.
    Geometry is unchanged; some rasterizers and PDF tools mishandle nesting."""
    gly=f['glyf']
    def leaves(n):
        g=gly[n]
        if not g.isComposite():return [(n,(1,0,0,1,0,0))]
        out=[]
        for c in g.components:
            name,(a,b,cc,d,e,h)=c.getComponentInfo()
            for leaf,(a2,b2,c2,d2,e2,h2) in leaves(name):
                out.append((leaf,(a2*a+b2*cc,a2*b+b2*d,c2*a+d2*cc,c2*b+d2*d,e2*a+h2*cc+e,e2*b+h2*d+h)))
        return out
    for n in f.getGlyphOrder():
        g=gly[n]
        if not g.isComposite() or not any(gly[c.glyphName].isComposite() for c in g.components):continue
        pen=TTGlyphPen(gly)
        for leaf,t in leaves(n):pen.addComponent(leaf,t[:4]+(otRound(t[4]),otRound(t[5])))
        new=pen.glyph();new.components[0].flags|=0x0400 # OVERLAP_COMPOUND
        save_glyph(f,n,new)

def mono(f,w,italic):
    width=640
    # Flatten glyphs into independently centered outlines. All spacing glyphs
    # take exactly one cell; combining marks remain zero-width.
    source=f.getGlyphSet(); shapes={}
    for n in f.getGlyphOrder():
        rec=DecomposingRecordingPen(source)
        source[n].draw(rec)
        x0,y0,x1,y1=bounds(f,n)
        aw=f['hmtx'][n][0]
        if aw==0: scale=1; shift=0; newaw=0
        else:
            scale=min(1, (width-68)/max(1,x1-x0))
            shift=(width-(x1-x0)*scale)/2-x0*scale
            newaw=width
        pen=TTGlyphPen(None);rec.replay(TransformPen(pen,(scale,0,0,1,shift,0)))
        shapes[n]=(pen.glyph(),newaw)
    for n,(g,aw) in shapes.items():save_glyph(f,n,g,aw)
    # Capital I with horizontal bars; distinct from lowercase l and 1.
    stem=round(46+(w-100)*.118);p=TTGlyphPen(None)
    q=TransformPen(p,(1,0,.14 if italic else 0,1,-49 if italic else 0,0))
    rect(q,320-stem/2,0,320+stem/2,700)
    rect(q,140,0,500,stem);rect(q,140,700-stem,500,700)
    save_glyph(f,'I',p.glyph(),width)
    # Lowercase l: an open curved foot distinguishes it from pipe and I.
    p=TTGlyphPen(None);q=TransformPen(p,(1,0,.14 if italic else 0,1,-49 if italic else 0,0))
    left=260;right=left+stem; foot=435; T=round(stem*.83)
    q.moveTo((left,740));q.lineTo((right,740));q.lineTo((right,T*1.4));q.qCurveTo((right,T),(right+T*.65,T));q.lineTo((foot,T));q.lineTo((foot,0));q.lineTo((right+T*.5,0));q.qCurveTo((left,0),(left,T*1.4));q.closePath()
    save_glyph(f,'l',p.glyph(),width)
    # Slashed zero, distinguish 0 and O. Preserve original oval.
    n=f.getBestCmap()[ord('0')];rec=DecomposingRecordingPen(f.getGlyphSet());f.getGlyphSet()[n].draw(rec)
    p=TTGlyphPen(None);rec.replay(p)
    T=round(stem*.62);p.moveTo((197,175));p.lineTo((197+T,145));p.lineTo((443,525));p.lineTo((443-T,555));p.closePath()
    save_glyph(f,n,p.glyph(),width)
    # No proportional kerning or multi-cell ligatures in a terminal.
    if 'GPOS' in f:
        t=f['GPOS'].table
        for r in t.FeatureList.FeatureRecord:
            if r.FeatureTag=='kern':r.Feature.LookupListIndex=[];r.Feature.LookupCount=0
    for r in f['GSUB'].table.FeatureList.FeatureRecord:
        if r.FeatureTag in ('liga','calt','dlig','frac','aalt','ordn'):
            r.Feature.LookupListIndex=[];r.Feature.LookupCount=0
    # Common single/double line box drawing and block glyphs.
    ylo=-310;yhi=1170;mid=350;t=round(30+w*.045)
    single={0x2500:'LR',0x2502:'UD',0x250C:'RD',0x2510:'LD',0x2514:'RU',0x2518:'LU',0x251C:'UDR',0x2524:'UDL',0x252C:'LRD',0x2534:'LRU',0x253C:'LRUD'}
    for cp,dirs in single.items():
        p=TTGlyphPen(None)
        if 'L' in dirs:rect(p,0,mid-t/2,320+t/2,mid+t/2)
        if 'R' in dirs:rect(p,320-t/2,mid-t/2,width,mid+t/2)
        if 'U' in dirs:rect(p,320-t/2,mid-t/2,320+t/2,yhi)
        if 'D' in dirs:rect(p,320-t/2,ylo,320+t/2,mid+t/2)
        save_glyph(f,'uni%04X'%cp,p.glyph(),width,cp)
    for cp,box in {0x2580:(0,mid,width,yhi),0x2584:(0,ylo,width,mid),0x2588:(0,ylo,width,yhi),0x258C:(0,ylo,width/2,yhi),0x2590:(width/2,ylo,width,yhi)}.items():
        p=TTGlyphPen(None);rect(p,*box);save_glyph(f,'uni%04X'%cp,p.glyph(),width,cp)
    f['post'].isFixedPitch=1
    f['OS/2'].panose.bProportion=9

def names(f,family,w,italic):
    weight=WEIGHTS[w];style=('Italic' if w==400 else weight+' Italic') if italic else weight
    legacy_family=family if w in (400,700) else family+' '+weight
    legacy_style=('Bold Italic' if w==700 and italic else 'Bold' if w==700 else 'Italic' if italic else 'Regular')
    ps=family.replace(' ','')+'-'+style.replace(' ','')
    name=f['name']
    strings={1:legacy_family,2:legacy_style,3:'1.000;ANT;'+ps,4:family+' '+style,5:'Version 1.000',6:ps,16:family,17:style,25:family.replace(' ','')}
    # Preserve original copyright, designer and OFL records verbatim.
    for r in list(name.names):
        if r.nameID in strings:name.removeNames(nameID=r.nameID,platformID=r.platformID,platEncID=r.platEncID,langID=r.langID)
    for i,s in strings.items():
        name.setName(s,i,3,1,0x409);name.setName(s,i,1,0,0)
    name.setName('Derived from DM Sans 4.004; Vietnamese extensions and Ant Sans adaptation.',10,3,1,0x409)
    name.setName('Derived from DM Sans 4.004; Vietnamese extensions and Ant Sans adaptation.',10,1,0,0)
    os=f['OS/2'];os.usWeightClass=w
    os.fsSelection=(os.fsSelection & ~((1<<0)|(1<<5)|(1<<6))) | (1 if italic else 0) | (32 if w==700 else 0) | (64 if w!=700 and not italic else 0) # REGULAR follows nameID 2
    f['head'].macStyle=(1 if w==700 else 0)|(2 if italic else 0)
    f['head'].fontRevision=1.0
    f['post'].italicAngle=-8 if italic and f['post'].italicAngle==0 else f['post'].italicAngle
    os.achVendID='ANT '
    # Consistent line metrics, including upper stacked vowels and below-dot.
    f['OS/2'].sTypoAscender=1170;f['OS/2'].sTypoDescender=-310;f['OS/2'].sTypoLineGap=0
    f['OS/2'].usWinAscent=1170;f['OS/2'].usWinDescent=310
    f['hhea'].ascent=1170;f['hhea'].descent=-310;f['hhea'].lineGap=0
    f['OS/2'].recalcUnicodeRanges(f);f['OS/2'].recalcCodePageRanges(f)
    f['OS/2'].ulCodePageRange1 |= 1<<8
    if 'STAT' in f:del f['STAT']
    if family.endswith('Mono'):
        f['post'].isFixedPitch=1
        os.xAvgCharWidth=640

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--upstream',type=Path,default=Path(__file__).parent/'upstream');ap.add_argument('--output',type=Path,default=Path(__file__).parent.parent);args=ap.parse_args()
    result=[]; root=args.output
    for italic in [False,True]:
        file=args.upstream/('DM-Sans-Italic.ttf' if italic else 'DM-Sans.ttf')
        for w in WEIGHTS:
            f=instantiateVariableFont(TTFont(file),{'opsz':9,'wght':w},inplace=True)
            add_vietnamese(f,w,italic)
            flatten_components(f)
            for ismono in [False,True]:
                if ismono and w not in (400,500,600,700):continue
                g=copy.deepcopy(f)
                family='Ant Sans Mono' if ismono else 'Ant Sans'
                if ismono:mono(g,w,italic)
                names(g,family,w,italic)
                style=('Italic' if w==400 else WEIGHTS[w]+'Italic') if italic else WEIGHTS[w]
                stem=family.replace(' ','')+'-'+style
                folder=root/'fonts'/family.replace(' ','');folder.mkdir(parents=True,exist_ok=True)
                dest=folder/(stem+'.ttf');g.save(dest)
                check=TTFont(dest)
                missing=VI-set(check.getBestCmap())
                if missing:raise AssertionError(missing)
                if ismono:
                    advances=set(a for a,b in check['hmtx'].metrics.values())
                    assert advances<={0,640},advances
                maxy=max(bounds(check,n)[3] for n in check.getGlyphOrder())
                miny=min(bounds(check,n)[1] for n in check.getGlyphOrder())
                result.append({'file':str(dest.relative_to(root)), 'name':check['name'].getDebugName(16),'style':check['name'].getDebugName(17),'weight':w,'italic':italic,'glyphs':len(check.getGlyphOrder()),'cmap':len(check.getBestCmap()),'vietnamese_coverage':len(VI),'max_y':maxy,'min_y':miny,'fixed_pitch':bool(check['post'].isFixedPitch)})
                (root/'web').mkdir(exist_ok=True);check.flavor='woff2';check.save(root/'web'/(stem+'.woff2'))
                print(stem,'OK',maxy,miny,flush=True)
    (root/'qa'/'coverage.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
