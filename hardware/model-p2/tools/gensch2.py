"""Wired schematic generator (P2 rev B, 13 Dec 2026).

Style, per block:
- the block's multi-pin parts are "hubs"; two-pin parts (R, C, L, D, LED, fuse, NTC, ...) are attached to the hub pin
  they belong to and drawn on wires: each such pin gets a lane (a wire leaving the pin, fanned out to its own row) and
  its parts hang off the lane at right angles; what is at the far end of a hanging part is a power symbol, the next part
  of a short chain (R - LED - GND, R - C - GND), or a label;
- supply nets (GND and the rails listed in POWER) are power symbols, never labels;
- every other net carries its name once as a global label (at the lane end or at a pin): KiCad names nets after
  labels, and the board uses those names. Nets that leave the block meet by these labels;
- parts that belong to no hub pin are drawn in a row at the bottom of the block with labels/power symbols at their pins.
Everything is placed on a 1.27 mm grid; pins of the KiCad library symbols sit on 2.54 mm.
"""
import sys,os,math
sys.path.insert(0,os.path.dirname(__file__))
import sx,symlib,gensch
from design import NC
U=gensch.U; q=gensch.q; G=2.54
def sn(v): return round(v/1.27)*1.27
def rot_pt(px,py,r): return gensch.rot_pt(px,py,r)
def vec(ang): # KiCad text/label angle -> screen unit vector
    return {0:(1,0),90:(0,-1),180:(-1,0),270:(0,1)}[ang%360]
def ang_of(v): return {(1,0):0,(0,-1):90,(-1,0):180,(0,1):270}[v]
PWR_ROT_GND={(0,1):0,(1,0):90,(0,-1):180,(-1,0):270}     # body direction -> rotation
PWR_ROT_VCC={(0,-1):0,(-1,0):90,(0,1):180,(1,0):270}
def lab_len(net): return 1.0*len(net)+3.0

def pins_at(comp,unit,rot):
    """screen offsets and outward direction of each pin"""
    out={}
    for p in symlib.pins(comp.sym):
        if p['unit'] not in (0,unit): continue
        dx,dy=rot_pt(p['x'],p['y'],rot)
        a=math.radians(p['angle']); vx,vy=rot_pt(-round(math.cos(a)),-round(math.sin(a)),rot)
        out.setdefault(p['number'],(dx,dy,(int(vx),int(vy)),p))
    return out
def two_pins(comp):
    ps=symlib.pins(comp.sym); return [p['number'] for p in ps]
def place1(comp,at,direction):
    """a one-pin part (test point) with its pin at `at` and its body along `direction`"""
    pn=two_pins(comp)[0]
    for rot in (0,90,180,270):
        x,y,o,p=pins_at(comp,1,rot)[pn]
        if (-o[0],-o[1])==tuple(direction): return rot,(at[0]-x,at[1]-y)
    raise ValueError('cannot orient %s'%comp.ref)
def place2(comp,pin_a,at,direction):
    """rotation and origin so that pin_a sits at `at` and the other pin lies along `direction`"""
    nums=two_pins(comp); pb=[n for n in nums if n!=pin_a][0]
    for rot in (0,90,180,270):
        P=pins_at(comp,1,rot); ax,ay=P[pin_a][:2]; bx,by=P[pb][:2]
        dx,dy=bx-ax,by-ay; L=math.hypot(dx,dy)
        if L>0 and abs(dx/L-direction[0])<1e-6 and abs(dy/L-direction[1])<1e-6:
            ox,oy=at[0]-ax,at[1]-ay
            return rot,(ox,oy),(at[0]+dx,at[1]+dy),L,pb
    raise ValueError('cannot orient %s'%comp.ref)

