"""copygroup.py: give one group of symbols in a saved schematic sheet the drawing of another group, for two copies of
the same circuit (the two battery packs). Byte for byte otherwise; the sheet's line endings are kept.

  copygroup.py <sheet> <out> --map A1=B1 A2=B2 ... --from X0 Y0 X1 Y1 --to X0 Y0 X1 Y1 --dx DX --dy DY
               [--rename OLD=NEW ...] [--skip X,Y ...] [--source <sheet of group A>]

  --map      symbol pairs: the B symbol takes the symbol drawing (library link), place, rotation, mirroring and field
             placement of the A symbol,
             moved by DX, DY (for symbols with several units, unit by unit). B keeps its designator, value, fields,
             identifier and link to the board.
  --from     the box around group A: wires, junctions, no-connect flags, labels and power symbols that lie wholly
             inside it are drawn again, moved by DX, DY, with new identifiers
  --to       the box around group B: wires, junctions, no-connect flags, labels and power symbols wholly inside it
             are taken out first. Any other symbol inside it, or any wire that crosses its edge, stops the script.
  --rename   label texts that change in the copy (whole text, or a prefix ending in '_')
  --skip     items of group A at X,Y that are not to be copied (a stray no-connect flag, say)
  --keep     symbols in the target box that are not in group B and stay where they are (their wires there go:
             connect them again afterwards)
  --source   group A is on another sheet (the same circuit on two sheets): its drawing comes from there, and the
             library cache entries the copy uses are taken over from there. --rename also renames power symbols.
Check the result with chkrepo.py: the netlist must not change."""
import sys,re,uuid
def blocks(t):
    """top-level items of the sheet: (start, end, kind, text)"""
    out=[]
    for m in re.finditer(r'\n\t\((symbol|wire|junction|label|global_label|hierarchical_label|no_connect|text|bus|bus_entry|sheet|rectangle|polyline)\b',t):
        s=m.start()+1
        first=t[s:t.index('\n',s)]
        e=t.index('\n',s)+1 if first.count('(')==first.count(')') else t.index('\n\t)\n',s)+4
        out.append((s,e,m.group(1),t[s:e]))
    return out
def points(kind,blk):
    if kind in ('wire','bus','polyline'):
        return [tuple(map(float,p)) for p in re.findall(r'\(xy ([-0-9.]+) ([-0-9.]+)\)',blk)]
    a=re.search(r'\n\t\t\(at ([-0-9.]+) ([-0-9.]+)',blk) or re.search(r'\(at ([-0-9.]+) ([-0-9.]+)',blk)
    return [(float(a.group(1)),float(a.group(2)))] if a else []
def inside(pts,b): return bool(pts) and all(b[0]-1e-6<=x<=b[2]+1e-6 and b[1]-1e-6<=y<=b[3]+1e-6 for x,y in pts)
def crosses(pts,b): return any(b[0]<=x<=b[2] and b[1]<=y<=b[3] for x,y in pts) and not inside(pts,b)
def num(v):
    s=('%.4f'%v).rstrip('0').rstrip('.'); return '0' if s in ('-0','') else s
def shift(blk,dx,dy):
    blk=re.sub(r'\(at ([-0-9.]+) ([-0-9.]+)( [-0-9.]+)?\)',lambda m:'(at %s %s%s)'%(num(float(m.group(1))+dx),num(float(m.group(2))+dy),m.group(3) or ''),blk)
    return re.sub(r'\(xy ([-0-9.]+) ([-0-9.]+)\)',lambda m:'(xy %s %s)'%(num(float(m.group(1))+dx),num(float(m.group(2))+dy)),blk)
def newids(blk,salt):
    return re.sub(r'\(uuid "([^"]+)"\)',lambda m:'(uuid "%s")'%uuid.uuid5(uuid.UUID(m.group(1)),salt),blk)
def symkey(blk):
    ref=re.search(r'\(property "Reference" "([^"]+)"',blk).group(1); unit=int(re.search(r'\n\t\t\(unit (\d+)\)',blk).group(1)); return ref,unit
def props(blk):
    """name -> (start, end) of each property block of a symbol"""
    out={}
    for m in re.finditer(r'\n\t\t\(property "([^"]+)" "',blk):
        s=m.start()+1; e=blk.index('\n\t\t)\n',s)+5; out[m.group(1)]=(s,e)
    return out
