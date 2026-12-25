"""p2m_check.py <model-p2 folder>: are the three schematics of the modular P2 (rev E) the circuit of the one-board P2
(rev C) cut into three, with the expansion port in between, and nothing else?

Exports the netlist of p2-repeater (rev C) and of p2-mainboard, p2-module-lora and p2-module-lte with kicad-cli,
derives from rev C's netlist what each new board must be (the rules below ARE the change, written out), and
compares pin by pin: every part with its value, footprint and fitted flag, every net with its name and its pins.
Then runs ERC on the three. Nothing is written into the projects; the netlists go to a temporary folder."""
import os,sys,subprocess,tempfile,json,collections
import xml.etree.ElementTree as ET
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mkport
P2=os.path.abspath(sys.argv[1]); CLI=os.environ.get('KICAD_CLI','kicad-cli'); TMP=tempfile.mkdtemp()
def netlist(project):
    out=os.path.join(TMP,project+'.xml')
    subprocess.run([CLI,'sch','export','netlist','--format','kicadxml','-o',out,os.path.join(P2,project,project+'.kicad_sch')],check=True,capture_output=True)
    t=ET.parse(out).getroot(); comp={}; nets={}
    for c in t.find('components'):
        props={p.get('name'):p.get('value') for p in c.findall('property')}
        comp[c.get('ref')]=(c.findtext('value'),c.findtext('footprint') or '','dnp' in props,c.find('sheetpath').get('names'))
    for n in t.find('nets'): nets[n.get('name')]={(x.get('ref'),x.get('pin')) for x in n.findall('node')}
    return comp,nets
def erc(project):
    out=os.path.join(TMP,project+'.erc.json')
    subprocess.run([CLI,'sch','erc','--severity-all','--format','json','-o',out,os.path.join(P2,project,project+'.kicad_sch')],capture_output=True)
    return [(v['severity'],v['type'],v['description']) for s in json.load(open(out)).get('sheets',[]) for v in s.get('violations',[])]
C,N=netlist('p2-repeater')
# ---------------------------------------------------------------- which board each rev C part is on now
MB_FROM_LORA={'U4','U5','C19','C20','C21','U9','C34','J7','TP15','R21','R22'}   # telemetry, sensor, bus pull-ups
GONE={'R32','R33'}                                                               # series resistors of the shared I2C bus
def board(ref):
    sheet=C[ref][3]
    if ref in GONE: return None
    if 'Power' in sheet: return 'mb'
    if 'Telemetry' in sheet: return 'mb' if ref in MB_FROM_LORA else 'lora'
    if 'Management' in sheet: return 'mb' if ref=='SW5' else 'lora' if ref in ('D15','R57') else 'lte'
    return 'lte'
PORT='TwinOak:XP_Port_Module_2x12'; SOCKET='TwinOak:XP_Port_Mainboard_2x12'; R='Resistor_SMD:R_0805_2012Metric'; SOT='Package_TO_SOT_SMD:SOT-23'; LED='LED_SMD:LED_0805_2012Metric'
NEW={'lora':{'J20':('XP header 2x12',PORT),'Q8':('BSS138',SOT),'Q9':('BSS138',SOT),'R62':('10k',R),'R63':('10k',R)},
     'lte':dict({'J20':('XP header 2x12',PORT),'Q10':('BSS138',SOT),'Q11':('BSS138',SOT)},**{'R%d'%i:('470R',R) for i in range(64,71)}),
     'mb':{'J21':('XP socket 2x12',SOCKET),'J22':('XP socket 2x12',SOCKET),'D17':('AMB',LED),'D18':('AMB',LED),'R60':('1k',R),'R61':('1k',R)}}
