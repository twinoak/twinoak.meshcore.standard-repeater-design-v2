"""sheetedit.py: changes to a schematic sheet that KiCad has saved, for a sheet that is not to go through build_sch.py
again. Byte for byte: what is not named stays as it is, line endings included (the sheet's own, CRLF or LF).

  sheetedit.py replace <sheet> <out> OLDREF NEWREF LIB_ID DX DY
      Puts the symbol LIB_ID (from ../lib/TwinOak.kicad_sym or KiCad's own libraries) in the place of OLDREF, moved by
      DX, DY (mm), under the designator NEWREF. Its pins must land where pins of OLDREF were, or on nothing: a pin of
      the new symbol on a wire end that OLDREF did not have, or a pin of OLDREF with a wire that no pin of the new
      symbol takes over, is refused. Value and fields: run updatesym.py afterwards.
  sheetedit.py remove <sheet> <out> REF [REF ...]
      Takes the symbols out, and with them what then leads nowhere: wires with a free end, power symbols and labels
      on nothing, junctions with fewer than three things left on them (repeated until nothing changes).
In both, a symbol of the sheet's library cache that no symbol uses any more is taken out of the cache."""
import sys,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import symlib,sx
from gensch import rot_pt
LIB=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lib','TwinOak.kicad_sym')
if not os.path.exists(LIB): LIB='/opt/kc/root/work/p2/lib/TwinOak.kicad_sym'
def r2(v): return round(v+0.0,2)
class Sheet:
    def __init__(s,path):
        s.b=open(path,'rb').read(); s.nl=b'\r\n' if b'\r\n' in s.b else b'\n'; s.path=path
    def text(s): return s.b.decode('utf-8').replace('\r\n','\n')
    def blocks(s,kind):
        """(start, end, bytes) of each top-level item of a kind, end after its closing line"""
        nl=s.nl; out=[]
        for key in (nl+b'\t('+kind.encode()+nl,nl+b'\t('+kind.encode()+b' '):      # "(wire" + newline, "(label "X"" ...
            i=0
            while True:
                i=s.b.find(key,i)
                if i<0: break
                a=i+len(nl); e=s.b.index(nl+b'\t)'+nl,a)+len(nl)+2+len(nl); out.append((a,e,s.b[a:e])); i=e-len(nl)
        return sorted(out)
    def symbols(s):
        out=[]
        for a,e,blk in s.blocks('symbol'):
            t=blk.decode('utf-8')
            lib=re.search(r'\(lib_id "([^"]+)"\)',t).group(1); at=re.search(r'\n\t\t\(at ([-0-9.]+) ([-0-9.]+) ([-0-9.]+)\)',t)
            mir=re.search(r'\n\t\t\(mirror ([xy])\)',t); ref=re.search(r'\(property "Reference" "([^"]+)"',t).group(1)
            out.append(dict(a=a,e=e,lib=lib,x=float(at.group(1)),y=float(at.group(2)),rot=float(at.group(3)),mir=mir.group(1) if mir else '',ref=ref,
                            unit=int(re.search(r'\n\t\t\(unit (\d+)\)',t).group(1))))
        return out
    def libsym(s,lib_id):
        """the symbol as the sheet's cache has it, else from the libraries"""
        return symlib.get(lib_id,{'TwinOak':LIB,'power':s.path})     # KiCad's libraries for the rest (as build_sch.py)
    def cached(s,lib_id): return ('\n\t\t(symbol "%s"\n'%lib_id).encode() in s.b.replace(b'\r\n',b'\n')
    def pins(s,sym,lib_sym=None):
        L=lib_sym or s.libsym(sym['lib']); out=[]
        for p in symlib.pins(L):
            if p['unit'] not in (0,sym['unit']): continue
            px,py=p['x'],p['y']
            if sym['mir']=='x': py=-py
            if sym['mir']=='y': px=-px
            dx,dy=rot_pt(px,py,sym['rot']); out.append((p['number'],r2(sym['x']+dx),r2(sym['y']+dy)))
        return out
    def wires(s):
        out=[]
        for a,e,blk in s.blocks('wire'):
            v=[float(x) for x in re.search(rb'\(xy ([-0-9.]+) ([-0-9.]+)\) \(xy ([-0-9.]+) ([-0-9.]+)\)',blk).groups()]
            out.append((a,e,(r2(v[0]),r2(v[1])),(r2(v[2]),r2(v[3]))))
        return out
    def points(s,kind):
        out=[]
        for a,e,blk in s.blocks(kind):
            m=re.search(rb'\n\t\t\(at ([-0-9.]+) ([-0-9.]+)',blk); out.append((a,e,(r2(float(m.group(1))),r2(float(m.group(2))))))
        return out
    def cut(s,spans):
        for a,e in sorted(spans,reverse=True): s.b=s.b[:a]+s.b[e:]
    def tidy_cache(s):
        used={x['lib'] for x in s.symbols()}
        t=s.b; nl=s.nl
        changed=True
        while changed:
            changed=False
            # find the cache's top-level symbols
            i=s.b.index(b'\t(lib_symbols'); j=s.b.index(nl+b'\t)'+nl,i)
            k=i
            while True:
                k=s.b.find(nl+b'\t\t(symbol "',k,j)
                if k<0: break
                name=s.b[k+len(nl)+11:s.b.index(b'"',k+len(nl)+11)].decode()
                end=s.b.index(nl+b'\t\t)'+nl,k)+len(nl)+3
                if name not in used:
                    s.b=s.b[:k]+s.b[end:]; print('  library cache: %s taken out (no symbol uses it)'%name); changed=True; break
                k=end
    def save(s,out): open(out,'wb').write(s.b)
