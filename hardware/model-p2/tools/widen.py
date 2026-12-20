"""widen.py <routes.json> [net ...]: after routing, strengthen the supply paths. Two passes, nothing is moved:

1. Width. The router draws a connection at one width, and when the wide one does not fit at a pin it draws the whole
   connection narrow. This goes along the copper path between the heavy pads of a net (routespec 'heavy') and gives
   every track on it the widest width of the net's list that keeps the clearance to all other copper, pads, vias,
   keep-out areas and the board edge. Nothing becomes narrower.
2. Vias. Where such a path changes layer through one via between two wide tracks (0.8 mm or more), a second via is
   set 0.8 mm beside it, under the wide track of one layer, with a short piece of track on the other layer to reach
   it: one 0.3 mm hole is thin for the charger's and the battery's current.

finish.py and KiCad's DRC come after it, as always."""
import sys,os,json,math,collections,heapq
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import routespec
CLR=0.2; EDGE=0.5; EPS=0.011; TWIN=0.8; TWIN_MIN_W=0.8
LN={'F':0,'B':1}
def pseg(px,py,t):
    dx,dy=t['x2']-t['x1'],t['y2']-t['y1']; L=dx*dx+dy*dy
    u=max(0,min(1,((px-t['x1'])*dx+(py-t['y1'])*dy)/L)) if L else 0
    return math.hypot(px-t['x1']-u*dx,py-t['y1']-u*dy)
