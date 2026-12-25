"""p2m_plan.py <model-p2 folder> <work folder> [board ...]: plan the three boards of the modular P2 (rev E) from the
routed one-board P2 (rev C). Plain Python, no KiCad. Reads <work>/old.json (p2m_dump.py of p2-repeater.kicad_pcb),
<work>/libfp.json (p2m_dump.py --lib) and the netlist of each new schematic (<work>/<project>.xml, kicad-cli);
writes <work>/<project>.plan.json for p2m_pcb.py and, with Pillow installed, a picture <work>/<project>.plan.png.

The idea: a board of rev E is rev C's board with parts taken off, groups of parts moved as they are, and a few parts
added. What Thomas has already routed inside a group moves with it.

  group   an area of rev C's board (rectangles) and a rigid move (a turn by a multiple of 90 degrees and a shift).
          The parts standing in the area go along, and so does every track piece and via that lies wholly in it.
  set     a part of rev C put somewhere else by itself; its tracks are not kept.
  add     a part rev C does not have, from the library.

Tracks: after the move, a track end that touches no pad, via or other track of its piece of copper is taken off, and
so on until nothing changes (what led to a part that is gone, or to another group, goes back to the last pad or
branch). A via stays if tracks on two layers meet in it or if its net has a plane in the new board. A piece of copper
takes the net of the pads it touches in the new netlist; a piece touching pads of two nets, a piece touching none, and
anything closer than the clearance to a pad or hole of another net or to the board edge is taken off. Nothing is
routed here: what is missing shows as ratsnest in KiCad.

All coordinates below are in mm from the board's top-left corner, y down; angles as in KiCad (positive is
anticlockwise on the screen)."""
import sys,os,json,math,collections
import xml.etree.ElementTree as ET
OLD_OFF=(75.0,86.0)                       # rev C's corner on its sheet
CLEAR=0.2; EDGE=0.5; HOLE=0.25
# ---------------------------------------------------------------- the module standard (see ../XP-PORT.md)
MOD_W=43.0                                # every module
PORT=(21.5,12.0)                          # centre of the 2 x 12 header
GUIDE=[(7.0,4.5),(36.0,4.5)]              # guide pin holes, engaged before the header's pins
SCREW=[(7.0,80.0),(36.0,80.0)]            # captive panel screws
PORT_A=(1.5,126.0); PORT_B=(102.5,126.0)  # a module's top-left corner over the mainboard
LORA_H=88.0; LTE_H=112.0
def new_parts_module():
    return [('J20','TwinOak:XP_Port_Module_2x12',PORT[0],PORT[1],0),
            ('H1','TwinOak:XP_Guide_Hole_M3',GUIDE[0][0],GUIDE[0][1],0),('H2','TwinOak:XP_Guide_Hole_M3',GUIDE[1][0],GUIDE[1][1],0),
            ('H3','TwinOak:PEM_PFK-M3-40',SCREW[0][0],SCREW[0][1],0),('H4','TwinOak:PEM_PFK-M3-40',SCREW[1][0],SCREW[1][1],0)]
MECH_VALUE={'TwinOak:XP_Guide_Hole_M3':'guide pin hole 3.1','TwinOak:PEM_PFK-M3-40':'PEM PFK-M3-40','TwinOak:XP_Standoff_M3x10_Guide':'M3x10 standoff + guide pin',
            'TwinOak:XP_Standoff_M3x10_Screw':'M3x10 standoff'}
# ---------------------------------------------------------------- LoRa module
# Rev C's whole LoRa block as one group: it is 40.3 mm wide and 59 mm long and was routed as it stands.
LD=(-1.2,-112.0)                          # rev C -> module
def L(x,y): return (round(x+LD[0],3),round(y+LD[1],3))
LORA=dict(project='p2-module-lora',size=(MOD_W,LORA_H),paper='A4',offset=(84.0,104.0),corner=1.5,title='TwinOak P2 module LoRa',
    groups=[dict(name='lora',rects=[(0.0,126.6,45.6,187.25)],rot=0,A=(0,0),B=LD)],
    set={'D15':L(7.6,161.4)+(0,),'R57':L(12.2,161.4)+(180,)},                       # rail LED: a fourth row under FAULT / ALIVE / ACT
    add=new_parts_module()+[('Q8','Package_TO_SOT_SMD:SOT-23',)+L(37.0,165.3)+(0,),('Q9','Package_TO_SOT_SMD:SOT-23',)+L(41.3,165.3)+(0,),
                           ('R62','Resistor_SMD:R_0805_2012Metric',)+L(41.0,168.45)+(0,),('R63','Resistor_SMD:R_0805_2012Metric',)+L(41.0,170.65)+(0,)],
    zones=[('GND','F.Cu'),('GND','In1.Cu'),('GND','In2.Cu'),('GND','B.Cu')],planes={'GND'},keep_zones=['under RAK4630'],
    keep_texts=['FAULT','ALIVE','ACT','LoRa','SWD','LoRa USB','RESET'],
    texts=[(L(3.5,161.4),'PWR',0.8,0),((21.5,86.0),'TwinOak P2-E LoRa',1.0,0),((21.5,6.6),'XP',1.0,0)])
