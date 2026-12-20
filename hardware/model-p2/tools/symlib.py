"""Symbol sources: KiCad stock libraries, TwinOak library, and symbols cached inside existing schematics."""
import os,copy,sys
sys.path.insert(0,os.path.dirname(__file__))
import sx
KSYM='/usr/share/kicad/symbols' if os.path.exists('/work/p2') else '/opt/kc/root/usr/share/kicad/symbols'
_cache={}
def _load_file(path):
    if path not in _cache:
        root=sx.parse(open(path,encoding='utf-8').read())
        _cache[path]={s[1]:s for s in sx.find(root,'symbol')}
    return _cache[path]
def _load_sch_cache(path):
    key='SCH:'+path
    if key not in _cache:
        root=sx.parse(open(path,encoding='utf-8').read())
        _cache[key]={s[1]:s for s in sx.find(sx.first(root,'lib_symbols'),'symbol')}
    return _cache[key]
def _flatten(lib,name):
    s=lib[name]
    ext=sx.first(s,'extends')
    if not ext: return copy.deepcopy(s)
    parent=_flatten(lib,ext[1])
    out=copy.deepcopy(parent)
    out[1]=sx.Q(name)
    pname=ext[1]
    # rename unit sub-symbols
    for sub in sx.find(out,'symbol'):
        sub[1]=sx.Q(name+sub[1][len(pname):])
    # override properties
    for p in sx.find(s,'property'):
        q=sx.prop(out,p[1])
        if q: q[2]=p[2]
        else: out.append(copy.deepcopy(p))
    return out
def get(lib_id, extra=None):
    """lib_id 'Lib:Name'. extra: {libname: path} for non-stock libs; path may be .kicad_sym or a .kicad_sch (cached symbols)."""
    lib,name=lib_id.split(':',1)
    if extra and lib in extra:
        p=extra[lib]
        if p.endswith('.kicad_sch'):
            d=_load_sch_cache(p); s=copy.deepcopy(d[lib_id]); 
            # cached symbols are named 'Lib:Name' with sub-symbols 'Name_u_s'
            return s
        d=_load_file(p)
    else:
        d=_load_file(os.path.join(KSYM,lib+'.kicad_sym'))
    s=_flatten(d,name)
    s[1]=sx.Q(lib_id)
    return s
def pins(sym):
    """-> list of dict(number,name,x,y,angle,length,unit,etype)"""
    out=[]
    for sub in sx.find(sym,'symbol'):
        parts=sub[1].rsplit('_',2)
        unit=int(parts[1])
        for p in sx.find(sub,'pin'):
            at=sx.first(p,'at')
            out.append(dict(number=str(sx.first(p,'number')[1]),name=str(sx.first(p,'name')[1]),x=float(at[1]),y=float(at[2]),angle=float(at[3]) if len(at)>3 else 0.0,length=float(sx.first(p,'length')[1]),unit=unit,etype=p[1],hide=any(x=='hide' or (isinstance(x,list) and x[0]=='hide' and x[1]=='yes') for x in p)))
    return out
def units(sym):
    return sorted({int(sub[1].rsplit('_',2)[1]) for sub in sx.find(sym,'symbol')}-{0}) or [1]
def bbox(sym,unit=1):
    xs=[];ys=[]
    for p in pins(sym):
        if p['unit'] in (0,unit): xs.append(p['x']); ys.append(p['y'])
    return (min(xs),min(ys),max(xs),max(ys)) if xs else (0,0,0,0)
def body_bbox(sym,unit=1):
    """extent of the drawn body (rectangles, circles, polylines, arcs) in library coordinates (y up)"""
    xs=[];ys=[]
    for sub in sx.find(sym,'symbol'):
        u=int(sub[1].rsplit('_',2)[1])
        if u not in (0,unit): continue
        for g in sub:
            if not isinstance(g,list) or not g: continue
            k=g[0]
            if k=='rectangle':
                for t in ('start','end'):
                    a=sx.first(g,t); xs.append(float(a[1])); ys.append(float(a[2]))
            elif k=='circle':
                c=sx.first(g,'center'); r=float(sx.first(g,'radius')[1])
                xs+=[float(c[1])-r,float(c[1])+r]; ys+=[float(c[2])-r,float(c[2])+r]
            elif k in ('polyline','bezier'):
                for p in sx.find(sx.first(g,'pts'),'xy'): xs.append(float(p[1])); ys.append(float(p[2]))
            elif k=='arc':
                for t in ('start','mid','end'):
                    a=sx.first(g,t)
                    if a: xs.append(float(a[1])); ys.append(float(a[2]))
    return (min(xs),min(ys),max(xs),max(ys)) if xs else bbox(sym,unit)