def cache_entries(t):
    """name -> text of each symbol in the sheet's library cache"""
    out={}; i=t.index('\n\t(lib_symbols'); j=t.index('\n\t)\n',i)
    for m in re.finditer(r'\n\t\t\(symbol "([^"]+)"\n',t[i:j]):
        s=i+m.start()+1; e=t.index('\n\t\t)\n',s)+5; out[m.group(1)]=(s,e,t[s:e])
    return out
def run(src,out,pairs,box_a,box_b,dx,dy,renames,skips,source=None,keep=()):
    raw=open(src,'rb').read(); crlf=b'\r\n' in raw; t=raw.decode('utf-8').replace('\r\n','\n')
    st=open(source,'rb').read().decode('utf-8').replace('\r\n','\n') if source else t   # the sheet group A is drawn on
    B=blocks(t); BS=blocks(st) if source else B; amap=dict(pairs)
    syms={}
    for s,e,k,blk in B:
        if k=='symbol': syms.setdefault(symkey(blk),[]).append(('B',s,e,blk))
    for s,e,k,blk in BS:
        if k=='symbol' and symkey(blk)[0] in amap: syms.setdefault(symkey(blk),[]).append(('A',s,e,blk))
    need=set()                                   # library cache entries the copied drawing uses
    def is_power(blk): return '(lib_id "power:' in blk
    def ref_of(blk): return symkey(blk)[0]
    # check box B: only group-B symbols, power symbols and drawing; nothing crossing its edge
    bset=set(amap.values()); aset=set(amap)
    for s,e,k,blk in B:
        pts=points(k,blk)
        if k=='symbol' and inside(pts,box_b) and not is_power(blk): assert ref_of(blk) in bset or ref_of(blk) in keep,('a symbol of another circuit in the target box',ref_of(blk))
        if k in ('wire','bus'): assert not crosses(pts,box_b),('a wire crosses the edge of the target box',pts)
    for s,e,k,blk in BS:
        pts=points(k,blk)
        if k=='symbol' and inside(pts,box_a) and not is_power(blk): assert ref_of(blk) in aset,('a symbol of another circuit in the source box',ref_of(blk))
        if k in ('wire','bus'): assert not crosses(pts,box_a),('a wire crosses the edge of the source box',pts)
    # 1) group B's symbols take group A's drawing
    edits=[]
    for a,b in pairs:
        for (ref,unit),lst in list(syms.items()):
            if ref!=a: continue
            la_=[x for x in lst if x[0]=='A']; assert len(la_)==1,(a,unit); _,sa,ea,ba=la_[0]
            tb=[x for x in syms[(b,unit)] if x[0]=='B']; assert len(tb)==1,(b,unit); _,sb,eb,bb=tb[0]
            need.add(re.search(r'\(lib_name "([^"]+)"\)',ba).group(1) if '(lib_name "' in ba.split('(unit ')[0] else re.search(r'\(lib_id "([^"]+)"\)',ba).group(1))
            # the head of the symbol: library link (and lib_name of a symbol edited in the sheet), place, mirroring
            ha=ba[:ba.index('\n\t\t(unit ')]; hb=bb[:bb.index('\n\t\t(unit ')]
            nb=shift(ha,dx,dy)+bb[len(hb):]
            if re.search(r'\(lib_(?:name|id) [^\n]*',ha).group(0)!=re.search(r'\(lib_(?:name|id) [^\n]*',hb).group(0): print('  %s takes the symbol of %s'%(b,a))
            pa=props(ba); pb=props(nb)
            for name,(s,e) in sorted(pb.items(),key=lambda kv:-kv[1][0]):
                if name not in pa: continue
                blk_a=ba[pa[name][0]:pa[name][1]]; val_b=re.match(r'\t\t\(property "[^"]+" "((?:[^"\\]|\\.)*)"',nb[s:e]).group(1)
                blk_a=re.sub(r'^(\t\t\(property "[^"]+" )"(?:[^"\\]|\\.)*"',lambda m:m.group(1)+'"'+val_b+'"',blk_a,count=1)
                nb=nb[:s]+shift(blk_a,dx,dy)+nb[e:]
            edits.append((sb,eb,nb))
    # 2) group B's wires, junctions, flags, labels and power symbols go
    cut=[(s,e) for s,e,k,blk in B if k in ('wire','junction','no_connect','label','global_label','hierarchical_label','bus','bus_entry') and inside(points(k,blk),box_b)]
    cut+=[(s,e) for s,e,k,blk in B if k=='symbol' and is_power(blk) and inside(points(k,blk),box_b)]
    # 3) group A's drawn again, moved, renamed, new identifiers; power symbols numbered on
    pwr=[int(x) for x in re.findall(r'\(property "Reference" "#PWR0*(\d+)"',t)]; nxt=max(pwr)+1 if pwr else 1
    new=[]
    for s,e,k,blk in BS:
        pts=points(k,blk)
        if not inside(pts,box_a) or any(abs(pts[0][0]-x)<1e-3 and abs(pts[0][1]-y)<1e-3 for x,y in skips): continue
        if k in ('wire','junction','no_connect','label','global_label','hierarchical_label','bus','bus_entry') or (k=='symbol' and is_power(blk)):
            c=shift(newids(blk,'copygroup'),dx,dy)
            if k in ('label','global_label','hierarchical_label'):
                name=re.match(r'\t\((?:label|global_label|hierarchical_label) "([^"]*)"',c).group(1); nn=name
                for o,n in renames:
                    if name==o: nn=n
                    elif o.endswith('_') and name.startswith(o): nn=n+name[len(o):]
                c=c.replace('"%s"'%name,'"%s"'%nn,1)
            if k=='symbol':
                old=re.search(r'\(property "Reference" "(#PWR\d+)"',c).group(1); newref='#PWR0%d'%nxt; nxt+=1
                c=c.replace('"%s"'%old,'"%s"'%newref)
                v=re.search(r'\(property "Value" "([^"]*)"',c).group(1)
                for o_,n_ in renames:
                    if v==o_: c=c.replace('(property "Value" "%s"'%v,'(property "Value" "%s"'%n_,1)
                need.add(re.search(r'\(lib_id "([^"]+)"\)',c).group(1))
                if source:      # the instance path is the target sheet's
                    tp=re.search(r'\(path "(/[^"]*)"',[b_ for _,_,k_,b_ in B if k_=='symbol'][0]).group(1)
                    c=re.sub(r'\(path "/[^"]*"',lambda m:'(path "%s"'%tp,c)
            new.append(c)
    # apply: edits and cuts by position, the new items before the sheet's closing part
    spans=[(s,e,nb) for s,e,nb in edits]+[(s,e,'') for s,e in cut]
    for s,e,rep in sorted(spans,key=lambda x:-x[0]): t=t[:s]+rep+t[e:]
    for key in ('\n\t(sheet_instances','\n\t(embedded_fonts'):
        if key in t: anchor=t.index(key)+1; break
    else: anchor=t.rindex('\n)')+1                    # the sheet's closing bracket
    t=t[:anchor]+''.join(new)+t[anchor:]
    if source:
        # the library cache: what the copied drawing uses must be in the target sheet, as it is in the source sheet
        ca=cache_entries(st)
        for name in sorted(need):
            ct=cache_entries(t)
            if name in ct and ct[name][2]==ca[name][2]: continue
            if name in ct:
                s_,e_,_=ct[name]; t=t[:s_]+ca[name][2]+t[e_:]; print('  library cache: %s replaced by the source sheet\'s'%name)
            else:
                j=t.index('\n\t)\n',t.index('\n\t(lib_symbols'))+1; t=t[:j]+ca[name][2]+t[j:]; print('  library cache: %s added'%name)
    if crlf: t=t.replace('\n','\r\n')
    open(out,'wb').write(t.encode('utf-8'))
    print('  %d symbol units moved, %d items of group B taken out, %d items of group A drawn again'%(len(edits),len(cut),len(new)))
if __name__=='__main__':
    a=sys.argv[3:]; i=0; pairs=[]; ren=[]; sk=[]; kp=[]; fa=tb=None; dx=dy=0.0; cur=None; source=None
    while i<len(a):
        x=a[i]
        if x=='--map': cur=pairs
        elif x=='--rename': cur=ren
        elif x=='--skip': cur=sk
        elif x=='--keep': cur=kp
        elif x=='--from': fa=tuple(map(float,a[i+1:i+5])); i+=4; cur=None
        elif x=='--to': tb=tuple(map(float,a[i+1:i+5])); i+=4; cur=None
        elif x=='--dx': dx=float(a[i+1]); i+=1; cur=None
        elif x=='--dy': dy=float(a[i+1]); i+=1; cur=None
        elif x=='--source': source=a[i+1]; i+=1; cur=None
        elif cur is sk: cur.append(tuple(map(float,x.split(','))))
        elif cur is kp: cur.append(x)
        else: cur.append(tuple(x.split('=')))
        i+=1
    run(sys.argv[1],sys.argv[2],pairs,fa,tb,dx,dy,ren,sk,source,kp)