def cache_entry(lib_id,nl):
    """the library symbol as a cache entry of the sheet: named LIB:NAME, indented by two tabs"""
    lib,name=lib_id.split(':')
    src=open(LIB if lib=='TwinOak' else os.path.join(symlib.KSYM,lib+'.kicad_sym'),encoding='utf-8').read().replace('\r\n','\n')
    m=re.search(r'\n\t\(symbol "%s"\n'%re.escape(name),src); assert m,(lib_id)
    e=src.index('\n\t)\n',m.start()+1)+3
    t=src[m.start()+1:e].replace('(symbol "%s"'%name,'(symbol "%s"'%lib_id,1)
    t='\n'.join('\t'+l for l in t.split('\n'))
    return t.replace('\n',nl.decode()).encode()+nl
def replace(path,out,old,new,lib_id,dx,dy):
    s=Sheet(path); syms=[x for x in s.symbols() if x['ref']==old]; assert len(syms)==1,(old,len(syms))
    o=syms[0]; L=symlib.get(lib_id,{'TwinOak':LIB})
    oldp={(x,y):n for n,x,y in s.pins(o)}
    n_=dict(o,lib=lib_id,x=r2(o['x']+dx),y=r2(o['y']+dy),rot=0.0,mir='',unit=1); newp=s.pins(n_,L)
    ends={}
    for a,e,p,q in s.wires():
        for pt in (p,q): ends[pt]=ends.get(pt,0)+1
    taken=set()
    for num,x,y in newp:
        if (x,y) in oldp: taken.add((x,y)); print('  %s pin %s at (%s, %s): on %s pin %s'%(new,num,x,y,old,oldp[(x,y)]))
        else:
            assert ends.get((x,y),0)==0,(new,num,'lands on a wire end')
            print('  %s pin %s at (%s, %s): free'%(new,num,x,y))
    for pt,num in oldp.items(): assert pt in taken or ends.get(pt,0)==0,(old,num,'has a wire that no pin takes over')
    blk=s.b[o['a']:o['e']]; nl=s.nl
    assert o['rot']==0 and not o['mir'],'only an unturned symbol'
    blk=blk.replace(('(lib_id "%s")'%o['lib']).encode(),('(lib_id "%s")'%lib_id).encode(),1)
    def mv(m): return ('(at %s %s %s)'%(fmt(float(m.group(1))+dx),fmt(float(m.group(2))+dy),m.group(3).decode())).encode()
    def fmt(v): t=('%.4f'%v).rstrip('0').rstrip('.'); return t
    blk=re.sub(rb'\(at ([-0-9.]+) ([-0-9.]+) ([-0-9.]+)\)',mv,blk)          # the symbol and its fields move together
    blk=blk.replace(('(property "Reference" "%s"'%old).encode(),('(property "Reference" "%s"'%new).encode(),1)
    blk,k=re.subn(('(reference "%s")'%old).replace('(','\\(').replace(')','\\)').encode(),('(reference "%s")'%new).encode(),blk); assert k>=1
    # the pins: one line per pin of the new symbol, with identifiers made from the sheet's symbol identifier
    import uuid
    su=re.search(rb'\n\t\t\(uuid "([^"]+)"\)',blk).group(1).decode()
    pl=[m for m in re.finditer(rb'\t\t\(pin "[^"]+"'+re.escape(nl)+rb'\t\t\t\(uuid "[^"]+"\)'+re.escape(nl)+rb'\t\t\)'+re.escape(nl),blk)]
    assert pl,'pin blocks'
    newpins=b''.join(('\t\t(pin "%s"%s\t\t\t(uuid "%s")%s\t\t)%s'%(p['number'],nl.decode(),uuid.uuid5(uuid.UUID(su),'pin '+p['number']),nl.decode(),nl.decode())).encode() for p in symlib.pins(L))
    blk=blk[:pl[0].start()]+newpins+blk[pl[-1].end():]
    s.b=s.b[:o['a']]+blk+s.b[o['e']:]
    if not s.cached(lib_id):
        i=s.b.index(b'\t(lib_symbols'); j=s.b.index(nl+b'\t)'+nl,i)+len(nl)
        s.b=s.b[:j]+cache_entry(lib_id,nl)+s.b[j:]; print('  library cache: %s added'%lib_id)
    s.tidy_cache(); s.save(out)
