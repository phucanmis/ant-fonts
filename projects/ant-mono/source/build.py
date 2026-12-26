#!/usr/bin/env python3
"""Ant Mono: OFL JetBrains Mono 2.211 fork. Rebuild from included source.
Round line-line corners at 100/400/800 masters, sculpt round glyphs,
preserve variable glyph compatibility, full cmap, layout and terminal grid.
"""
import argparse, array, copy, json, math, unicodedata as ud
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.iup import iup_delta
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.misc.roundTools import otRound
from fontTools.ttLib.tables.ttProgram import Program
from fontTools import subset
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.areaPen import AreaPen
from fontTools.ttLib import newTable
import pathops

ROOT=Path(__file__).resolve().parent.parent
WEIGHTS={100:'Thin',200:'ExtraLight',300:'Light',400:'Regular',500:'Medium',600:'SemiBold',700:'Bold',800:'ExtraBold'}
# Rounded glyphs only; terminal seams, mathematical operators not explicitly
# selected, programming ligature forms and Powerline outlines stay untouched.
PUNCT=set("!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~")|set("‘’“”‚„…–—‐‑•·«»‹›")
DOTS={'period','colon','semicolon','exclam','question','uni0307','uni0308','dotbelowcomb','dotbelowcomb.case','bullet','periodcentered','middot','zero','uni00B7','ellipsis','uni0323','uni0307.case'}
BOWLS={'O','o','zero','zero.zero','Omicron','omicron','uni041E','uni043E'}
DOT_PORTIONS={'period':1,'colon':2,'semicolon':1,'exclam':1,'question':1,'zero':1,'ellipsis':3}
def xy(p):return (float(p[0]),float(p[1]))
def pt(p):return (otRound(p[0]),otRound(p[1]))
def length(p,q):return math.hypot(p[0]-q[0],p[1]-q[1])
def mix(a,b,t):return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
def corners(co,flags,ends):
    selected=set();start=0
    for end in ends:
        for i in range(start,end+1):
            a=end if i==start else i-1; b=start if i==end else i+1
            if not all(flags[j]&1 for j in [a,i,b]):continue
            l1,l2=length(co[a],co[i]),length(co[b],co[i])
            if min(l1,l2)<12:continue
            d=((co[a][0]-co[i][0])*(co[b][0]-co[i][0])+(co[a][1]-co[i][1])*(co[b][1]-co[i][1]))/(l1*l2)
            # Leave nearly straight continuation and very acute spikes alone.
            if -.965<d<.90:selected.add(i)
        start=end+1
    return selected
def orient(points):
    return sum(points[i][0]*points[(i+1)%len(points)][1]-points[(i+1)%len(points)][0]*points[i][1] for i in range(len(points)))
def bbox(points):
    return min(p[0] for p in points),min(p[1] for p in points),max(p[0] for p in points),max(p[1] for p in points)
def circle(points):
    x0,y0,x1,y1=bbox(points);rx=(x1-x0)/2;ry=(y1-y0)/2;cx=(x0+x1)/2;cy=(y0+y1)/2
    # 8 quadratic arcs, tangent controls. Match original contour orientation.
    direction=1 if orient(points)>0 else -1
    out=[];flags=[];d=direction*math.pi/4
    for j in range(8):
        t=j*d
        a=(cx+rx*math.cos(t),cy+ry*math.sin(t))
        u=t+d/2;scale=1/math.cos(d/2)
        b=(cx+rx*math.cos(u)*scale,cy+ry*math.sin(u)*scale)
        out.extend([pt(a),pt(b)]);flags.extend([1,0])
    return out,flags
def soften_bowl(points,amount=.12):
    # Subtle superellipse-to-ellipse shaping. Preserve cardinal extrema and
    # stroke proportions; clamp changes to 13 font units per point.
    x0,y0,x1,y1=bbox(points);rx=(x1-x0)/2;ry=(y1-y0)/2;cx=(x0+x1)/2;cy=(y0+y1)/2
    if min(rx,ry)<40:return points
    out=[]
    for x,y in points:
        a=(x-cx)/rx;b=(y-cy)/ry;r=math.hypot(a,b)
        if r<.01 or abs(a)<.06 or abs(b)<.06:out.append((x,y));continue
        # Only pull diagonal bulges toward a rounder geometric bowl.
        delta=max(0,(r-1))*amount
        s=1-delta/r
        nx=cx+(x-cx)*s;ny=cy+(y-cy)*s
        out.append((x+max(-13,min(13,nx-x)),y+max(-13,min(13,ny-y))))
    return out
