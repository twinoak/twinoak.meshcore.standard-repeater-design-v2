"""Placement check for the single board (rev C, in the Gainta HQ011EMS): courtyards that overlap, parts off the board
or in a cut corner, parts on a mounting hole, through-hole pins on a boss of the enclosure, anything in the SIM card's
way, anything on the back. Reads p2-repeater.pads.json (run_mkboard.py) and the geometry in boards.py."""
import sys,json,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import boards
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def run(show=()):
    d=json.load(open('%s/p2/p2-repeater/p2-repeater.pads.json'%W)); F={f['ref']:f for f in d['fps']}; BW,BH=d['size']; N=boards.NOTCH
    def ov(a,b,m=0.0): return min(a[2],b[2])-max(a[0],b[0])>0.01-m and min(a[3],b[3])-max(a[1],b[1])>0.01-m
    refs=sorted(F); o=[]
    for i,a in enumerate(refs):
        for b in refs[i+1:]:
            if ov(F[a]['bbox'],F[b]['bbox']) and not ('NoCourtyard' in F[a]['fp'] and 'NoCourtyard' in F[b]['fp']): o.append('%s/%s'%(a,b))
    print('overlaps:',' '.join(o) or 'none')
    corners=[(0,0,N,N),(BW-N,0,BW,N),(0,BH-N,N,BH),(BW-N,BH-N,BW,BH)]
    def out(r):
        m=0.3 if r.startswith('H') else 0.5      # a boss hole's pad may come to 0.7 mm from the edge
        b=F[r]['bbox']; return b[0]<m or b[1]<m or b[2]>BW-m or b[3]>BH-m or any(ov(b,c,m) for c in corners)
    off=[r for r in refs if out(r) and r!='U13']        # the ESP32's antenna end lies along the board edge on purpose
    print('off the board or in a cut corner:',' '.join(off) or 'none')
    print('on the back:',' '.join(r for r in refs if F[r]['side']!='F') or 'none')
    holes=[p for p in d['pads'] if p['ref'].startswith(('H','FL'))]
    hit=set()
    for h in holes:
        for f in d['fps']:
            if f['ref']==h['ref']: continue
            if ov(f['bbox'],h['bbox'],0.3): hit.add('%s@%s'%(f['ref'],h['ref']))
    print('parts on mounting holes:',' '.join(sorted(hit)) or 'none')
    tabs=boards.boss_tabs()
    tht=[p for p in d['pads'] if p['drill'][0]>0 and not p['ref'].startswith(('H','FL'))]
    print('through-hole pins over a boss:',' '.join(sorted({p['ref'] for p in tht for t in tabs if ov(p['bbox'],t,0.5)})) or 'none')
    print('in the SIM card\'s way:',' '.join(r for r in refs if r!='J11' and ov(F[r]['bbox'],boards.SIM_ZONE)) or 'none')
    for r in show:
        print(r,[round(v,2) for v in F[r]['bbox']],' '.join('%s=%s@%.2f,%.2f'%(p['num'],p['net'][:10],p['x'],p['y']) for p in d['pads'] if p['ref']==r)[:700])
if __name__=='__main__': run(sys.argv[1:])
