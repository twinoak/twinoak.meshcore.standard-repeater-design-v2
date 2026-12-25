"""p2m_pcb.py <model-p2 folder> <work folder> <project>: make <project>/<project>.kicad_pcb of the modular P2 from the
routed one-board P2 (p2-repeater/p2-repeater.kicad_pcb) and the plan p2m_plan.py wrote. Runs inside the KiCad root
(pcbnew). p2-repeater is only read.

What the plan says is done to a copy of rev C's board, so everything that stays is the item it was (identifier, 3D
model, text placement): parts not on this board go, groups are turned and moved with their tracks, single parts are
put at their new place, new parts come from the library, every pad gets its net from the new schematic's netlist and
every part its link to its symbol there. Then the outline (modules), the planes, the texts. No tracks are drawn.
Each part's pads are compared with where the plan expects them; a difference stops the script."""
import sys,os,json,gc,shutil,re
gc.disable()
import pcbnew
MM=pcbnew.FromMM; mm=pcbnew.ToMM
def V(x,y): return pcbnew.VECTOR2I(MM(x),MM(y))
def items(c): return [c[i].Cast() for i in range(len(c))]
P2,WORK,KEY=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2]),sys.argv[3]
STAGE=sys.argv[4] if len(sys.argv)>4 else None
if STAGE is None:
    # two runs of this script, each in a process of its own: after items have been taken off a board this pcbnew build
    # no longer hands out the board's lists
    import subprocess
    for st in ('1','2'):
        r=subprocess.run([sys.executable,os.path.abspath(__file__),P2,WORK,KEY,st],capture_output=True,text=True)
        sys.stdout.write(''.join(l+'\n' for l in r.stdout.splitlines() if 'memory leak' not in l.lower())); err=[l for l in r.stderr.splitlines() if 'memory leak' not in l and 'swig/python detected' not in l and l.strip()]
        if r.returncode: sys.exit('\n'.join(err[-12:]))
    sys.exit(0)
plan=json.load(open(os.path.join(WORK,KEY+'.plan.json')))
SRC=os.path.join(P2,'p2-repeater','p2-repeater.kicad_pcb'); DST=os.path.join(P2,KEY,KEY+'.kicad_pcb')
assert not [f for f in os.listdir(os.path.join(P2,KEY)) if f.endswith('.lck')],'the project is open in KiCad'
if STAGE=='1': shutil.copyfile(SRC,DST)
b=pcbnew.LoadBoard(DST)
(ox,oy),(nx,ny)=plan['old_offset'],plan['offset']; W,H=plan['size']
LAYER={'F.Cu':pcbnew.F_Cu,'In1.Cu':pcbnew.In1_Cu,'In2.Cu':pcbnew.In2_Cu,'B.Cu':pcbnew.B_Cu}
def move(item,gi):
    g=plan['groups'][gi]; A=V(g['A'][0]+ox,g['A'][1]+oy)
    if g['rot']: item.Rotate(A,pcbnew.EDA_ANGLE(g['rot'],pcbnew.DEGREES_T))
    d=V(g['B'][0]+nx-g['A'][0]-ox,g['B'][1]+ny-g['A'][1]-oy)
    if d.x or d.y: item.Move(d)
nets={}
def net(name):
    if not name: return None
    if name not in nets:
        n=b.FindNet(name)
        if n is None: n=pcbnew.NETINFO_ITEM(b,name); b.Add(n)
        nets[name]=n
    return nets[name]
def setnet(item,name):
    n=net(name)
    if n is None: item.SetNetCode(0)
    else: item.SetNet(n)
# ---------------------------------------------------------------- what goes, what moves
have={f.GetReference():f for f in b.GetFootprints()}; gone=0
if STAGE=='1':
  tracks=items(b.Tracks()); drawings=items(b.Drawings()); zones=items(b.Zones())
  for ref,f in have.items():
      q=plan['fp'].get(ref)
      if q is None or q['how'][0]=='add': b.Remove(f); gone+=1
      elif q['how'][0]=='group': move(f,q['how'][1])
      else: f.SetPosition(V(q['x']+nx,q['y']+ny)); f.SetOrientationDegrees(q['rot'])
  ct=[0,0]
  for t in tracks:
      u=t.m_Uuid.AsString(); q=plan['via' if t.GetClass()=='PCB_VIA' else 'seg'].get(u)
      if q is None: b.Remove(t); ct[1]+=1
      else: move(t,q[0]); setnet(t,q[1]); ct[0]+=1
  for d in drawings:
      gi=plan['draw'].get(d.m_Uuid.AsString())
      if gi is None: b.Remove(d)
      else: move(d,gi)
  for z in zones:
      gi=plan['zone'].get(z.m_Uuid.AsString())
      if gi is None: b.Remove(z)
      else: move(z,gi)
  pcbnew.SaveBoard(DST,b)
  print('%-16s %d parts of rev C taken off, %d track pieces and vias kept, %d taken off'%(KEY,gone,ct[0],ct[1]))
  sys.exit(0)
