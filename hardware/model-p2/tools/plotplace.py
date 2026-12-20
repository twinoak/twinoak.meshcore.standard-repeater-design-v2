"""plotplace.py [out.png] : the placement as a picture - board outline, holes, courtyards with their designators, and the
airwires (a minimum spanning tree per net over its pads). Nets that are planes or pours (GND, VSYS, B1-, B2-) are left
out. Airwires longer than 15 mm are drawn orange, the rest blue. Prints the longest nets and, for two-pin parts, the
pads that are far from what they connect to. Reads p2-repeater.pads.json (written by run_mkboard.py)."""
import sys,json,math,os
from PIL import Image,ImageDraw,ImageFont
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLANE={'GND','VSYS','B1-','B2-'}
def mst(pts):
    n=len(pts); inT=[False]*n; d=[1e18]*n; par=[-1]*n; d[0]=0; E=[]
    for _ in range(n):
        u=min((i for i in range(n) if not inT[i]),key=lambda i:d[i]); inT[u]=True
        if par[u]>=0: E.append((par[u],u))
        for v in range(n):
            if not inT[v]:
                w=math.hypot(pts[u][0]-pts[v][0],pts[u][1]-pts[v][1])
                if w<d[v]: d[v]=w; par[v]=u
    return E
def run(out=None,S=8,quiet=False):
    d=json.load(open('%s/p2/p2-repeater/p2-repeater.pads.json'%W)); BW,BH=d['size']; o=30
    im=Image.new('RGB',(int(BW*S)+2*o,int(BH*S)+2*o),'white'); g=ImageDraw.Draw(im)
    try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10)
    except Exception: f=ImageFont.load_default()
    X=lambda v:o+v*S
    ol=d.get('outline') or [[0,0],[BW,0],[BW,BH],[0,BH]]
    g.polygon([(X(x),X(y)) for x,y in ol],outline=(0,0,0),fill=(250,250,244))
    for i in range(len(ol)): g.line([X(ol[i][0]),X(ol[i][1]),X(ol[(i+1)%len(ol)][0]),X(ol[(i+1)%len(ol)][1])],fill=(0,0,0),width=3)
    for fp in d['fps']:
        b=fp['bbox']; mech=fp['ref'].startswith(('H','FL','BT'))
        g.rectangle([X(b[0]),X(b[1]),X(b[2]),X(b[3])],outline=(120,120,120) if not mech else (150,110,40),width=1 if not mech else 2)
        if (b[2]-b[0])*(b[3]-b[1])>2.5: g.text((X(b[0])+2,X(b[1])+1),fp['ref'],fill=(90,90,90),font=f)
    nets={}
    for p in d['pads']:
        hole=p['drill'][0]>0
        r=max(0.25,(p['bbox'][2]-p['bbox'][0])/2 if hole else 0.25)
        if hole: g.ellipse([X(p['x']-r),X(p['y']-r),X(p['x']+r),X(p['y']+r)],outline=(0,0,0),fill=(230,230,150))
        else: g.rectangle([X(p['bbox'][0]),X(p['bbox'][1]),X(p['bbox'][2]),X(p['bbox'][3])],fill=(200,200,200))
        if p['net'] and not p['net'].startswith('unconnected-') and p['net'] not in PLANE: nets.setdefault(p['net'],[]).append((p['x'],p['y'],p['ref'],p['num']))
    tot={}
    for n,pts in nets.items():
        L=0
        for a,b in mst(pts):
            pa,pb=pts[a],pts[b]; w=math.hypot(pa[0]-pb[0],pa[1]-pb[1]); L+=w
            g.line([X(pa[0]),X(pa[1]),X(pb[0]),X(pb[1])],fill=(230,120,0) if w>15 else (0,0,170),width=2 if w>15 else 1)
        tot[n]=L
    npad={}
    for p in d['pads']: npad[p['ref']]=npad.get(p['ref'],0)+1
    far=[]
    for n,pts in nets.items():
        for (x,y,ref,num) in pts:
            if npad[ref]>2: continue
            ds=[math.hypot(x-q[0],y-q[1]) for q in pts if q[2]!=ref]
            if ds and min(ds)>12: far.append((min(ds),'%s.%s %s'%(ref,num,n)))
    if out: im.save(out)
    if not quiet:
        print('airwires %.0f mm in %d nets'%(sum(tot.values()),len(tot)))
        print('longest nets:',', '.join('%s %.0f'%(n,l) for n,l in sorted(tot.items(),key=lambda kv:-kv[1])[:20]))
        print('two-pin parts with a pad more than 12 mm from its net:',', '.join('%s %.0f'%(s,dd) for dd,s in sorted(far,reverse=True)) or 'none')
    return tot,far
if __name__=='__main__': run(sys.argv[1] if len(sys.argv)>1 else '%s/p2/docs/p2-repeater-placement.png'%W)