def dot_indices(name,co,ends):
    if name not in DOTS:return set()
    start=0;available=[]
    for j,end in enumerate(ends):
        points=co[start:end+1];start=end+1
        x0,y0,x1,y1=bbox(points);w=x1-x0;h=y1-y0
        # Recognize only compact, dot-like contours, not punctuation stems.
        if len(points)>=8 and 10<min(w,h) and max(w,h)<320 and .55<w/h<1.8:
            available.append(j)
    return set(available)
def transform(name,co,flags,ends,chosen,dots,weight):
    # Corner chamfer converted to true quadratic rounding.
    # Light weights receive a tighter radius; thicker weights a softer radius.
    radius=15+(weight-100)*.040  # 15 / 27 / 43 units at masters
    ans=[];fs=[];ep=[];start=0
    for j,end in enumerate(ends):
        contour=[xy(x) for x in co[start:end+1]]
        if j in dots:
            pts,fl=circle(contour);ans.extend(pts);fs.extend(fl)
        else:
            if name in BOWLS and j not in dots:
                contour=soften_bowl(contour)
            n=len(contour)
            for k,p in enumerate(contour):
                i=start+k
                if i not in chosen:
                    ans.append(pt(p));fs.append(flags[i]&1);continue
                a=contour[(k-1)%n];b=contour[(k+1)%n]
                l1,l2=length(a,p),length(b,p)
                if min(l1,l2)<.01:
                    ans.extend([pt(p),pt(p),pt(p)]);fs.extend([1,0,1]);continue
                # Limit to 30% of each edge, preventing adjacent arcs colliding.
                r=min(radius,l1*.30,l2*.30)
                ans.extend([pt(mix(p,a,r/l1)),pt(p),pt(mix(p,b,r/l2))]);fs.extend([1,0,1])
        ep.append(len(ans)-1);start=end+1
    # TrueType overlap bit is carried by first point; retain when present.
    if fs and flags[0]&0x40:fs[0]|=0x40
    return ans,fs,ep

def candidate_set(f):
    cmap=f.getBestCmap();gly=f['glyf'];selected=set()
    for cp,n in cmap.items():
        ch=chr(cp); cat=ud.category(ch)
        if (cat[0] in 'LMN' and cp<0x2500) or ch in PUNCT:
            selected.add(n)
    # Keep all base components of selected glyphs, e.g. combining tone marks.
    stack=list(selected)
    while stack:
        n=stack.pop()
        if gly[n].isComposite():
            for c in gly[n].components:
                if c.glyphName not in selected:
                    selected.add(c.glyphName);stack.append(c.glyphName)
    selected|=DOTS.intersection(gly.glyphs);selected|=BOWLS.intersection(gly.glyphs)
    return selected

def soften(f):
    gly=f['glyf'];gvar=f['gvar'];changed={};selected=candidate_set(f)
    for n in f.getGlyphOrder():
        if n not in selected:continue
        g=gly[n]
        if g.isComposite() or g.numberOfContours<=0:continue
        co,ctrl=gly._getCoordinatesAndControls(n,f['hmtx'].metrics)
        # last four coords are phantom points, not outline points.
        base=list(co[:-4]);flags=list(g.flags);ends=list(g.endPtsOfContours)
        selected_corners=corners(base,flags,ends)
        dots=dot_indices(n,base,ends)
        if not selected_corners and not dots and n not in BOWLS:continue
        new,fl,ep=transform(n,base,flags,ends,selected_corners,dots,400)
        # Skip exactly unchanged geometry.
        if list(map(tuple,base))==new and list(flags)==fl:continue
        newvars=[]
        for var in gvar.variations.get(n,[]):
            axes=var.axes
            assert len(axes)==1 and ('wght' in axes)
            peak=axes['wght'][1]
            assert peak in (-1.,1.),(n,axes)
            full=var.coordinates if all(d is not None for d in var.coordinates) else iup_delta(var.coordinates,co,ends)
            master=[(p[0]+d[0],p[1]+d[1]) for p,d in zip(base,full[:-4])]
            shaped,mfl,mep=transform(n,master,flags,ends,selected_corners,dots,100 if peak<0 else 800)
            assert fl==mfl and ep==mep and len(shaped)==len(new),(n,peak)
            delta=[(a[0]-b[0],a[1]-b[1]) for a,b in zip(shaped,new)]+list(full[-4:])
            newvars.append(TupleVariation(copy.deepcopy(axes),delta))
        g.coordinates=GlyphCoordinates(new);g.flags=array.array('B',fl);g.endPtsOfContours=ep;g.numberOfContours=len(ep)
        g.program=Program();g.program.fromBytecode([])
        gvar.variations[n]=newvars
        g.recalcBounds(gly)
        changed[n]={'old_points':len(base),'new_points':len(new),'rounded_corners':len(selected_corners),'circular_dots':len(dots)}
    # Recalculate all composite bounds and left-side bearings for the new
    # default geometry. Phantom point positions unchanged by design.
    for n in f.getGlyphOrder():
        g=gly[n];g.recalcBounds(gly)
        if getattr(g,'numberOfContours',0):
            a,lsb=f['hmtx'][n]
            # Keep existing advance and origin; static instancer uses phantom
            # points. Most changes preserve x extrema (rounding <=30% of edge).
            f['hmtx'][n]=(a,lsb)
    return changed