# ---------------------------------------------------------------- new parts
FPROOT='/usr/share/kicad/footprints'
def fp_path(lib): return os.path.join(P2,'lib','TwinOak.pretty') if lib=='TwinOak' else '%s/%s.pretty'%(FPROOT,lib)
for ref,q in sorted(plan['fp'].items()):
    if q['how'][0]!='add': continue
    lib,name=q['how'][1].split(':'); f=pcbnew.FootprintLoad(fp_path(lib),name); assert f is not None,(lib,name)
    f.SetFPID(pcbnew.LIB_ID(lib,name)); f.SetReference(ref); f.SetPosition(V(q['x']+nx,q['y']+ny)); b.Add(f); f.SetOrientationDegrees(q['rot'])
    f.Reference().SetTextSize(pcbnew.VECTOR2I(MM(0.8),MM(0.8))); f.Reference().SetTextThickness(MM(0.15))
    have[ref]=f
# ---------------------------------------------------------------- nets, values, fields and symbol links of every part
for ref,q in plan['fp'].items():
    f=have[ref]; worst=0.0
    got=sorted((p.GetNumber(),round(mm(p.GetPosition().x)-nx,3),round(mm(p.GetPosition().y)-ny,3)) for p in f.Pads()); want=sorted((n,round(x,3),round(y,3)) for n,x,y in q['check'])
    assert len(got)==len(want),(ref,len(got),len(want))
    for g,w in zip(got,want): assert g[0]==w[0] and abs(g[1]-w[1])<0.002 and abs(g[2]-w[2])<0.002,('pad not where the plan has it',ref,g,w)
    for p in f.Pads(): setnet(p,q['pads'].get(p.GetNumber(),''))
    if q['value'] is not None: f.SetValue(q['value'])
    a=f.GetAttributes()&~(pcbnew.FP_BOARD_ONLY|pcbnew.FP_DNP|pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES)
    c=q['comp']
    if c is None: a|=pcbnew.FP_BOARD_ONLY|pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES
    else:
        if c['dnp']: a|=pcbnew.FP_DNP
        if c['no_bom']: a|=pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES
        f.SetPath(pcbnew.KIID_PATH(c['path'])); f.SetSheetname(c['sheetname']); f.SetSheetfile(c['sheetfile'])
        fl={x.GetName():x for x in f.GetFields()}
        for k,v in c['fields'].items():
            if k in ('Reference','Value'): continue
            if k in fl: fl[k].SetText(v)
            else:
                x=pcbnew.PCB_FIELD(f,pcbnew.FIELD_T_USER,k); x.SetText(v); x.SetVisible(False); x.SetLayer(pcbnew.F_Fab); x.SetPosition(f.GetPosition()); f.Add(x)
        for k,x in fl.items():                                   # a field the symbol no longer has (the part's number changed with its value)
            if k not in c['fields'] and k not in ('Reference','Value','Footprint','Datasheet') and x.GetText(): x.SetText('')
        if 'Datasheet' in fl: fl['Datasheet'].SetText('')
    f.SetAttributes(a)
# ---------------------------------------------------------------- outline, planes, texts
def line(x1,y1,x2,y2,layer,w=0.1):
    l=pcbnew.PCB_SHAPE(b); l.SetShape(pcbnew.SHAPE_T_SEGMENT); l.SetStart(V(x1+nx,y1+ny)); l.SetEnd(V(x2+nx,y2+ny)); l.SetLayer(layer); l.SetWidth(MM(w)); b.Add(l)
def arc(cx,cy,r,a0,layer,w=0.1):
    """a quarter circle about (cx, cy) starting at angle a0 (degrees, 0 = +x, turning towards +y)"""
    import math
    l=pcbnew.PCB_SHAPE(b); l.SetShape(pcbnew.SHAPE_T_ARC); l.SetLayer(layer); l.SetWidth(MM(w))
    l.SetCenter(V(cx+nx,cy+ny)); l.SetStart(V(cx+nx+r*math.cos(math.radians(a0)),cy+ny+r*math.sin(math.radians(a0))))
    l.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(90,pcbnew.DEGREES_T),True); b.Add(l)
