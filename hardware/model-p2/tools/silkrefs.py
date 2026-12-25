"""silkrefs.py <board.kicad_pcb>: one rule for the designators and values of every part, and the designators placed
on the silkscreen where they can be read. Changes only the texts of the footprints; nothing else on the board.

The rule (KiCad's own convention, which the generator did not follow for small parts):
  F.Silkscreen  the designator (R13, C35, U7 ...), 0.8 mm high, 0.15 mm stroke (JLCPCB: at least 0.8 / 0.15),
                upright, beside the part
  F.Fab         one "${REFERENCE}" in the part's middle (the assembly drawing), and the value, or for parts with
                the field "Function" (p2_design.py) that field instead of the value
So a view of F.Silkscreen shows each designator once, and a view of F.Fab shows what goes where.

Placing a designator, deterministic: a designator already on the silkscreen stays where it is if it is clear (no
pad, hole, other silkscreen or board edge in its way, not under another part). Every other one is tried at places
around its part's courtyard (above, below, left, right, at growing distance and sliding along the side, upright
first, then turned 90 degrees) and put at the first place, in that order of cost, that is clear: 0.2 mm from any pad,
0.3 mm from any hole, 0.15 mm from other silkscreen, 0.3 mm inside the board edge (for a part lying beside the board: clear of the edge), and not over another part's
courtyard (the part's body would hide it). Parts are taken largest first. A designator that finds no clear place is
reported and put where it breaks the fewest of these rules.

Three steps, so that the geometry can use shapely on the host (pip install shapely):
  silkrefs.py <board>             host: runs the other two through the KiCad root
  silkrefs.py --dump <board> <json>    inside the KiCad root: the geometry
  silkrefs.py --apply <board> <json>   inside the KiCad root: writes the texts
"""
import sys,os,json,subprocess
H=0.8; W_STROKE=0.15                       # designator size on the silkscreen
CL_PAD=0.2; CL_HOLE=0.3; CL_SILK=0.15; CL_EDGE=0.3
def _poly(ps):
    out=[]
    for i in range(ps.OutlineCount()):
        o=ps.Outline(i); out.append([(o.CPoint(k).x/1e6,o.CPoint(k).y/1e6) for k in range(o.PointCount())])
    return out
def dump(path,out):
    import pcbnew,gc
    gc.disable()
    b=pcbnew.LoadBoard(path); FS=pcbnew.F_SilkS; FC=pcbnew.F_Cu
    D={'fps':[],'edge':[],'board_silk':[]}
    ol=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(ol,True); D['edge']=_poly(ol)
    dr=b.Drawings()
    for d in [dr[i].Cast() for i in range(len(dr))]:
        if d.GetLayer()!=FS: continue
        ps=pcbnew.SHAPE_POLY_SET()
        if d.GetClass()=='PCB_TEXT':
            bb=d.GetBoundingBox(); D['board_silk'].append([[(bb.GetX()/1e6,bb.GetY()/1e6),(bb.GetRight()/1e6,bb.GetY()/1e6),(bb.GetRight()/1e6,bb.GetBottom()/1e6),(bb.GetX()/1e6,bb.GetBottom()/1e6)]])
        else:
            d.TransformShapeToPolygon(ps,FS,0,5000,pcbnew.ERROR_OUTSIDE); D['board_silk'].append(_poly(ps))
    for f in b.GetFootprints():
        f.BuildCourtyardCaches()
        crt=_poly(f.GetCourtyard(pcbnew.F_CrtYd))
        if not crt:
            bb=f.GetBoundingBox(False); crt=[[(bb.GetX()/1e6,bb.GetY()/1e6),(bb.GetRight()/1e6,bb.GetY()/1e6),(bb.GetRight()/1e6,bb.GetBottom()/1e6),(bb.GetX()/1e6,bb.GetBottom()/1e6)]]
        pads=[];holes=[]
        for p in f.Pads():
            if p.IsOnLayer(FC):
                ps=pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps,FC,0,5000,pcbnew.ERROR_OUTSIDE); pads+=_poly(ps)
            if p.GetDrillSize().x>0:
                holes.append((p.GetPosition().x/1e6,p.GetPosition().y/1e6,max(p.GetDrillSize().x,p.GetDrillSize().y)/2e6))
        silk=[]
        g=f.GraphicalItems()
        for it in [g[i].Cast() for i in range(len(g))]:
            if it.GetLayer()!=FS: continue
            ps=pcbnew.SHAPE_POLY_SET()
            if it.GetClass()=='PCB_TEXT':
                bb=it.GetBoundingBox(); silk.append([(bb.GetX()/1e6,bb.GetY()/1e6),(bb.GetRight()/1e6,bb.GetY()/1e6),(bb.GetRight()/1e6,bb.GetBottom()/1e6),(bb.GetX()/1e6,bb.GetBottom()/1e6)])
            else:
                it.TransformShapeToPolygon(ps,FS,0,5000,pcbnew.ERROR_OUTSIDE); silk+=_poly(ps)
        r=f.Reference()
        cur=None
        if r.GetLayer()==FS and r.IsVisible():
            bb=r.GetBoundingBox(); cur=dict(x=r.GetPosition().x/1e6,y=r.GetPosition().y/1e6,box=(bb.GetX()/1e6,bb.GetY()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6),
                                         h=r.GetTextHeight()/1e6,ang=r.GetTextAngleDegrees())
        # the size of the designator in the target style, upright
        t=pcbnew.PCB_TEXT(b); t.SetText(f.GetReference()); t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(H),pcbnew.FromMM(H)))
        t.SetTextThickness(pcbnew.FromMM(W_STROKE)); t.SetLayer(FS); bb=t.GetBoundingBox()
        D['fps'].append(dict(ref=f.GetReference(),crt=crt,pads=pads,holes=holes,silk=silk,cur=cur,tw=bb.GetWidth()/1e6,th=bb.GetHeight()/1e6,
                             x=f.GetPosition().x/1e6,y=f.GetPosition().y/1e6))
    json.dump(D,open(out,'w'))