# ---------------------------------------------------------------- LTE and management module
# Rev C's block is 51 mm wide and does not fit as one piece. Groups: the USB input with the VLOAD -> VSYS switch, the
# 3.3 V converter, the modem with its headers and pull-ups (turned half a turn: UART side towards the ESP32), the SIM
# holder (card slot at the module's end), the ESP32 (turned a quarter: antenna at the module's end), the LEDs.
ESP_C=(27.4,98.95)                        # where U13's origin goes: antenna flush with the end of the board
LTE=dict(project='p2-module-lte',size=(MOD_W,LTE_H),paper='A4',offset=(84.0,92.0),corner=1.5,title='TwinOak P2 module LTE',
    groups=[dict(name='usb',rects=[(95.3,126.3,119.0,137.3)],rot=0,A=(0,0),B=(-95.0,-110.3)),
            dict(name='u11',rects=[(125.2,126.3,139.4,136.6),(123.5,126.3,125.2,135.2)],rot=0,A=(0,0),B=(-97.1,-109.9)),
            dict(name='modem',rects=[(101.3,161.95,127.1,201.7),(101.3,159.6,107.0,161.95)],rot=180,A=(114.25,180.65),B=(13.75,48.85)),
            dict(name='sim',rects=[(127.15,172.0,142.0,190.4)],rot=0,A=(0,0),B=(-126.3,-78.4)),
            dict(name='esp',rects=[(120.3,139.9,147.1,160.2),(132.8,135.9,140.5,139.9),(116.9,157.7,120.3,159.7)],rot=-90,A=(133.95,150.0),B=ESP_C),
            dict(name='led',rects=[(127.4,160.7,134.6,168.3)],rot=0,A=(0,0),B=(-93.2,-116.1))],
    set={'SW2':(36.8,61.0,0),'SW3':(36.8,68.2,0),'J8':(29.5,59.0,0),'TP1':(40.6,73.2,0),'TP17':(24.7,18.7,0),'U14':(24.7,24.0,-90),
         'R38':(31.4,43.2,0),'R39':(38.4,43.2,0),'R56':(30.2,46.5,-90),'D14':(30.2,50.3,90),'R58':(32.6,46.5,-90),'D16':(32.6,50.3,90)},
    add=new_parts_module()+[('R%d'%n,'Resistor_SMD:R_0805_2012Metric',x,y,0) for n,(x,y) in zip(range(64,71),[(31.0,29.6),(31.0,31.8),(31.0,34.0),(31.0,36.2),(38.6,29.6),(38.6,31.8),(38.6,34.0)])]
        +[('Q10','Package_TO_SOT_SMD:SOT-23',31.4,40.0,0),('Q11','Package_TO_SOT_SMD:SOT-23',38.4,40.0,0)],
    zones=[('GND','F.Cu'),('GND','In1.Cu'),('VSYS','In2.Cu'),('GND','B.Cu')],planes={'GND','VSYS'},keep_zones=[],keep_texts=[],
    texts=[((30.2,54.3),'VSYS',0.8,90),((32.6,54.3),'MGMT',0.8,90),((35.4,54.5),'ALIVE',0.8,90),((37.8,54.0),'ACT',0.8,90),((40.2,54.6),'FAULT',0.8,90),
           ((36.8,56.9),'RESET',0.8,0),((36.8,72.3),'BOOT',0.8,0),((12.0,15.9),'USB',0.8,0),((21.5,6.6),'XP',1.0,0),((16.5,104.0),'SIM',0.8,90),
           ((8.0,86.8),'TwinOak P2-E LTE',1.0,0)])
