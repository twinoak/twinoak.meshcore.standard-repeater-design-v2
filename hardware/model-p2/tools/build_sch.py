import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import p2_design,gensch,gensch2,netlist,subprocess
from design import NC
W='/opt/kc/root/work'; P2=W+'/p2'
from build_sch_plan import PLAN,POWER
def build(which=None):
    res={}
    for f in (p2_design.repeater,):
        d=f()
        if which and d.name not in which: continue
        folder,sheets,paper=PLAN[d.name]; out=os.path.join(P2,folder)
        gensch2.generate(d,sheets,out,paper,power=POWER.get(d.name,()))
        gensch.write_project(d,out,W+'/p1/battery-module/battery-module.kicad_pro')
        rel=out.replace(W,'/work')
        r=subprocess.run(['chroot','/opt/kc/root','sh','-c','cd %s && kicad-cli sch export netlist --format kicadsexpr -o /work/tmp/%s.net %s.kicad_sch 2>&1 | tail -1; kicad-cli sch erc --severity-all --format report -o /work/tmp/%s.erc %s.kicad_sch 2>&1 | tail -1'%(rel,d.name,d.name,d.name,d.name)],capture_output=True,text=True)
        print(d.name,'|',r.stdout.strip().replace('\n',' | '))
        comps,nets=netlist.load(W+'/tmp/%s.net'%d.name)
        # compare by name: the board uses the design's net names, so every schematic net must carry exactly that name
        want=d.nets(); got={}
        for n,nodes in nets.items():
            for ref,pin,_ in nodes: got[(ref,pin)]=n
        bad=[]
        for n,nodes in want.items():
            for rp in nodes:
                if got.get(rp)!=n: bad.append((rp,n,got.get(rp)))
        extra=[(k,v) for k,v in got.items() if not v.startswith('unconnected-') and k not in {rp for nodes in want.values() for rp in nodes}]
        missing=sorted(set(d.comps)-set(comps))
        print('   netlist check: %d pins wanted, %d mismatches, %d unexpected, missing comps %s'%(sum(len(v) for v in want.values()),len(bad),len(extra),missing))
        for b in bad[:12]: print('     ',b)
        for b in extra[:8]: print('     extra',b)
        res[d.name]=(len(bad),len(extra))
    return res
if __name__=='__main__': build(sys.argv[1:] or None)
