"""placeparts.py <board.kicad_pcb> [--remove REF ...] [--add REF ...] [--texts]: take parts off an existing board and put
new ones on, and leave the rest of the board as it is. Runs inside the KiCad root (pcbnew). Not routed: what the new
parts need is left to be drawn in KiCad (the ratsnest shows it).
  --remove  the footprints go, and with them the tracks and vias that then lead nowhere: a track end that touches no
            pad, via or other track of its net, a via that no track reaches and no zone of its net covers (repeated
            until nothing changes).
  --add     the design's part (p2_design.py) at boards.py's place, with its nets, value, fields and flags, as
            run_mkboard.py would put it on.
  --texts   boards.py's board texts that the board does not have yet.
  --drop-text TEXT ...  board texts with exactly that text are taken off.
The board's offset on the sheet is taken from H1. Zones are filled again."""
import sys,os,gc
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pcbnew
gc.disable()
import p2_design,boards,mkboard,build_sch_plan,gensch
from design import NC
MM=pcbnew.FromMM; ToMM=pcbnew.ToMM
def items(c): return [c[i].Cast() for i in range(len(c))]
def load(path):
    spec=boards.repeater(); b=pcbnew.LoadBoard(path)
    have={f.GetReference():f for f in b.GetFootprints()}
    p1=have['H1'].GetPosition(); ox=ToMM(p1.x)-spec['holes'][0][0]; oy=ToMM(p1.y)-spec['holes'][0][1]
    return spec,b,have,ox,oy
def stage_remove(path,refs,texts=()):
    spec,b,have,ox,oy=load(path)
    for ref in refs: b.Remove(have[ref]); print('  %s taken off'%ref)
    for t in [t for t in items(b.Drawings()) if t.GetClass()=='PCB_TEXT' and t.GetText() in texts]:
        print('  text %r taken off'%t.GetText()); b.Remove(t)
    pcbnew.SaveBoard(path,b)
def stage_prune(path):
    """one round: returns how many tracks and vias were taken off"""
    spec,b,have,ox,oy=load(path)
    zone_nets={(z.GetNetname(),l) for z in b.Zones() if not z.GetIsRuleArea() for l in z.GetLayerSet().Seq()}
    tr=items(b.Tracks()); pads=[p for f in b.GetFootprints() for p in f.Pads()]
    vias=[t for t in tr if t.GetClass()=='PCB_VIA']; segs=[t for t in tr if t.GetClass()!='PCB_VIA']
    def touches(pt,net,layer,me):
        for p in pads:
            if p.GetNetname()==net and p.IsOnLayer(layer) and p.HitTest(pt): return True
        for v in vias:
            if v.GetNetname()==net and v.HitTest(pt): return True
        for t in segs:
            if t is not me and t.GetNetname()==net and t.GetLayer()==layer and t.HitTest(pt,0): return True
        return False
    cut=[t for t in segs if not (touches(t.GetStart(),t.GetNetname(),t.GetLayer(),t) and touches(t.GetEnd(),t.GetNetname(),t.GetLayer(),t))]
    for v in vias:
        n=v.GetNetname()
        if any((n,l) in zone_nets for l in (pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu)): continue
        if not any(t.GetNetname()==n and t.HitTest(v.GetPosition(),0) for t in segs): cut.append(v)
    for t in cut: b.Remove(t)
    if cut: pcbnew.SaveBoard(path,b)
    return len(cut)
