"""Grid router for the P2 boards.
Two signal layers (F.Cu, B.Cu), 0.05 mm grid, 45-degree moves, through vias; the inner layers are planes.
Input: <board>.pads.json (written by mkboard.py) and a spec from routespec.py. Output: <board>.routes.json.
Nets with a plane (GND) are not routed pad to pad: every SMD pad gets a short track to a via ("fanout").
When a connection finds no way, it is routed across what is in its way; the nets it crossed are taken out and routed again."""
import json,math,sys,os,time,ctypes,collections
import numpy as np
RES=0.05; EPS=1e-6; CLR=0.2; XM=0.03
VIA_D=0.6; VIA_DRILL=0.3; VHOLE=0.75
HERE=os.path.dirname(os.path.abspath(__file__))
_core=ctypes.CDLL(os.path.join(HERE,'rcore.so'))
_u8=np.ctypeslib.ndpointer(np.uint8,flags='C_CONTIGUOUS'); _i32=np.ctypeslib.ndpointer(np.int32,flags='C_CONTIGUOUS')
_core.route.argtypes=[ctypes.c_int,ctypes.c_int,_u8,_u8,_u8,_i32,ctypes.c_int,_u8,_u8,_u8,_u8,ctypes.c_float]+[ctypes.c_int]*5+[ctypes.c_float,ctypes.c_float]+[ctypes.c_int]*5+[_i32,ctypes.c_int]
_core.route.restype=ctypes.c_int
LAY={'F':0,'B':1}
class Obj:
    def __init__(s,item,net):
        s.item=item; s.net=net; s.tracks=[]; s.vias=[]; s.recs=[]; s.keys=[]; s.alive=True; s.fixed=False; s.dep=0; s.id=0