VALUE={'mb':{'R21':'4k7','R22':'4k7'}}                                            # rev C parts whose value changes
STATUS=[n for n,v in N.items() if ('SW5','2') in v][0]
GNDP=[p for p,n in mkport.PINS.items() if n=='GND']; VLP=[p for p,n in mkport.PINS.items() if n=='VLOAD']
def expect(b):
    comp={r:(VALUE.get(b,{}).get(r,v[0]),v[1],v[2]) for r,v in C.items() if board(r)==b}
    for r,(v,f) in NEW[b].items(): comp[r]=(v,f,False)
    E={n:{x for x in v if x[0] in comp} for n,v in N.items()}                    # rev C's nets, the parts of this board only
    def move(old,new,*add):
        """rev C's net old is called new here and has these pins as well"""
        E[new]=E.pop(old,set())|E.get(new,set())|set(add)
    def pins(j,nums): return [(j,str(p)) for p in nums]
    if b=='lora':
        move('I2C_SDA','LORA_SDA',('Q8','2'),('R62','2')); move('I2C_SCL','LORA_SCL',('Q9','2'),('R63','2'))
        E['XP_SDA']={('J20','5'),('Q8','3')}; E['XP_SCL']={('J20','6'),('Q9','3')}
        E['3V3_LORA']|={('Q8','1'),('Q9','1'),('R62','1'),('R63','1')}
        move(STATUS,'XP_STATUS_K',('J20','7'))
        for old,new,p in (('MGMT_nRESET','XP_TGT_nRST',14),('MGMT_UART_RX','XP_TX',9),('MGMT_UART_TX','XP_RX',10),('MGMT_AUX','XP_AUX',11),
                          ('LORA_PWR_KILL','XP_TGT_KILL',16),('MGMT_SWDIO','XP_TGT_SWDIO',18),('MGMT_SWDCLK','XP_TGT_SWCLK',20)): move(old,new,('J20',str(p)))
        free=[13,15,17,19,21,22,23]
    if b=='lte':
        E['MGMT_SDA']|={('Q10','2')}; E['MGMT_SCL']|={('Q11','2')}
        E['XP_SDA']={('J20','5'),('Q10','3')}; E['XP_SCL']={('J20','6'),('Q11','3')}
        E['3V3_MGMT']|={('R38','1'),('R39','1'),('Q10','1'),('Q11','1')}; E['free IO11']=E.pop('I2C_PU')-{('R38','1'),('R39','1')}   # IO11 (I2C_PU) is not connected any more
        move(STATUS,'XP_STATUS_K',('J20','7'))
        for r,net,xp,p in (('R64','MGMT_UART_TX','XP_TX',9),('R65','MGMT_UART_RX','XP_RX',10),('R66','MGMT_AUX','XP_AUX',11),('R67','MGMT_nRESET','XP_CTL_nRST',13),
                           ('R68','LORA_PWR_KILL','XP_CTL_KILL',15),('R69','MGMT_SWDIO','XP_CTL_SWDIO',17),('R70','MGMT_SWDCLK','XP_CTL_SWCLK',19)):
            E[net]|={(r,'1')}; E[xp]={(r,'2'),('J20',str(p))}
        free=[14,16,18,20,21,22,23]
    if b=='mb':
        E['3V3_AON']|=E.pop('3V3_LORA')|{('R61','1')}                             # sensor, header and pull-ups on the always-on rail
        E['I2C_SDA']|={('J21','5'),('J22','5')}; E['I2C_SCL']|={('J21','6'),('J22','6')}
        move(STATUS,'STATUS_K',('J21','7'),('J22','7'),('D17','1'),('D18','1'))
        E['VLOAD']|={('R60','1')}; E['led VLOAD']={('R60','2'),('D17','2')}; E['led AON']={('R61','2'),('D18','2')}
        for a,o in (('A','B'),('B','A')):
            ja,jo={'A':'J21','B':'J22'}[a],{'A':'J21','B':'J22'}[o]
            E[a+'_TX']={(ja,'9'),(jo,'10')}
            for p,sig in ((13,'nRST'),(15,'KILL'),(17,'SWDIO'),(19,'SWCLK')): E[a+o+'_'+sig]={(ja,str(p)),(jo,str(p+1))}
        E['XP_AUX']={('J21','11'),('J22','11')}
        for i,p in enumerate((21,22,23)): E['XP_SP%d'%(i+1)]={('J21',str(p)),('J22',str(p))}
        free=[]
    for j in [r for r in NEW[b] if r.startswith('J')]:
        E['VLOAD']|=set(pins(j,VLP)); E['GND']|=set(pins(j,GNDP))
        for p in free: E['free %s.%d'%(j,p)]={(j,str(p))}
    return comp,{n:v for n,v in E.items() if v}