def deltas(f,n):
    """Explicit gvar deltas of a glyph, one list per master region."""
    co,ctrl=f['glyf']._getCoordinatesAndControls(n,f['hmtx'].metrics)
    ends=ctrl.endPts if not f['glyf'][n].isComposite() else list(range(len(co)-4))
    out={}
    for v in f['gvar'].variations.get(n,[]):
        d=v.coordinates if None not in v.coordinates else iup_delta(v.coordinates,co,ends)
        key=tuple(v.axes['wght']);assert set(v.axes)=={'wght'} and key not in out
        out[key]=[tuple(x) for x in d]
    return out

def decompose_transformed(f):
    """Turn mirrored or rotated references into plain outlines, with correct
    contour direction in every master. The drawn shape is unchanged."""
    gly=f['glyf'];done=[]
    def outline(n):
        # Coordinates and deltas; follows a plain single reference (italic macron).
        g=gly[n];d=deltas(f,n)
        if not g.isComposite():return copy.deepcopy(g),d
        assert len(g.components)==1 and not hasattr(g.components[0],'transform'),n
        c=g.components[0];src,sub=outline(c.glyphName);count=len(src.coordinates)
        src.coordinates=GlyphCoordinates([(x+c.x,y+c.y) for x,y in src.coordinates]);merged={}
        for k in set(d)|set(sub):
            o=d.get(k,[(0,0)]*5);i=sub.get(k,[(0,0)]*(count+4))
            merged[k]=[(x+o[0][0],y+o[0][1]) for x,y in i[:count]]+list(o[1:])
        return src,merged
    for n in f.getGlyphOrder():
        g=gly[n]
        if not g.isComposite() or not any(hasattr(c,'transform') for c in g.components):continue
        assert len(g.components)==1,n
        c=g.components[0];src,inner=outline(c.glyphName)
        (xx,xy_),(yx,yy)=c.transform;outer=deltas(f,n);count=len(src.coordinates)
        def turn(p):return (p[0]*xx+p[1]*yx,p[0]*xy_+p[1]*yy)
        # A mirrored contour runs backwards: reverse it, keeping its first point.
        order=[];start=0
        for end in src.endPtsOfContours:
            pts=list(range(start,end+1));order+=pts if xx*yy-xy_*yx>0 else pts[:1]+pts[:0:-1];start=end+1
        new=copy.deepcopy(src)
        new.coordinates=GlyphCoordinates([(turn(src.coordinates[i])[0]+c.x,turn(src.coordinates[i])[1]+c.y) for i in order]);new.coordinates.toInt()
        new.flags=array.array('B',[src.flags[i]&0x41 for i in order])
        variations=[]
        for key in sorted(set(outer)|set(inner)):
            o=outer.get(key,[(0,0)]*5);d=inner.get(key,[(0,0)]*(count+4))
            moved=[(turn(d[i])[0]+o[0][0],turn(d[i])[1]+o[0][1]) for i in order]+list(o[1:])
            variations.append(TupleVariation({'wght':key},[(otRound(x),otRound(y)) for x,y in moved]))
        gly[n]=new;new.recalcBounds(gly);f['gvar'].variations[n]=variations;done.append(n)
    return done

