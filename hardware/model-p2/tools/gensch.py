"""Schematic generator: one hierarchical KiCad 10 schematic per board from a Design.
Style: every pin ends in a global label (or a no-connect); parts are grouped in titled blocks, two-pin parts in rows."""
import sys,os,uuid,math,copy
sys.path.insert(0,os.path.dirname(__file__))
import sx,symlib
from design import NC
NS=uuid.UUID('1f2e3d4c-5b6a-4978-8695-a4b3c2d1e0f9')
def U(*a): return str(uuid.uuid5(NS,'/'.join(str(x) for x in a)))
G=2.54
def snap(v): return round(v/1.27)*1.27
def q(s): return sx.qs(str(s))
FONT='(effects (font (size 1.27 1.27))%s)'
def rot_pt(px,py,r):
    r=int(r)%360
    if r==0: return (px,-py)
    if r==90: return (-py,-px)
    if r==180: return (-px,py)
    return (py,px)
PAPER={'A4':(297,210),'A3':(420,297),'A2':(594,420),'A1':(841,594)}
class Sheet:
    def __init__(s,design,name,fname,page,paper='A3'):
        s.d=design; s.name=name; s.fname=fname; s.page=page; s.paper=paper; s.items=[]; s.libs={}
        s.uuid=U(design.name,'sheetfile',fname); s.sym_uuid=U(design.name,'sheetsym',fname)
        s.root_uuid=U(design.name,'root'); s.path='/%s/%s'%(s.root_uuid,s.sym_uuid)
        s.W,s.H=PAPER[paper]; s.maxy=0
    def uselib(s,lib_id,sym):
        if lib_id not in s.libs: s.libs[lib_id]=sym
    def prop(s,name,val,x,y,hide=False,just='',ang=0):
        return '\t\t(property %s %s (at %.2f %.2f %d)%s (show_name no) (do_not_autoplace no) %s)'%(q(name),q(val),x,y,ang,' (hide yes)' if hide else '',FONT%((' (justify %s)'%just) if just else ''))
    def label(s,net,x,y,ang):
        just='right' if ang in (180,270) else 'left'
        s.items.append('\t(global_label %s (shape passive) (at %.2f %.2f %d) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify %s)) (uuid "%s")\n\t\t(property "Intersheetrefs" "${INTERSHEET_REFS}" (at 0 0 0) (hide yes) (show_name no) (do_not_autoplace no) (effects (font (size 1.27 1.27))))\n\t)'%(q(net),x,y,ang,just,U(s.d.name,s.fname,'gl',net,x,y)))
    def text(s,t,x,y,size=2.0,bold=False):
        s.items.append('\t(text %s (exclude_from_sim no) (at %.2f %.2f 0) (effects (font (size %.2f %.2f)%s) (justify left bottom)) (uuid "%s"))'%(q(t),x,y,size,size,' (bold yes)' if bold else '',U(s.d.name,s.fname,'t',t,x,y)))
    def place(s,comp,x,y,rot=0,unit=1):
        sym=comp.sym; s.uselib(comp.lib_id,sym)
        ps=[p for p in symlib.pins(sym) if p['unit'] in (0,unit)]
        nunits=len(symlib.units(sym))
        pts=[rot_pt(p['x'],p['y'],rot) for p in ps] or [(0,0)]
        x0=min(a for a,b in pts); x1=max(a for a,b in pts); y0=min(b for a,b in pts); y1=max(b for a,b in pts)
        ref=comp.ref
        L=['\t(symbol (lib_id %s) (at %.2f %.2f %d) (unit %d) (body_style 1) (exclude_from_sim no) (in_bom %s) (on_board yes) (in_pos_files %s) (dnp %s) (uuid "%s")'%(q(comp.lib_id),x,y,rot,unit,'yes' if comp.in_bom else 'no','yes' if comp.in_bom else 'no','yes' if comp.dnp else 'no',U(s.d.name,'sym',ref,unit))]
        small=len(ps)<=2 and nunits==1
        if small and len(ps)==2:
            fa=90 if rot in (90,270) else 0
            L.append(s.prop('Reference',ref,x,y-3.0,ang=fa)); L.append(s.prop('Value',comp.value,x,y+3.2,ang=fa))
        else:
            L.append(s.prop('Reference',ref,x+x0+2.54,y+y0-5.3,just='left')); L.append(s.prop('Value',comp.value,x+x0+2.54,y+y0-3.3,just='left'))
        L.append(s.prop('Footprint',comp.fp,x,y,hide=True)); L.append(s.prop('Datasheet','',x,y,hide=True)); L.append(s.prop('Description',comp.desc,x,y,hide=True))
        if comp.lcsc: L.append(s.prop('LCSC Part #',comp.lcsc,x,y,hide=True))
        for k,v in comp.fields.items(): L.append(s.prop(k,v,x,y,hide=True))
        for p in ps: L.append('\t\t(pin %s (uuid "%s"))'%(q(p['number']),U(s.d.name,'pin',ref,p['number'])))
        L.append('\t\t(instances (project %s (path %s (reference %s) (unit %d))))\n\t)'%(q(s.d.name),q(s.path),q(ref),unit))
        s.items.append('\n'.join(L))
        for p in ps:
            dx,dy=rot_pt(p['x'],p['y'],rot); X=x+dx; Y=y+dy
            net=comp.pins.get(p['number'])
            if net is None: continue
            if net==NC:
                s.items.append('\t(no_connect (at %.2f %.2f) (uuid "%s"))'%(X,Y,U(s.d.name,'nc',ref,p['number'])))
            else:
                ang=int(p['angle']+180+rot)%360
                s.label(net,X,Y,ang)
        s.maxy=max(s.maxy,y+y1)
        return (x+x0,y+y0,x+x1,y+y1)
    def flag(s,net,x,y):
        sym=symlib.get('power:PWR_FLAG'); s.uselib('power:PWR_FLAG',sym)
        n=len([i for i in s.items if 'power:PWR_FLAG' in i])+1
        ref='#FLG%s%02d'%(s.page,n)
        s.items.append('\t(symbol (lib_id "power:PWR_FLAG") (at %.2f %.2f 0) (unit 1) (body_style 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (in_pos_files yes) (dnp no) (uuid "%s")\n%s\n%s\n%s\n%s\n%s\n\t\t(pin "1" (uuid "%s"))\n\t\t(instances (project %s (path %s (reference %s) (unit 1))))\n\t)'%(x,y,U(s.d.name,'flg',net,s.fname),
            s.prop('Reference',ref,x,y-5,hide=True),s.prop('Value','PWR_FLAG',x,y-3.5),s.prop('Footprint','',x,y,hide=True),s.prop('Datasheet','',x,y,hide=True),s.prop('Description','',x,y,hide=True),U(s.d.name,'flgpin',net,s.fname),q(s.d.name),q(s.path),q(ref)))
        s.label(net,x,y,270)
    def render(s,titleblock):
        out=['(kicad_sch\n\t(version 20260306)\n\t(generator "eeschema")\n\t(generator_version "10.0")\n\t(uuid "%s")\n\t(paper "%s")'%(s.uuid,s.paper),titleblock,'\t(lib_symbols']
        for lid in sorted(s.libs): out.append('\t\t'+sx.dump(s.libs[lid],2))
        out.append('\t)')
        out+=s.items
        out.append('\t(embedded_fonts no)\n)\n')
        return '\n'.join(out)