# ---------------------------------------------------------------- mainboard
def _ports():
    out=[]
    for name,ref0,(px,py) in (('A',21,PORT_A),('B',22,PORT_B)):
        out.append(('J%d'%ref0,'TwinOak:XP_Port_Mainboard_2x12',px+PORT[0],py+PORT[1],0))
    n=14
    for px,py in (PORT_A,PORT_B):
        for gx,gy in GUIDE: out.append(('H%d'%n,'TwinOak:XP_Standoff_M3x10_Guide',px+gx,py+gy,0)); n+=1
    for px,py in (PORT_A,PORT_B):
        for gx,gy in SCREW: out.append(('H%d'%n,'TwinOak:XP_Standoff_M3x10_Screw',px+gx,py+gy,0)); n+=1
    return out
MAIN=dict(project='p2-mainboard',size=(147.0,248.0),paper='A3',offset=OLD_OFF,keep_outline=True,title='TwinOak P2 mainboard',
    groups=[dict(name='main',rects=[(-5.0,-5.0,152.0,253.0)],rot=0,A=(0,0),B=(0,0))],
    # sensor, I2C header and the bus pull-ups: out from under the left module into the open middle, clear of the SMA plugs
    set={'U9':(52.0,152.6,90),'C34':(52.1,150.2,0),'R22':(57.5,150.0,180),'R21':(57.5,152.2,180),'J7':(48.5,159.5,90)},
    add=_ports()+[('R60','Resistor_SMD:R_0805_2012Metric',71.7,129.8,-90),('D17','LED_SMD:LED_0805_2012Metric',71.7,133.6,90),
                  ('R61','Resistor_SMD:R_0805_2012Metric',75.3,129.8,-90),('D18','LED_SMD:LED_0805_2012Metric',75.3,133.6,90)],
    keep_mech=['H%d'%i for i in range(1,14)]+['FL1'],
    zones=[('VLOAD','In2.Cu',[(77.8,25.4),(83.9,25.4),(83.9,126.4),(116.0,126.4),(116.0,143.6),(4.0,143.6),(4.0,126.4),(64.0,126.4),(64.0,42.0),(77.8,42.0)],1,'VLOAD I2')],
    planes={'GND','VLOAD','B1-','B2-'},drop_zones=['VLOAD I2','VSYS I2','under RAK4630'],
    drop_texts=['LORA','VSYS','MGMT','FAULT','ALIVE','ACT','SWD','LoRa','LoRa USB','ESP32 USB','ESP32','I2C','RESET','BOOT','SIM card','TwinOak repeater P2-C'],
    drop_shapes=[(126.0,189.0,143.5,204.5)],                     # the SIM card's path, drawn on User.Drawings
    texts=[((71.7,136.7),'VLOAD',0.8,0),((75.6,136.7),'AON',0.8,0),((73.5,229.4),'TwinOak repeater P2-E mainboard',1.5,0),((45.4,159.5),'I2C',0.8,90),
           ((PORT_A[0]+PORT[0],PORT_A[1]+PORT[1]+4.6),'PORT A',1.2,0),((PORT_B[0]+PORT[0],PORT_B[1]+PORT[1]+4.6),'PORT B',1.2,0)],
    module_marks=[(PORT_A,'A'),(PORT_B,'B')])
BOARDS={b['project']:b for b in (MAIN,LORA,LTE)}
# ---------------------------------------------------------------- geometry
def rot(dx,dy,deg):
    deg%=360
    if deg==0: return dx,dy
    if deg==90: return dy,-dx
    if deg==180: return -dx,-dy
    if deg==270: return -dy,dx
    raise ValueError(deg)
def mover(g):
    A,B,r=g['A'],g['B'],g['rot']
    if r==0 and A==(0,0): return lambda x,y:(round(x+B[0],4),round(y+B[1],4))
    def f(x,y):
        dx,dy=rot(x-A[0],y-A[1],r); return round(B[0]+dx,4),round(B[1]+dy,4)
    return f
def mbox(f,b):
    x0,y0=f(b[0],b[1]); x1,y1=f(b[2],b[3]); return [min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1)]
def inrects(x,y,rects): return any(r[0]<=x<=r[2] and r[1]<=y<=r[3] for r in rects)
def d_pt_seg(px,py,x1,y1,x2,y2):
    vx,vy=x2-x1,y2-y1; L2=vx*vx+vy*vy
    t=0 if L2==0 else max(0,min(1,((px-x1)*vx+(py-y1)*vy)/L2))
    return math.hypot(px-x1-t*vx,py-y1-t*vy)
def seg_x(a,b):
    def o(p,q,r): return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    (p1,p2),(p3,p4)=a,b; d1,d2,d3,d4=o(p3,p4,p1),o(p3,p4,p2),o(p1,p2,p3),o(p1,p2,p4)
    return ((d1>0)!=(d2>0)) and ((d3>0)!=(d4>0)) and d1*d2!=0 and d3*d4!=0