class Router:
    def __init__(s,dump,spec):
        s.W,s.H=dump['size']; s.nx=int(round(s.W/RES))+1; s.ny=int(round(s.H/RES))+1; s.N=s.nx*s.ny
        s.spec=spec; s.dump=dump
        ws=set([spec.get('default_width',0.25),spec.get('fan_width',0.3),0.2])
        for v in spec.get('widths',{}).values():
            for x in (v.values() if isinstance(v,dict) else [v]): ws.update(x)
        if spec.get('fan_heavy'): ws.update(spec.get('fan_heavy_width',[0.8,0.5,0.3]))
        for cl in spec.get('clusters',{}).values():
            for c in cl: ws.update(c.get('widths',[0.6,0.4,0.25,0.2]))
        s.classes=sorted(ws)
        s.netid={}; s.pads_by_net={}
        for p in dump['pads']:
            if p['net']: s.pads_by_net.setdefault(p['net'],[]).append(p)
        for i,n in enumerate(sorted(s.pads_by_net),1): s.netid[n]=i
        sh=(s.ny,s.nx)
        s.fix={(w,l):np.zeros(sh,np.int16) for w in s.classes for l in (0,1)}
        s.prot={(w,l):np.zeros(sh,bool) for w in s.classes for l in (0,1)}
        s.occ={(w,l):np.zeros(sh,np.uint16) for w in s.classes for l in (0,1)}
        s.viafix=np.zeros(sh,np.int16); s.vblock=np.zeros(sh,bool); s.viaocc=np.zeros(sh,np.uint16); s.vhole=np.zeros(sh,np.uint16); s.vcnt=np.zeros(sh,np.uint8)
        z=lambda:np.zeros(sh,np.uint8)
        s.F=[z(),z()]; s.T=[z(),z()]; s.P=[z(),z()]; s.VOK=z(); s.hist=[z(),z()]
        s.out=np.zeros(400000,np.int32)
        s.objs={}; s.by_net=collections.defaultdict(list); s.by_item={}; s.nobj=0
        s.fail={}; s.rips=collections.Counter(); s.conn={}; s.nrip=0; s.pending=[]
        pl=spec.get('planes',['GND']); s.planes=pl if isinstance(pl,dict) else {n:{} for n in pl}
        s.region={}
        for n,d in s.planes.items():
            if d.get('incl') is None and not d.get('excl'): s.region[n]=None; continue
            m=np.zeros(sh,bool) if d.get('incl') is not None else np.ones(sh,bool)
            for (x0,y0,x1,y1) in d.get('incl') or []:
                ix0,ix1=s._span(x0+0.6,x1-0.6,s.nx); iy0,iy1=s._span(y0+0.6,y1-0.6,s.ny); m[iy0:iy1,ix0:ix1]=True
            for (x0,y0,x1,y1) in d.get('excl') or []:
                ix0,ix1=s._span(x0-0.6,x1+0.6,s.nx); iy0,iy1=s._span(y0-0.6,y1+0.6,s.ny); m[iy0:iy1,ix0:ix1]=False
            s.region[n]=m
        s._edges(); s._pads(); s._keepouts()
    def wspec(s,net):
        v=s.spec.get('widths',{}).get(net,[s.spec.get('default_width',0.25),0.2])
        return v if isinstance(v,dict) else dict(heavy=v,thin=v)
    def _span(s,a,b,n,incl=False):
        e=-EPS if incl else EPS
        i0=max(0,int(math.ceil((a+e)/RES))); i1=min(n-1,int(math.floor((b-e)/RES)))
        return i0,i1+1
    def _st(s,arr,prot,x0,y0,x1,y1,r,nid):
        ix0,ix1=s._span(x0-r,x1+r,s.nx); iy0,iy1=s._span(y0-r,y1+r,s.ny)
        if ix1<=ix0 or iy1<=iy0: return
        reg=arr[iy0:iy1,ix0:ix1]
        if prot is None:
            if nid==-1: reg[:]=-1
            else:
                o=(reg!=0)&(reg!=nid); reg[reg==0]=nid; reg[o]=-1
        else:
            pr=prot[iy0:iy1,ix0:ix1]
            if nid==-1: reg[~pr]=-1
            else:
                o=(reg!=0)&(reg!=nid)&(~pr); reg[reg==0]=nid; reg[o]=-1
    def stamp_fix(s,x0,y0,x1,y1,layers,nid,extra=0.0):
        for (w,l),arr in s.fix.items():
            if l in layers: s._st(arr,s.prot[(w,l)],x0,y0,x1,y1,CLR+w/2+extra,nid)
        s._st(s.viafix,None,x0,y0,x1,y1,CLR+VIA_D/2+extra,nid)
    def _edges(s):
        e=s.spec.get('edge',0.55)
        for (w,l),arr in s.fix.items():
            r=int(math.ceil((e+w/2)/RES)); arr[:r,:]=-1; arr[-r:,:]=-1; arr[:,:r]=-1; arr[:,-r:]=-1
        r=int(math.ceil((e+VIA_D/2)/RES)); s.viafix[:r,:]=-1; s.viafix[-r:,:]=-1; s.viafix[:,:r]=-1; s.viafix[:,-r:]=-1
    def pad_layers(s,p):
        if p['drill'][0]>0: return [0,1]
        return [LAY[l] for l in p['layers'] if l in LAY]
    def _pads(s):
        vb=s.vblock.view(np.int8)
        for p in s.dump['pads']:
            x0,y0,x1,y1=p['bbox']; nid=s.netid.get(p['net'],-1); layers=s.pad_layers(p)
            if p['npth']:
                s.stamp_fix(x0,y0,x1,y1,(0,1),-1,0.1); s._st(vb,None,x0,y0,x1,y1,0.3+VIA_D/2,-1); continue
            if not layers: continue
            s.stamp_fix(x0,y0,x1,y1,layers,nid)
            s._st(vb,None,x0,y0,x1,y1,(0.3 if p['drill'][0]>0 else 0.2)+VIA_DRILL/2,-1)
        # the inside of a pad stays open for its own net whatever passes next to it
        s.carve={}
        for pi,p in enumerate(s.dump['pads']):
            p['_i']=pi
            if not p['net'] or p['npth']: continue
            x0,y0,x1,y1=p['bbox']; nid=s.netid[p['net']]
            if p['shape'] in (0,2):          # round and oval pads: only the rectangle that lies inside the shape
                m=min(x1-x0,y1-y0)*(1-0.7071)/2
                x0+=m; x1-=m; y0+=m; y1-=m
            for w in s.classes:
                boxes=[]
                if x1-x0>=w-EPS and y1-y0>=w-EPS:
                    ix0,ix1=s._span(x0+w/2,x1-w/2,s.nx,True); iy0,iy1=s._span(y0+w/2,y1-w/2,s.ny,True)
                    if ix1>ix0 and iy1>iy0:
                        for l in s.pad_layers(p):
                            s.fix[(w,l)][iy0:iy1,ix0:ix1]=nid; s.prot[(w,l)][iy0:iy1,ix0:ix1]=True; boxes.append((l,ix0,ix1,iy0,iy1))
                if not boxes:
                    ix=int(round(p['x']/RES)); iy=int(round(p['y']/RES))
                    boxes=[(l,ix,ix+1,iy,iy+1) for l in s.pad_layers(p)]
                s.carve[(pi,w)]=boxes
    def _keepouts(s):
        vb=s.vblock.view(np.int8)
        for k in list(s.spec.get('keepouts',[]))+list(s.dump.get('keepouts',[])):
            x0,y0,x1,y1=k['rect']
            for (w,l),arr in s.fix.items():
                if l in k.get('layers',(0,1)) and k.get('tracks',True): s._st(arr,s.prot[(w,l)],x0,y0,x1,y1,w/2,-1)
            if k.get('vias',True): s._st(vb,None,x0,y0,x1,y1,VIA_D/2,-1)
    # ------------------------------------------------------------------ what the routed objects occupy
    def _occ(s,recs,sign):
        for (x0,y0,x1,y1,lm,isvia) in recs:
            for (w,l),arr in s.occ.items():
                if lm&(1<<l):
                    r=CLR+w/2+XM; ix0,ix1=s._span(x0-r,x1+r,s.nx); iy0,iy1=s._span(y0-r,y1+r,s.ny)
                    if sign>0: arr[iy0:iy1,ix0:ix1]+=1
                    else: arr[iy0:iy1,ix0:ix1]-=1
            r=CLR+VIA_D/2+XM; ix0,ix1=s._span(x0-r,x1+r,s.nx); iy0,iy1=s._span(y0-r,y1+r,s.ny)
            if sign>0: s.viaocc[iy0:iy1,ix0:ix1]+=1
            else: s.viaocc[iy0:iy1,ix0:ix1]-=1
            if isvia:
                cx,cy=(x0+x1)/2,(y0+y1)/2; ix0,ix1=s._span(cx-VHOLE,cx+VHOLE,s.nx); iy0,iy1=s._span(cy-VHOLE,cy+VHOLE,s.ny)
                if sign>0: s.vhole[iy0:iy1,ix0:ix1]+=1
                else: s.vhole[iy0:iy1,ix0:ix1]-=1
    def net_recs(s,net,bbox):
        bx0,by0,bx1,by1=[v*RES for v in bbox]; out=[]
        for o in s.by_net[net]:
            for r in o.recs:
                if r[2]>bx0-1.5 and r[0]<bx1+1.5 and r[3]>by0-1.5 and r[1]<by1+1.5: out.append(r)
        return out
    def new_obj(s,item,net):
        o=Obj(item,net); s.nobj+=1; o.id=s.nobj; s.objs[o.id]=o; s.by_net[net].append(o); s.by_item[item]=o; return o
    def rip(s,o):
        if not o.alive: return []
        s._occ(o.recs,-1); o.alive=False; s.by_net[o.net].remove(o); s.rips[o.item]+=1; s.nrip+=1
        for v in o.vias:
            ix0,ix1=s._span(v['x']-VHOLE,v['x']+VHOLE,s.nx); iy0,iy1=s._span(v['y']-VHOLE,v['y']+VHOLE,s.ny); s.vcnt[iy0:iy1,ix0:ix1]-=1
        for (x0,y0,x1,y1,lm,isvia) in o.recs:      # what had to give way becomes dearer there, so that the nets spread out
            ix0,ix1=s._span(x0,x1,s.nx,True); iy0,iy1=s._span(y0,y1,s.ny,True)
            for l in (0,1):
                if lm&(1<<l):
                    h=s.hist[l][iy0:iy1,ix0:ix1]; h[h<200]+=4
        if s.by_item.get(o.item) is o: del s.by_item[o.item]
        out=[o]
        if o.item[0] in ('fan','clu'):
            c=s.conn[o.net]
            for l in (0,1): c[l][c[l]==o.id]=0
            for d in [x for x in s.by_net[o.net] if x.dep==o.id]: out+=s.rip(d)
        return out
    # ------------------------------------------------------------------ search
    def pad_keys(s,p,w):
        ks=[]
        for l,ix0,ix1,iy0,iy1 in s.carve[(p['_i'],w)]:
            yy,xx=np.mgrid[iy0:iy1,ix0:ix1]; ks.append((l*s.N+yy*s.nx+xx).ravel())
        return np.concatenate(ks).astype(np.int32) if ks else np.zeros(0,np.int32)
    def _usable(s,keys,bbox,layers):
        if not len(keys): return keys
        bx0,by0,bx1,by1=bbox
        l=keys>=s.N; r=keys-l*s.N; iy=r//s.nx; ix=r-iy*s.nx
        ok=(ix>=bx0)&(ix<bx1)&(iy>=by0)&(iy<by1)&np.isin(l.astype(int),layers)
        for L in (0,1):
            m=ok&(l==L)
            if m.any(): ok[m]=s.F[L].ravel()[r[m]]>0
        return keys[ok]
    def search(s,net,w,src,tgt,bbox,layers=(0,1),use_h=True,via=True,tmask=None,soft=False):
        nid=s.netid[net]; bx0,by0,bx1,by1=bbox; sl=(slice(by0,by1),slice(bx0,bx1))
        own=s.net_recs(net,bbox)
        if own: s._occ(own,-1)
        try:
            ff=[None,None]; oc=[None,None]
            for l in (0,1):
                a=s.fix[(w,l)][sl]; ff[l]=(a==0)|(a==nid); oc[l]=s.occ[(w,l)][sl]==0
                if l in layers:
                    if soft: s.F[l][sl]=ff[l]; s.P[l][sl]=s.hist[l][sl]+np.where(oc[l],0,16).astype(np.uint8)
                    else: s.F[l][sl]=ff[l]&oc[l]; s.P[l][sl]=s.hist[l][sl]
                else: s.F[l][sl]=0; s.P[l][sl]=0
                s.T[l][sl]=0
            v=s.viafix[sl]; vfix=((v==0)|(v==nid))&(~s.vblock[sl])&ff[0]&ff[1]&(s.vcnt[sl]==0)
            vfree=vfix&(s.viaocc[sl]==0)&(s.vhole[sl]==0)&oc[0]&oc[1]
            if via and len(layers)==2: s.VOK[sl]=vfix if soft else vfree
            else: s.VOK[sl]=0
            if tmask is not None:
                n=0
                for l in layers:
                    m=tmask(l,sl,vfix if soft else vfree)&(s.F[l][sl]>0); s.T[l][sl]=m; n+=int(m.sum())
                    if soft: s.P[l][sl]+=np.where((~vfree)&vfix&m,16,0).astype(np.uint8)
                if not n: return None
                hx0=hy0=hx1=hy1=0
            else:
                tgt=s._usable(tgt,bbox,layers)
                if not len(tgt): return None
                l=tgt>=s.N; r=tgt-l*s.N; iy=r//s.nx; ix=r-iy*s.nx
                for L in (0,1):
                    m=(l==L); s.T[L].ravel()[r[m]]=1
                hx0,hx1,hy0,hy1=int(ix.min()),int(ix.max()),int(iy.min()),int(iy.max())
            src=s._usable(src,bbox,layers)
            if not len(src): return None
            src=np.ascontiguousarray(src,np.int32)
            n=_core.route(s.nx,s.ny,s.F[0],s.F[1],s.VOK,src,len(src),s.T[0],s.T[1],s.P[0],s.P[1],0.25,hx0,hy0,hx1,hy1,1 if use_h else 0,
                          float(s.spec.get('via_cost',60)),float(s.spec.get('bend_cost',2.0)),bx0,by0,bx1,by1,int(s.spec.get('max_expand',8000000)),s.out,len(s.out))
            if n<=0 or n>len(s.out): return None
            keys=s.out[:n][::-1].copy()
            l=keys>=s.N; r=keys-l*s.N; iy=r//s.nx; ix=r-iy*s.nx
            path=list(zip(l.astype(int).tolist(),ix.tolist(),iy.tolist()))
            block=set()
            if soft: block=s.blockers(net,path,w)
            return path,keys,block
        finally:
            if own: s._occ(own,1)
    def blockers(s,net,path,w,extra_via=None):
        """objects of other nets whose copper is closer than the clearance to this path"""
        R=[]; O=[]
        for o in s.objs.values():
            if o.alive and o.net!=net:
                R+=o.recs; O+=[o.id]*len(o.recs)
        if not R: return set()
        A=np.array([r[:5] for r in R],float); O=np.array(O); isv=np.array([r[5] for r in R],bool)
        cx=(A[:,0]+A[:,2])/2; cy=(A[:,1]+A[:,3])/2
        out=set(); n=len(path)
        vias=set(i for i in range(n-1) if path[i][0]!=path[i+1][0])
        if extra_via is not None: vias.add(extra_via)
        for i,(l,ix,iy) in enumerate(path):
            x,y=ix*RES,iy*RES
            if i in vias or (i-1) in vias:
                r=CLR+VIA_D/2+XM+VIA_D/2
                m=(A[:,0]-r<x)&(A[:,2]+r>x)&(A[:,1]-r<y)&(A[:,3]+r>y)
                m|=isv&(np.abs(cx-x)<VHOLE+0.01)&(np.abs(cy-y)<VHOLE+0.01)
            else:
                if s.occ[(w,l)][iy,ix]==0: continue
                r=CLR+w/2+XM+w/2
                m=(A[:,4].astype(int)&(1<<l)>0)&(A[:,0]-r<x)&(A[:,2]+r>x)&(A[:,1]-r<y)&(A[:,3]+r>y)
            if m.any(): out.update(O[m].tolist())
        return out
    def box(s,cells,margin):
        if margin is None: return (0,0,s.nx,s.ny)
        m=int(margin/RES); xs=[c[0] for c in cells]; ys=[c[1] for c in cells]
        return (max(0,min(xs)-m),max(0,min(ys)-m),min(s.nx,max(xs)+m+1),min(s.ny,max(ys)+m+1))
    # ------------------------------------------------------------------ commit
    def add_via(s,o,ix,iy):
        x,y=ix*RES,iy*RES; h=VIA_D/2
        o.vias.append(dict(net=o.net,x=round(x,4),y=round(y,4),d=VIA_D,drill=VIA_DRILL))
        rec=(x-h,y-h,x+h,y+h,3,True); o.recs.append(rec); s._occ([rec],1)
        ix0,ix1=s._span(x-VHOLE,x+VHOLE,s.nx); iy0,iy1=s._span(y-VHOLE,y+VHOLE,s.ny); s.vcnt[iy0:iy1,ix0:ix1]+=1
    def commit(s,o,path,keys,w):
        hw=w/2; i=0; n=len(path); recs=[]
        while i<n-1:
            l,ix,iy=path[i]; l2,jx,jy=path[i+1]
            if l2!=l: s.add_via(o,ix,iy); i+=1; continue
            dx,dy=jx-ix,jy-iy; j=i+1
            while j<n-1 and path[j+1][0]==l and (path[j+1][1]-path[j][1],path[j+1][2]-path[j][2])==(dx,dy): j+=1
            ex,ey=path[j][1],path[j][2]
            o.tracks.append(dict(net=o.net,layer='FB'[l],x1=round(ix*RES,4),y1=round(iy*RES,4),x2=round(ex*RES,4),y2=round(ey*RES,4),w=w))
            if dx==0 or dy==0:
                recs.append((min(ix,ex)*RES-hw,min(iy,ey)*RES-hw,max(ix,ex)*RES+hw,max(iy,ey)*RES+hw,1<<l,False))
            else:
                for q in range(i,j+1):
                    x,y=path[q][1]*RES,path[q][2]*RES; recs.append((x-hw,y-hw,x+hw,y+hw,1<<l,False))
            i=j
        s._occ(recs,1); o.recs+=recs; o.keys.append(keys)
    def try_connect(s,o,widths,src_fn,tgt_fn,cells,layers,**kw):
        """hard search with the widths in turn; then across other nets, which are taken out. Returns (path,keys,w,ripped objects) or None"""
        net=o.net
        for w in widths:
            for margin in ((3.0,10.0,None) if w==widths[-1] else (3.0,10.0)):
                res=s.search(net,w,src_fn(w),tgt_fn(w) if tgt_fn else None,s.box(cells,margin),layers,**kw)
                if res: return res[0],res[1],w,[]
        if not s.spec.get('ripup',True): return None
        w=widths[-1]
        for margin in (6.0,None):
            res=s.search(net,w,src_fn(w),tgt_fn(w) if tgt_fn else None,s.box(cells,margin),layers,soft=True,**kw)
            if not res: continue
            bl=[s.objs[i] for i in res[2]]
            if any(b.fixed or s.rips[b.item]>=s.spec.get('max_rips',12) for b in bl): continue
            ripped=[]
            for b in bl: ripped+=s.rip(b)
            return res[0],res[1],w,ripped
        return None
    # ------------------------------------------------------------------ nets
    def route_net(s,net,fixed=False):
        item=('net',net); pads=s.pads_by_net[net]; ws=s.wspec(net); ripped=[]
        s.fail.pop(item,None)
        if len(pads)<2: return ripped
        if item in s.by_item: s.rip(s.by_item[item]); s.rips[item]-=1
        o=s.new_obj(item,net); o.fixed=fixed or ws['heavy'][0]>=s.spec.get('fixed_width',9.9)
        heavy=s.spec.get('heavy',{}).get(net); layers=s.spec.get('layers',{}).get(net,(0,1))
        hv=lambda p: heavy is None or p['ref'] in heavy
        cx=sum(p['x'] for p in pads)/len(pads); cy=sum(p['y'] for p in pads)/len(pads)
        start=min(pads,key=lambda p:(0 if hv(p) else 1,(p['x']-cx)**2+(p['y']-cy)**2))
        done=[start]; todo=[p for p in pads if p is not start]
        while todo:
            cand=[p for p in todo if hv(p)] or todo
            best=min(cand,key=lambda p:min((p['x']-q['x'])**2+(p['y']-q['y'])**2 for q in done))
            near=min(done,key=lambda q:(best['x']-q['x'])**2+(best['y']-q['y'])**2)
            widths=ws['heavy'] if hv(best) else ws['thin']
            cells=[(int(round(best['x']/RES)),int(round(best['y']/RES))),(int(round(near['x']/RES)),int(round(near['y']/RES)))]
            res=s.try_connect(o,widths,lambda w:np.concatenate([s.pad_keys(q,w) for q in done]+o.keys).astype(np.int32),lambda w:s.pad_keys(best,w),cells,layers)
            todo.remove(best)
            if not res: s.fail.setdefault(item,[]).append((net,best['ref'],best['num'])); continue
            path,keys,w,rp=res; ripped+=rp
            s.commit(o,path,keys,w); done.append(best)
        return ripped
    def conn_of(s,net):
        if net not in s.conn:
            c=[np.zeros((s.ny,s.nx),np.int32),np.zeros((s.ny,s.nx),np.int32)]
            for p in s.pads_by_net[net]:
                if p['drill'][0]>0:
                    for l,ix0,ix1,iy0,iy1 in s.carve[(p['_i'],s.classes[0])]: c[l][iy0:iy1,ix0:ix1]=-1
            s.conn[net]=c
        return s.conn[net]
    def fan_pads(s,net):
        smd=[p for p in s.pads_by_net[net] if p['drill'][0]==0 and s.pad_layers(p) and p['ref'] not in s.spec.get('fan_skip',())]
        smd.sort(key=lambda p:(p['bbox'][2]-p['bbox'][0])*(p['bbox'][3]-p['bbox'][1]))
        return smd
    def fan_pad(s,net,p,k=0):
        """a track from this pad to a via, or to copper of the net that already has one.
        Pads of parts that carry current get a wide track and more than one via (k counts the extra ones)."""
        item=('fan',net,p['_i']) if k==0 else ('fan',net,p['_i'],k); conn=s.conn_of(net); ripped=[]
        hvy=p['ref'] in s.spec.get('fan_heavy',{})
        s.fail.pop(item,None)
        if item in s.by_item: s.rip(s.by_item[item]); s.rips[item]-=1
        l=s.pad_layers(p)[0]; c=(int(round(p['x']/RES)),int(round(p['y']/RES))); l0=l; cx0,cy0=c
        fw=list(s.spec.get('fan_heavy_width',[0.8,0.5,0.3])) if hvy else [s.spec.get('fan_width',0.3),0.2]; res=None
        reg=s.region.get(net)
        def tm_near(L,sl,vok): return conn[L][sl]!=0
        def tm_via(L,sl,vok): return vok if reg is None else vok&reg[sl]
        def tm_any(L,sl,vok): return (conn[L][sl]!=0)|tm_via(L,sl,vok)
        if hvy: tm_any=tm_via
        cc=conn[l0][cy0,cx0] if k==0 else 0
        if cc!=0 and (cc<0 or s.objs[cc].alive): s.fail.pop(item,None); return ripped      # already on copper of a routed group
        o=s.new_obj(item,net)
        for w in fw:
            for margin,tm in (((2.0,tm_via),(5.0,tm_via)) if hvy else ((1.2,tm_near),(2.5,tm_any),(6.0,tm_any))):
                r=s.search(net,w,s.pad_keys(p,w),None,s.box([c],margin),(l,),use_h=False,via=False,tmask=tm)
                if r: res=(r[0],r[1],w,[]); break
            if res: break
        if not res and s.spec.get('ripup',True):
            w=fw[-1]
            r=s.search(net,w,s.pad_keys(p,w),None,s.box([c],4.0),(l,),use_h=False,via=False,tmask=tm_any,soft=True)
            if r:
                path=r[0]; el,ex,ey=path[-1]
                need=conn[el][ey,ex]==0
                bl=s.blockers(net,path,w,len(path)-1 if need else None)
                bl=[s.objs[i] for i in bl]
                if not any(b.fixed or s.rips[b.item]>=s.spec.get('max_rips',12) for b in bl):
                    rp=[]
                    for b in bl: rp+=s.rip(b)
                    res=(r[0],r[1],w,rp)
        if not res:
            if k==0: s.fail[item]=[(net,p['ref'],p['num'])]
            s.rip(o); s.rips[item]-=1; return ripped
        path,keys,w,rp=res; ripped+=rp; el,ex,ey=path[-1]
        cv=conn[el][ey,ex]
        if len(path)>1: s.commit(o,path,keys,w)
        if cv==0 or (cv>0 and not s.objs[cv].alive):
            s.add_via(o,ex,ey); conn[0][ey,ex]=o.id; conn[1][ey,ex]=o.id
        elif cv>0: o.dep=cv
        for (L,ix,iy) in path:
            if conn[L][iy,ix]==0: conn[L][iy,ix]=o.id
        for L,ix0,ix1,iy0,iy1 in s.carve[(p['_i'],s.classes[0])]:
            reg=conn[L][iy0:iy1,ix0:ix1]; reg[reg==0]=o.id
        return ripped
    def route_cluster(s,net,idx):
        """pads of a plane net that belong together (a regulator and its capacitors): joined by tracks on the surface, then vias to the plane"""
        cl=s.spec['clusters'][net][idx]; item=('clu',net,idx); conn=s.conn_of(net); ripped=[]
        if item in s.by_item: s.rip(s.by_item[item]); s.rips[item]-=1
        want=set(cl['pads'])
        pads=[p for p in s.pads_by_net[net] if '%s.%s'%(p['ref'],p['num']) in want or p['ref'] in want]
        if not pads: return ripped
        o=s.new_obj(item,net); widths=cl.get('widths',[0.6,0.4,0.25,0.2])
        done=[pads[0]]; todo=pads[1:]
        while todo:
            best=min(todo,key=lambda p:min((p['x']-q['x'])**2+(p['y']-q['y'])**2 for q in done))
            near=min(done,key=lambda q:(best['x']-q['x'])**2+(best['y']-q['y'])**2)
            cells=[(int(round(best['x']/RES)),int(round(best['y']/RES))),(int(round(near['x']/RES)),int(round(near['y']/RES)))]
            res=s.try_connect(o,widths,lambda w:np.concatenate([s.pad_keys(q,w) for q in done]+o.keys).astype(np.int32),lambda w:s.pad_keys(best,w),cells,cl.get('layers',(0,1)))
            todo.remove(best)
            if not res: s.pending.append(('fan',net,best['_i'])); continue
            path,keys,w,rp=res; ripped+=rp; s.commit(o,path,keys,w); done.append(best)
        reg=s.region.get(net); l=s.pad_layers(pads[0])[0]
        def tm_via(L,sl,vok): return vok if reg is None else vok&reg[sl]
        cells=[(int(round(p['x']/RES)),int(round(p['y']/RES))) for p in done]; nv=0
        for k in range(cl.get('vias',2)):
            for w in widths[1:] or widths:
                src=np.concatenate([s.pad_keys(q,w) for q in done]+o.keys).astype(np.int32)
                r=None
                for margin in (2.0,4.0,8.0):
                    r=s.search(net,w,src,None,s.box(cells,margin),(l,),use_h=False,via=False,tmask=tm_via)
                    if r: break
                if r: break
            if not r: break
            path,keys=r[0],r[1]; el,ex,ey=path[-1]
            if len(path)>1: s.commit(o,path,keys,w)
            s.add_via(o,ex,ey); nv+=1
            for (L,ix,iy) in path:
                if conn[L][iy,ix]==0: conn[L][iy,ix]=o.id
            conn[0][ey,ex]=o.id; conn[1][ey,ex]=o.id
        if nv==0:
            s.rip(o); s.rips[item]-=1
            s.pending+=[('fan',net,p['_i']) for p in pads]; return ripped
        for q in done:
            for L,ix0,ix1,iy0,iy1 in s.carve[(q['_i'],s.classes[0])]:
                rg=conn[L][iy0:iy1,ix0:ix1]; rg[rg==0]=o.id
        for ks in o.keys:
            L=ks>=s.N; r_=ks-L*s.N
            for LL in (0,1):
                m=(L==LL); c=conn[LL].ravel(); idxs=r_[m]; c[idxs[c[idxs]==0]]=o.id
        return ripped
    def solve(s,order,log=print):
        t0=time.time(); q=collections.deque(); fixed=set(s.spec.get('first',()))
        for it in order:
            if it[0]=='fanout':
                q.extend(('clu',it[1],i) for i in range(len(s.spec.get('clusters',{}).get(it[1],[]))))
                for p in s.fan_pads(it[1]):
                    q.append(('fan',it[1],p['_i']))
                    for k in range(1,s.spec.get('fan_heavy',{}).get(p['ref'],0)+1): q.append(('fan',it[1],p['_i'],k))
            else: q.append(it)
        pads={p['_i']:p for p in s.dump['pads']}; n=0
        for rnd in range(s.spec.get('rounds',4)):
            while q:
                it=q.popleft(); n+=1
                if it in s.by_item and s.by_item[it].alive and it not in s.fail: continue
                if it[0]=='net': rp=s.route_net(it[1],it[1] in fixed)
                elif it[0]=='clu': rp=s.route_cluster(it[1],it[2])
                else: rp=s.fan_pad(it[1],pads[it[2]],it[3] if len(it)>3 else 0)
                for o in rp:
                    if o.item not in q: q.append(o.item)
                for x in s.pending:
                    if x not in q: q.append(x)
                s.pending=[]
            log('   round %d: %d open, %d rip-ups, %.0f s'%(rnd+1,sum(len(v) for v in s.fail.values()),s.nrip,time.time()-t0)); sys.stdout.flush()
            cur=s._failed()                       # rounds can get worse again: the best one is kept
            if s.snap is None or len(cur)<len(s.snap[1]): s.snap=(json.loads(json.dumps(s._result())),list(cur),rnd+1)
            if not s.fail or time.time()-t0>s.spec.get('time_limit',240) or rnd==s.spec.get('rounds',4)-1: break
            # what is still open gets another go, with the rip counts reset and the cost history kept
            s.rips.clear(); q.extend(list(s.fail.keys()))
        failed=s.snap[1] if s.snap and len(s.snap[1])<len(s._failed()) else s._failed()
        if s.snap and failed is s.snap[1]: log('   kept the result of round %d'%s.snap[2])
        else: s.snap=None
        log('%s: %d objects routed, %d taken out and redone, %d connections failed, %.0f s'%(s.spec['name'],n,s.nrip,len(failed),time.time()-t0)); sys.stdout.flush()
        return failed
    def _failed(s):
        failed=[f for v in s.fail.values() for f in v]
        for net in s.planes:                      # every surface pad of a plane net must sit on copper that has a via
            conn=s.conn_of(net)
            for p in s.fan_pads(net):
                l=s.pad_layers(p)[0]; cv=conn[l][int(round(p['y']/RES)),int(round(p['x']/RES))]
                if (cv==0 or (cv>0 and not s.objs[cv].alive)) and (net,p['ref'],p['num']) not in failed: failed.append((net,p['ref'],p['num']))
        return failed
    snap=None
    def result(s):
        return s.snap[0] if s.snap else s._result()
    def _result(s):
        tr=[t for o in s.objs.values() if o.alive for t in o.tracks]; vi=[v for o in s.objs.values() if o.alive for v in o.vias]
        return tr,vi
