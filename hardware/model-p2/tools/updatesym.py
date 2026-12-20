"""updatesym.py <sheet.kicad_sch> <out> REF [REF ...]: bring the named symbols of a schematic sheet that KiCad has saved
up to the design (p2_design.py): the value, the footprint, and the fields (LCSC Part #, Note, Function ...). Byte for byte: nothing
else in the file changes, line endings included. The sheet's counterpart of updatefp.py, for a sheet that is not to go
through build_sch.py again (that writes the generator's layout over whatever was moved in KiCad).

A field the symbol has gets the design's text and stays where it is. A field it does not have yet is added after its
last field: "Function" (what the part is for) visible, one line beyond the value and set like the value; any other
one hidden at the symbol, like the footprint field. The fitted flag is fitted.py's."""
import sys,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import p2_design
SHOWN=('Function',)
def num(v):
    s=('%.4f'%v).rstrip('0').rstrip('.'); return '0' if s in ('-0','') else s
def run(src,out,refs):
    d=p2_design.repeater(); b=open(src,'rb').read(); nl=b'\r\n' if b'\r\n' in b else b'\n'
    def q(s):
        assert '"' not in s and '\\' not in s,s
        return ('"%s"'%s).encode('utf-8')
    for ref in refs:
        c=d.comps[ref]; key=b'(property "Reference" '+q(ref)
        assert b.count(key)==1,(ref,b.count(key))
        i=b.index(key); s0=b.rfind(nl+b'\t(symbol',0,i)+len(nl); s1=b.index(nl+b'\t)'+nl,i)+len(nl)+2+len(nl)
        blk=b[s0:s1]
        def prop(name):
            """(start, end) of the field's block within the symbol, or None"""
            k=b'\t\t(property '+q(name)+b' '
            if blk.count(k)==0: return None
            assert blk.count(k)==1,(ref,name)
            a=blk.index(k); e=blk.index(nl+b'\t\t)'+nl,a)+len(nl)+3+len(nl); return a,e
        def at(pb): m=re.search(rb'\(at ([-0-9.]+) ([-0-9.]+) ([-0-9.]+)\)',pb); return float(m.group(1)),float(m.group(2)),m.group(3)
        want=[('Value',c.value),('Footprint',c.fp)]+([('LCSC Part #',c.lcsc)] if c.lcsc else [])+list(c.fields.items())
        done=[]
        for name,text in want:
            p=prop(name)
            if p:
                a,e=p; pb=blk[a:e]; m=re.match(rb'\t\t\(property "[^"]*" "((?:[^"\\]|\\.)*)"',pb)
                if m.group(1).decode('utf-8')==text: continue
                done.append('%s %r -> %r'%(name,m.group(1).decode('utf-8'),text))
                blk=blk[:a]+pb[:m.start(1)]+q(text)[1:-1]+pb[m.end(1):]+blk[e:]
            else:
                va,ve=prop('Value'); vb=blk[va:ve]; x,y,ang=at(vb)
                if name in SHOWN:
                    ra,re_=prop('Reference'); rx,ry,_=at(blk[ra:re_])
                    nx,ny=2*x-rx,2*y-ry; assert b'(hide yes)' not in vb,(ref,'the value is hidden')
                    nb=vb
                else:
                    fa,fe=prop('Footprint'); nb=blk[fa:fe]; nx,ny,ang=at(nb); assert b'(hide yes)' in nb
                head=re.match(rb'\t\t\(property "[^"]*" "(?:[^"\\]|\\.)*"',nb)
                nb=b'\t\t(property '+q(name)+b' '+q(text)+nb[head.end():]
                nb=re.sub(rb'\(at [-0-9.]+ [-0-9.]+ [-0-9.]+\)',('(at %s %s '%(num(nx),num(ny))).encode()+ang+b')',nb,count=1)
                last=blk.rindex(b'\t\t(property '); le=blk.index(nl+b'\t\t)'+nl,last)+len(nl)+3+len(nl)
                blk=blk[:le]+nb+blk[le:]
                done.append('%s %r added%s'%(name,text,' at (%s, %s), shown'%(num(nx),num(ny)) if name in SHOWN else ', hidden'))
        b=b[:s0]+blk+b[s1:]
        print('  %s: %s'%(ref,'; '.join(done) or 'as in the design'))
    open(out,'wb').write(b)
if __name__=='__main__': run(sys.argv[1],sys.argv[2],sys.argv[3:])