class Draw:
    """primitives in sheet coordinates"""
    def __init__(s): s.ops=[]
    def sym(s,comp,x,y,rot,unit=1,side='right',fpos=None): s.ops.append(('sym',comp,x,y,rot,unit,side,fpos))
    def wire(s,a,b):
        if abs(a[0]-b[0])>1e-6 or abs(a[1]-b[1])>1e-6: s.ops.append(('wire',a,b))
    def label(s,net,pt,ang): s.ops.append(('label',net,pt,ang))
    def pwr(s,net,pt,rot): s.ops.append(('pwr',net,pt,rot))
    def nc(s,pt): s.ops.append(('nc',pt))
    def junction(s,pt): s.ops.append(('junction',pt))
    def text(s,t,pt,size=2.2,bold=True): s.ops.append(('text',t,pt,size,bold))
    def add(s,D): s.ops+=D.ops
    def bbox(s):
        xs=[];ys=[]
        for o in s.ops:
            if o[0]=='sym':
                comp,x,y,rot,unit=o[1:6]
                bb=symlib.bbox(comp.sym,unit); pts=[rot_pt(bb[0],bb[1],rot),rot_pt(bb[2],bb[3],rot)]
                xs+= [x+p[0] for p in pts]; ys+=[y+p[1] for p in pts]
                # the reference and value text
                tw=1.05*max(len(comp.ref),len(comp.value)); side,fpos=o[6],o[7]
                if fpos:
                    fx=x+fpos[0]; xs+=[fx+tw] if fpos[2]=='left' else [fx-tw]; ys+=[y+fpos[1]-1.3,y+fpos[1]+3.3]
                elif small(comp):
                    px0=x+min(p[0] for p in pts); px1=x+max(p[0] for p in pts); py=y+(pts[0][1]+pts[1][1])/2
                    horiz2=len(symlib.pins(comp.sym))==2 and abs(pts[0][1]-pts[1][1])<abs(pts[0][0]-pts[1][0])
                    if horiz2: xs+=[x-tw/2,x+tw/2]; ys+=[y-3.9,y+4.1]
                    elif side=='right': xs+=[px1+1.9+tw]; ys+=[py-2,py+3.2]
                    else: xs+=[px0-1.9-tw]; ys+=[py-2,py+3.2]
            elif o[0]=='wire': xs+=[o[1][0],o[2][0]]; ys+=[o[1][1],o[2][1]]
            elif o[0]=='label':
                v=vec(o[3]); L=lab_len(o[1]); xs+=[o[2][0],o[2][0]+v[0]*L]; ys+=[o[2][1]+v[1]*L-1.3,o[2][1]+v[1]*L+1.3]
            elif o[0]=='flag': xs+=[o[2][0]-2.6,o[2][0]+2.6]; ys+=[o[2][1]-5.5,o[2][1]]
            elif o[0]=='text': xs+=[o[2][0],o[2][0]+len(o[1])*o[3]*0.9]; ys+=[o[2][1]-o[3]*1.2,o[2][1]]
            elif o[0] in ('pwr','nc','junction'): xs+=[o[-2][0]-2.6,o[-2][0]+2.6] if o[0]=='pwr' else [o[1][0]]; ys+=[o[-2][1]-3.2,o[-2][1]+3.2] if o[0]=='pwr' else [o[1][1]]
        return (min(xs),min(ys),max(xs),max(ys)) if xs else (0,0,0,0)
    def shifted(s,dx,dy):
        n=Draw()
        for o in s.ops:
            if o[0]=='sym': n.ops.append(('sym',o[1],o[2]+dx,o[3]+dy,o[4],o[5],o[6],o[7]))
            elif o[0]=='wire': n.ops.append(('wire',(o[1][0]+dx,o[1][1]+dy),(o[2][0]+dx,o[2][1]+dy)))
            elif o[0]=='label': n.ops.append(('label',o[1],(o[2][0]+dx,o[2][1]+dy),o[3]))
            elif o[0]=='pwr': n.ops.append(('pwr',o[1],(o[2][0]+dx,o[2][1]+dy),o[3]))
            elif o[0]=='text': n.ops.append(('text',o[1],(o[2][0]+dx,o[2][1]+dy),o[3],o[4]))
            elif o[0]=='flag': n.ops.append(('flag',o[1],(o[2][0]+dx,o[2][1]+dy)))
            else: n.ops.append((o[0],(o[1][0]+dx,o[1][1]+dy)))
        return n

class Ctx:
    def __init__(s,d,power,gnd):
        s.d=d; s.power=set(power); s.gnd=set(gnd); s.nets=d.nets(); s.claimed=set(); s.named=set(); s.reserved=set()
    def is_pwr(s,n): return n in s.power or n in s.gnd
    def term(s,D,net,pt,direction):
        """end a net at pt: power symbol pointing along `direction`, or a global label"""
        if net==NC: D.nc(pt); return
        if net in s.gnd: D.pwr(net,pt,PWR_ROT_GND[direction]); return
        if net in s.power: D.pwr(net,pt,PWR_ROT_VCC[direction]); return
        D.label(net,pt,ang_of(direction)); s.named.add(net)
    def term_len(s,net):
        if net==NC: return 1.27
        if s.is_pwr(net): return 3.81
        return lab_len(net)

def small(c):
    ps=symlib.pins(c.sym)
    if len(symlib.units(c.sym))!=1 or len(ps)>2: return False
    if len(ps)==2:
        a=(ps[0]['x'],ps[0]['y']); b=(ps[1]['x'],ps[1]['y'])
        if not (abs(a[0]-b[0])<1e-6 or abs(a[1]-b[1])<1e-6): return False
        if int(abs(ps[0]['angle']-ps[1]['angle']))%360!=180: return False
    return True