bad=0
for b,project in (('mb','p2-mainboard'),('lora','p2-module-lora'),('lte','p2-module-lte')):
    comp,E=expect(b); c2,n2=netlist(project); msg=[]
    for r in sorted(set(comp)|set(c2)):
        if r not in c2: msg.append('part %s is missing'%r)
        elif r not in comp: msg.append('part %s is not expected'%r)
        elif comp[r]!=c2[r][:3]: msg.append('part %s: %s, expected %s'%(r,c2[r][:3],comp[r]))
    want=collections.defaultdict(list)
    for n,v in E.items(): want[frozenset(v)].append(n)
    got={frozenset(v):n for n,v in n2.items()}
    for v,names in want.items():
        if v not in got: msg.append('net %s: no net with exactly these pins %s'%(names[0],sorted(v)[:8]))
        else:
            n=names[0]; g=got[v]
            named=not (n.startswith('Net-(') or n.startswith('unconnected-') or n.startswith('free ') or n.startswith('led '))
            if named and g.lstrip('/')!=n: msg.append('net %s is called %s'%(n,g))
    for v,n in got.items():
        if v not in want: msg.append('net %s %s is not expected'%(n,sorted(v)[:8]))
    e=erc(project)
    print('%-16s %3d parts, %3d nets, %4d pins: %s; ERC: %s'%(project,len(c2),len(n2),sum(len(v) for v in n2.values()),
          'as expected' if not msg else '%d DIFFERENCES'%len(msg),'clean' if not e else '%d messages'%len(e)))
    for m in msg[:40]: print('    '+m)
    for m in e[:20]: print('    ERC %s %s: %s'%m)
    bad+=len(msg)+len(e)
# ---------------------------------------------------------------- the three boards plugged together
# From every pin of the ESP32 and of the RAK4630: which pins of other parts does it reach through signal nets, series
# resistors, the bus switches and the two ports, with the modules in either arrangement? It must be what the pin
# reaches on rev C. Supply nets are not followed. IO11 (U13.19) is left out: on rev C it fed the bus pull-ups, on
# rev E it is not connected.
RAILS=('GND','VLOAD','VSYS','VMAIN','VBAT','VCELL','VUSB','3V3_','1V8_','VSIM','VPANEL','VCHG','B1-','B2-','I2C_PU')    # I2C_PU: rev C's switched pull-up supply
def graph(parts):
    """parts: [(tag, comps, nets)] -> pin -> pins it is joined to (same net, or the other end of a resistor or bus switch)"""
    adj=collections.defaultdict(set)
    for tag,comp,nets in parts:
        for name,pins in nets.items():
            if name.lstrip('/').startswith(RAILS): continue
            pl=[(tag,r,p) for r,p in pins]
            for q in pl: adj[q]|=set(pl)
        for r in comp:
            if r.startswith('R') and r[1:].isdigit(): adj[(tag,r,'1')].add((tag,r,'2')); adj[(tag,r,'2')].add((tag,r,'1'))
            if r in ('Q8','Q9','Q10','Q11'): adj[(tag,r,'2')].add((tag,r,'3')); adj[(tag,r,'3')].add((tag,r,'2'))
    return adj
def reach(adj,start,skip):
    seen={start}; todo=[start]
    while todo:
        for q in adj[todo.pop()]:
            if q not in seen: seen.add(q); todo.append(q)
    return {(r,p) for _,r,p in seen if not (r.startswith('R') and r[1:].isdigit()) and r not in skip and (r,p)!=start[1:]}
SKIP={'Q8','Q9','Q10','Q11','J20','J21','J22','TP15','R21','R22'}|{'TP%d'%i for i in range(1,30)}
old=graph([('c',C,N)]); mbC,mbN=netlist('p2-mainboard'); loC,loN=netlist('p2-module-lora'); ltC,ltN=netlist('p2-module-lte')
for lora_port,lte_port in (('J21','J22'),('J22','J21')):
    adj=graph([('mb',mbC,mbN),('lora',loC,loN),('lte',ltC,ltN)])
    for mod,port in (('lora',lora_port),('lte',lte_port)):
        for p in range(1,25): adj[(mod,'J20',str(p))].add(('mb',port,str(p))); adj[('mb',port,str(p))].add((mod,'J20',str(p)))
    where={}
    for tag,comp in (('mb',mbC),('lora',loC),('lte',ltC)):
        for r in comp: where[r]=tag
    diff=[]; n=0
    for ic in ('U13','U7'):
        for (r,p) in sorted({q for v in N.values() for q in v if q[0]==ic},key=lambda q:int(q[1]) if q[1].isdigit() else 0):
            if (r,p)==('U13','19'): continue
            a=reach(old,('c',r,p),SKIP)-{('U13','19')}; b_=reach(adj,(where[r],r,p),SKIP); n+=1
            if a!=b_: diff.append('%s.%s reaches %s on rev C and %s here'%(r,p,sorted(a-b_) or 'the same',sorted(b_-a) or 'nothing more'))
    print('LoRa module in %s, LTE module in %s: %d pins of U13 and U7 followed through the ports: %s'%(lora_port,lte_port,n,'each reaches what it reaches on rev C' if not diff else '%d DIFFER'%len(diff)))
    for d in diff[:30]: print('    '+d)
    bad+=len(diff)
sys.exit(1 if bad else 0)
