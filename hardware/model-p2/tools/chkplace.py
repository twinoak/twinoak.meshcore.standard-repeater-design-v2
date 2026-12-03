"""Placement check from <board>.pads.json: courtyard overlaps, parts off the board, pads of named parts."""
import sys,json,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import routespec
def run(which,show=()):
    spec=routespec.SPECS[which](); W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    d=json.load(open('%s/p2/%s/%s.pads.json'%(W,spec['dir'],spec['name']))); F={f['ref']:f for f in d['fps']}; BW,BH=d['size']
    def ov(a,b): return min(a[2],b[2])-max(a[0],b[0])>0.01 and min(a[3],b[3])-max(a[1],b[1])>0.01
    refs=sorted(F); o=[]
    for i,a in enumerate(refs):
        for b in refs[i+1:]:
            if F[a]['side']==F[b]['side'] and ov(F[a]['bbox'],F[b]['bbox']): o.append('%s/%s'%(a,b))
    print('overlaps:',' '.join(o) or 'none')
    print('off board:',' '.join(r for r in refs if F[r]['bbox'][0]<0.2 or F[r]['bbox'][1]<0.2 or F[r]['bbox'][2]>BW-0.2 or F[r]['bbox'][3]>BH-0.2) or 'none')
    for r in show:
        print(r,[round(v,2) for v in F[r]['bbox']],' '.join('%s=%s@%.2f,%.2f'%(p['num'],p['net'][:10],p['x'],p['y']) for p in d['pads'] if p['ref']==r)[:600])
if __name__=='__main__': run(sys.argv[1],sys.argv[2:])
