"""sheetkit.py: text edits on schematic sheets that KiCad has saved (used by p2m_sch.py).

Works on the sheet's text with LF line ends; Sheet.save() writes LF. What is not named stays as it is. The same
kind of edit as sheetedit.py (whose geometry this uses for remove()), gathered in one class: take symbols out with
what then leads nowhere, copy a symbol of the sheet to another place under a new designator, put a library symbol on
the sheet, wires, junctions, global labels, power symbols, no-connect marks, texts, and the instance path of every
symbol for another project."""
import os,re,sys,uuid,tempfile
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sheetedit,rails
NS=uuid.UUID('6b1f0e1c-2f7d-4c51-9a55-7e1d4a0c5e21')
def U(*k): return str(uuid.uuid5(NS,' '.join(map(str,k))))
def num(v):
    s=('%.4f'%v).rstrip('0').rstrip('.'); return '0' if s in ('-0','') else s
class Sheet:
    def __init__(s,f,tag=None):
        s.f=f; s.t=open(f,'rb').read().decode('utf-8').replace('\r\n','\n'); s.tag=tag or os.path.basename(f); s.npwr=None
    def save(s,f=None): open(f or s.f,'wb').write(s.t.encode('utf-8'))
    # ---------------------------------------------------------------- finding
    def blocks(s,kind):
        for m in re.finditer(r'\n\t\(%s\b'%kind,s.t):
            a=m.start()+1; yield a,s.t.index('\n\t)\n',a)+4
    def sym(s,ref):
        for a,b in s.blocks('symbol'):
            if re.search(r'\(property "Reference" "%s"\n'%re.escape(ref),s.t[a:b]): return a,b
        raise KeyError(ref)
    def has(s,ref):
        try: s.sym(ref); return True
        except KeyError: return False
    def template(s,ref): a,b=s.sym(ref); return s.t[a:b]
    def cut(s,a,b): s.t=s.t[:a]+s.t[b:]
    def add(s,txt): j=s.t.rindex('\n)')+1; s.t=s.t[:j]+txt+s.t[j:]
    # ---------------------------------------------------------------- taking out
    def remove(s,refs,limit=400):
        """symbols out, and what then leads nowhere (sheetedit.py's rule, without its limit of twelve a round)"""
        tmp=tempfile.mktemp(suffix='.kicad_sch'); open(tmp,'wb').write(s.t.encode('utf-8'))
        q=sheetedit.Sheet(tmp); q.path=s.f; r2=sheetedit.r2
        gone=[x for x in q.symbols() if x['ref'] in refs]; assert sorted(x['ref'] for x in gone)==sorted(refs),sorted(set(refs)-{x['ref'] for x in gone})
        q.cut([(x['a'],x['e']) for x in gone]); n=0
        while True:
            syms=q.symbols(); pins={}
            for x in syms:
                for nn,px,py in q.pins(x): pins.setdefault((px,py),[]).append(x)
            W=q.wires(); ends={}
            for a,e,p,pp in W:
                for pt in (p,pp): ends[pt]=ends.get(pt,0)+1
            labels=[]
            for kind in ('label','global_label','hierarchical_label'): labels+=q.points(kind)
            lab={pt for a,e,pt in labels}
            def onwire(pt):
                for a,e,p,pp in W:
                    if p[0]==pp[0]==pt[0] and min(p[1],pp[1])<pt[1]<max(p[1],pp[1]): return True
                    if p[1]==pp[1]==pt[1] and min(p[0],pp[0])<pt[0]<max(p[0],pp[0]): return True
                return False
            cuts={}
            for a,e,p,pp in W:
                for pt in (p,pp):
                    if ends[pt]-1+len(pins.get(pt,[]))+(1 if pt in lab else 0)+(1 if onwire(pt) else 0)==0: cuts[(a,e)]=1; break
            for x in syms:
                if not x['lib'].startswith('power:'): continue
                pt=(r2(x['x']),r2(x['y']))
                if ends.get(pt,0)==0 and not onwire(pt) and len(pins.get(pt,[]))<=1: cuts[(x['a'],x['e'])]=1
            for a,e,pt in labels:
                if ends.get(pt,0)==0 and not onwire(pt) and not pins.get(pt): cuts[(a,e)]=1
            for a,e,pt in q.points('junction'):
                if ends.get(pt,0)+len(pins.get(pt,[]))+(2 if onwire(pt) else 0)<3: cuts[(a,e)]=1
            for a,e,pt in q.points('no_connect'):
                if not pins.get(pt) and ends.get(pt,0)==0: cuts[(a,e)]=1
            if not cuts: break
            n+=len(cuts); assert n<=limit,'more would go than expected'
            q.cut(list(cuts))
        q.tidy_cache(); s.t=q.text(); os.remove(tmp); return n
    def del_wire(s,x1,y1,x2,y2):
        for p in ((x1,y1,x2,y2),(x2,y2,x1,y1)):
            k='(xy %s %s) (xy %s %s)'%tuple(map(num,p))
            for a,b in s.blocks('wire'):
                if k in s.t[a:b]: s.cut(a,b); return
        raise KeyError(('wire',x1,y1,x2,y2))
    def del_at(s,kind,x,y,must=True):
        for a,b in s.blocks(kind):
            if re.search(r'\n\t\t\(at %s %s[ )]'%(re.escape(num(x)),re.escape(num(y))),s.t[a:b]): s.cut(a,b); return True
        if must: raise KeyError((kind,x,y))
        return False
    def del_text(s,start):
        for a,b in s.blocks('text'):
            if s.t[a:b].startswith('\t(text "%s'%start): s.cut(a,b); return
        raise KeyError(('text',start))
    def set_text(s,start,new):
        for a,b in s.blocks('text'):
            if s.t[a:b].startswith('\t(text "%s'%start):
                s.t=s.t[:a]+re.sub(r'^\t\(text "[^"]*"',lambda m:'\t(text "%s"'%new,s.t[a:b],count=1)+s.t[b:]; return
        raise KeyError(('text',start))
    # ---------------------------------------------------------------- drawing
    def wire(s,*pts):
        """a wire through the points, one piece between each two"""
        for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
            s.add('\t(wire\n\t\t(pts\n\t\t\t(xy %s %s) (xy %s %s)\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n\t\t(uuid "%s")\n\t)\n'%(num(x1),num(y1),num(x2),num(y2),U('w',s.tag,x1,y1,x2,y2)))
    def junction(s,x,y):
        s.add('\t(junction\n\t\t(at %s %s)\n\t\t(diameter 0)\n\t\t(color 0 0 0 0)\n\t\t(uuid "%s")\n\t)\n'%(num(x),num(y),U('j',s.tag,x,y)))
    def nc(s,x,y):
        s.add('\t(no_connect\n\t\t(at %s %s)\n\t\t(uuid "%s")\n\t)\n'%(num(x),num(y),U('nc',s.tag,x,y)))
    def glabel(s,name,x,y,ang,shape='passive'):
        j='left' if ang in (0,90) else 'right'
        s.add(('\t(global_label "%s"\n\t\t(shape %s)\n\t\t(at %s %s %d)\n\t\t(fields_autoplaced yes)\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n'
               '\t\t\t)\n\t\t\t(justify %s)\n\t\t)\n\t\t(uuid "%s")\n\t\t(property "Intersheetrefs" "${INTERSHEET_REFS}"\n\t\t\t(at %s %s 0)\n\t\t\t(hide yes)\n'
               '\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no)\n\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n\t\t\t\t(justify %s)\n\t\t\t)\n\t\t)\n\t)\n')
              %(name,shape,num(x),num(y),ang,j,U('gl',s.tag,name,x,y),num(x),num(y),j))
    def move_label(s,x,y,dx,dy):
        for a,b in s.blocks('global_label'):
            blk=s.t[a:b]
            if re.search(r'\n\t\t\(at %s %s '%(re.escape(num(x)),re.escape(num(y))),blk):
                blk=re.sub(r'(\n\t\t\t?\(at )([-0-9.]+) ([-0-9.]+)',lambda m:m.group(1)+num(float(m.group(2))+dx)+' '+num(float(m.group(3))+dy),blk)
                s.t=s.t[:a]+blk+s.t[b:]; return
        raise KeyError(('label',x,y))
    def rename_labels(s,m):
        for old,new in m.items():
            k='\t(global_label "%s"\n'%old; assert k in s.t,old
            s.t=s.t.replace(k,'\t(global_label "%s"\n'%new)
    def text(s,txt,x,y,size=1.27,bold=False):
        s.add('\t(text "%s"\n\t\t(exclude_from_sim no)\n\t\t(at %s %s 0)\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size %s %s)\n%s\t\t\t)\n\t\t\t(justify left bottom)\n\t\t)\n\t\t(uuid "%s")\n\t)\n'
              %(txt,num(x),num(y),num(size),num(size),'\t\t\t\t(bold yes)\n' if bold else '',U('text',s.tag,x,y)))
    def title(s,txt,x,y): s.text(txt,x,y,2.2,True)
    def power(s,name,x,y,rot=0):
        """power symbol: GND, PWR_FLAG, or a rail (drawn as power:VCC with the rail's name)"""
        if s.npwr is None: s.npwr=max([0]+[int(v) for v in re.findall(r'"#(?:PWR|FLG)0*(\d+)"',s.t)])+1
        kind=name if name in ('GND','PWR_FLAG') else 'VCC'
        s.t=rails.add_power(s.t,kind,name,x,y,rot,'%s %s %s %s'%(s.tag,name,x,y),('#FLG0%d' if name=='PWR_FLAG' else '#PWR0%d')%s.npwr); s.npwr+=1
    def flag(s,rail,x,y):
        """PWR_FLAG above, the rail under it"""
        s.power('PWR_FLAG',x,y); s.wire((x,y),(x,y+2.54)); s.power(rail,x,y+2.54,0 if rail=='GND' else 180)
    # ---------------------------------------------------------------- symbols
    def setprop(s,ref,name,val):
        a,b=s.sym(ref); blk=s.t[a:b]; k='(property "%s" "'%name; assert blk.count(k)==1,(ref,name)
        s.t=s.t[:a]+re.sub(re.escape(k)+r'[^"]*"',lambda m:k+val+'"',blk,count=1)+s.t[b:]
    def set_flags(s,ref,**kw):
        a,b=s.sym(ref); blk=s.t[a:b]
        for k,v in kw.items(): blk,c=re.subn(r'\n\t\t\(%s (yes|no)\)'%k,'\n\t\t(%s %s)'%(k,v),blk,count=1); assert c==1,(ref,k)
        s.t=s.t[:a]+blk+s.t[b:]
    def func(s,ref,val,dy=3.82):
        """the field Function: set, or added one line beyond the value and drawn like it"""
        a,b=s.sym(ref); blk=s.t[a:b]
        if '(property "Function" "' in blk: s.setprop(ref,'Function',val); return
        m=re.search(r'\t\t\(property "Value" "[^"]*"\n\t\t\t\(at ([-0-9.]+) ([-0-9.]+) ([-0-9.]+)\)\n(?:\t\t\t[^\n]*\n)*?\t\t\)\n',blk)
        p=re.sub(r'\(property "Value" "[^"]*"','(property "Function" "%s"'%val,m.group(0),count=1)
        p=p.replace('(at %s %s %s)'%m.groups(),'(at %s %s %s)'%(m.group(1),num(float(m.group(2))+dy),m.group(3)),1)
        j=blk.index('\t\t(pin "'); s.t=s.t[:a]+blk[:j]+p+blk[j:]+s.t[b:]
    def shift(s,ref,dx,dy):
        a,b=s.sym(ref); blk=s.t[a:b]
        blk=re.sub(r'(\n\t\t\t?\(at )([-0-9.]+) ([-0-9.]+)',lambda m:m.group(1)+num(float(m.group(2))+dx)+' '+num(float(m.group(3))+dy),blk)
        s.t=s.t[:a]+blk+s.t[b:]
    def clone(s,tpl,src,ref,x,y,value=None,lcsc=None,fn=None,footprint=None):
        """tpl: a symbol's text (Sheet.template); a copy of it at x, y as ref"""
        blk=re.sub(r'\(uuid "([^"]+)"\)',lambda m:'(uuid "%s")'%U(s.tag,ref,m.group(1)),tpl)
        assert blk.count('"%s"'%src)==2,(src,blk.count('"%s"'%src))
        blk=blk.replace('"%s"'%src,'"%s"'%ref)
        sx,sy=map(float,re.search(r'\n\t\t\(at ([-0-9.]+) ([-0-9.]+) ',blk).groups())
        s.add(blk); s.shift(ref,x-sx,y-sy)
        if value: s.setprop(ref,'Value',value)
        if lcsc is not None: s.setprop(ref,'LCSC Part #',lcsc)
        if footprint: s.setprop(ref,'Footprint',footprint)
        if fn is not None: s.func(ref,fn)
    def place(s,lib_id,ref,x,y,value,footprint,pins,fields=(),shown=(),desc='',rot=0):
        """a library symbol on the sheet. fields: (name, value) hidden at the origin; shown: (name, value, dx, dy, justify)"""
        def prop(name,val,px,py,hide,just=None):
            return ('\t\t(property "%s" "%s"\n\t\t\t(at %s %s 0)\n%s\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no)\n\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n%s\t\t\t)\n\t\t)\n'
                    %(name,val,num(px),num(py),'\t\t\t(hide yes)\n' if hide else '','\t\t\t\t(justify %s)\n'%just if just else ''))
        u=U(s.tag,'sym',ref)
        t=('\t(symbol\n\t\t(lib_id "%s")\n\t\t(at %s %s %d)\n\t\t(unit 1)\n\t\t(body_style 1)\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n'
           '\t\t(in_pos_files yes)\n\t\t(dnp no)\n\t\t(uuid "%s")\n'%(lib_id,num(x),num(y),rot,u))
        sh={k:(v,dx,dy,j) for k,v,dx,dy,j in shown}
        for name,val in (('Reference',ref),('Value',value)):
            v,dx,dy,j=sh.pop(name); t+=prop(name,val,x+dx,y+dy,False,j)
        t+=prop('Footprint',footprint,x,y,True)+prop('Datasheet','',x,y,True)+prop('Description',desc,x,y,True)
        for name,val in fields: t+=prop(name,val,x,y,True)
        for name,(v,dx,dy,j) in sh.items(): t+=prop(name,v,x+dx,y+dy,False,j)
        for p in pins: t+='\t\t(pin "%s"\n\t\t\t(uuid "%s")\n\t\t)\n'%(p,U(u,'pin',p))
        t+='\t\t(instances\n\t\t\t(project "x"\n\t\t\t\t(path "/x"\n\t\t\t\t\t(reference "%s")\n\t\t\t\t\t(unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n'%ref
        s.add(t)
    def cache(s,lib_id,src_text):
        """put a library symbol into the sheet's cache: src_text is a library file or another sheet that has it"""
        if '\n\t\t(symbol "%s"\n'%lib_id in s.t: return
        name=lib_id.split(':')[1]
        m=re.search(r'\n\t\t\(symbol "%s"\n'%re.escape(lib_id),src_text)
        if m:
            e=src_text.index('\n\t\t)\n',m.start()+1)+5; blk=src_text[m.start()+1:e]
        else:
            m=re.search(r'\n\t\(symbol "%s"\n'%re.escape(name),src_text); assert m,lib_id
            e=src_text.index('\n\t)\n',m.start()+1)+4
            blk='\n'.join('\t'+l if l else l for l in src_text[m.start()+1:e].split('\n')).replace('(symbol "%s"'%name,'(symbol "%s"'%lib_id,1)
        j=s.t.index('\n\t)\n',s.t.index('(lib_symbols'))+1
        s.t=s.t[:j]+blk+s.t[j:]
    # ---------------------------------------------------------------- the sheet in another project
    def retarget(s,project,path):
        s.t,c=re.subn(r'\(instances\n\t\t\t\(project "[^"]*"\n\t\t\t\t\(path "[^"]*"','(instances\n\t\t\t(project "%s"\n\t\t\t\t(path "%s"'%(project,path),s.t); return c
    def title_block(s,title,date,rev,comments):
        a=s.t.index('\t(title_block\n'); b=s.t.index('\n\t)\n',a)+4
        t='\t(title_block\n\t\t(title "%s")\n\t\t(date "%s")\n\t\t(rev "%s")\n\t\t(company "TwinOak")\n'%(title,date,rev)
        for i,c in enumerate(comments): t+='\t\t(comment %d "%s")\n'%(i+1,c)
        s.t=s.t[:a]+t+'\t)\n'+s.t[b:]
