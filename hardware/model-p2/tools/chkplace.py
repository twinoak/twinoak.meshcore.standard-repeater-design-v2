"""Placement check for the single board: courtyard overlaps per side, parts off the board, through-hole parts and
front parts against the holders and their holes on the back, parts on the mounting holes."""
import sys,json,os
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def run(show=()):
    d=json.load(open('%s/p2/p2-repeater/p2-repeater.pads.json'%W)); F={f['ref']:f for f in d['fps']}; BW,BH=d['size']
    def ov(a,b,m=0.0): return min(a[2],b[2])-max(a[0],b[0])>0.01-m and min(a[3],b[3])-max(a[1],b[1])>0.01-m
    refs=sorted(F); o=[]
    for i,a in enumerate(refs):
        for b in refs[i+1:]:
            nc=('NoCourtyard' in F[a]['fp'])!=('NoCourtyard' in F[b]['fp']) and 'BatteryHolder' in F[a]['fp']+F[b]['fp']   # flat pads under the holder floor
            if F[a]['side']==F[b]['side'] and not nc and ov(F[a]['bbox'],F[b]['bbox']): o.append('%s/%s'%(a,b))
    print('overlaps:',' '.join(o) or 'none')
    print('off board:',' '.join(r for r in refs if F[r]['bbox'][0]<-0.5 or F[r]['bbox'][1]<-0.5 or F[r]['bbox'][2]>BW+0.5 or F[r]['bbox'][3]>BH+0.5) or 'none')
    # holder bodies (back): the holder courtyard minus the pad ends; body is +-38.8 along the cells
    bodies=[]
    for r in ('BT1','BT2'):
        f=F[r]; bb=f['bbox']; cy=(bb[1]+bb[3])/2; bodies.append((bb[0],cy-38.8,bb[2],cy+38.8))
    bpads=[p for p in d['pads'] if p['ref'] in ('BT1','BT2')]
    tht=[p for p in d['pads'] if p['drill'][0]>0 and not p['npth'] and p['ref'] not in ('BT1','BT2') and not p['ref'].startswith('H')]
    bad=set()
    for p in tht:
        for b in bodies:
            if ov(p['bbox'],b): bad.add(p['ref'])
        for q in bpads:
            if ov(p['bbox'],q['bbox'],-0.3): bad.add(p['ref'])
    print('through-hole on a holder:',' '.join(sorted(bad)) or 'none')
    holes=[p for p in d['pads'] if p['npth'] or p['ref'].startswith('H')]
    hit=set()
    for h in holes:
        for f in d['fps']:
            if f['ref']==h['ref'] or f['ref'] in ('BT1','BT2') or f['side']!='F': continue
            if ov(f['bbox'],h['bbox'],-0.3): hit.add('%s@%s'%(f['ref'],h['ref']))
    print('parts on holes:',' '.join(sorted(hit)) or 'none')
    for r in show:
        print(r,[round(v,2) for v in F[r]['bbox']],' '.join('%s=%s@%.2f,%.2f'%(p['num'],p['net'][:10],p['x'],p['y']) for p in d['pads'] if p['ref']==r)[:700])
if __name__=='__main__': run(sys.argv[1:])