def d_seg_seg(a,b):
    if seg_x(a,b): return 0.0
    return min(d_pt_seg(*a[0],*b[0],*b[1]),d_pt_seg(*a[1],*b[0],*b[1]),d_pt_seg(*b[0],*a[0],*a[1]),d_pt_seg(*b[1],*a[0],*a[1]))
def d_seg_box(s,b):
    """distance from a line piece ((x1,y1),(x2,y2)) to a box; 0 if it is inside or crosses"""
    (x1,y1),(x2,y2)=s
    if b[0]<=x1<=b[2] and b[1]<=y1<=b[3]: return 0.0
    if b[0]<=x2<=b[2] and b[1]<=y2<=b[3]: return 0.0
    c=[(b[0],b[1]),(b[2],b[1]),(b[2],b[3]),(b[0],b[3])]
    return min(d_seg_seg(s,(c[i],c[(i+1)%4])) for i in range(4))
def d_seg_circle(s,c,r): return max(0.0,d_pt_seg(c[0],c[1],*s[0],*s[1])-r)
# ---------------------------------------------------------------- the netlist of a new schematic
def netlist(path):
    t=ET.parse(path).getroot(); comp={}; pad={}
    for c in t.find('components'):
        sp=c.find('sheetpath'); props={p.get('name'):p.get('value') for p in c.findall('property')}
        fields={f.get('name'):(f.text or '') for f in c.find('fields')} if c.find('fields') is not None else {}
        comp[c.get('ref')]=dict(value=c.findtext('value'),fpid=c.findtext('footprint') or '',dnp='dnp' in props,no_bom='exclude_from_bom' in props,
                                path=sp.get('tstamps')+c.findtext('tstamps'),sheetname=sp.get('names'),sheetfile=props.get('Sheetfile',''),
                                fields={k:v for k,v in fields.items() if k not in ('Footprint','Datasheet')})
    for n in t.find('nets'):
        name=n.get('name')
        if name.startswith(('Net-(','unconnected-(')): name=name.replace('/','{slash}')      # as the board file spells it
        for x in n.findall('node'): pad[(x.get('ref'),x.get('pin'))]=name
    return comp,pad
