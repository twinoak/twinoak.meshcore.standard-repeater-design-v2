"""repair.py <routes.json> <net> [x0 y0 x1 y1]: route one open connection of a net into an existing result with a
plain A* on a 0.05 mm grid (front, back, through vias), keeping 0.2 mm clearance to every other copper item in the
stored routes and pads. Used for the last connection the router left open; the result goes through finish.py and DRC."""
import sys,json,heapq,math,collections
import numpy as np
RES=0.05; CLR=0.2; W=0.2; VD=0.6; VDR=0.3
B='/opt/kc/root/work/p2/p2-repeater/p2-repeater'
rp=sys.argv[1]; net=sys.argv[2]; win=[float(v) for v in sys.argv[3:7]] if len(sys.argv)>6 else None
d=json.load(open(B+'.pads.json')); r=json.load(open(rp))
def route(r,net):
    global gx,gy,nx,ny
    X0,Y0,X1,Y1=win; nx=int((X1-X0)/RES)+1; ny=int((Y1-Y0)/RES)+1
    blk=[np.zeros((ny,nx),bool),np.zeros((ny,nx),bool)]   # track centre not allowed
    vbl=np.zeros((ny,nx),bool)                             # via centre not allowed
    own=[np.zeros((ny,nx),bool),np.zeros((ny,nx),bool)]
    gx=X0+np.arange(nx)*RES; gy=Y0+np.arange(ny)*RES
    def rect(arr,x0,y0,x1,y1,m):
        i0=max(0,int((x0-m-X0)/RES)); i1=min(nx,int(math.ceil((x1+m-X0)/RES))+1); j0=max(0,int((y0-m-Y0)/RES)); j1=min(ny,int(math.ceil((y1+m-Y0)/RES))+1)
        if i1>i0 and j1>j0: arr[j0:j1,i0:i1]=True
    def seg(arr,xa,ya,xb,yb,m):
        i0=max(0,int((min(xa,xb)-m-X0)/RES)); i1=min(nx,int(math.ceil((max(xa,xb)+m-X0)/RES))+1)
        j0=max(0,int((min(ya,yb)-m-Y0)/RES)); j1=min(ny,int(math.ceil((max(ya,yb)+m-Y0)/RES))+1)
        if i1<=i0 or j1<=j0: return
        X,Y=np.meshgrid(gx[i0:i1],gy[j0:j1]); dx,dy=xb-xa,yb-ya; L=dx*dx+dy*dy
        t=np.clip(((X-xa)*dx+(Y-ya)*dy)/L,0,1) if L>0 else 0
        arr[j0:j1,i0:i1]|=((X-xa-t*dx)**2+(Y-ya-t*dy)**2)<=m*m
    LI={'F':0,'B':1}
    for p in d['pads']:
        ls=[LI[l] for l in p['layers'] if l in LI]
        x0,y0,x1,y1=p['bbox']
        if p['net']==net:
            for l in ls: rect(own[l],x0+0.1,y0+0.1,x1-0.1,y1-0.1,0)
            if p['drill'][0]==0: rect(vbl,x0,y0,x1,y1,VD/2)     # no via in a pad
            continue
        for l in ls: rect(blk[l],x0,y0,x1,y1,CLR+W/2)
        rect(vbl,x0,y0,x1,y1,CLR+VD/2)
        if p['drill'][0]>0: rect(vbl,x0,y0,x1,y1,CLR+VD/2+0.1)
    for k in d['keepouts']:
        x0,y0,x1,y1=k['rect']
        for l in k['layers']:
            if k.get('tracks',True): rect(blk[l],x0,y0,x1,y1,W/2)
        if k.get('vias',True): rect(vbl,x0,y0,x1,y1,VD/2)
    for t in r['tracks']:
        if t['net']==net: continue
        l=LI[t['layer']]; seg(blk[l],t['x1'],t['y1'],t['x2'],t['y2'],t['w']/2+CLR+W/2); seg(vbl,t['x1'],t['y1'],t['x2'],t['y2'],t['w']/2+CLR+VD/2)
    for v in r['vias']:
        if v['net']==net: continue
        for l in (0,1): seg(blk[l],v['x'],v['y'],v['x'],v['y'],v['d']/2+CLR+W/2)
        seg(vbl,v['x'],v['y'],v['x'],v['y'],v['d']/2+CLR+VD/2+0.05)
    # board edge 0.5 mm
    for l in (0,1):
        blk[l]|=((gx[None,:]<0.5+W/2)|(gx[None,:]>120-0.5-W/2)|(gy[:,None]<0.5+W/2)|(gy[:,None]>100-0.5-W/2))
    pads=[p for p in d['pads'] if p['net']==net]
    import os
    FROM=os.environ.get('REPAIR_FROM'); TO=os.environ.get('REPAIR_TO','pad')   # pad | copper | via
    if FROM:
        src=[p for p in pads if '%s.%s'%(p['ref'],p['num'])==FROM][0]; dst=src
    else:
        src=pads[0]; dst=pads[1]
    def cell(x,y): return int(round((y-Y0)/RES)),int(round((x-X0)/RES))
    sl=[LI[l] for l in src['layers'] if l in LI]; dl=[LI[l] for l in dst['layers'] if l in LI]
    for l in (0,1): blk[l]&=~own[l]
    start=[(l,)+cell(src['x'],src['y']) for l in sl]; goal=set((l,)+cell(dst['x'],dst['y']) for l in dl)
    for l in (0,1):
        for c in [s for s in start if s[0]==l]: blk[l][c[1],c[2]]=False
    gj,gi=cell(dst['x'],dst['y'])
    def h(j,i): dj,di=abs(j-gj),abs(i-gi); return (max(dj,di)+0.414*min(dj,di))
    if TO=='copper':                     # to any copper of the net already there (tracks, vias, its other pads)
        h=lambda j,i:0; goal=set()
        for t in r['tracks']:
            if t['net']!=net: continue
            n_=max(1,int(math.hypot(t['x2']-t['x1'],t['y2']-t['y1'])/RES))
            for k in range(n_+1):
                c=cell(t['x1']+(t['x2']-t['x1'])*k/n_,t['y1']+(t['y2']-t['y1'])*k/n_)
                if 0<=c[0]<ny and 0<=c[1]<nx: goal.add((LI[t['layer']],)+c)
        for v in r['vias']:
            if v['net']==net:
                c=cell(v['x'],v['y'])
                if 0<=c[0]<ny and 0<=c[1]<nx: goal|={(0,)+c,(1,)+c}
        for q in pads:
            if q is src: continue
            for l in [LI[x] for x in q['layers'] if x in LI]:
                c=cell(q['x'],q['y'])
                if 0<=c[0]<ny and 0<=c[1]<nx: goal.add((l,)+c)
    if TO=='via':                        # to the nearest place for a via (plane nets)
        h=lambda j,i:0
        class _G:
            def __contains__(self,u): return (not vbl[u[1],u[2]]) and (not blk[0][u[1],u[2]]) and (not blk[1][u[1],u[2]]) and abs(u[1]-gj)+abs(u[2]-gi)>12
        goal=_G()
    VC=40
    dist={s:0 for s in start}; prev={}; pq=[(h(s[1],s[2]),0,s) for s in start]
    mv=[(0,1,1),(0,-1,1),(1,0,1),(-1,0,1),(1,1,1.414),(1,-1,1.414),(-1,1,1.414),(-1,-1,1.414)]
    found=None
    while pq:
        f,g,u=heapq.heappop(pq)
        if g>dist.get(u,1e18): continue
        if u in goal: found=u; break
        l,j,i=u
        for dj,di,c in mv:
            v=(l,j+dj,i+di)
            if 0<=v[1]<ny and 0<=v[2]<nx and not blk[l][v[1],v[2]]:
                ng=g+c+(0.3 if l==1 else 0)
                if ng<dist.get(v,1e18): dist[v]=ng; prev[v]=u; heapq.heappush(pq,(ng+h(v[1],v[2]),ng,v))
        if not vbl[j,i]:
            v=(1-l,j,i)
            if not blk[1-l][j,i]:
                ng=g+VC
                if ng<dist.get(v,1e18): dist[v]=ng; prev[v]=u; heapq.heappush(pq,(ng+h(j,i),ng,v))
    if not found: return None
    path=[found]
    while path[-1] in prev: path.append(prev[path[-1]])
    path.reverse()
    P=lambda c:(round(X0+c[2]*RES,3),round(Y0+c[1]*RES,3))
    tracks=[]; vias=[]; i=0
    segs=[]; cur=[path[0]]
    for a,b in zip(path,path[1:]):
        if a[0]!=b[0]:
            segs.append(cur); vias.append(P(a)); cur=[b]
        else: cur.append(b)
    segs.append(cur)
    for s in segs:
        if len(s)<2: continue
        pts=[s[0]]
        for k in range(1,len(s)-1):
            d1=(s[k][1]-pts[-1][1],s[k][2]-pts[-1][2]); d2=(s[k+1][1]-s[k][1],s[k+1][2]-s[k][2])
            if d1[0]*d2[1]-d1[1]*d2[0]!=0 or (d1[0]*d2[0]+d1[1]*d2[1])<0: pts.append(s[k])
        pts.append(s[-1])
        for a,b in zip(pts,pts[1:]):
            (xa,ya),(xb,yb)=P(a),P(b); tracks.append(dict(net=net,layer='FB'[a[0]],x1=xa,y1=ya,x2=xb,y2=yb,w=W))
    if TO=='via': vias.append(P(path[-1]))
    r['tracks']+=tracks; r['vias']+=[dict(net=net,x=x,y=y,d=VD,drill=VDR) for x,y in vias]
    r['failed']=[f for f in r['failed'] if f[0]!=net]
    return tracks,vias