def text_w(ctx,comp,pin_a,depth=0):
    """width of the reference/value text beside a hanging part (and the parts chained below it)"""
    w=1.9+1.05*max(len(comp.ref),len(comp.value))
    ps=two_pins(comp)
    if len(ps)==2:
        far=comp.pins[[n for n in ps if n!=pin_a][0]]
        if far!=NC and not ctx.is_pwr(far):
            nxt=[(r,p) for r,p in ctx.nets[far] if r!=comp.ref]
            if depth<2 and len(nxt)==1 and nxt[0][0] in ctx.d.comps: w=max(w,text_w(ctx,ctx.d.comps[nxt[0][0]],nxt[0][1],depth+1))
    return w
def can_chain(ctx,side,ref):
    c=ctx.d.comps[ref]
    return ref in side['free'] and ref not in ctx.claimed and ref not in ctx.reserved and len(symlib.pins(c.sym))==2
def chain_len(ctx,side,comp,pin_a,depth=0):
    """(length along the hanging direction, width of the joint label) of chain() for this part"""
    if len(two_pins(comp))==1: return 3.81,0
    pb=[n for n in two_pins(comp) if n!=pin_a][0]; far=comp.pins[pb]
    if far==NC: return 7.62+1.27,0
    if ctx.is_pwr(far): return 7.62+6.35,0      # the symbol and its name
    nxt=[(r,p) for r,p in ctx.nets[far] if r!=comp.ref]
    if depth<2 and len(nxt)==1 and can_chain(ctx,side,nxt[0][0]):
        l,w=chain_len(ctx,side,ctx.d.comps[nxt[0][0]],nxt[0][1],depth+1)
        return 7.62+l,max(w,lab_len(far))
    return 7.62+lab_len(far),0
def chain(ctx,D,comp,pin_a,at,direction,side,depth=0):
    """draw a two-pin part hanging from `at` along `direction`; returns the extent along direction (from at)"""
    if len(two_pins(comp))==1:
        rot,org=place1(comp,at,direction); D.sym(comp,org[0],org[1],rot); ctx.claimed.add(comp.ref); return 3.81
    rot,org,pb_pt,L,pb=place2(comp,pin_a,at,direction)
    D.sym(comp,org[0],org[1],rot); ctx.claimed.add(comp.ref)
    far=comp.pins[pb]
    if far==NC: D.nc(pb_pt); return L+1.27
    if ctx.is_pwr(far):
        ctx.term(D,far,pb_pt,direction if far in ctx.gnd else direction)
        # a rail at the far end of a part hanging down is drawn pointing down too; that reads fine for the GND symbol,
        # and the rail symbols turn with the part
        return L+3.81
    # continue a chain if the far net only goes on to one more free two-pin part of this block
    nxt=[(r,p) for r,p in ctx.nets[far] if r!=comp.ref]
    if depth<2 and len(nxt)==1 and can_chain(ctx,side,nxt[0][0]):
        c2=ctx.d.comps[nxt[0][0]]
        D.label(far,pb_pt,ang_of((side.get('out',(1,0)) if direction[0]==0 else (0,1))))   # the net's name, beside the joint
        ctx.named.add(far)
        e=chain(ctx,D,c2,nxt[0][1],pb_pt,direction,side,depth+1)
        return L+e
    ctx.term(D,far,pb_pt,direction)
    return L+ctx.term_len(far)

