"""plotroute.py x0 y0 x1 y1 out.png [scale]: pads, routed tracks and vias of the P2 board in a window, failed pads ringed"""
import json,sys
from PIL import Image,ImageDraw
B='/opt/kc/root/work/p2/p2-repeater/p2-repeater'
d=json.load(open(B+'.pads.json')); r=json.load(open(B+'.routes.json'))
x0,y0,x1,y1=map(float,sys.argv[1:5]); out=sys.argv[5]; S=float(sys.argv[6]) if len(sys.argv)>6 else 30
im=Image.new('RGB',(int((x1-x0)*S),int((y1-y0)*S)),'white'); g=ImageDraw.Draw(im,'RGBA')
P=lambda x,y:((x-x0)*S,(y-y0)*S)
for k in d['keepouts']:
    a,b,c,e=k['rect']; g.rectangle([P(a,b),P(c,e)],outline=(200,0,200,120))
for f in d['fps']:
    a,b,c,e=f['bbox']; g.rectangle([P(a,b),P(c,e)],outline=(150,150,150)); g.text(P(a,b),f['ref'],fill=(0,0,0))
fail={(n,rf,nm) for n,rf,nm in r['failed']}
for p in d['pads']:
    a,b,c,e=p['bbox']; col=(220,0,0,140) if 'F' in p['layers'] else (0,0,220,140)
    if len(p['layers'])>2: col=(200,150,0,160)
    g.rectangle([P(a,b),P(c,e)],fill=col)
    if (p['net'],p['ref'],p['num']) in fail:
        cx,cy=P(p['x'],p['y']); g.ellipse([cx-12,cy-12,cx+12,cy+12],outline=(0,200,0),width=3); g.text((cx+12,cy-12),p['net'],fill=(0,120,0))
for t in r['tracks']:
    col=(230,60,60,170) if t['layer']=='F' else (60,60,230,170)
    g.line([P(t['x1'],t['y1']),P(t['x2'],t['y2'])],fill=col,width=max(1,int(t['w']*S)))
for v in r['vias']:
    cx,cy=P(v['x'],v['y']); rr=v['d']/2*S; g.ellipse([cx-rr,cy-rr,cx+rr,cy+rr],fill=(120,120,120))
im.save(out)