def place(D,only=None):
    """only: if given, the designators that may be moved; every other one stays where it is, clear or not"""
    from shapely.geometry import Polygon,Point,box
    from shapely.ops import unary_union
    from shapely.strtree import STRtree
    def P(rings):
        ps=[Polygon(r).buffer(0) for r in rings if len(r)>=3]
        return unary_union(ps) if ps else Polygon()
    board=P(D['edge']).buffer(-CL_EDGE)
    fps={f['ref']:f for f in D['fps']}
    crt={r:P(f['crt']) for r,f in fps.items()}
    pads=unary_union([P(f['pads']) for f in fps.values()]).buffer(CL_PAD)
    holes=unary_union([Point(x,y).buffer(rr+CL_HOLE) for f in fps.values() for (x,y,rr) in f['holes']])
    hard_fixed=unary_union([pads,holes])
    silk=[P(f['silk']) for f in fps.values()]+[P(s) for s in D['board_silk']]
    silk=unary_union([s for s in silk if not s.is_empty]).buffer(CL_SILK)
    placed=[]                     # designators already put down, buffered
    outline=P(D['edge'])
    parked={r for r in fps if not outline.contains(crt[r].centroid)}     # parts lying beside the board (being placed by hand)
    def check(ref,rect):
        """(hard violations in mm2, overlap with other parts' courtyards in mm2)"""
        bad=rect.intersection(hard_fixed).area+rect.intersection(silk).area
        bad+=rect.intersection(outline.boundary.buffer(CL_EDGE)).area if ref in parked else rect.difference(board).area
        for q in placed: bad+=rect.intersection(q).area
        other=0.0
        for r,c in crt.items():
            if r!=ref and rect.intersects(c): other+=rect.intersection(c).area
        return bad,other
    res={}; report=[]
    order=sorted(fps.values(),key=lambda f:-crt[f['ref']].area)
    # first the designators that are on the silkscreen already and clear: they stay
    keep=set()
    for f in order:
        c=f['cur']
        if not c: continue
        rect=box(*c['box'])
        bad,other=check(f['ref'],rect)
        if (bad<1e-6 and other<1e-6 and c['h']>=H-1e-6) or (only is not None and f['ref'] not in only):
            keep.add(f['ref']); placed.append(rect.buffer(CL_SILK)); res[f['ref']]=dict(x=c['x'],y=c['y'],ang=c['ang'],keep=True)
    for f in order:
        ref=f['ref']
        if ref in keep: continue
        if only is not None and ref not in only:                  # not on the silkscreen (hidden, or on F.Fab) and not to be touched
            res[ref]=dict(x=0,y=0,ang=0,keep=True); continue
        cb=crt[ref].bounds; cx=(cb[0]+cb[2])/2; cy=(cb[1]+cb[3])/2
        best=None
        for ang in (0,90):
            w,h=(f['tw'],f['th']) if ang==0 else (f['th'],f['tw'])
            for gap in (0.1,0.4,0.8,1.3,2.0,3.0,4.0):
                cands=[]
                halfw=(cb[2]-cb[0])/2; halfh=(cb[3]-cb[1])/2
                for s in (0,-1,1,-2,2,-3,3,-4,4):
                    dx=s*0.5; dy=s*0.5
                    cands+=[(cx+dx,cb[1]-gap-h/2,'top'),(cx+dx,cb[3]+gap+h/2,'bottom'),(cb[0]-gap-w/2,cy+dy,'left'),(cb[2]+gap+w/2,cy+dy,'right')]
                for (x,y,side) in cands:
                    rect=box(x-w/2,y-h/2,x+w/2,y+h/2)
                    bad,other=check(ref,rect)
                    cost=(bad*1000+other*100)+abs(x-cx)*0.05+abs(y-cy)*0.05+gap+(3 if ang else 0)+({'top':0,'bottom':0.2,'left':0.5,'right':0.5}[side])
                    if best is None or cost<best[0]: best=(cost,x,y,ang,bad,other,rect)
            if best and best[4]<1e-6 and best[5]<1e-6: break
        cost,x,y,ang,bad,other,rect=best
        if bad>1e-6 or other>1e-6: report.append('%s: no clear place (in the way: %.2f mm2, under another part: %.2f mm2)'%(ref,bad,other))
        placed.append(rect.buffer(CL_SILK)); res[ref]=dict(x=x,y=y,ang=ang,keep=False)
    return res,report