def titleblock(d,sub,page,total):
    c=''.join('\n\t\t(comment %d %s)'%(i+1,q(t)) for i,t in enumerate(d.comments))
    return '\t(title_block\n\t\t(title %s)\n\t\t(date %s)\n\t\t(rev %s)\n\t\t(company "TwinOak")%s\n\t)'%(q(d.title+(' - '+sub if sub else '')),q(getattr(d,'date','2026-11-28')),q(d.rev),c)
def label_len(comp,side_pins):
    return max([len(str(comp.pins.get(p['number']) or '')) for p in side_pins]+[2])
def layout_sheet(sh,blocks,by_block):
    """flow layout: blocks stacked in columns"""
    d=sh.d; x0=20.32; y=25.4; colw=0; X=x0
    ROW=10.16; CELLW=66.04
    for b in blocks:
        comps=by_block.get(b,[])
        if not comps: continue
        def is_small(c):
            ps=symlib.pins(c.sym)
            if len(symlib.units(c.sym))!=1 or len(ps)>2: return False
            if len(ps)==2 and int(abs(ps[0]['angle']-ps[1]['angle']))%360!=180: return False
            return True
        big=[c for c in comps if not is_small(c)]
        small=[c for c in comps if c not in big]
        # estimate block height
        hs=[]
        for c in big:
            for u in symlib.units(c.sym):
                bb=symlib.bbox(c.sym,u); hs.append(bb[3]-bb[1]+12.7)
        nrow_cells=max(1,int((sh.W-2*x0)//CELLW))
        bh=10+ (max(hs) if hs else 0)
        sh.text(b,x0,snap(y),2.2,True)
        y+=7.62
        # big parts in a row, wrapping
        cx=x0; rowh=0; ytop=y
        for c in big:
            for u in symlib.units(c.sym):
                ps=[p for p in symlib.pins(c.sym) if p['unit'] in (0,u)]
                left=[p for p in ps if int(p['angle'])%360==0]; right=[p for p in ps if int(p['angle'])%360==180]
                bb=symlib.bbox(c.sym,u)
                lm=label_len(c,left)*1.25+6; rm=label_len(c,right)*1.25+6
                w=lm+(bb[2]-bb[0])+rm; h=(bb[3]-bb[1])+13
                up=[p for p in ps if int(p['angle'])%360==270]; dn=[p for p in ps if int(p['angle'])%360==90]
                if up: h+=label_len(c,up)*1.25+4
                if dn: h+=label_len(c,dn)*1.25+4
                if cx+w>sh.W-x0 and cx>x0:
                    cx=x0; ytop+=rowh+5; rowh=0
                px=snap(cx+lm-bb[0]); py=snap(ytop+7+(label_len(c,up)*1.25+4 if up else 0)+bb[3])
                sh.place(c,px,py,0,u)
                cx+=w+5; rowh=max(rowh,h)
        y=ytop+rowh+(6 if big else 0)
        # small parts table
        for i,c in enumerate(small):
            ps=symlib.pins(c.sym)
            col=i%nrow_cells; row=i//nrow_cells
            px=snap(x0+col*CELLW+CELLW/2); py=snap(y+row*ROW+5)
            rot=0
            if len(ps)==2 and abs(ps[0]['y']-ps[1]['y'])>abs(ps[0]['x']-ps[1]['x']): rot=90
            if len(ps)==1: px=snap(x0+col*CELLW+20)
            sh.place(c,px,py,rot,1)
        if small: y+=((len(small)-1)//nrow_cells+1)*ROW+6
        y+=4
    return y
def generate(d,sheets,outdir,paper='A3'):
    """sheets: [(title, filename, [blocks])]"""
    os.makedirs(outdir,exist_ok=True)
    by={}
    for r in d.order: by.setdefault(d.comps[r].block,[]).append(d.comps[r])
    assigned={b for _,_,bl in sheets for b in bl}
    assert set(by)<=assigned, set(by)-assigned
    root_uuid=U(d.name,'root'); total=len(sheets)+1
    # power flags: nets with power_in pins and no power_out
    nets=d.nets(); etype={}
    for r in d.order:
        c=d.comps[r]
        for p in symlib.pins(c.sym):
            n=c.pins.get(p['number'])
            if n and n!=NC: etype.setdefault(n,set()).add(p['etype'])
    flags=sorted(n for n,t in etype.items() if 'power_in' in t and 'power_out' not in t)
    made=[]
    for i,(title,fname,blocks) in enumerate(sheets):
        for pp in ('A3','A2','A1'):
            sh=Sheet(d,title,fname,str(i+2),pp)
            yend=layout_sheet(sh,blocks,by)
            if i==0 and flags:
                sh.text('Power flags (tell the rule check these nets are driven)',20.32,snap(yend+6),1.6,True)
                for k,n in enumerate(flags): sh.flag(n,snap(30+(k%14)*25.4),snap(yend+16+(k//14)*20))
                yend+=30+(len(flags)//14)*20
            if yend<=sh.H-14: break
        else: raise SystemExit('sheet %s too tall: %.0f'%(title,yend))
        print('   sheet',fname,pp,'used height %.0f of %.0f'%(yend,sh.H))
        open(os.path.join(outdir,fname),'w',encoding='utf-8').write(sh.render(titleblock(d,title,i+2,total)))
        made.append(sh)
    # root
    R=['(kicad_sch\n\t(version 20260306)\n\t(generator "eeschema")\n\t(generator_version "10.0")\n\t(uuid "%s")\n\t(paper "A4")'%root_uuid,titleblock(d,'',1,total),'\t(lib_symbols)']
    R.append('\t(text %s (exclude_from_sim no) (at 25.4 30.48 0) (effects (font (size 2.5 2.5) (bold yes)) (justify left bottom)) (uuid "%s"))'%(q(d.title),U(d.name,'roottitle')))
    for k,t in enumerate(d.comments+['Generated from tools/p2_design.py: every pin carries its net name as a global label; nets join by name across sheets.']):
        R.append('\t(text %s (exclude_from_sim no) (at 25.4 %.2f 0) (effects (font (size 1.5 1.5)) (justify left bottom)) (uuid "%s"))'%(q(t),38.1+k*5.08,U(d.name,'rootc',k)))
    for i,sh in enumerate(made):
        x=25.4+ (i%3)*81.28; y=71.12+(i//3)*40.64
        R.append('\t(sheet (at %.2f %.2f) (size 66.04 25.4) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (fields_autoplaced yes) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0)) (uuid "%s")\n\t\t(property "Sheetname" %s (at %.2f %.2f 0) (show_name no) (do_not_autoplace no) (effects (font (size 1.27 1.27)) (justify left bottom)))\n\t\t(property "Sheetfile" %s (at %.2f %.2f 0) (show_name no) (do_not_autoplace no) (effects (font (size 1.27 1.27)) (justify left top)))\n\t\t(instances (project %s (path "/%s" (page "%s"))))\n\t)'%(x,y,sh.sym_uuid,q(sh.name),x,y-0.7,q(sh.fname),x,y+26.2,q(d.name),root_uuid,sh.page))
    R.append('\t(sheet_instances (path "/" (page "1")))\n\t(embedded_fonts no)\n)\n')
    open(os.path.join(outdir,d.name+'.kicad_sch'),'w',encoding='utf-8').write('\n'.join(R))
    return made
def write_project(d,outdir,template_pro):
    import json
    pro=json.load(open(template_pro))
    pro['meta']['filename']=d.name+'.kicad_pro'
    pro['board']['design_settings']['rules']['min_resolved_spokes']=1   # header pins next to each other leave one spoke on the outer layers; the inner planes carry the rest
    # the SIM holder's 0.8 mm peg holes lie under the unfitted battery holder on the back (its courtyard covers almost the whole board)
    pro['board']['design_settings']['rule_severities']['npth_inside_courtyard']='warning'
    pro['board']['design_settings']['rules']['solder_mask_to_copper_clearance']=0.005   # set by Thomas in KiCad, 12 Dec 2026
    open(os.path.join(outdir,d.name+'.kicad_pro'),'w').write(json.dumps(pro,indent=2))
    open(os.path.join(outdir,'fp-lib-table'),'w').write('(fp_lib_table\n\t(version 7)\n\t(lib (name "TwinOak") (type "KiCad") (uri "${KIPRJMOD}/../lib/TwinOak.pretty") (options "") (descr "TwinOak shared footprints"))\n)\n')
    open(os.path.join(outdir,'sym-lib-table'),'w').write('(sym_lib_table\n\t(version 7)\n\t(lib (name "TwinOak") (type "KiCad") (uri "${KIPRJMOD}/../lib/TwinOak.kicad_sym") (options "") (descr "TwinOak shared symbols"))\n)\n')
