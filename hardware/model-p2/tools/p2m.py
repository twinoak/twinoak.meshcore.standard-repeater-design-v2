"""p2m.py [lib] [sch] [pcb] [silk] [check]: build the modular P2 (rev E) from the one-board P2 (rev C). No argument: all
steps. Run on Linux. Here KiCad 10 lives in a separate root (KICAD_ROOT, default /opt/kc/root) and model-p2 must lie
inside it; with KiCad installed in the system itself, set KICAD_ROOT to nothing. p2-repeater/ is only read.

  lib    tools/mkport.py: symbol XP_Port and the footprints of the expansion port into lib/
  sch    tools/p2m_sch.py: the sheets of p2-mainboard, p2-module-lora, p2-module-lte from p2-repeater's sheets
  pcb    netlists of the new sheets, tools/p2m_dump.py (rev C's board and the library parts), tools/p2m_plan.py (which
         part goes where, which of rev C's tracks stay), tools/p2m_pcb.py (the three boards). NOT ROUTED: what the
         plan could not keep is left as ratsnest. This step writes the three .kicad_pcb anew from rev C's board:
         once a board of rev E has been worked on in KiCad, do not run it again for that board.
  silk   tools/silkrefs.py on the three boards. Mainboard: only the designators of the parts that are new or were
         placed singly; modules: every designator that is no longer clear (new edges, new neighbours)
  check  tools/p2m_check.py (the new sheets are rev C's circuit cut in three, pin by pin; ERC; every pin of the two MCUs
         followed through the ports, modules in either port), tools/p2m_mech.py (the modules land on the ports) and
         KiCad's DRC with schematic parity on the three boards

Work files (netlists, plans, plan pictures, DRC reports) go to the folder in P2M_WORK, by default p2m-work in the
temporary folder (of the KiCad root, if there is one): nothing is written beside the projects."""
import sys,os,subprocess,json,collections
HERE=os.path.dirname(os.path.abspath(__file__)); P2=os.path.normpath(os.path.join(HERE,'..'))
import tempfile
ROOT=os.environ.get('KICAD_ROOT','/opt/kc/root').rstrip('/'); WORK=os.path.abspath(os.environ.get('P2M_WORK') or (ROOT+'/tmp/p2m-work' if ROOT else os.path.join(tempfile.gettempdir(),'p2m-work')))
assert not ROOT or (P2.startswith(ROOT+'/') and WORK.startswith(ROOT+'/')),'model-p2 and the work folder must lie inside the KiCad root '+ROOT
IN=['chroot',ROOT] if ROOT else []
def inner(p): return os.path.abspath(p)[len(ROOT):]
PROJECTS=['p2-mainboard','p2-module-lora','p2-module-lte']
LIBFP=['TwinOak:XP_Port_Module_2x12','TwinOak:XP_Port_Mainboard_2x12','TwinOak:XP_Guide_Hole_M3','TwinOak:PEM_PFK-M3-40','TwinOak:XP_Standoff_M3x10_Guide',
       'TwinOak:XP_Standoff_M3x10_Screw','Resistor_SMD:R_0805_2012Metric','Package_TO_SOT_SMD:SOT-23','LED_SMD:LED_0805_2012Metric']
def kc(*a,quiet=False):
    r=subprocess.run(IN+list(a),capture_output=True,text=True)
    err=[l for l in r.stderr.splitlines() if 'memory leak' not in l.lower() and 'swig/python detected' not in l and l.strip()]
    if r.returncode and not quiet: sys.exit('\n'.join([' '.join(a)]+r.stdout.splitlines()[-15:]+err[-15:]))
    return ''.join(l+'\n' for l in r.stdout.splitlines() if 'memory leak' not in l.lower())
def host(*a):
    r=subprocess.run([sys.executable]+list(a));
    if r.returncode: sys.exit(r.returncode)
steps=sys.argv[1:] or ['lib','sch','pcb','silk','check']; os.makedirs(WORK,exist_ok=True)
for p in PROJECTS+['p2-repeater']:
    d=os.path.join(P2,p)
    if os.path.isdir(d): assert not [f for f in os.listdir(d) if f.endswith('.lck')],'%s is open in KiCad: close it first'%p
