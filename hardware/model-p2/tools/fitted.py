"""fitted.py <sheet.kicad_sch> <out> REF=yes|no [REF=...] [--note OLD NEW]: set the "do not populate" flag of the named
symbols in a schematic sheet that KiCad has saved, and replace a field text, byte for byte: nothing else in the file
changes, line endings included. For a sheet that is not to go through build_sch.py again (that writes the generator's
layout over whatever was moved in KiCad). The design itself is changed in p2_design.py; this brings the saved sheet
in line with it, and build_sch.py's netlist comparison and KiCad's parity check then hold both to the board."""
import sys
def run(src,out,sets,notes):
    b=open(src,'rb').read()
    for ref,fit in sets:
        key=('(property "Reference" "%s"'%ref).encode()
        assert b.count(key)==1,(ref,b.count(key))
        i=b.index(key); j=max(b.rfind(b'(dnp yes)',0,i),b.rfind(b'(dnp no)',0,i))
        assert 0<=j and i-j<120,(ref,i-j)                       # the flag stands a few lines above the designator
        old=b[j:b.index(b')',j)+1]; new=b'(dnp no)' if fit else b'(dnp yes)'
        b=b[:j]+new+b[j+len(old):]
        print('  %s: %s -> %s'%(ref,old.decode(),new.decode()))
    for old,new in notes:
        o=('"%s"'%old).encode(); n=('"%s"'%new).encode()
        print('  field text replaced %d times'%b.count(o)); assert b.count(o)>0
        b=b.replace(o,n)
    open(out,'wb').write(b)
if __name__=='__main__':
    a=sys.argv[3:]; notes=[]
    while '--note' in a:
        i=a.index('--note'); notes.append((a[i+1],a[i+2])); a=a[:i]+a[i+3:]
    run(sys.argv[1],sys.argv[2],[(x.split('=')[0],x.split('=')[1]=='yes') for x in a],notes)