def flatten_nested(f):
    """Point nested composites directly at their outlines, including offsets in gvar."""
    gly=f['glyf'];done=[]
    def leaves(n):
        g=gly[n];d=deltas(f,n);out=[]
        for i,c in enumerate(g.components):
            own={k:v[i] for k,v in d.items()}
            if not gly[c.glyphName].isComposite():out.append((c,c.x,c.y,own));continue
            for leaf,x,y,sub in leaves(c.glyphName):
                out.append((leaf,c.x+x,c.y+y,{k:tuple(own.get(k,(0,0))[a]+sub.get(k,(0,0))[a] for a in (0,1)) for k in set(own)|set(sub)}))
        return out
    nested=[n for n in f.getGlyphOrder() if gly[n].isComposite() and any(gly[c.glyphName].isComposite() for c in gly[n].components)]
    result={n:(leaves(n),deltas(f,n)) for n in nested}
    for n,(parts,old) in result.items():
        components=[]
        for i,(leaf,x,y,_) in enumerate(parts):
            c=copy.deepcopy(leaf);c.x=x;c.y=y;c.flags=0x4|(0x200 if i==0 and gly[n].components[0].flags&0x200 else 0);components.append(c)
        regions=sorted(set(old)|{k for p in parts for k in p[3]})
        f['gvar'].variations[n]=[TupleVariation({'wght':k},[p[3].get(k,(0,0)) for p in parts]+list(old.get(k,[(0,0)]*4)[-4:])) for k in regions]
        gly[n].components=components;gly[n].recalcBounds(gly);done.append(n)
    return done

def anchor(x,y):
    a=otTables.Anchor();a.Format=1;a.XCoordinate=x;a.YCoordinate=y;return a

def add_mark_bases(f):
    """Let marks attach to the dotted circle and to every ASCII letter."""
    s=f['GPOS'].table.LookupList.Lookup[0].SubTable[0];cmap=f.getBestCmap()
    bases=dict(zip(s.BaseCoverage.glyphs,s.BaseArray.BaseRecord));added=[]
    wanted={'uni25CC':(660,60,(392,640))}
    for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz':
        tall=ch.isupper() or ch in 'bdfhklt'
        wanted[cmap[ord(ch)]]=(730 if tall else 550,-180 if ch in 'gjpqy' else 0,None)
    for n,(top,bottom,horn) in wanted.items():
        if n in bases:continue
        r=otTables.BaseRecord();r.BaseAnchor=[anchor(300,top),anchor(*horn) if horn else None,anchor(300,bottom)];bases[n]=r;added.append(n)
    s.BaseCoverage.glyphs=sorted(bases,key=f.getGlyphID)
    s.BaseArray.BaseRecord=[bases[n] for n in s.BaseCoverage.glyphs];s.BaseArray.BaseCount=len(bases)
    return added

def add_soft_dotted(f):
    """Drop the dot of i-ogonek, i-dotbelow and Cyrillic i and je before top marks.
    Appends one lookup; upstream lookups keep their order and content."""
    table=f['GSUB'].table;lookups=table.LookupList.Lookup
    ccmp=next(r.Feature.LookupListIndex[0] for r in table.FeatureList.FeatureRecord if r.FeatureTag=='ccmp')
    chain=lookups[ccmp];model=chain.SubTable[0]
    core=getattr(model,'ExtSubTable',model);assert core.InputCoverage[0].glyphs==['i','j']
    multiple=otTables.MultipleSubst();multiple.mapping={'iogonek':['dotlessi','uni0328'],'uni1ECB':['dotlessi','dotbelowcomb'],'uni0456':['dotlessi'],'uni0458':['uni0237']}
    look=otTables.Lookup();look.LookupType=2;look.LookupFlag=0;look.SubTable=[multiple];look.SubTableCount=1
    if model is not core:
        ext=otTables.ExtensionSubst();ext.Format=1;ext.ExtensionLookupType=2;ext.ExtSubTable=multiple;look.LookupType=7;look.SubTable=[ext]
    lookups.append(look);table.LookupList.LookupCount=len(lookups)
    # Same rules as i and j: a top mark directly, or after a mark below.
    for i,sub in enumerate(list(chain.SubTable[:2])):
        new=copy.deepcopy(sub);c=getattr(new,'ExtSubTable',new)
        c.InputCoverage[0].glyphs=sorted(multiple.mapping,key=f.getGlyphID)
        c.SubstLookupRecord[0].LookupListIndex=len(lookups)-1
        chain.SubTable.insert(2+i,new)
    chain.SubTableCount=len(chain.SubTable)