# ---------------------------------------------------------------- planning one board
def plan(key,work):
    S=BOARDS[key]; old=json.load(open(os.path.join(work,'old.json'))); lib=json.load(open(os.path.join(work,'libfp.json')))
    comp,padnet=netlist(os.path.join(work,key+'.xml'))
    W,H=S['size']; ox,oy=OLD_OFF; G=S['groups']; mv=[mover(g) for g in G]; log=[]
    def loc(x,y): return x-ox,y-oy
    def group_of(x,y):
        for i,g in enumerate(G):
            if inrects(x,y,g['rects']): return i
        return None
    # ---- footprints
    FP={}                                     # ref -> what the new board has: x, y, rot, pads [(num, x, y, box, cu, npth, drill)], court, how
    keep=set(comp)|set(S.get('keep_mech',[])); added={a[0]:a for a in S['add']}
    for ref,f in old['fp'].items():
        if ref not in keep or ref in added: continue
        x,y=loc(f['x'],f['y'])
        def rel(b): return [b[0]-ox,b[1]-oy,b[2]-ox,b[3]-oy]
        if ref in S['set']:
            nx,ny,nr=S['set'][ref]; dr=nr-f['rot']; assert dr%90==0,(ref,dr)
            m=lambda px,py,x=x,y=y,nx=nx,ny=ny,dr=dr:(lambda d:(round(nx+d[0],4),round(ny+d[1],4)))(rot(px-x,py-y,dr))
            how=('set',nx,ny,nr)
        else:
            gi=group_of(x,y); assert gi is not None,'%s at (%.1f, %.1f) is in no group of %s and has no place'%(ref,x,y,key)
            m=mv[gi]; nx,ny=m(x,y); nr=f['rot']+G[gi]['rot']; how=('group',gi)
        pads=[dict(num=p['num'],x=m(*loc(p['x'],p['y']))[0],y=m(*loc(p['x'],p['y']))[1],box=mbox(m,rel(p['box'])),cu=p['cu'],npth=p['npth'],drill=p['drill'],
                   old=p['net'],g=(how[1] if how[0]=='group' else None)) for p in f['pads']]
        FP[ref]=dict(x=nx,y=ny,rot=nr,pads=pads,court=mbox(m,rel(f['court'])),how=how,zones=[mbox(m,rel(z)) for z in f['zones']],fpid=f['fpid'],old=True)
    for ref,spec,x,y,r in S['add']:
        f=lib[spec]; m=lambda px,py,x=x,y=y,r=r:(lambda d:(round(x+d[0],4),round(y+d[1],4)))(rot(px,py,r))
        pads=[dict(num=p['num'],x=m(p['x'],p['y'])[0],y=m(p['x'],p['y'])[1],box=mbox(m,p['box']),cu=p['cu'],npth=p['npth'],drill=p['drill'],old=None,g=None) for p in f['pads']]
        FP[ref]=dict(x=x,y=y,rot=r,pads=pads,court=mbox(m,f['court']),how=('add',spec),zones=[mbox(m,z) for z in f['zones']],fpid=spec,old=False)
    missing=sorted(set(comp)-set(FP)); assert not missing,('in the schematic, without a place on the board',key,missing)
    for ref,c in comp.items():
        assert FP[ref]['fpid']==c['fpid'],('footprint differs from the schematic',ref,FP[ref]['fpid'],c['fpid'])
    for ref,f in FP.items():
        for p in f['pads']:
            p['net']=padnet.get((ref,p['num']),'')
            if ref in S.get('keep_mech',[]) or (ref.startswith('H') and ref not in comp): p['net']='' if p['npth'] else 'GND'
    # ---- copper of rev C that goes along
    segs=[]; vias=[]
    for s in old['seg']:
        a=loc(s['x1'],s['y1']); b=loc(s['x2'],s['y2']); ga,gb=group_of(*a),group_of(*b)
        if ga is None or ga!=gb or group_of((a[0]+b[0])/2,(a[1]+b[1])/2)!=ga: continue
        m=mv[ga]; segs.append(dict(p=(m(*a),m(*b)),layer=s['layer'],old=s['net'],w=s['w'],uuid=s['uuid'],g=ga,alive=True))
    for v in old['via']:
        a=loc(v['x'],v['y']); ga=group_of(*a)
        if ga is None: continue
        vias.append(dict(p=mv[ga](*a),old=v['net'],d=v['d'],drill=v['drill'],uuid=v['uuid'],g=ga,alive=True))
    n0=(len(segs),len(vias))
    pads=[(ref,p) for ref,f in FP.items() for p in f['pads'] if not p['npth']]
    def pad_hits(x,y,layer,it):
        """the pads a track end or via stood on in rev C: of its own group, of its net. As KiCad counts it: the end is
        on the pad if it lies within half the track's width of it."""
        a=(it['w'] if 'w' in it else it['d'])/2
        return [(ref,p) for ref,p in pads if p['g']==it['g'] and p['old']==it['old'] and (layer is None or layer in p['cu']) and p['box'][0]-a<=x<=p['box'][2]+a and p['box'][1]-a<=y<=p['box'][3]+a]
    EPS=0.02
    def touching(s):
        """for each end of a track piece: the live things it touches (pads, vias, other pieces). As KiCad's check for
        loose track ends counts: within half the piece's width of the other thing's copper, and a thing that reaches
        both ends of a short piece holds only the end it is nearer to."""
        acc=s['w']/2; (x1,y1),(x2,y2)=s['p']; out=[[],[]]
        def put(tag,d1,d2,reach,n1,n2):
            h1,h2=d1<=reach+EPS,d2<=reach+EPS
            if h1 and h2: out[0 if n1<=n2 else 1].append(tag)
            elif h1: out[0].append(tag)
            elif h2: out[1].append(tag)
        def dbox(x,y,b): return math.hypot(max(b[0]-x,0,x-b[2]),max(b[1]-y,0,y-b[3]))
        for ref,p in pads:
            if p['g']==s['g'] and p['old']==s['old'] and s['layer'] in p['cu']:
                put(('pad',ref,p['num']),dbox(x1,y1,p['box']),dbox(x2,y2,p['box']),acc,math.hypot(x1-p['x'],y1-p['y']),math.hypot(x2-p['x'],y2-p['y']))
        for i,v in enumerate(vias):
            if v['alive'] and v['old']==s['old']:
                d1,d2=math.hypot(v['p'][0]-x1,v['p'][1]-y1),math.hypot(v['p'][0]-x2,v['p'][1]-y2); put(('via',i),d1,d2,v['d']/2+acc,d1,d2)
        for i,o in enumerate(segs):
            if o is not s and o['alive'] and o['old']==s['old'] and o['layer']==s['layer']:
                d1,d2=d_pt_seg(x1,y1,*o['p'][0],*o['p'][1]),d_pt_seg(x2,y2,*o['p'][0],*o['p'][1])
                if d1>o['w']/2+acc+EPS and d2>o['w']/2+acc+EPS: continue
                n=lambda x,y:min(math.hypot(x-o['p'][0][0],y-o['p'][0][1]),math.hypot(x-o['p'][1][0],y-o['p'][1][1]))
                put(('seg',i),d1,d2,o['w']/2+acc,n(x1,y1),n(x2,y2))
        return out
    def via_touch(v):
        t=[('seg',i,s['layer']) for i,s in enumerate(segs) if s['alive'] and s['old']==v['old'] and d_pt_seg(v['p'][0],v['p'][1],*s['p'][0],*s['p'][1])<=max(s['w'],v['d'])/2+EPS]
        t+=[('pad',ref,p['num']) for ref,p in pad_hits(v['p'][0],v['p'][1],None,v)]
        return t
    def prune():
        n=0
        while True:
            cut=[s for s in segs if s['alive'] and not all(touching(s))]
            for v in vias:
                if not v['alive']: continue
                t=via_touch(v); layers={x[2] for x in t if x[0]=='seg'}|({'F.Cu'} if any(x[0]=='pad' for x in t) else set())
                if len(layers)>=2 or (v['old'] in S['planes'] ): continue      # a plane via stays, also one standing free in the pour
                cut.append(v)
            if not cut: return n
            for c in cut: c['alive']=False
            n+=len(cut)
    pruned=prune()
    # ---- obstacles: other nets' pads, holes, keep-outs of the new parts, the edge
    def blocked(item,net):
        if 'layer' in item:
            s=item['p']; hw=item['w']/2; layer=item['layer']
            if min(s[0][0],s[1][0])-hw<EDGE or min(s[0][1],s[1][1])-hw<EDGE or max(s[0][0],s[1][0])+hw>W-EDGE or max(s[0][1],s[1][1])+hw>H-EDGE: return 'edge'
        else:
            s=(item['p'],item['p']); hw=item['d']/2; layer=None
            if not (EDGE+hw<=item['p'][0]<=W-EDGE-hw and EDGE+hw<=item['p'][1]<=H-EDGE-hw): return 'edge'
        for ref,f in FP.items():
            if f['how'][0]=='group' and f['how'][1]==item['g']: continue          # stands to this copper as it did on rev C
            for p in f['pads']:
                if p['npth']:
                    if d_seg_circle(s,(p['x'],p['y']),p['drill']/2)<hw+HOLE: return 'hole of '+ref
                elif (p['net']!=net or layer is None) and (layer is None or layer in p['cu']) and d_seg_box(s,p['box'])<hw+CLEAR: return 'pad %s.%s (%s)'%(ref,p['num'],p['net'])
                elif p['net']!=net and p['drill'] and d_seg_circle(s,(p['x'],p['y']),p['drill']/2)<hw+HOLE: return 'drill of %s.%s'%(ref,p['num'])
            if f['how'][0]=='add':
                for z in f['zones']:
                    if d_seg_circle(s,((z[0]+z[2])/2,(z[1]+z[3])/2),(z[2]-z[0])/2)<hw: return 'keep-out of '+ref
        for o in segs+vias:
            if o is item or not o['alive'] or o['g']==item['g'] or o.get('net')==net or 'net' not in o: continue
            if 'layer' in o and layer is not None and o['layer']!=layer: continue
            so=o['p'] if 'layer' in o else (o['p'],o['p']); ho=(o['w'] if 'layer' in o else o['d'])/2
            if d_seg_seg(s,so)<hw+ho+CLEAR: return 'copper of group '+G[o['g']]['name']
        return None
    # ---- pieces of copper and their nets
    def pieces():
        par={}
        def find(a):
            while par.setdefault(a,a)!=a: par[a]=par[par[a]]; a=par[a]
            return a
        def join(a,b): par[find(a)]=find(b)
        for i,s in enumerate(segs):
            if not s['alive']: continue
            find(('seg',i))
            for end in touching(s):
                for t in end: join(('seg',i),t[:2] if t[0]!='pad' else ('pad',t[1],t[2]))
        for i,v in enumerate(vias):
            if not v['alive']: continue
            find(('via',i))
            for t in via_touch(v): join(('via',i),t[:2] if t[0]!='pad' else ('pad',t[1],t[2]))
        comps=collections.defaultdict(list)
        for a in list(par): comps[find(a)].append(a)
        return list(comps.values())
    padnet_new={(ref,p['num']):p['net'] for ref,f in FP.items() for p in f['pads']}
    reasons=collections.Counter()
    for rounds in range(6):
        changed=0
        for pc in pieces():
            nets={padnet_new[(a[1],a[2])] for a in pc if a[0]=='pad'}; its=[(segs if a[0]=='seg' else vias)[a[1]] for a in pc if a[0]!='pad']
            if not its: continue
            if len(nets)==1: net=nets.pop()
            elif not nets and all('layer' not in i for i in its) and its[0]['old'] in S['planes']: net=its[0]['old']       # a free via in a pour
            else:
                for i in its: i['alive']=False
                changed+=len(its); reasons['no pad' if not nets else 'pads of %d nets'%len(nets)]+=len(its)
                if nets: log.append('  copper of rev C net %s touches pads of %s: taken off (%d items)'%(its[0]['old'],sorted(nets),len(its)))
                continue
            for i in its:
                i['net']=net; why=blocked(i,net)
                if why: i['alive']=False; changed+=1; reasons[why.split(' of ')[0].split(' ')[0]]+=1; log.append('  %s of %s at (%.2f, %.2f): %s'%('track' if 'layer' in i else 'via',net,i['p'][0][0] if 'layer' in i else i['p'][0],i['p'][0][1] if 'layer' in i else i['p'][1],why))
        changed+=prune()
        if not changed: break
    ks=[s for s in segs if s['alive']]; kv=[v for v in vias if v['alive']]
    # ---- drawings and zones of rev C
    draw={}
    for d in old['draw']:
        b=d['box']; cx,cy=loc((b[0]+b[2])/2,(b[1]+b[3])/2); gi=group_of(cx,cy)
        if S.get('keep_outline'):
            if d.get('text') in S.get('drop_texts',()): continue
            if d['cls']=='PCB_SHAPE' and d['layer']=='User.Drawings' and any(r[0]<=b[0]-ox and b[2]-ox<=r[2] and r[1]<=b[1]-oy and b[3]-oy<=r[3] for r in S.get('drop_shapes',())): continue
            draw[d['uuid']]=0
        elif d.get('text') in S.get('keep_texts',()) and d['layer']=='F.Silkscreen' and gi is not None and G[gi]['rot']==0: draw[d['uuid']]=gi
    zone={}
    for z in old['zone']:
        b=z['box']; gi=group_of(*loc((b[0]+b[2])/2,(b[1]+b[3])/2))
        if S.get('keep_outline'):
            if z['name'] not in S.get('drop_zones',()): zone[z['uuid']]=0
        elif z['name'] in S.get('keep_zones',()) and gi is not None: zone[z['uuid']]=gi
    # ---- checks of the placement
    refs=sorted(FP)
    for i,a in enumerate(refs):
        ca=FP[a]['court']
        if not (ca[0]>=-0.01 and ca[1]>=-0.01 and ca[2]<=W+0.01 and ca[3]<=H+0.01): log.append('  %s reaches over the edge: %s'%(a,[round(v,2) for v in ca]))
        for b in refs[i+1:]:
            cb=FP[b]['court']
            if min(ca[2],cb[2])-max(ca[0],cb[0])>0.02 and min(ca[3],cb[3])-max(ca[1],cb[1])>0.02:
                if {a,b}<=set(S.get('keep_mech',[])) or (FP[a]['how'][0]=='group' and FP[b]['how'][0]=='group' and FP[a]['how'][1]==FP[b]['how'][1]): continue   # as on rev C
                log.append('  courtyards of %s and %s overlap'%(a,b))
    # ---- what is still to be routed: per net, the groups of pads that kept copper does not join
    par={}
    def find(a):
        while par.setdefault(a,a)!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for pc in pieces():
        pp=[('pad',a[1],a[2]) for a in pc if a[0]=='pad']
        for q in pp[1:]: par[find(q)]=find(pp[0])
    bynet=collections.defaultdict(list)
    for ref,f in FP.items():
        seen=set()
        for p in f['pads']:
            if p['net'] and not p['net'].startswith('unconnected-') and not p['npth']: bynet[p['net']].append((find(('pad',ref,p['num'])),p['x'],p['y'],ref,p['num']))
    rats=[]; open_n=0
    for net,pl in bynet.items():
        cl=collections.defaultdict(list)
        for c,x,y,ref,num in pl: cl[c].append((x,y))
        cl=list(cl.values())
        if net in S['planes']: continue
        done=[cl[0]]; rest=cl[1:]
        while rest:
            best=None
            for i,c in enumerate(rest):
                for d in done:
                    for p in c:
                        for q in d:
                            dd=math.hypot(p[0]-q[0],p[1]-q[1])
                            if best is None or dd<best[0]: best=(dd,i,p,q)
            rats.append((net,best[2],best[3])); done.append(rest.pop(best[1])); open_n+=1
    out=dict(project=key,size=[W,H],offset=list(S['offset']),old_offset=list(OLD_OFF),paper=S['paper'],corner=S.get('corner',0),keep_outline=bool(S.get('keep_outline')),title=S['title'],
             groups=[dict(name=g['name'],rot=g['rot'],A=list(g['A']),B=list(g['B'])) for g in G],
             fp={ref:dict(x=f['x'],y=f['y'],rot=f['rot'],how=list(f['how']),pads={p['num']:p['net'] for p in f['pads'] if p['num']},check=[[p['num'],p['x'],p['y']] for p in f['pads']],
                          board_only=ref not in comp,value=(comp[ref]['value'] if ref in comp else MECH_VALUE.get(f['fpid'])),comp=comp.get(ref)) for ref,f in FP.items()},
             seg={s['uuid']:[s['g'],s['net']] for s in ks},via={v['uuid']:[v['g'],v['net']] for v in kv},draw=draw,zone=zone,
             zones=[list(z) for z in S['zones']],texts=[[t[0][0],t[0][1],t[1],t[2],t[3]] for t in S['texts']],module_marks=[[list(p),n] for p,n in S.get('module_marks',[])],
             module=dict(w=MOD_W,lora=LORA_H,lte=LTE_H,port=list(PORT),guide=[list(g) for g in GUIDE],screw=[list(s) for s in SCREW]))
    json.dump(out,open(os.path.join(work,key+'.plan.json'),'w'))
    print('%-16s %3d parts (%d of rev C moved in groups, %d placed singly, %d new); rev C copper in the groups: %d track pieces and %d vias, kept %d and %d; %d connections left to route'%(
          key,len(FP),sum(1 for f in FP.values() if f['how'][0]=='group'),sum(1 for f in FP.values() if f['how'][0]=='set'),sum(1 for f in FP.values() if f['how'][0]=='add'),n0[0],n0[1],len(ks),len(kv),open_n))
    if reasons: print('    taken off besides loose ends: '+', '.join('%d %s'%(v,k) for k,v in reasons.most_common()))
    for l in log[:60]: print(l)
    picture(os.path.join(work,key+'.plan.png'),W,H,FP,ks,kv,rats,S)
    return out