def rrect(x0,y0,x1,y1,r,layer,w=0.1):
    line(x0+r,y0,x1-r,y0,layer,w); line(x1,y0+r,x1,y1-r,layer,w); line(x1-r,y1,x0+r,y1,layer,w); line(x0,y1-r,x0,y0+r,layer,w)
    if r: arc(x0+r,y0+r,r,180,layer,w); arc(x1-r,y0+r,r,270,layer,w); arc(x1-r,y1-r,r,0,layer,w); arc(x0+r,y1-r,r,90,layer,w)
def text(x,y,s,size,rot=0,layer=pcbnew.F_SilkS,just=None):
    t=pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x+nx,y+ny)); t.SetLayer(layer); t.SetTextSize(pcbnew.VECTOR2I(MM(size),MM(size))); t.SetTextThickness(MM(max(0.15,size*0.15)))
    if rot: t.SetTextAngle(pcbnew.EDA_ANGLE(rot,pcbnew.DEGREES_T))
    if just=='left': t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    b.Add(t)
if not plan['keep_outline']: rrect(0,0,W,H,plan['corner'],pcbnew.Edge_Cuts)
for z in plan['zones']:
    name,layer=z[0],z[1]; pts=z[2] if len(z)>2 else [(0,0),(W,0),(W,H),(0,H)]
    zn=pcbnew.ZONE(b); zn.SetLayer(LAYER[layer]); zn.SetNet(net(name)); o=zn.Outline(); o.NewOutline()
    for x,y in pts: o.Append(MM(x+nx),MM(y+ny))
    zn.SetLocalClearance(MM(0.25)); zn.SetMinThickness(MM(0.2)); zn.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
    zn.SetThermalReliefGap(MM(0.3)); zn.SetThermalReliefSpokeWidth(MM(0.5)); zn.SetAssignedPriority(z[3] if len(z)>3 else 0)
    # a supply plane without a through-hole pad of its net is an island until the first via is set: keep it, to drop vias into,
    if name=='GND': zn.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    else: zn.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_AREA); zn.SetMinIslandArea(MM(1)*MM(1)*25)     # but not the scraps between a connector's pins
    zn.SetZoneName(z[4] if len(z)>4 else '%s %s'%(name,{'F.Cu':'F','In1.Cu':'I1','In2.Cu':'I2','B.Cu':'B'}[layer])); b.Add(zn)
for x,y,s,size,r in plan['texts']: text(x,y,s,size,r)
M=plan['module']
for (px,py),name in plan['module_marks']:
    # where a module stands over this board: the two lengths on User.Drawings, corner marks of the short one on the silkscreen
    for h,label in ((M['lora'],'LoRa module %g x %g, 10 mm above the board'%(M['w'],M['lora'])),(M['lte'],'LTE module %g x %g'%(M['w'],M['lte']))):
        rrect(px,py,px+M['w'],py+h,1.5,pcbnew.Dwgs_User,0.15); text(px+1.5,py+h-1.8,label,1.0,0,pcbnew.Dwgs_User,'left')
    text(px+M['w']/2,py+30.0,'PORT %s: any XP module'%name,1.5,0,pcbnew.Dwgs_User)
    k=4.0
    for cx,cy,sx,sy in ((px,py,1,1),(px+M['w'],py,-1,1),(px,py+M['lora'],1,-1),(px+M['w'],py+M['lora'],-1,-1)):
        line(cx,cy,cx+sx*k,cy,pcbnew.F_SilkS,0.15); line(cx,cy,cx,cy+sy*k,pcbnew.F_SilkS,0.15)
ds=b.GetDesignSettings(); ds.SetAuxOrigin(V(nx,ny)); ds.SetGridOrigin(V(nx,ny))
tb=b.GetTitleBlock(); tb.SetTitle(plan['title']); tb.SetRevision('P2-E'); tb.SetDate('2026-12-25'); tb.SetCompany('TwinOak'); b.SetTitleBlock(tb)
b.BuildListOfNets()
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(DST,b)
t=open(DST,encoding='utf-8').read(); t2=re.sub(r'\(paper "[^"]*"( portrait)?\)','(paper "%s" portrait)'%plan['paper'],t,count=1)
if t2!=t: open(DST,'w',encoding='utf-8',newline='\n').write(t2)
print('%-16s %d parts on the board'%(KEY,len(plan['fp'])))