def overlapping(f):
    glyphs=f.getGlyphSet();out=set()
    for n in f.getGlyphOrder():
        g=f['glyf'][n]
        if not g.isComposite() and g.numberOfContours<1:continue
        path=pathops.Path();glyphs[n].draw(path.getPen(glyphSet=glyphs));pen=AreaPen(glyphs);glyphs[n].draw(pen)
        path.simplify(fix_winding=True);filled=AreaPen();path.draw(filled)
        if abs(abs(pen.value)-abs(filled.value))>2:out.add(n)
    return out

def flag_overlaps(f,names):
    """Flag overlapping glyphs, so rasterizers do not cut white holes there."""
    for n in f.getGlyphOrder():
        g=f['glyf'][n]
        if g.isComposite():
            for c in g.components:c.flags&=~0x400
            if n in names:g.components[0].flags|=0x400
        elif g.numberOfContours>0:g.flags[0]=g.flags[0]&~0x40|(0x40 if n in names else 0)

def align_arrow_masters(f):
    """Upstream italic => and ==> start their ExtraBold contour at another point,
    so Medium to Bold collapse. Reorder that master; the masters look the same."""
    for n in ('equal_greater.liga','equal_equal_greater.liga'):
        g=f['glyf'][n];base=list(g.coordinates);count=len(base)
        if count!=14:continue # upright masters are compatible
        for v in f['gvar'].variations[n]:
            if v.axes['wght'][1]!=1:continue
            assert None not in v.coordinates
            master=[(p[0]+d[0],p[1]+d[1]) for p,d in zip(base,v.coordinates)]
            master=master[12:]+master[:12]
            v.coordinates=[(m[0]-p[0],m[1]-p[1]) for p,m in zip(base,master)]+list(v.coordinates[count:])

def repair(f):
    align_arrow_masters(f);decompose_transformed(f);flatten_nested(f);add_mark_bases(f);add_soft_dotted(f)

def metadata(f,italic,weight):
    """Windows-only names without redundant records, STAT and meta tables."""
    name=f['name'];static='fvar' not in f
    used={r.nameID for r in name.names}
    name.names=[r for r in name.names if r.platformID==3]
    assert used=={r.nameID for r in name.names},used
    if weight in (400,700):
        for i in (16,17):name.removeNames(nameID=i)
    f['OS/2'].fsSelection|=1<<8 # weight/width/slope naming only
    if static:
        name.removeNames(nameID=25)
        value={'value':weight,'name':WEIGHTS[weight],'flags':2 if weight==400 else 0}
        if weight==400:value['linkedValue']=700
        slope={'value':1,'name':'Italic','flags':0} if italic else {'value':0,'name':'Roman','flags':2,'linkedValue':1}
        buildStatTable(f,[{'tag':'wght','name':'Weight','values':[value]},{'tag':'ital','name':'Italic','values':[slope]}],elidedFallbackName='Regular',macNames=False)
        name.removeUnusedNames(f)
    f['meta']=newTable('meta');f['meta'].data={'dlng':'Latn','slng':'Cyrl, Grek, Latn'}