def picture(path,W,H,FP,segs,vias,rats,S):
    try: from PIL import Image,ImageDraw,ImageFont
    except ImportError: return
    k=1500/max(W,60) if W<60 else 14; M=20
    im=Image.new('RGB',(int(W*k)+2*M,int(H*k)+2*M),'#101418'); d=ImageDraw.Draw(im)
    try: font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',max(9,int(k*0.9)))
    except Exception: font=ImageFont.load_default()
    P=lambda x,y:(M+x*k,M+y*k)
    d.rectangle([P(0,0),P(W,H)],outline='#e0e0e0',width=2)
    for ref,f in FP.items():
        c=f['court']; col={'group':'#4a6a8a','set':'#b08020','add':'#40a060'}[f['how'][0]]
        d.rectangle([P(c[0],c[1]),P(c[2],c[3])],outline=col,width=2)
        for z in f['zones']: d.ellipse([P(z[0],z[1]),P(z[2],z[3])],outline='#804040')
        for p in f['pads']: d.rectangle([P(p['box'][0],p['box'][1]),P(p['box'][2],p['box'][3])],fill='#c0a030' if not p['npth'] else '#303030')
    for s in segs: d.line([P(*s['p'][0]),P(*s['p'][1])],fill='#e04040' if s['layer']=='F.Cu' else '#4080ff',width=max(1,int(s['w']*k)))
    for v in vias: d.ellipse([P(v['p'][0]-v['d']/2,v['p'][1]-v['d']/2),P(v['p'][0]+v['d']/2,v['p'][1]+v['d']/2)],fill='#f0f0f0')
    for net,p,q in rats: d.line([P(*p),P(*q)],fill='#70d070',width=1)
    for ref,f in FP.items():
        c=f['court']
        if (c[2]-c[0])*(c[3]-c[1])>3: d.text(P((c[0]+c[2])/2,(c[1]+c[3])/2),ref,fill='#ffffff',font=font,anchor='mm')
    for t in S['texts']: d.text(P(*t[0]),t[1],fill='#f0e090',font=font,anchor='mm')
    im.save(path)
if __name__=='__main__':
    work=sys.argv[2]
    for key in (sys.argv[3:] or list(BOARDS)): plan(key,work)