if 'lib' in steps: host(os.path.join(HERE,'mkport.py'),os.path.join(P2,'lib'))
if 'sch' in steps: host(os.path.join(HERE,'p2m_sch.py'),P2)
if 'pcb' in steps:
    for p in PROJECTS: kc('kicad-cli','sch','export','netlist','--format','kicadxml','-o',inner(os.path.join(WORK,p+'.xml')),inner(os.path.join(P2,p,p+'.kicad_sch')))
    print(kc('python3',inner(os.path.join(HERE,'p2m_dump.py')),inner(os.path.join(P2,'p2-repeater','p2-repeater.kicad_pcb')),inner(os.path.join(WORK,'old.json'))),end='')
    kc('python3',inner(os.path.join(HERE,'p2m_dump.py')),'--lib',inner(os.path.join(WORK,'libfp.json')),inner(os.path.join(P2,'lib')),*LIBFP)
    host(os.path.join(HERE,'p2m_plan.py'),P2,WORK)
    for p in PROJECTS: print(kc('python3',inner(os.path.join(HERE,'p2m_pcb.py')),inner(P2),inner(WORK),p),end='')
if 'silk' in steps:
    sys.path.insert(0,HERE); import silkrefs
    for p in PROJECTS:
        b=os.path.join(P2,p,p+'.kicad_pcb'); gj=os.path.join(WORK,p+'.silk.json'); pj=os.path.join(WORK,p+'.silkplace.json')
        kc('python3',inner(os.path.join(HERE,'silkrefs.py')),'--dump',inner(b),inner(gj))
        pl=json.load(open(os.path.join(WORK,p+'.plan.json')))           # only what is new, moved singly or turned: the rest keeps Thomas's places
        only={ref for ref,q in pl['fp'].items() if q['how'][0]!='group'} if pl['keep_outline'] else None      # a module has new edges: any designator that is no longer clear moves
        res,report=silkrefs.place(json.load(open(gj)),only); json.dump(res,open(pj,'w'))
        print('%-16s designators: %d kept where they were, %d placed'%(p,sum(1 for v in res.values() if v['keep']),sum(1 for v in res.values() if not v['keep'])))
        for l in report: print('    '+l)
        kc('python3',inner(os.path.join(HERE,'silkrefs.py')),'--apply',inner(b),inner(pj)); os.remove(gj); os.remove(pj)
bad=0
if 'check' in steps:
    for script in ('p2m_check.py','p2m_mech.py'):
        r=subprocess.run(IN+['python3',inner(os.path.join(HERE,script)),inner(P2)],capture_output=True,text=True)
        print(''.join(l+'\n' for l in r.stdout.splitlines() if 'memory leak' not in l.lower() and 'Debug:' not in l),end=''); bad+=r.returncode
    for p in PROJECTS:
        out=os.path.join(WORK,p+'.drc.json')
        kc('kicad-cli','pcb','drc','--schematic-parity','--severity-all','--format','json','-o',inner(out),inner(os.path.join(P2,p,p+'.kicad_pcb')),quiet=True)
        d=json.load(open(out)); c=collections.Counter((v['severity'],v['type']) for v in d['violations']); err=[v for v in d['violations'] if v['severity']=='error']
        print('%-16s DRC: %d errors, %d parity differences, %d connections not routed; warnings: %s'%(p,len(err),len(d['schematic_parity']),len(d['unconnected_items']),
              ', '.join('%d %s'%(n,t) for (s,t),n in sorted(c.items()) if s!='error') or 'none'))
        for v in err[:20]: print('    %s: %s'%(v['type'],' / '.join('%s (%.2f, %.2f)'%(i['description'][:70],i['pos']['x'],i['pos']['y']) for i in v['items'][:2])))
        for v in d['schematic_parity'][:20]: print('    parity %s: %s'%(v['type'],v['description'][:120]))
        bad+=len(err)+len(d['schematic_parity'])
sys.exit(1 if bad else 0)
