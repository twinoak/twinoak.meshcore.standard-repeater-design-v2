"""p2m_dump.py <board.kicad_pcb> <out.json> | p2m_dump.py --lib <out.json> <libfolder> LIB:NAME ...
Runs inside the KiCad root (pcbnew). Writes what p2m_plan.py needs to know of a board, in mm on the sheet: every
footprint with its pads and courtyard, every track and via, the zones' outlines, the board's drawings (with their
identifiers, so that p2m_pcb.py can find each item again). With --lib: the pads and courtyard of library footprints
at 0 degrees, for the parts a plan adds."""
import sys,gc,json
gc.disable()
import pcbnew
mm=pcbnew.ToMM
def items(c): return [c[i].Cast() for i in range(len(c))]      # this build cannot iterate these containers
def box(r): return [round(mm(v),4) for v in (r.GetX(),r.GetY(),r.GetRight(),r.GetBottom())]
def pads_of(f):
    out=[]
    for q in f.Pads():
        p=q.GetPosition(); ls=q.GetLayerSet()
        out.append(dict(num=q.GetNumber(),net=q.GetNetname(),x=round(mm(p.x),4),y=round(mm(p.y),4),box=box(q.GetBoundingBox()),
                        cu=[n for n,l in (('F.Cu',pcbnew.F_Cu),('In1.Cu',pcbnew.In1_Cu),('In2.Cu',pcbnew.In2_Cu),('B.Cu',pcbnew.B_Cu)) if ls.Contains(l)],
                        drill=round(mm(q.GetDrillSize().x),3),npth=q.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH))
    return out
def court(f):
    cy=f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd)
    return box(cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False))
def fp(f):
    p=f.GetPosition()
    return dict(value=f.GetValue(),fpid=str(f.GetFPID().GetUniStringLibId()),x=round(mm(p.x),4),y=round(mm(p.y),4),rot=f.GetOrientationDegrees(),court=court(f),
                sheet=f.GetSheetname(),path=f.GetPath().AsString(),dnp=f.IsDNP(),board_only=bool(f.GetAttributes()&pcbnew.FP_BOARD_ONLY),pads=pads_of(f),
                zones=[box(z.GetBoundingBox()) for z in f.Zones()])
if sys.argv[1]=='--lib':
    out={}
    for spec in sys.argv[4:]:
        lib,name=spec.split(':'); folder='%s/%s.pretty'%(sys.argv[3],lib) if lib=='TwinOak' else '/usr/share/kicad/footprints/%s.pretty'%lib
        f=pcbnew.FootprintLoad(folder,name); assert f is not None,spec
        b=pcbnew.BOARD(); b.Add(f); f.SetPosition(pcbnew.VECTOR2I(0,0)); out[spec]=fp(f)
    json.dump(out,open(sys.argv[2],'w')); print(len(out),'library footprints'); sys.exit(0)
b=pcbnew.LoadBoard(sys.argv[1]); out=dict(fp={},seg=[],via=[],draw=[],zone=[])
for f in b.GetFootprints(): out['fp'][f.GetReference()]=fp(f)
for t in items(b.Tracks()):
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); out['via'].append(dict(x=round(mm(p.x),4),y=round(mm(p.y),4),net=t.GetNetname(),d=round(mm(t.GetWidth(pcbnew.F_Cu)),3),drill=round(mm(t.GetDrillValue()),3),uuid=t.m_Uuid.AsString()))
    else:
        assert t.GetClass()=='PCB_TRACK',t.GetClass()      # no arcs on this board
        a=t.GetStart(); e=t.GetEnd()
        out['seg'].append(dict(x1=round(mm(a.x),4),y1=round(mm(a.y),4),x2=round(mm(e.x),4),y2=round(mm(e.y),4),layer=b.GetLayerName(t.GetLayer()),net=t.GetNetname(),w=round(mm(t.GetWidth()),3),uuid=t.m_Uuid.AsString()))
for d in items(b.Drawings()):
    e=dict(cls=d.GetClass(),layer=b.GetLayerName(d.GetLayer()),box=box(d.GetBoundingBox()),uuid=d.m_Uuid.AsString())
    if d.GetClass()=='PCB_TEXT': e['text']=d.GetText()
    out['draw'].append(e)
for z in items(b.Zones()):
    o=z.Outline(); pts=[[round(mm(o.CVertex(i).x),4),round(mm(o.CVertex(i).y),4)] for i in range(o.TotalVertices())]
    out['zone'].append(dict(net=z.GetNetname(),layers=[b.GetLayerName(l) for l in z.GetLayerSet().Seq()],name=z.GetZoneName(),rule=bool(z.GetIsRuleArea()),box=box(z.GetBoundingBox()),
                            pts=pts,outlines=o.OutlineCount(),prio=z.GetAssignedPriority(),uuid=z.m_Uuid.AsString()))
json.dump(out,open(sys.argv[2],'w'))
print(len(out['fp']),'footprints,',len(out['seg']),'track pieces,',len(out['via']),'vias,',len(out['zone']),'zones,',len(out['draw']),'drawings')
