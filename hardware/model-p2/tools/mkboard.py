"""Create a board from a Design and a board spec (outline, holes, placement). Runs inside the KiCad root (pcbnew)."""
import sys,os,json,gc,uuid
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pcbnew
gc.disable()
from design import NC
import gensch
MM=pcbnew.FromMM
def V(x,y): return pcbnew.VECTOR2I(MM(x),MM(y))
FPROOT='/usr/share/kicad/footprints'
def fp_path(lib): return '/work/p2/lib/TwinOak.pretty' if lib=='TwinOak' else '%s/%s.pretty'%(FPROOT,lib)
SHOWN_FOR_VALUE=('Function',)     # fields that say what a part is for: drawn where the value was, the value hidden
def show_for_value(f,fld):
    """put the field's text where the footprint's value text is, with the same size and direction, and hide the value"""
    v=f.Value()
    fld.SetAttributes(v.GetAttributes()); fld.SetLayer(v.GetLayer()); fld.SetPosition(v.GetPosition())
    fld.SetVisible(True); v.SetVisible(False)
def build(d,spec,sheet_of,out):
    b=pcbnew.BOARD()
    b.SetCopperLayerCount(spec.get('layers',4))
    ds=b.GetDesignSettings()
    ds.m_TrackMinWidth=MM(0.2); ds.m_MinClearance=MM(0.2); ds.m_ViasMinSize=MM(0.5); ds.m_MinThroughDrill=MM(0.3)
    ds.m_CopperEdgeClearance=MM(0.5); ds.m_HoleClearance=MM(0.25); ds.m_HoleToHoleMin=MM(0.25); ds.m_ViasMinAnnularWidth=MM(0.1)
    ds.SetBoardThickness(MM(1.6)); ds.m_MinResolvedSpokes=1
    W,H=spec['size']
    def seg(x1,y1,x2,y2,layer,w=0.1):
        l=pcbnew.PCB_SHAPE(b); l.SetShape(pcbnew.SHAPE_T_SEGMENT); l.SetStart(V(x1,y1)); l.SetEnd(V(x2,y2)); l.SetLayer(layer); l.SetWidth(MM(w)); b.Add(l)
    if spec.get('outline'):
        o=spec['outline']        # the board's edge as a closed polygon (corner cuts)
        for i,(x,y) in enumerate(o): seg(x,y,o[(i+1)%len(o)][0],o[(i+1)%len(o)][1],pcbnew.Edge_Cuts)
    else:
        r=pcbnew.PCB_SHAPE(b); r.SetShape(pcbnew.SHAPE_T_RECT); r.SetStart(V(0,0)); r.SetEnd(V(W,H)); r.SetLayer(pcbnew.Edge_Cuts); r.SetWidth(MM(0.1)); b.Add(r)
    # reference drawing (enclosure, things standing above the board): rectangles with a label on Dwgs.User
    for d_ in spec.get('drawings',[]):
        if d_[0]=='rect':
            _,x0,y0,x1,y1,label=d_
            for (xa,ya,xb,yb) in ((x0,y0,x1,y0),(x1,y0,x1,y1),(x1,y1,x0,y1),(x0,y1,x0,y0)): seg(xa,ya,xb,yb,pcbnew.Dwgs_User,0.15)
            if label:
                t=pcbnew.PCB_TEXT(b); t.SetText(label); t.SetLayer(pcbnew.Dwgs_User); t.SetTextSize(pcbnew.VECTOR2I(MM(1.0),MM(1.0))); t.SetTextThickness(MM(0.15))
                t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT); t.SetPosition(V(min(x0,x1)+0.8,min(y0,y1)+1.4)); b.Add(t)
    for (cx,cy,cw,ch,label) in spec.get('cards',[]):
        r=pcbnew.PCB_SHAPE(b); r.SetShape(pcbnew.SHAPE_T_RECT); r.SetStart(V(cx,cy)); r.SetEnd(V(cx+cw,cy+ch)); r.SetLayer(pcbnew.Dwgs_User); r.SetWidth(MM(0.15)); b.Add(r)
        t=pcbnew.PCB_TEXT(b); t.SetText(label+' above'); t.SetPosition(V(cx+cw/2,cy+3)); t.SetLayer(pcbnew.Dwgs_User); t.SetTextSize(pcbnew.VECTOR2I(MM(1.5),MM(1.5))); t.SetTextThickness(MM(0.2)); b.Add(t)
    nets={}
    def net(name):
        if name not in nets:
            n=pcbnew.NETINFO_ITEM(b,name); b.Add(n); nets[name]=n
        return nets[name]
    for name in sorted(d.nets()): net(name)
    padsdump=[]
    def add_fp(ref,lib,name,x,y,rot,side,value,pins,fields=None,board_only=False,dnp=False,in_bom=True,path=None):
        f=pcbnew.FootprintLoad(fp_path(lib),name)
        assert f is not None,(lib,name)
        f.SetFPID(pcbnew.LIB_ID(lib,name))
        f.SetReference(ref); f.SetValue(value)
        f.SetPosition(V(x,y))
        b.Add(f)
        if side=='B': f.Flip(V(x,y),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        f.SetOrientationDegrees(rot)
        for p in f.Pads():
            n=pins.get(p.GetNumber()) if pins else None
            if n and n!=NC: p.SetNet(net(n))
            if p.GetDrillSize().x!=p.GetDrillSize().y: p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)   # slotted shell tabs: no thermal spokes
        attrs=f.GetAttributes()
        if board_only: attrs|=pcbnew.FP_BOARD_ONLY|pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES
        if dnp: attrs|=pcbnew.FP_DNP
        if not in_bom: attrs|=pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES
        f.SetAttributes(attrs)
        for k,v in (fields or {}).items():
            fld=pcbnew.PCB_FIELD(f,pcbnew.FIELD_T_USER,k); fld.SetText(v); fld.SetVisible(False); fld.SetLayer(pcbnew.F_Fab if side!='B' else pcbnew.B_Fab); fld.SetPosition(V(x,y)); f.Add(fld)
            if k in SHOWN_FOR_VALUE: show_for_value(f,fld)
        if path: f.SetPath(pcbnew.KIID_PATH(path))
        # keep reference text small and on silk; value on fab
        f.Reference().SetTextSize(pcbnew.VECTOR2I(MM(0.8),MM(0.8))); f.Reference().SetTextThickness(MM(0.12))
        for fld in f.GetFields():
            if fld.GetName()=='Datasheet': fld.SetText('')
        import re
        if re.match(r'^(R|C|FB|RS|TP)\d+$',ref) or ref in spec.get('ref_on_fab',()):
            # small parts: the designator goes on the fabrication layer, the silkscreen has no room for it
            f.Reference().SetLayer(pcbnew.B_Fab if side=='B' else pcbnew.F_Fab); f.Reference().SetPosition(V(x,y)); f.Reference().SetTextSize(pcbnew.VECTOR2I(MM(0.5),MM(0.5))); f.Reference().SetTextThickness(MM(0.08))
        return f
    for ref in d.order:
        c=d.comps[ref]
        assert ref in spec['place'],'no placement for '+ref
        x,y,rot,side=spec['place'][ref]
        lib,name=c.fp.split(':')
        fields={}
        if c.lcsc: fields['LCSC Part #']=c.lcsc
        fields.update(c.fields)
        path='/%s/%s'%(gensch.U(d.name,'sheetsym',sheet_of[c.block]),gensch.U(d.name,'sym',ref,1))
        add_fp(ref,lib,name,x,y,rot,side,c.value,c.pins,fields,dnp=c.dnp,in_bom=c.in_bom,path=path)
    for i,h in enumerate(spec.get('holes',[])):
        x,y,fpname,netname=h[:4]
        add_fp('H%d'%(i+1),'MountingHole',fpname,x,y,0,'F',h[4] if len(h)>4 else 'M3',{'1':netname} if netname else {},board_only=True)
    # mechanical parts that are not in the schematic (the cavity filter's mounting pattern)
    for (ref,lib,name,x,y,rot,value,pins) in spec.get('mech',[]):
        add_fp(ref,lib,name,x,y,rot,'F',value,pins,board_only=True)
    # pins the schematic leaves open carry KiCad's own "unconnected-(...)" net names; take them from the exported netlist
    import netlist
    nl='/work/tmp/%s.net'%d.name
    if os.path.exists(nl):
        comps,nn=netlist.load(nl); un={}
        for name,pl in nn.items():
            if name.startswith('unconnected-'):
                for ref,pin,_ in pl: un[(ref,str(pin))]=name
        for f in b.GetFootprints():
            for p in f.Pads():
                k=(f.GetReference(),p.GetNumber())
                if k in un and p.GetNetname()=='': p.SetNet(net(un[k]))
    for (x,y,text,size,layer) in spec.get('texts',[]):
        t=pcbnew.PCB_TEXT(b); t.SetText(text); t.SetPosition(V(x,y)); t.SetLayer({'F':pcbnew.F_SilkS,'B':pcbnew.B_SilkS}[layer]); t.SetTextSize(pcbnew.VECTOR2I(MM(size),MM(size))); t.SetTextThickness(MM(max(0.12,size*0.15)))
        if layer=='B': t.SetMirrored(True)
        b.Add(t)
    b.BuildListOfNets()
    pcbnew.SaveBoard(out,b)
    # dump geometry for the router
    dump={'size':[W,H],'outline':[list(q) for q in spec.get('outline',[])],'pads':[],'fps':[],'keepouts':[]}
    for f in b.GetFootprints():
        for z in f.Zones():
            if z.GetIsRuleArea():
                zb=z.GetBoundingBox(); ls=z.GetLayerSet()
                dump['keepouts'].append(dict(rect=[pcbnew.ToMM(zb.GetX()),pcbnew.ToMM(zb.GetY()),pcbnew.ToMM(zb.GetX()+zb.GetWidth()),pcbnew.ToMM(zb.GetY()+zb.GetHeight())],
                    layers=[i for i,l in ((0,pcbnew.F_Cu),(1,pcbnew.B_Cu)) if ls.Contains(l)],tracks=bool(z.GetDoNotAllowTracks()),vias=bool(z.GetDoNotAllowVias()),pour=False,ref=f.GetReference()))
        bb=f.GetBoundingBox(False)
        cy=f.GetCourtyard(pcbnew.F_CrtYd if not f.IsFlipped() else pcbnew.B_CrtYd)
        cbb=cy.BBox() if cy.OutlineCount() else bb
        dump['fps'].append(dict(ref=f.GetReference(),x=pcbnew.ToMM(f.GetPosition().x),y=pcbnew.ToMM(f.GetPosition().y),rot=f.GetOrientationDegrees(),side='B' if f.IsFlipped() else 'F',
            bbox=[pcbnew.ToMM(cbb.GetX()),pcbnew.ToMM(cbb.GetY()),pcbnew.ToMM(cbb.GetX()+cbb.GetWidth()),pcbnew.ToMM(cbb.GetY()+cbb.GetHeight())],fp=str(f.GetFPID().GetUniStringLibItemName())))
        for p in f.Pads():
            bbp=p.GetBoundingBox()
            ls=p.GetLayerSet()
            layers=[n for n,l in (('F',pcbnew.F_Cu),('B',pcbnew.B_Cu),('I1',pcbnew.In1_Cu),('I2',pcbnew.In2_Cu)) if ls.Contains(l)]
            dr=p.GetDrillSize()
            dump['pads'].append(dict(ref=f.GetReference(),num=p.GetNumber(),net=p.GetNetname(),x=pcbnew.ToMM(p.GetPosition().x),y=pcbnew.ToMM(p.GetPosition().y),
                bbox=[pcbnew.ToMM(bbp.GetX()),pcbnew.ToMM(bbp.GetY()),pcbnew.ToMM(bbp.GetX()+bbp.GetWidth()),pcbnew.ToMM(bbp.GetY()+bbp.GetHeight())],layers=layers,
                drill=[pcbnew.ToMM(dr.x),pcbnew.ToMM(dr.y)],npth=(p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH),shape=int(p.GetShape(pcbnew.F_Cu if 'F' in layers else pcbnew.B_Cu))))
            if dump['pads'][-1]['shape']==int(pcbnew.PAD_SHAPE_CUSTOM):      # the copper of a custom pad is smaller than its box: keep the outline (prune.py)
                try:
                    ol=p.GetEffectivePolygon(pcbnew.F_Cu if 'F' in layers else pcbnew.B_Cu,pcbnew.ERROR_INSIDE).Outline(0)
                    dump['pads'][-1]['poly']=[[pcbnew.ToMM(ol.CPoint(i).x),pcbnew.ToMM(ol.CPoint(i).y)] for i in range(ol.PointCount())]
                except Exception as e: print('no outline for',f.GetReference(),p.GetNumber(),e)
    json.dump(dump,open(out.replace('.kicad_pcb','.pads.json'),'w'))
    return dump
