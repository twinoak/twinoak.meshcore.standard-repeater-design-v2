"""chkrepo.py <project folder under /opt/kc/root/work>: check a project as it stands in the repository (sheets and board
saved by KiCad, the repository's own project file) against the design in p2_design.py, without writing to it:
the schematic's netlist pin by pin and its fitted / in-BOM flags part by part, KiCad's ERC, and KiCad's DRC with
schematic parity. build_sch.py and drc.py do the same for what the generator has just written. Host side."""
import sys,os,json,subprocess,collections,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import p2_design,netlist
W='/opt/kc/root/work'
def run(folder,show=3):
    d=p2_design.repeater(); rel='/work/'+os.path.relpath(os.path.abspath(folder),W); tag=d.name+'-repo'
    r=subprocess.run(['chroot','/opt/kc/root','sh','-c','cd %s && kicad-cli sch export netlist --format kicadsexpr -o /work/tmp/%s.net %s.kicad_sch 2>&1 | tail -1; kicad-cli sch erc --severity-all --format report -o /work/tmp/%s.erc %s.kicad_sch 2>&1 | tail -1; kicad-cli pcb drc --schematic-parity --severity-all --format json --units mm -o /work/tmp/%s.drc.json %s.kicad_pcb 2>&1 | tail -1'%(rel,tag,d.name,tag,d.name,tag,d.name)],capture_output=True,text=True)
    print(r.stdout.strip().replace('\n',' | '))
    comps,nets=netlist.load(W+'/tmp/%s.net'%tag)
    want=d.nets(); got={}
    for n,nodes in nets.items():
        for ref,pin,_ in nodes: got[(ref,pin)]=n
    bad=[(rp,n,got.get(rp)) for n,nodes in want.items() for rp in nodes if got.get(rp)!=n]
    allp={rp for nodes in want.values() for rp in nodes}
    extra=[(k,v) for k,v in got.items() if not v.startswith('unconnected-') and k not in allp]
    print('netlist: %d pins wanted, %d mismatches, %d unexpected, parts missing %s, parts not in the design %s'%(len(allp),len(bad),len(extra),sorted(set(d.comps)-set(comps)),sorted(set(comps)-set(d.comps))))
    for b in bad[:12]: print('   ',b)
    # the fitted flag, from the sheets themselves (the netlist carries it only as a property)
    dnp={}
    for f in sorted(os.listdir(folder)):
        if not f.endswith('.kicad_sch'): continue
        t=open(os.path.join(folder,f),encoding='utf-8').read()
        for m in re.finditer(r'\(dnp (yes|no)\)\s*(?:\(fields_autoplaced[^)]*\)\s*)?\(uuid "[^"]+"\)\s*\(property "Reference" "([^"#]+)"',t):
            dnp[m.group(2)]=m.group(1)=='yes'
    wrong=sorted(r_ for r_,c in d.comps.items() if r_ in dnp and dnp[r_]!=bool(c.dnp)); nof=sorted(r_ for r_ in d.comps if r_ not in dnp and r_ in comps)
    print('fitted flag: %d parts read from the sheets, %d differ from the design %s, %d not found %s'%(len([r_ for r_ in dnp if r_ in d.comps]),len(wrong),wrong,len(nof),nof[:6]))
    e=open(W+'/tmp/%s.erc'%tag).read(); print('ERC:',' '.join(l.strip() for l in e.split('\n') if 'Errors' in l or 'Warnings' in l or 'violations' in l.lower())[:200])
    j=json.load(open(W+'/tmp/%s.drc.json'%tag))
    cnt=collections.Counter(); ex=collections.defaultdict(list)
    for sec in ('violations','unconnected_items','schematic_parity'):
        for v in j.get(sec,[]):
            k=(sec[:5],v['severity'],v['type']); cnt[k]+=1
            if len(ex[k])<show: ex[k].append(v['description']+' | '+' ; '.join('%s @%.2f,%.2f'%(i['description'][:60],i['pos']['x'],i['pos']['y']) for i in v.get('items',[])[:2]))
    print('DRC: %d errors, %d warnings, %d unconnected, %d parity'%(sum(c for k,c in cnt.items() if k[1]=='error'),sum(c for k,c in cnt.items() if k[1]=='warning'),len(j.get('unconnected_items',[])),len(j.get('schematic_parity',[]))))
    for k,c in sorted(cnt.items(),key=lambda kv:(kv[0][1],-kv[1])):
        print('  %-5s %-7s %-28s %d'%(k[0],k[1],k[2],c))
        for x in ex[k][:show]: print('       ',x[:230])
    return cnt,bad,wrong
if __name__=='__main__': run(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 3)