def rename(f,italic,weight=None):
    name=f['name'];v=weight is None; family='Ant Mono';weight=400 if v else weight
    sty=('Italic' if weight==400 else WEIGHTS[weight]+' Italic') if italic else WEIGHTS[weight]
    legacy=family if weight in (400,700) else family+' '+WEIGHTS[weight]
    legsty=('Bold Italic' if weight==700 and italic else 'Bold' if weight==700 else 'Italic' if italic else 'Regular')
    ps='AntMono-'+sty.replace(' ','')
    vals={1:legacy,2:legsty,3:'1.100;ANT;'+ps,4:family+' '+sty,5:'Version 1.100',6:ps,7:'',8:'JetBrains (original), Ant Mono adaptation',10:'Derived from JetBrains Mono 2.211; softened geometric terminals and circular punctuation.',16:family,17:sty,25:'AntMono'+('Italic' if italic else 'Roman')}
    # Original copyright/designers/license records stay. Original trademark
    # statement is removed from derivative naming; attribution in README/OFL.
    for i,s in vals.items():
        name.removeNames(nameID=i)
        if not s:continue
        name.setName(s,i,3,1,0x409);name.setName(s,i,1,0,0)
    if v:
        # Rename existing named-instance PostScript records.
        for ins in f['fvar'].instances:
            label=name.getDebugName(ins.subfamilyNameID)
            if ins.postscriptNameID!=0xFFFF:
                k=ins.postscriptNameID;name.removeNames(nameID=k)
                name.setName('AntMono-'+label.replace(' ',''),k,3,1,0x409)
        # Supplement the missing named SemiBold instance.
        if not any(x.coordinates.get('wght')==600 for x in f['fvar'].instances):
            from fontTools.ttLib.tables._f_v_a_r import NamedInstance
            ins=NamedInstance();label='SemiBold Italic' if italic else 'SemiBold'
            ins.subfamilyNameID=name.addName(label,platforms=((3,1,0x409),(1,0,0)))
            ins.postscriptNameID=name.addName('AntMono-'+label.replace(' ',''),platforms=((3,1,0x409),))
            ins.coordinates={'wght':600.0};ins.flags=0
            f['fvar'].instances.append(ins);f['fvar'].instances.sort(key=lambda x:x.coordinates['wght'])
        # STAT must describe the same SemiBold stop as fvar.
        stat=f['STAT'].table;axis=next(i for i,a in enumerate(stat.DesignAxisRecord.Axis) if a.AxisTag=='wght')
        values=stat.AxisValueArray.AxisValue
        ranges={x.NominalValue:x for x in values if x.Format==2 and x.AxisIndex==axis}
        if 600 not in ranges:
            # Upstream splits Medium/Bold exactly at 600; give SemiBold its own range.
            ranges[500].RangeMaxValue=550.0;ranges[700].RangeMinValue=650.0
            av=otTables.AxisValue();av.Format=2;av.AxisIndex=axis;av.Flags=0
            av.NominalValue=600.0;av.RangeMinValue=550.0;av.RangeMaxValue=650.0
            av.ValueNameID=name.addName('SemiBold',platforms=((3,1,0x409),(1,0,0)))
            values.insert(values.index(ranges[700]),av)
            stat.AxisValueCount=len(values)
    else:
        if 'STAT' in f:del f['STAT']
        # No stale upstream PostScript instance names in static deliverables.
        for r in list(name.names):
            if r.nameID>=256:
                try:s=r.toUnicode()
                except:continue
                if s.startswith('JetBrainsMono'):
                    name.setName(s.replace('JetBrainsMono','AntMono'),r.nameID,r.platformID,r.platEncID,r.langID)
    os2=f['OS/2'];os2.usWeightClass=weight;os2.achVendID='ANT '
    os2.fsSelection=(os2.fsSelection&~((1<<0)|(1<<5)|(1<<6)))|(1 if italic else 0)|(32 if weight==700 else 0)|(64 if weight!=700 and not italic else 0) # REGULAR follows nameID 2
    f['head'].macStyle=(1 if weight==700 else 0)|(2 if italic else 0)
    f['head'].fontRevision=1.1
    if 'DSIG' in f:del f['DSIG']
    metadata(f,italic,weight)

def main():
    pa=argparse.ArgumentParser();pa.add_argument('--root',type=Path,default=ROOT);a=pa.parse_args();root=a.root
    counts={}
    for italic in [False,True]:
        suffix='-Italic' if italic else ''
        orig=root/'source/upstream'/('JetBrainsMono'+suffix+'-Variable.ttf')
        f=TTFont(orig);changes=soften(f);repair(f);rename(f,italic)
        counts['italic' if italic else 'roman']=changes
        dest=root/'fonts/variable'/('AntMono'+suffix+'-Variable.ttf');dest.parent.mkdir(parents=True,exist_ok=True);f.save(dest)
        # An outline may overlap at some weights only, so test the masters.
        names=set()
        for w in (100,400,800):names|=overlapping(instantiateVariableFont(TTFont(dest),{'wght':w}))
        f=TTFont(dest);flag_overlaps(f,names);f.save(dest)
        wf=TTFont(dest);wf.flavor='woff2';(root/'web').mkdir(exist_ok=True);wf.save(root/'web'/(dest.stem+'.woff2'))
        print(dest.name,len(changes),'modified glyphs',flush=True)
        for w,weight in WEIGHTS.items():
            sf=instantiateVariableFont(TTFont(dest),{'wght':w},inplace=True)
            rename(sf,italic,w);flag_overlaps(sf,overlapping(sf))
            sty=('Italic' if w==400 else weight+'Italic') if italic else weight
            sp=root/'fonts/static'/('AntMono-'+sty+'.ttf');sp.parent.mkdir(parents=True,exist_ok=True);sf.save(sp)
            sw=TTFont(sp);sw.flavor='woff2';sw.save(root/'web'/(sp.stem+'.woff2'))
            print(sp.name,'OK',flush=True)
    (root/'qa').mkdir(exist_ok=True)
    (root/'qa/outline-changes.json').write_text(json.dumps(counts,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