def hub(ctx,comp,unit,free):
    """draw one hub unit at the origin with its lanes; returns a Draw"""
    D=Draw(); rot=0; P=pins_at(comp,unit,rot)
    used={o for (x,y,o,p) in P.values()}
    bb0=symlib.body_bbox(comp.sym,unit); pb=symlib.bbox(comp.sym,unit)
    bx0=min(bb0[0],pb[0]); bx1=max(bb0[2],pb[2]); ym=-(bb0[1]+bb0[3])/2      # screen y of the body's middle
    fpos=None
    if (0,-1) in used:       # something leaves upwards: the text goes to a side without pins
        if (1,0) not in used: fpos=(bx1+1.27,ym-1.27,'left')
        elif (-1,0) not in used: fpos=(bx0-1.27,ym-1.27,'right')
        elif bb0[2]-bb0[0]<=26:    # small part with pins all round: above its upper left corner, clear of the top lanes
            fpos=(bb0[0]-1.27,-bb0[3]-3.81,'right')
    D.sym(comp,0,0,rot,unit,fpos=fpos)
    sides={}
    seen=set()
    for num,(x,y,o,p) in sorted(P.items(),key=lambda kv:str(kv[0])):
        k=(round(x,2),round(y,2))
        if k in seen: continue            # stacked pins (same net at one spot): one lane
        seen.add(k); sides.setdefault(o,[]).append((num,x,y))
    side={'free':free}
    sym_bb=symlib.bbox(comp.sym,unit); sbb=[rot_pt(sym_bb[0],sym_bb[1],rot),rot_pt(sym_bb[2],sym_bb[3],rot)]
    sx0=min(a for a,b in sbb); sx1=max(a for a,b in sbb); sy0=min(b for a,b in sbb); sy1=max(b for a,b in sbb)
    ext={}   # how far the left/right lanes reach above and below the symbol
    order=[o for o in [(-1,0),(1,0),(0,-1),(0,1)] if o in sides]
    for o in order:
        pins=sides[o]
        horiz=o[1]==0
        perp=(0,1) if horiz else (1,0)
        key=(lambda t:t[2]) if horiz else (lambda t:t[1])
        pins=sorted(pins,key=key)
        lanes=[]
        for num,x,y in pins:
            net=comp.pins.get(num)
            sats=[]
            if net and net!=NC and net not in ctx.gnd:
                for r,pn in ctx.nets.get(net,[]):
                    if r in free and r not in ctx.claimed and r not in ctx.reserved and len(symlib.pins(ctx.d.comps[r].sym)) in (1,2) and r not in [a for a,_ in sats]:
                        sats.append((r,pn))
            for r,_ in sats: ctx.reserved.add(r)
            lanes.append(dict(num=num,x=x,y=y,net=net,sats=sats))
        # trivial stubs first (at the pins), to know where the fan-out may start
        tmax=0; prev=None
        # power stubs on a left/right side whose neighbour row is another power stub would put their turned names
        # on top of each other: those pins get a label with the rail's name instead
        def pstub(k):
            if k<0 or k>=len(lanes): return False
            l_=lanes[k]; return (not l_['sats']) and l_['net'] not in (None,NC) and ctx.is_pwr(l_['net'])
        crowd=set()
        if horiz:
            for k in range(len(lanes)):
                for j in (k-1,k+1):
                    if pstub(k) and pstub(j) and lanes[j]['net']!=lanes[k]['net'] and abs(lanes[j]['y']-lanes[k]['y'])<5.09: crowd.add(k)
        for li,ln in enumerate(lanes):
            pt=(ln['x'],ln['y']); net=ln['net']; mid=(pt[0]+o[0]*G,pt[1]+o[1]*G)
            # a pin next to one on the same net joins it with a short wire: one symbol or label per run
            if prev and net not in (None,NC) and prev[0]==net and math.hypot(pt[0]-prev[1][0],pt[1]-prev[1][1])<=5.09 and not ln['sats']:
                if prev[2]==prev[1]:             # the neighbour carries a label at its pin: join pin to pin
                    D.wire(pt,prev[1]); prev=(net,pt,pt)
                else:
                    D.wire(pt,mid); D.wire(mid,prev[2]); D.junction(prev[2]); prev=(net,pt,mid)
                continue
            # where a neighbour on the same net would join this pin: the stub's end, or the pin when it carries a label
            prev=(net,pt,mid if (ln['sats'] or (ctx.is_pwr(net) and li not in crowd)) else pt)
            if ln['sats']: continue
            if net is None: continue
            if net==NC: D.nc(pt); continue
            if li in crowd: D.label(net,pt,ang_of(o)); tmax=max(tmax,lab_len(net)); continue
            if ctx.is_pwr(net):
                e=(pt[0]+o[0]*G,pt[1]+o[1]*G); D.wire(pt,e); ctx.term(D,net,e,o); tmax=max(tmax,G+3.81)
            else:
                ctx.term(D,net,pt,o); tmax=max(tmax,lab_len(net))
        nt=[ln for ln in lanes if ln['sats']]
        if not nt: continue
        side['out']=(-1,0) if o==(-1,0) else (1,0)
        # a vertical side's lanes must clear what the horizontal sides put above/below the symbol
        base=max(tmax,G)+G
        if not horiz: base=max(base,(ext.get('up',0) if o==(0,-1) else ext.get('down',0))+G)
        # each lane: hangers along the lane at right angles; GND-type down/right, rails up/left, others down/right
        plans=[]
        for ln in nt:
            slots=[]; neg=0; pos=0
            for r,pn in ln['sats']:
                c=ctx.d.comps[r]; other=[n for k,n in c.pins.items() if k!=pn]
                far=other[0] if other else NC
                d_=(-perp[0],-perp[1]) if (far in ctx.power) else perp
                ctx.reserved.discard(r)
                L,jw=chain_len(ctx,side,c,pn)
                ctx.reserved.add(r)
                tw=text_w(ctx,c,pn)
                w=max(5.08,sn(jw+2.54),sn(tw+2.54)) if horiz else max(7.62,sn(jw+2.54))
                slots.append((r,pn,d_,L,w))
                if d_==perp: pos=max(pos,L)
                else: neg=max(neg,L)
            endlen=ctx.term_len(ln['net'])
            plans.append(dict(ln=ln,slots=slots,neg=max(neg,G),pos=max(pos,G),endlen=endlen))
        # rows along perp: in pin order, no overlap, centred on the pins
        s_pins=[(p['ln']['y'] if horiz else p['ln']['x']) for p in plans]
        rows=[]
        for i,p in enumerate(plans):
            r=s_pins[i] if i==0 else max(s_pins[i],rows[-1]+plans[i-1]['pos']+p['neg']+1.27)
            rows.append(r)
        shift=sn(sum(s_pins[i]-rows[i] for i in range(len(rows)))/len(rows))
        rows=[sn(r+shift) for r in rows]
        # fan-out columns: rows above their pin turn first at the inner columns from the top, rows below from the bottom
        up=[i for i in range(len(rows)) if rows[i]<s_pins[i]-1e-6]; dn=[i for i in range(len(rows)) if rows[i]>s_pins[i]+1e-6]
        col={}
        for k,i in enumerate(up): col[i]=k
        for k,i in enumerate(reversed(dn)): col[i]=k
        ncol=max([0]+[v+1 for v in col.values()])
        for i,p in enumerate(plans):
            ln=p['ln']; pin=(ln['x'],ln['y'])
            tcol=base+G*col.get(i,0)
            def at(t,s_): return (pin[0]+o[0]*t,s_) if horiz else (s_,pin[1]+o[1]*t)
            a=at(tcol,s_pins[i]); b=at(tcol,rows[i])
            m=at(G,s_pins[i]); D.wire(pin,m); D.wire(m,a); D.wire(a,b)     # split at G: neighbours on the same net join there
            t=base+G*ncol+G; prev=b
            for (r,pn,d_,L,w) in p['slots']:
                pt=at(t,rows[i]); D.wire(prev,pt); D.junction(pt)
                ctx.reserved.discard(r)
                n0=len(D.ops)
                chain(ctx,D,ctx.d.comps[r],pn,pt,d_,side)
                if o==(-1,0):
                    D.ops[n0:]=[(op[:6]+('left',)+op[7:]) if op[0]=='sym' else op for op in D.ops[n0:]]
                prev=pt; t+=w
            end=at(t,rows[i]); D.wire(prev,end)
            # the last attach point is a corner, not a junction, when nothing follows it
            ctx.term(D,ln['net'],end,o)
        if horiz:
            topmost=min(rows[i]-plans[i]['neg'] for i in range(len(rows))); botmost=max(rows[i]+plans[i]['pos'] for i in range(len(rows)))
            ext['up']=max(ext.get('up',0),sy0-topmost); ext['down']=max(ext.get('down',0),botmost-sy1)
    # junction dots only where three or more wire ends meet
    ends={}
    for op in D.ops:
        if op[0]=='wire':
            for pt in (op[1],op[2]): k=(round(pt[0],2),round(pt[1],2)); ends[k]=ends.get(k,0)+1
    D.ops=[op for op in D.ops if op[0]!='junction' or ends.get((round(op[1][0],2),round(op[1][1],2)),0)>=2]
    return D