def apply(path,js):
    import pcbnew,gc
    gc.disable()
    R=json.load(open(js)); b=pcbnew.LoadBoard(path); MM=pcbnew.FromMM
    n_moved=n_fab=0
    for f in b.GetFootprints():
        ref=f.GetReference(); r=f.Reference(); p=R[ref]
        if not p['keep']:
            r.SetLayer(pcbnew.F_SilkS); r.SetVisible(True)
            r.SetTextSize(pcbnew.VECTOR2I(MM(H),MM(H))); r.SetTextThickness(MM(W_STROKE))
            r.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); r.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER); r.SetMirrored(False)
            r.SetTextAngleDegrees(p['ang']); r.SetPosition(pcbnew.VECTOR2I(MM(p['x']),MM(p['y']))); n_moved+=1
        # F.Fab: one ${REFERENCE}, and the value (or the field "Function", which mkboard.py shows instead of it)
        g=f.GraphicalItems(); its=[g[i].Cast() for i in range(len(g))]
        fab=[t for t in its if t.GetClass()=='PCB_TEXT' and t.GetText()=='${REFERENCE}']
        for t in fab[1:]: f.Remove(t)
        if not fab:
            f.BuildCourtyardCaches(); bb=f.GetCourtyard(pcbnew.F_CrtYd).BBox() if f.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else f.GetBoundingBox(False)
            s=max(0.5,min(1.0,min(bb.GetWidth(),bb.GetHeight())/1e6*0.25))
            t=pcbnew.PCB_TEXT(f); t.SetText('${REFERENCE}'); t.SetLayer(pcbnew.F_Fab); t.SetPosition(f.GetPosition())
            t.SetTextSize(pcbnew.VECTOR2I(MM(s),MM(s))); t.SetTextThickness(MM(s*0.15)); t.SetTextAngleDegrees(0); f.Add(t); n_fab+=1
        func=[x for x in f.GetFields() if x.GetName()=='Function' and x.IsVisible()]
        v=f.Value(); v.SetLayer(pcbnew.F_Fab); v.SetVisible(not func)
    pcbnew.SaveBoard(path,b)
    print('  designators placed: %d (the rest kept where they were); ${REFERENCE} added on F.Fab: %d'%(n_moved,n_fab))
if __name__=='__main__':
    if sys.argv[1]=='--dump': dump(sys.argv[2],sys.argv[3])
    elif sys.argv[1]=='--apply': apply(sys.argv[2],sys.argv[3])
    else:
        brd=os.path.abspath(sys.argv[1]); root='/opt/kc/root'
        assert brd.startswith(root+'/'),'the board must be inside the KiCad root'
        inner=brd[len(root):]; me='/work/tools/silkrefs.py'; gj=inner+'.geom.json'; pj=inner+'.place.json'
        def run(*a):
            r=subprocess.run(['chroot',root,'python3',me]+list(a),capture_output=True,text=True)
            err=[l for l in r.stderr.splitlines() if 'memory leak' not in l]
            assert r.returncode==0,err[-10:]
            print(r.stdout,end='')
        run('--dump',inner,gj)
        res,report=place(json.load(open(root+gj)))
        json.dump(res,open(root+pj,'w'))
        print('  kept: %d, placed: %d'%(sum(1 for v in res.values() if v['keep']),sum(1 for v in res.values() if not v['keep'])))
        for l in report: print('  '+l)
        run('--apply',inner,pj)
        os.remove(root+gj); os.remove(root+pj)