def nets_near(r,x,y,rad):
    out=set()
    for t in r['tracks']:
        xa,ya,xb,yb=t['x1'],t['y1'],t['x2'],t['y2']; dx,dy=xb-xa,yb-ya; L=dx*dx+dy*dy
        u=max(0,min(1,((x-xa)*dx+(y-ya)*dy)/L)) if L else 0
        if math.hypot(x-xa-u*dx,y-ya-u*dy)<rad: out.add(t['net'])
    return out
res=route(r,net)
if res is None:
    import itertools
    src=[p for p in d['pads'] if p['net']==net]
    npads=collections.Counter(p['net'] for p in d['pads'])
    cand=set()
    for p in src: cand|=nets_near(r,p['x'],p['y'],2.5)
    cand=sorted(n for n in cand if n!=net and npads[n]==2)
    print('nets around the pin:',cand)
    done=False
    for k in range(1,len(cand)+1):
        for grp in itertools.combinations(cand,k):
            for order in itertools.permutations(grp):
                r2=json.loads(json.dumps(r)); r2['tracks']=[t for t in r2['tracks'] if t['net'] not in grp]; r2['vias']=[v for v in r2['vias'] if v['net'] not in grp]
                if route(r2,net) is None: break          # the target first; if it fails with this group gone, no order helps
                if all(route(r2,m) is not None for m in order):
                    r=r2; res=True; done=True; print('rerouted',order); break
            if done: break
        if done: break
if res is None: print('no path'); sys.exit(1)
r['failed']=[f for f in r['failed'] if f[0]!=net]
json.dump(r,open(rp,'w'))
print('routed',net)
