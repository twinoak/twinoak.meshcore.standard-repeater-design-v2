"""Run KiCad's DRC with schematic parity on one board and print a summary. Host side (calls kicad-cli in the KiCad root)."""
import sys,os,json,subprocess,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import routespec
def run(which,show=6):
    spec=routespec.SPECS[which](); rel='p2/%s/%s'%(spec['dir'],spec['name'])
    out='/work/tmp/drc-%s.json'%which
    # pcbnew rewrites the project file when it saves the board; put the one deliberate severity change back
    # (the SIM holder's peg holes under the unfitted battery holder: see gensch.write_project)
    pp='/opt/kc/root/work/%s.kicad_pro'%rel; pro=json.load(open(pp))
    if pro['board']['design_settings']['rules'].get('solder_mask_to_copper_clearance')!=0.005 or pro['board']['design_settings']['rule_severities'].get('npth_inside_courtyard')!='warning':
        pro['board']['design_settings']['rules']['solder_mask_to_copper_clearance']=0.005
        pro['board']['design_settings']['rule_severities']['npth_inside_courtyard']='warning'; open(pp,'w').write(json.dumps(pro,indent=2))
    r=subprocess.run(['chroot','/opt/kc/root','kicad-cli','pcb','drc','--schematic-parity','--severity-all','--format','json','--units','mm','-o',out,'/work/%s.kicad_pcb'%rel],capture_output=True,text=True)
    j=json.load(open('/opt/kc/root'+out))
    cnt=collections.Counter(); ex=collections.defaultdict(list)
    for sec in ('violations','unconnected_items','schematic_parity'):
        for v in j.get(sec,[]):
            k=(sec[:5],v['severity'],v['type']); cnt[k]+=1
            if len(ex[k])<show: ex[k].append(v['description']+' | '+' ; '.join('%s @%.2f,%.2f'%(i['description'][:60],i['pos']['x'],i['pos']['y']) for i in v.get('items',[])[:2]))
    ne=sum(c for k,c in cnt.items() if k[1]=='error'); nw=sum(c for k,c in cnt.items() if k[1]=='warning')
    print('%s: %d errors, %d warnings'%(which,ne,nw))
    for k,c in sorted(cnt.items(),key=lambda kv:(kv[0][1],-kv[1])):
        print('  %-5s %-7s %-28s %d'%(k[0],k[1],k[2],c))
        if show:
            for e in ex[k][:show]: print('       ',e[:230])
    return cnt
if __name__=='__main__': run(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 3)
