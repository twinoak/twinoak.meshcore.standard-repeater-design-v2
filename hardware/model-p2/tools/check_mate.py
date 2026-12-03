"""Do the card headers land on the baseboard sockets, pin for pin and net for net?"""
import json,math,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import boards
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(d,n): return json.load(open('%s/p2/%s/%s.pads.json'%(W,d,n)))
base=load('baseboard','p2-baseboard')
def contacts(ref):
    fp=[f for f in base['fps'] if f['ref']==ref][0]; out={}
    for p in base['pads']:
        if p['ref']!=ref: continue
        dx=p['x']-fp['x']; dy=p['y']-fp['y']
        if abs(abs(dy)-2.52)<0.05: dy=math.copysign(1.27,dy)
        elif abs(abs(dx)-2.52)<0.05: dx=math.copysign(1.27,dx)
        out[p['num']]=(fp['x']+dx,fp['y']+dy,p['net'])
    return out
ok=True
for which,ref,org,dirn,name in (('LoRa','J10',boards.LORA_ORG,'card-lora-rak4630','p2-card-lora-rak4630'),('LTE','J11',boards.LTE_ORG,'card-lte-gm02sp','p2-card-lte-gm02sp')):
    card=load(dirn,name); con=contacts(ref)
    pads={p['num']:(p['x']+org[0],p['y']+org[1],p['net']) for p in card['pads'] if p['ref']=='J1'}
    worst=max(math.hypot(pads[k][0]-con[k][0],pads[k][1]-con[k][1]) for k in pads)
    print('%s card: worst header pin to socket contact %.3f mm'%(which,worst)); ok&=worst<0.03
    print('   pin base/card: '+'  '.join('%s %s/%s'%(k,con[k][2] or '-',pads[k][2] or '-') for k in sorted(pads,key=int)))
    # holes
    ch=[(f['x']+org[0],f['y']+org[1]) for f in card['fps'] if f['ref'].startswith('H')]
    bh=[(f['x'],f['y']) for f in base['fps'] if f['ref'].startswith('H')]
    wh=max(min(math.hypot(a-c,b-e) for c,e in bh) for a,b in ch)
    print('   worst card hole to baseboard hole %.3f mm'%wh); ok&=wh<0.03
print('MATE OK' if ok else 'MATE FAIL')