def stage_add(path,add,texts):
    d=p2_design.repeater(); spec,b,have,ox,oy=load(path)
    def V(x,y): return pcbnew.VECTOR2I(MM(x+ox),MM(y+oy))
    sheet_of={bl:fn for _,fn,bls in build_sch_plan.PLAN[d.name][1] for bl in bls}      # as run_mkboard.py
    for ref in add:
        assert ref not in have,ref
        c=d.comps[ref]; lib,name=c.fp.split(':'); x,y,rot,side=spec['place'][ref]
        f=pcbnew.FootprintLoad(mkboard.fp_path(lib),name); assert f is not None,(lib,name)
        f.SetFPID(pcbnew.LIB_ID(lib,name)); f.SetReference(ref); f.SetValue(c.value); f.SetPosition(V(x,y)); b.Add(f)
        if side=='B': f.Flip(V(x,y),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        f.SetOrientationDegrees(rot)
        import symlib
        pname={q['number']:q['name'] for q in symlib.pins(symlib.get(c.lib_id,{'TwinOak':os.path.join(os.path.dirname(mkboard.fp_path('TwinOak')),'TwinOak.kicad_sym')}))}
        for p in f.Pads():
            n=c.pins.get(p.GetNumber())
            if n==NC and p.GetNumber() in pname:
                # an open pin carries the net name KiCad gives it in the schematic, as run_mkboard.py takes it from the netlist
                n='unconnected-(%s-%s-Pad%s)'%(ref,pname[p.GetNumber()].replace(' ','_'),p.GetNumber())
            if n and n!=NC:
                ni=b.FindNet(n)
                if ni is None: ni=pcbnew.NETINFO_ITEM(b,n); b.Add(ni)
                p.SetNet(ni)
        attrs=f.GetAttributes()
        if c.dnp: attrs|=pcbnew.FP_DNP
        if not c.in_bom: attrs|=pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES
        f.SetAttributes(attrs)
        fields={}
        if c.lcsc: fields['LCSC Part #']=c.lcsc
        fields.update(c.fields)
        for k,v in fields.items():
            fld=pcbnew.PCB_FIELD(f,pcbnew.FIELD_T_USER,k); fld.SetText(v); fld.SetVisible(False); fld.SetLayer(pcbnew.F_Fab if side!='B' else pcbnew.B_Fab); fld.SetPosition(V(x,y)); f.Add(fld)
            if k in mkboard.SHOWN_FOR_VALUE: mkboard.show_for_value(f,fld)
        for fld in f.GetFields():
            if fld.GetName()=='Datasheet': fld.SetText('')
        f.Reference().SetTextSize(pcbnew.VECTOR2I(MM(0.8),MM(0.8))); f.Reference().SetTextThickness(MM(0.12))
        f.SetPath(pcbnew.KIID_PATH('/%s/%s'%(gensch.U(d.name,'sheetsym',sheet_of[c.block]),gensch.U(d.name,'sym',ref,1))))
        print('  %s %s put on at (%.2f, %.2f) %g deg, unrouted: %s'%(ref,name,x,y,rot,', '.join('%s %s'%(p.GetNumber(),p.GetNetname() or '-') for p in f.Pads())))
    if texts:
        dr=items(b.Drawings()); have_t={(t.GetText(),round(ToMM(t.GetPosition().x)-ox,2),round(ToMM(t.GetPosition().y)-oy,2)) for t in dr if t.GetClass()=='PCB_TEXT'}
        for (x,y,text,size,layer) in spec.get('texts',[]):
            if (text,round(x,2),round(y,2)) in have_t: continue
            t=pcbnew.PCB_TEXT(b); t.SetText(text); t.SetPosition(V(x,y)); t.SetLayer({'F':pcbnew.F_SilkS,'B':pcbnew.B_SilkS}[layer]); t.SetTextSize(pcbnew.VECTOR2I(MM(size),MM(size))); t.SetTextThickness(MM(max(0.12,size*0.15)))
            if layer=='B': t.SetMirrored(True)
            b.Add(t); print('  text %r put on at (%.2f, %.2f)'%(text,x,y))
    b.BuildListOfNets()
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(path,b)
def run(path,remove,add,texts,drop=()):
    """each stage in a process of its own (see stage_prune)"""
    import subprocess
    me=[sys.executable,os.path.abspath(__file__),'--stage']
    def call(*a):
        r=subprocess.run(me+list(a),capture_output=True,text=True)
        out=[l for l in r.stdout.splitlines()]; err=[l for l in r.stderr.splitlines() if 'memory leak' not in l]
        assert r.returncode==0,(a,err[-8:])
        return out
    if remove or drop:
        for l in call('remove',path,'|'.join(drop),*remove): print(l)
        gone=0
        while True:
            n=int(call('prune',path)[-1]); gone+=n
            if n==0: break
        print('  %d track pieces and vias that led to them taken off'%gone)
    for l in call('add',path,'1' if texts else '0',*add): print(l)
if __name__=='__main__' and sys.argv[1]=='--stage':
    st=sys.argv[2]
    if st=='remove': stage_remove(sys.argv[3],sys.argv[5:],[t for t in sys.argv[4].split('|') if t])
    elif st=='prune': print(stage_prune(sys.argv[3]))
    elif st=='add': stage_add(sys.argv[3],sys.argv[5:],sys.argv[4]=='1')
elif __name__=='__main__':
    a=sys.argv[2:]; rem=[]; add=[]; drop=[]; cur=None; tx=False
    for x in a:
        if x=='--remove': cur=rem
        elif x=='--add': cur=add
        elif x=='--drop-text': cur=drop
        elif x=='--texts': tx=True; cur=None
        else: cur.append(x)
    run(sys.argv[1],rem,add,tx,drop)