def cross(a,b):
    def o(ax,ay,bx,by,cx,cy): return (bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
    d1=o(b['x1'],b['y1'],b['x2'],b['y2'],a['x1'],a['y1']); d2=o(b['x1'],b['y1'],b['x2'],b['y2'],a['x2'],a['y2'])
    d3=o(a['x1'],a['y1'],a['x2'],a['y2'],b['x1'],b['y1']); d4=o(a['x1'],a['y1'],a['x2'],a['y2'],b['x2'],b['y2'])
    return d1*d2<0 and d3*d4<0
def sseg(a,b):
    if cross(a,b): return 0.0
    return min(pseg(a['x1'],a['y1'],b),pseg(a['x2'],a['y2'],b),pseg(b['x1'],b['y1'],a),pseg(b['x2'],b['y2'],a))
def srect(t,R):
    x0,y0,x1,y1=R
    if x0<=t['x1']<=x1 and y0<=t['y1']<=y1 or x0<=t['x2']<=x1 and y0<=t['y2']<=y1: return 0.0
    return min(sseg(t,dict(x1=a,y1=b,x2=c,y2=e)) for a,b,c,e in ((x0,y0,x1,y0),(x1,y0,x1,y1),(x1,y1,x0,y1),(x0,y1,x0,y0)))
def run(rp,only=()):
    sp=routespec.SPECS['rep'](); B='/opt/kc/root/work/p2/%s/%s'%(sp['dir'],sp['name'])
    r=json.load(open(rp)); d=json.load(open(B+'.pads.json')); W,H=d['size']
    T=r['tracks']; V=r['vias']
    ol=d.get('outline') or [(0,0),(W,0),(W,H),(0,H)]      # the board edge with its cut corners
    edges=[dict(x1=ol[i][0],y1=ol[i][1],x2=ol[i-1][0],y2=ol[i-1][1]) for i in range(len(ol))]
    kos=list(sp.get('keepouts',[]))+list(d.get('keepouts',[]))
    def room(t,skip=()):
        """half the widest width the track t may have on its layer"""
        m=9.0; bb=(min(t['x1'],t['x2'])-3,min(t['y1'],t['y2'])-3,max(t['x1'],t['x2'])+3,max(t['y1'],t['y2'])+3)
        for u in T:
            if u['net']==t['net'] or u['layer']!=t['layer']: continue
            if max(u['x1'],u['x2'])<bb[0] or min(u['x1'],u['x2'])>bb[2] or max(u['y1'],u['y2'])<bb[1] or min(u['y1'],u['y2'])>bb[3]: continue
            m=min(m,sseg(t,u)-u['w']/2-CLR)
        for v in V:
            if v['net']==t['net'] or not (bb[0]<=v['x']<=bb[2] and bb[1]<=v['y']<=bb[3]): continue
            m=min(m,pseg(v['x'],v['y'],t)-v['d']/2-CLR)
        for p in d['pads']:
            if p['net']==t['net'] and not p['npth']: continue
            x0,y0,x1,y1=p['bbox']
            if x1<bb[0] or x0>bb[2] or y1<bb[1] or y0>bb[3]: continue
            if t['layer'] in p['layers'] or p['drill'][0]>0: m=min(m,srect(t,p['bbox'])-CLR-(0.05 if p['drill'][0]>0 else 0))
        for k in kos:
            if LN[t['layer']] in k.get('layers',(0,1)) and k.get('tracks',True): m=min(m,srect(t,k['rect'])-0.05)
        for e in edges: m=min(m,sseg(t,e)-EDGE)
        return m
    def via_ok(net,x,y,dia):
        """a via of this net may stand here: clear of other nets on both outer layers, of every hole, pad, keep-out and edge"""
        pt=dict(x1=x,y1=y,x2=x,y2=y)
        for u in T:
            if u['net']!=net and pseg(x,y,u)-u['w']/2-dia/2<CLR+EPS: return False
        for v in V:
            dd=math.hypot(v['x']-x,v['y']-y)
            if dd<(dia/2+v['d']/2+(CLR if v['net']!=net else 0.1))+EPS: return False
        for p in d['pads']:
            dd=srect(pt,p['bbox'])
            if p['net']==net and not p['npth']:
                if dd<dia/2+0.1: return False                      # not in or on a pad of its own net either
            elif dd<dia/2+CLR+(0.1 if p['drill'][0]>0 else 0)+EPS: return False
        for k in kos:
            if k.get('vias',True) and srect(pt,k['rect'])<dia/2+0.05: return False
        return all(pseg(x,y,e)>=EDGE+dia/2 for e in edges)
    def graph(net,refs,report=False):
        pads=[p for p in d['pads'] if p['net']==net]; hp=[i for i,p in enumerate(pads) if p['ref'] in refs]
        key=lambda x,y,l:(round(x/0.05),round(y/0.05),l)
        G=collections.defaultdict(list)
        def edge(a,b,w,i): G[a].append((b,w,i)); G[b].append((a,w,i))
        ends=[]
        for i,t in enumerate(T):
            if t['net']!=net: continue
            a=key(t['x1'],t['y1'],t['layer']); b=key(t['x2'],t['y2'],t['layer']); edge(a,b,t['w'],('t',i)); ends+=[(t['x1'],t['y1'],t['layer'],a),(t['x2'],t['y2'],t['layer'],b)]
        for j,v in enumerate(V):
            if v['net']!=net: continue
            edge(key(v['x'],v['y'],'F'),key(v['x'],v['y'],'B'),9,('v',j))
            for i,t in enumerate(T):          # a via that stands in the middle of a track, not at its end
                if t['net']==net and pseg(v['x'],v['y'],t)<0.03 and min(math.hypot(t['x1']-v['x'],t['y1']-v['y']),math.hypot(t['x2']-v['x'],t['y2']-v['y']))>0.03:
                    for e in (key(t['x1'],t['y1'],t['layer']),key(t['x2'],t['y2'],t['layer'])): edge(key(v['x'],v['y'],t['layer']),e,t['w'],('t',i))
        for i,p in enumerate(pads):
            for x,y,l,k in ends:
                if l in p['layers'] and p['bbox'][0]-0.03<=x<=p['bbox'][2]+0.03 and p['bbox'][1]-0.03<=y<=p['bbox'][3]+0.03: edge(('pad',i),k,9,None)
        if report: return G,pads,hp
        if len(hp)<2: return set(),set()
        src=('pad',hp[0]); best={src:(9,None)}; pq=[(-9,0,src)]; c=0       # widest path from one heavy pad to the others
        while pq:
            nb,_,u=heapq.heappop(pq); nb=-nb
            if best[u][0]>nb: continue
            for v,w,i in G[u]:
                b=min(nb,w)
                if v not in best or best[v][0]<b: best[v]=(b,(u,i)); c+=1; heapq.heappush(pq,(-b,c,v))
        ont=set(); onv=set()
        for h in hp[1:]:
            u=('pad',h)
            while u in best and best[u][1]:
                pu,i=best[u][1]
                if i and i[0]=='t': ont.add(i[1])
                if i and i[0]=='v': onv.add(i[1])
                u=pu
        return ont,onv
    nets=[(n,refs) for n,refs in sp.get('heavy',{}).items() if not only or n in only]
    # ---- 1. width
    changed=collections.defaultdict(list)
    for net,refs in nets:
        ws=sp['widths'].get(net); ws=ws['heavy'] if isinstance(ws,dict) else ws
        if not ws: continue
        ont,_=graph(net,refs)
        for i in sorted(ont):
            t=T[i]
            if t['w']>=ws[0]-1e-9: continue
            m=room(t); new=t['w']
            for w in ws:
                if w>t['w'] and w/2<=m-EPS+1e-9: new=w; break
            if new>t['w']: changed[net].append((t['w'],new,math.hypot(t['x2']-t['x1'],t['y2']-t['y1']))); t['w']=new
    for net,ch in changed.items():
        c=collections.defaultdict(float)
        for a,b,l in ch: c[(a,b)]+=l
        print('   %-9s %d pieces wider, %.0f mm: %s'%(net,len(ch),sum(x[2] for x in ch),' '.join('%.2f->%.2f:%.0f'%(a,b,l) for (a,b),l in sorted(c.items()))))
    # ---- 2. a second via where a wide path changes layer
    twins=collections.Counter(); single=[]
    for net,refs in nets:
        ont,onv=graph(net,refs)
        for j in sorted(onv):
            v=V[j]
            at=[i for i in ont if pseg(v['x'],v['y'],T[i])<0.03]
            f=[i for i in at if T[i]['layer']=='F']; b=[i for i in at if T[i]['layer']=='B']
            if not f or not b or min(T[i]['w'] for i in f+b)<TWIN_MIN_W-1e-9: continue
            if any(u is not v and u['net']==net and math.hypot(u['x']-v['x'],u['y']-v['y'])<1.3 for u in V): continue      # already has a neighbour
            done=False
            def along(i,dist,end=0):
                """the point this far along the path's tracks on one layer, starting at the via with track i (towards
                its first or its second end, when the via stands in the middle of it)"""
                x,y=v['x'],v['y']; seen={i}; first=True
                while True:
                    t=T[i]; far=(t['x2'],t['y2']) if math.hypot(t['x1']-x,t['y1']-y)<0.03 else (t['x1'],t['y1'])
                    if first and end and math.hypot(t['x2']-x,t['y2']-y)>0.03: far=(t['x2'],t['y2'])
                    first=False
                    L=math.hypot(far[0]-x,far[1]-y)
                    if L>=dist: return (x+(far[0]-x)/L*dist,y+(far[1]-y)/L*dist,t['w'])
                    dist-=L; x,y=far
                    nx=[k for k in ont if k not in seen and T[k]['layer']==t['layer'] and T[k]['w']>=TWIN_MIN_W-1e-9 and min(math.hypot(T[k]['x1']-x,T[k]['y1']-y),math.hypot(T[k]['x2']-x,T[k]['y2']-y))<0.03]
                    if not nx: return None
                    i=nx[0]; seen.add(i)
            for dist in (TWIN,TWIN+0.2,TWIN+0.4,TWIN+0.7,TWIN+1.0):
                for carry,other,end in [(c,o,e) for c,o in ((f[0],b[0]),(b[0],f[0])) for e in (0,1)]:   # the new via under the path on the layer of 'carry'; a piece of track on the other layer
                    pt=along(carry,dist,end)
                    if not pt or math.hypot(pt[0]-v['x'],pt[1]-v['y'])<TWIN-0.05: continue
                    x,y=round(pt[0],3),round(pt[1],3)
                    stub=dict(net=net,layer=T[other]['layer'],x1=v['x'],y1=v['y'],x2=x,y2=y,w=min(T[other]['w'],pt[2]))
                    if not via_ok(net,x,y,v['d']): continue
                    while stub['w']>=TWIN_MIN_W-1e-9 and room(stub)<stub['w']/2+EPS: stub['w']=round(stub['w']-0.1,2)
                    if stub['w']<TWIN_MIN_W-1e-9: continue
                    add=[stub]
                    if pseg(x,y,T[carry])>0.05:          # the path bends before it gets there: the straight piece on its own layer as well
                        cs=dict(stub); cs['layer']=T[carry]['layer']; cs['w']=TWIN_MIN_W
                        if room(cs)<cs['w']/2+EPS: continue
                        add.append(cs)
                    nv=dict(v); nv['x'],nv['y']=x,y; V.append(nv); T.extend(add); twins[net]+=1; done=True; break
                if done: break
            if not done: single.append((net,round(v['x'],2),round(v['y'],2)))
    if twins: print('   second via at %d layer changes: %s'%(sum(twins.values()),' '.join('%s:%d'%kv for kv in sorted(twins.items()))))
    if single: print('   single via left (no room for a second):',' '.join('%s@%.1f,%.1f'%s for s in single))
    json.dump(r,open(rp,'w')); print('widened',sum(len(c) for c in changed.values()),'track pieces, added',sum(twins.values()),'vias')
    # ---- report: from the first heavy pad of each net to each of the others along the widest path, the length at each width
    print('   supply paths (width:length in mm):')
    for net,refs in nets:
        G,pads,hp=graph(net,refs,report=True)
        if len(hp)<2: continue
        src=('pad',hp[0]); best={src:(9,None)}; pq=[(-9,0,src)]; c=0
        while pq:
            nb,_,u=heapq.heappop(pq); nb=-nb
            if best[u][0]>nb: continue
            for v,w,i in G[u]:
                b=min(nb,w)
                if v not in best or best[v][0]<b: best[v]=(b,(u,w,i)); c+=1; heapq.heappush(pq,(-b,c,v))
        out=[]
        for h in hp[1:]:
            p=pads[h]; u=('pad',h)
            if u not in best: out.append('%s.%s NOT FOUND'%(p['ref'],p['num'])); continue
            ws=collections.defaultdict(float); nv=0
            while best[u][1]:
                pu,w,i=best[u][1]
                if i and i[0]=='t': ws[w]+=math.hypot(T[i[1]]['x2']-T[i[1]]['x1'],T[i[1]]['y2']-T[i[1]]['y1'])
                u=pu
            out.append('%s.%s %s'%(p['ref'],p['num'],' '.join('%.2f:%.0f'%(w,l) for w,l in sorted(ws.items())) or 'pad to pad'))
        print('   %-10s from %s.%s to %s'%(net,pads[hp[0]]['ref'],pads[hp[0]]['num'],' | '.join(out)))
if __name__=='__main__': run(sys.argv[1],set(sys.argv[2:]))