def free_part(ctx,c):
    """a part that belongs to no hub pin: drawn alone with terminals at its pins"""
    D=Draw()
    ps=symlib.pins(c.sym)
    if len(ps)==2 and small(c):
        a,b=[p['number'] for p in ps]
        na=c.pins.get(a); nb=c.pins.get(b)
        if nb in ctx.power or na in ctx.gnd: a,b,na,nb=b,a,nb,na          # a: the end that goes up
        vert=ctx.is_pwr(na) or ctx.is_pwr(nb)
        dirn=(0,1) if vert else (1,0)
        rot,org,pb_pt,L,pb=place2(c,a,(0,0),dirn)
        D.sym(c,org[0],org[1],rot)
        ctx.term(D,na,(0,0),(-dirn[0],-dirn[1])) if na else None
        ctx.term(D,nb,pb_pt,dirn) if nb else None
    else:
        D.sym(c,0,0,0)
        seen=set()
        for num,(x,y,o,p) in pins_at(c,1,0).items():
            k=(round(x,2),round(y,2))
            if k in seen: continue
            seen.add(k)
            net=c.pins.get(num)
            if net is None: continue
            if ctx.is_pwr(net) and net!=NC:
                e=(x+o[0]*G,y+o[1]*G); D.wire((x,y),e); ctx.term(D,net,e,o)
            else: ctx.term(D,net,(x,y),o)
    return D

def build_block(ctx,title,comps,wrap):
    """one functional block as a single drawing with its title at (0,0), wrapping rows at `wrap` mm"""
    B=Draw(); B.text(title,(0,0)); y=7.62
    free={c.ref for c in comps if small(c)}
    hubs=[c for c in comps if not small(c)]
    hubs.sort(key=lambda c:-len(symlib.pins(c.sym)))
    draws=[]
    for c in hubs:
        for u in symlib.units(c.sym): draws.append(hub(ctx,c,u,free))
    rest=[]
    for r in sorted(free-ctx.claimed,key=lambda r:ctx.d.order.index(r)):
        rest.append(free_part(ctx,ctx.d.comps[r])); ctx.claimed.add(r)
    for group,gap,vgap in ((draws,10.16,7.62),(rest,7.62,5.08)):
        if not group: continue
        wmax=max(D.bbox()[2]-D.bbox()[0] for D in group)
        lim=max(wrap,wmax)
        cx=0; rowh=0; ytop=y
        for D in group:
            bb=D.bbox(); w=bb[2]-bb[0]; h=bb[3]-bb[1]
            if cx+w>lim and cx>0: cx=0; ytop+=rowh+vgap; rowh=0
            B.add(D.shifted(sn(cx-bb[0]),sn(ytop-bb[1]))); cx+=w+gap; rowh=max(rowh,h)
        y=ytop+rowh+vgap
    return B

