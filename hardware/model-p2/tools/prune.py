"""prune.py <routes.json>: remove track pieces with a free end (stubs the router left), repeatedly"""
import sys,json,math
B='/opt/kc/root/work/p2/p2-repeater/p2-repeater'
# optional further arguments: only these nets, strictly (an end must meet another end, a via or a pad; dead vias go too)
rp=sys.argv[1]; r=json.load(open(rp)); ONLY=set(sys.argv[2:]); d=json.load(open(B+'.pads.json'))
pads={}
for p in d['pads']: pads.setdefault(p['net'],[]).append(p)
import os   # PRUNE_ANCHOR="net,x,y,layer;..." : extra points that count as pads (a pad that has just moved)
for a in filter(None,os.environ.get('PRUNE_ANCHOR','').split(';')):
    n_,x_,y_,l_=a.split(','); x_,y_=float(x_),float(y_); pads.setdefault(n_,[]).append(dict(bbox=[x_-0.05,y_-0.05,x_+0.05,y_+0.05],layers=[l_]))
def on_seg(x,y,t,tol):
    dx,dy=t['x2']-t['x1'],t['y2']-t['y1']; L=dx*dx+dy*dy
    u=max(0,min(1,((x-t['x1'])*dx+(y-t['y1'])*dy)/L)) if L else 0
    return math.hypot(x-t['x1']-u*dx,y-t['y1']-u*dy)<=tol
removed=0
while True:
    bynet={}
    for i,t in enumerate(r['tracks']): bynet.setdefault((t['net'],t['layer']),[]).append(i)
    vias={}
    for v in r['vias']: vias.setdefault(v['net'],[]).append(v)
    bad=set()
    for i,t in enumerate(r['tracks']):
        if ONLY and t['net'] not in ONLY: continue
        for x,y in ((t['x1'],t['y1']),(t['x2'],t['y2'])):
            ok=any(math.hypot(x-v['x'],y-v['y'])<=(0.02 if ONLY else v['d']/2) for v in vias.get(t['net'],[]))
            ok=ok or any(p['bbox'][0]-0.01<=x<=p['bbox'][2]+0.01 and p['bbox'][1]-0.01<=y<=p['bbox'][3]+0.01 and t['layer'] in p['layers'] for p in pads.get(t['net'],[]))
            ok=ok or any(j!=i and on_seg(x,y,r['tracks'][j],0.01 if ONLY else r['tracks'][j]['w']/2) for j in bynet[(t['net'],t['layer'])])
            if not ok: bad.add(i)
    # a via of a routed (non-plane) net that only one track reaches, on no pad, joins nothing
    PLANES={'GND','VSYS'}; badv=set()
    for k,v in enumerate(r['vias']):
        if v['net'] in PLANES or (ONLY and v['net'] not in ONLY) or not ONLY: continue
        n=sum(1 for t in r['tracks'] if t['net']==v['net'] and min(math.hypot(v['x']-t['x1'],v['y']-t['y1']),math.hypot(v['x']-t['x2'],v['y']-t['y2']))<0.02)
        onpad=any(p['bbox'][0]<=v['x']<=p['bbox'][2] and p['bbox'][1]<=v['y']<=p['bbox'][3] for p in pads.get(v['net'],[]))
        if n<=1 and not onpad: badv.add(k)
    if not bad and not badv: break
    removed+=len(bad)+len(badv); r['tracks']=[t for i,t in enumerate(r['tracks']) if i not in bad]; r['vias']=[v for k,v in enumerate(r['vias']) if k not in badv]
# a track that ends on the middle of another of its net: split the other there, so both end at one point
split=0
changed=True
while changed:
    changed=False
    for i,t in enumerate(r['tracks']):
        for x,y in ((t['x1'],t['y1']),(t['x2'],t['y2'])):
            for j,u in enumerate(r['tracks']):
                if j==i or u['net']!=t['net'] or u['layer']!=t['layer']: continue
                if min(math.hypot(x-u['x1'],y-u['y1']),math.hypot(x-u['x2'],y-u['y2']))<0.01: continue
                if on_seg(x,y,u,0.01):
                    a=dict(u); b=dict(u); a['x2'],a['y2']=x,y; b['x1'],b['y1']=x,y
                    r['tracks'][j]=a; r['tracks'].append(b); split+=1; changed=True; break
            if changed: break
        if changed: break
json.dump(r,open(rp,'w')); print('pruned',removed,'split',split)