def default_order(r,spec):
    planes=list(r.planes)
    nets=[n for n in r.pads_by_net if n not in planes and len(r.pads_by_net[n])>1]
    def key(n):
        ps=r.pads_by_net[n]; hp=(max(p['x'] for p in ps)-min(p['x'] for p in ps))+(max(p['y'] for p in ps)-min(p['y'] for p in ps))
        return (-r.wspec(n)['heavy'][0],hp)
    first=[n for n in spec.get('first',()) if n in nets]
    rest=sorted([n for n in nets if n not in first],key=key)
    wide=[n for n in rest if r.wspec(n)['heavy'][0]>=0.4]; thin=[n for n in rest if r.wspec(n)['heavy'][0]<0.4]
    N=lambda l:[('net',n) for n in l]; fan=[('fanout',p) for p in planes]
    return N(first)+N(wide)+N(thin)+fan if spec.get('fanout_last') else N(first)+N(wide)+fan+N(thin)
def route_board(which,log=print):
    import routespec
    W=os.path.dirname(HERE)
    spec=routespec.SPECS[which]()
    path='%s/p2/%s/%s'%(W,spec['dir'],spec['name'])
    dump=json.load(open(path+'.pads.json'))
    best=None
    vs=[{}]+list(spec.get('variants',[]))
    if os.environ.get('RVAR'): vs=[json.loads(os.environ['RVAR'])]   # one setting only, e.g. to run settings side by side
    out=path+os.environ.get('ROUT','')
    for ov in vs:      # the first setting that routes everything wins
        sp=dict(spec); sp.update(ov)
        r=Router(json.loads(json.dumps(dump)),sp)
        failed=r.solve(default_order(r,sp),log)
        for f in failed: log('   failed:',f)
        if best is None or len(failed)<len(best[1]):
            best=(r,failed,ov)                         # written at once, so a run cut short still leaves the best result
            tr,vi=r.result()
            json.dump(dict(tracks=tr,vias=vi,failed=failed,variant=ov),open(out+'.routes.json','w'))
        if not failed or os.environ.get('ONEVARIANT'): break
    r,failed,ov=best
    if ov: log('   used variant',ov)
    return r
if __name__=='__main__':
    route_board(sys.argv[1])