def pack(sh,B_list):
    """shelf packing: blocks left to right in reading order, a new shelf when the width is used up;
    keeps clear of the title block in the lower right corner. Returns the drawings placed, or None"""
    x0=20.32; y0=20.32; W=sh.W-x0-12.7; H=sh.H-12.7
    tb=(sh.W-10-112,sh.H-10-36)            # title block's upper left corner
    out=[]; cx=x0; cy=y0; shelf=0
    for B in B_list:
        bb=B.bbox(); w=bb[2]-bb[0]; h=bb[3]-bb[1]
        if cx+w>W and cx>x0: cx=x0; cy+=shelf+10.16; shelf=0
        if cx+w>W: return None
        # slide right of / below the title block if it would overlap
        if cx+w>tb[0] and cy+h>tb[1]:
            if cx>x0: cx=x0; cy+=shelf+10.16; shelf=0
            if cy+h>tb[1] and cx+w>tb[0]: return None
        if cy+h>H: return None
        out.append(B.shifted(sn(cx-bb[0]),sn(cy-bb[1]))); cx+=w+15.24; shelf=max(shelf,h)
    return out

class Sheet(gensch.Sheet):
    npwr=0
    def emit(s,D):
        for op in D.ops:
            k=op[0]
            if k=='sym':
                comp,x,y,rot,unit,side,fpos=op[1:]; s.place_only(comp,sn(x),sn(y),rot,unit,side,fpos)
            elif k=='wire':
                a,b=op[1],op[2]
                s.items.append('\t(wire (pts (xy %.2f %.2f) (xy %.2f %.2f)) (stroke (width 0) (type default)) (uuid "%s"))'%(sn(a[0]),sn(a[1]),sn(b[0]),sn(b[1]),U(s.d.name,s.fname,'w',round(a[0],2),round(a[1],2),round(b[0],2),round(b[1],2))))
            elif k=='label':
                net,pt,ang=op[1:]; s.label(net,sn(pt[0]),sn(pt[1]),ang)
            elif k=='pwr':
                net,pt,rot=op[1:]; s.power(net,sn(pt[0]),sn(pt[1]),rot)
            elif k=='nc':
                pt=op[1]; s.items.append('\t(no_connect (at %.2f %.2f) (uuid "%s"))'%(sn(pt[0]),sn(pt[1]),U(s.d.name,s.fname,'nc',round(pt[0],2),round(pt[1],2))))
            elif k=='flag':
                s.flag_nolabel(op[1],sn(op[2][0]),sn(op[2][1]))
            elif k=='text':
                t,pt,size,bold=op[1:]; s.text(t,sn(pt[0]),sn(pt[1]),size,bold)
            elif k=='junction':
                pt=op[1]; s.items.append('\t(junction (at %.2f %.2f) (diameter 0) (color 0 0 0 0) (uuid "%s"))'%(sn(pt[0]),sn(pt[1]),U(s.d.name,s.fname,'j',round(pt[0],2),round(pt[1],2))))
    def place_only(s,comp,x,y,rot,unit,side='right',fpos=None):
        """the symbol with its fields, without labels at the pins"""
        keep=s.label
        s.label=lambda *a,**k: None
        items=len(s.items)
        s.place(comp,x,y,rot,unit)
        ps=symlib.pins(comp.sym)
        import re
        def fld(name,fx,fy,just,fa=0):
            j=(' (justify %s)'%just) if just else ''
            s.items[items]=re.sub(r'(\(property "%s" "(?:[^"\\]|\\.)*" )\(at [-\d.]+ [-\d.]+ \d+\)([^\n]*?)\(effects \(font \(size 1.27 1.27\)\)(?: \(justify [a-z ]+\))?\)'%name,
                lambda m:'%s(at %.2f %.2f %d)%s(effects (font (size 1.27 1.27))%s)'%(m.group(1),fx,fy,fa,m.group(2),j),s.items[items],count=1)
        if fpos:
            fld('Reference',x+fpos[0],y+fpos[1],fpos[2]); fld('Value',x+fpos[0],y+fpos[1]+2.54,fpos[2])
        elif len(ps) in (1,2) and small(comp):
            P=pins_at(comp,1,rot)
            if len(ps)==2: (ax,ay),(bx,by)=[v[:2] for v in P.values()]
            import re
            def fld(name,fx,fy,just,fa=0):
                j=(' (justify %s)'%just) if just else ''
                s.items[items]=re.sub(r'(\(property "%s" "(?:[^"\\]|\\.)*" )\(at [-\d.]+ [-\d.]+ \d+\)([^\n]*?)\(effects \(font \(size 1.27 1.27\)\)(?: \(justify [a-z ]+\))?\)'%name,
                    lambda m:'%s(at %.2f %.2f %d)%s(effects (font (size 1.27 1.27))%s)'%(m.group(1),fx,fy,fa,m.group(2),j),s.items[items],count=1)
            # field angles are turned with the symbol in KiCad: 90 on a turned part reads horizontally
            fa=90 if rot in (90,270) else 0
            if len(ps)==1:           # test point: text beside its body, clear of the wire it hangs from
                bb=symlib.bbox(comp.sym,unit); q_=[rot_pt(bb[0],bb[1],rot),rot_pt(bb[2],bb[3],rot)]
                bx0=x+min(a for a,b in q_); bx1=x+max(a for a,b in q_); cy=y+(q_[0][1]+q_[1][1])/2
                j='left' if side=='right' else 'right'
                if rot in (90,180): j={'left':'right','right':'left'}[j]
                fx=bx1+1.27 if side=='right' else bx0-1.27
                fld('Reference',fx,cy-0.64,j,fa); fld('Value',fx,cy+1.91,j,fa)
            elif abs(ax-bx)<1e-6:      # vertical: beside the part, on the given side
                dxs=1.9 if side=='right' else -1.9; j='left' if side=='right' else 'right'
                # KiCad turns the justification with the part: undo it for the turned orientations
                if rot in (90,180): j={'left':'right','right':'left'}[j]
                fld('Reference',x+dxs,y-0.64,j,fa); fld('Value',x+dxs,y+1.91,j,fa)
            else:
                fld('Reference',x,y-2.54,'',fa); fld('Value',x,y+2.79,'',fa)
        # the field "Function" (what the part is for: p2_design.py) is shown one line beyond the value, set like the value
        if 'Function' in comp.fields:
            t=s.items[items]
            def at(name): return re.search(r'\(property "%s" "(?:[^"\\]|\\.)*" \(at ([-\d.]+) ([-\d.]+) (\d+)\)[^\n]*?\(effects \(font \(size 1.27 1.27\)\)((?: \(justify [a-z ]+\))?)\)'%name,t)
            r_,v_=at('Reference'),at('Value')
            fx=2*float(v_.group(1))-float(r_.group(1)); fy=2*float(v_.group(2))-float(r_.group(2))
            t,k=re.subn(r'(\(property "Function" "(?:[^"\\]|\\.)*" )\(at [-\d.]+ [-\d.]+ \d+\) \(hide yes\)([^\n]*?)\(effects \(font \(size 1.27 1.27\)\)\)',
                lambda m:'%s(at %.2f %.2f %s)%s(effects (font (size 1.27 1.27))%s)'%(m.group(1),fx,fy,v_.group(3),m.group(2),v_.group(4)),t,count=1)
            assert k==1,comp.ref
            s.items[items]=t
        # drop the no-connect flags place() adds; the wired generator draws its own
        s.items[items:]=[i for i in s.items[items:] if not i.startswith('\t(no_connect')]
        s.label=keep
    def flag_nolabel(s,net,x,y):
        keep=s.label; s.label=lambda *a,**k: None
        s.flag(net,x,y); s.label=keep
    def power(s,net,x,y,rot):
        lid='power:GND' if net=='GND' else 'power:VCC'
        sym=symlib.get(lid); s.uselib(lid,sym)
        Sheet.npwr+=1; ref='#PWR%04d'%Sheet.npwr
        vx,vy=rot_pt(0,-5.0 if lid=='power:GND' else 5.0,rot)
        s.items.append('\t(symbol (lib_id %s) (at %.2f %.2f %d) (unit 1) (body_style 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (in_pos_files yes) (dnp no) (uuid "%s")\n%s\n%s\n%s\n%s\n%s\n\t\t(pin "1" (uuid "%s"))\n\t\t(instances (project %s (path %s (reference %s) (unit 1))))\n\t)'%(
            q(lid),x,y,rot,U(s.d.name,s.fname,'pwr',net,x,y),
            s.prop('Reference',ref,x,y,hide=True),s.prop('Value',net,x+vx,y+vy),s.prop('Footprint','',x,y,hide=True),s.prop('Datasheet','',x,y,hide=True),s.prop('Description','',x,y,hide=True),
            U(s.d.name,s.fname,'pwrpin',net,x,y),q(s.d.name),q(s.path),q(ref)))