def remove(path,out,refs):
    s=Sheet(path)
    gone=[x for x in s.symbols() if x['ref'] in refs]; assert sorted(x['ref'] for x in gone)==sorted(refs),refs
    s.cut([(x['a'],x['e']) for x in gone]); print('  symbols taken out:',' '.join(refs))
    while True:
        syms=s.symbols(); pins={}
        for x in syms:
            for n,px,py in s.pins(x): pins.setdefault((px,py),[]).append(x)
        W=s.wires(); ends={}
        for a,e,p,q in W:
            for pt in (p,q): ends[pt]=ends.get(pt,0)+1
        labels=[]
        for kind in ('label','global_label','hierarchical_label'): labels+=s.points(kind)
        lab={pt for a,e,pt in labels}
        def onwire(pt):
            for a,e,p,q in W:
                if p[0]==q[0]==pt[0] and min(p[1],q[1])<pt[1]<max(p[1],q[1]): return True
                if p[1]==q[1]==pt[1] and min(p[0],q[0])<pt[0]<max(p[0],q[0]): return True
            return False
        cuts=[]
        for a,e,p,q in W:
            for pt in (p,q):
                others=ends[pt]-1+sum(1 for x in pins.get(pt,[]))+(1 if pt in lab else 0)+(1 if onwire(pt) else 0)
                if others==0: cuts.append((a,e,'wire %s-%s'%(p,q))); break
        for x in syms:
            if not x['lib'].startswith('power:'): continue
            pt=(r2(x['x']),r2(x['y']))
            if ends.get(pt,0)==0 and not onwire(pt) and len(pins.get(pt,[]))<=1: cuts.append((x['a'],x['e'],'power symbol %s (%s)'%(x['lib'],x['ref'])))
        for a,e,pt in labels:
            if ends.get(pt,0)==0 and not onwire(pt) and not pins.get(pt): cuts.append((a,e,'label at %s'%(pt,)))
        for a,e,pt in s.points('junction'):
            n=ends.get(pt,0)+len(pins.get(pt,[]))+(2 if onwire(pt) else 0)
            if n<3: cuts.append((a,e,'junction at %s'%(pt,)))
        if not cuts: break
        assert len(cuts)<=12,('more would go than a removed part can explain: stop and look',[w for a,e,w in cuts][:20])
        uniq={}
        for a,e,what in cuts: uniq[(a,e)]=what
        for what in uniq.values(): print('  taken out:',what)
        s.cut(list(uniq))
    s.tidy_cache(); s.save(out)
if __name__=='__main__':
    c=sys.argv[1]
    if c=='replace': replace(sys.argv[2],sys.argv[3],sys.argv[4],sys.argv[5],sys.argv[6],float(sys.argv[7]),float(sys.argv[8]))
    elif c=='remove': remove(sys.argv[2],sys.argv[3],sys.argv[4:])