def generate(d,sheets,outdir,paper='A2',power=(),gnd=('GND',)):
    os.makedirs(outdir,exist_ok=True)
    by={}
    for r in d.order: by.setdefault(d.comps[r].block,[]).append(d.comps[r])
    assigned={b for _,_,bl in sheets for b in bl}
    assert set(by)<=assigned, set(by)-assigned
    root_uuid=U(d.name,'root'); total=len(sheets)+1
    nets=d.nets(); etype={}
    for r in d.order:
        c=d.comps[r]
        for p in symlib.pins(c.sym):
            n=c.pins.get(p['number'])
            if n and n!=NC: etype.setdefault(n,set()).add(p['etype'])
    # nets that the rule check sees as consumed but not driven: power inputs on nets without a power output
    drawn=set(power)|set(gnd)
    flags=sorted(n for n in nets if 'power_out' not in etype.get(n,set()) and ('power_in' in etype.get(n,set()) or n in drawn))
    # each flag goes on the first sheet where its net has parts: the rule check wants the flag's own sheet to hold
    # pins of the net, not only power symbols
    sheet_of_block={b:k for k,(_,_,bl) in enumerate(sheets) for b in bl}
    flag_sheet={}
    for n in flags:
        flag_sheet[n]=min(sheet_of_block[d.comps[r].block] for r,_ in nets[n])
    made=[]
    for i,(title,fname,blocks) in enumerate(sheets):
        mine=[n for n in flags if flag_sheet[n]==i]
        done=False
        for pp in ('A3','A2','A1','A0'):
            gensch.PAPER.setdefault('A0',(1189,841))
            W,H=gensch.PAPER[pp]
            for frac in (0.30,0.42,0.55,0.75):
                Sheet.npwr=1000*(i+1)
                ctx=Ctx(d,power,gnd)
                sh=Sheet(d,title,fname,str(i+2),pp); sh.W,sh.H=W,H
                Bs=[build_block(ctx,blk,by[blk],(W-40)*frac) for blk in blocks if by.get(blk)]
                if mine:
                    F=Draw(); F.text('Power flags (tell the rule check these nets are driven)',(0,0),1.6)
                    for k,n in enumerate(mine):
                        x=(k%8)*20.32; y=10.16+(k//8)*17.78
                        F.ops.append(('flag',n,(x,y)))
                        fl=Draw(); fl.wire((x,y),(x,y+G)); ctx.term(fl,n,(x,y+G),(0,1)); F.add(fl)
                    Bs.append(F)
                placed=pack(sh,Bs)
                if placed is not None:
                    for P in placed: sh.emit(P)
                    done=True; break
            if done: break
        if not done:            raise SystemExit('sheet %s does not fit on A0'%title)
        print('   sheet',fname,pp,'blocks wrapped at %.0f %% of the width'%(frac*100))
        open(os.path.join(outdir,fname),'w',encoding='utf-8').write(sh.render(gensch.titleblock(d,title,i+2,total)))
        made.append(sh)
    R=['(kicad_sch\n\t(version 20260306)\n\t(generator "eeschema")\n\t(generator_version "10.0")\n\t(uuid "%s")\n\t(paper "A4")'%root_uuid,gensch.titleblock(d,'',1,total),'\t(lib_symbols)']
    R.append('\t(text %s (exclude_from_sim no) (at 25.4 30.48 0) (effects (font (size 2.5 2.5) (bold yes)) (justify left bottom)) (uuid "%s"))'%(q(d.title),U(d.name,'roottitle')))
    for k,t in enumerate(d.comments+['Generated from tools/p2_design.py by tools/gensch2.py: parts are joined by wires within each block; supplies are power symbols; nets that leave a block meet by global labels.']):
        R.append('\t(text %s (exclude_from_sim no) (at 25.4 %.2f 0) (effects (font (size 1.5 1.5)) (justify left bottom)) (uuid "%s"))'%(q(t),38.1+k*5.08,U(d.name,'rootc',k)))
    for i,sh in enumerate(made):
        x=25.4+(i%3)*81.28; y=71.12+(i//3)*40.64+len(d.comments)*5.08
        R.append('\t(sheet (at %.2f %.2f) (size 66.04 25.4) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (fields_autoplaced yes) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0)) (uuid "%s")\n\t\t(property "Sheetname" %s (at %.2f %.2f 0) (show_name no) (do_not_autoplace no) (effects (font (size 1.27 1.27)) (justify left bottom)))\n\t\t(property "Sheetfile" %s (at %.2f %.2f 0) (show_name no) (do_not_autoplace no) (effects (font (size 1.27 1.27)) (justify left top)))\n\t\t(instances (project %s (path "/%s" (page "%s"))))\n\t)'%(x,y,sh.sym_uuid,q(sh.name),x,y-0.7,q(sh.fname),x,y+26.2,q(d.name),root_uuid,sh.page))
    R.append('\t(sheet_instances (path "/" (page "1")))\n\t(embedded_fonts no)\n)\n')
    open(os.path.join(outdir,d.name+'.kicad_sch'),'w',encoding='utf-8').write('\n'.join(R))
    return made
