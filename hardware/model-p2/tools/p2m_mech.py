"""p2m_mech.py <model-p2 folder>: does a module of the modular P2 land on the mainboard's ports? Runs inside the KiCad
root (pcbnew), reads the three boards as they are saved, writes nothing.

For each module and each port: every pin of the module's header over the socket pad with the same number, each guide
hole over a guide standoff, each captive screw over a screw standoff; the module's outline inside the mainboard's and
clear of what stands higher than the gap under a module (cavity filter, cell holders, toggle switch, terminal block);
and what of the mainboard a module covers."""
import sys,os,gc
gc.disable()
import pcbnew
P2=os.path.abspath(sys.argv[1]); mm=pcbnew.ToMM
LIFT=10.0                                   # a module's underside above the mainboard's front
TALL=('BT','FL','SW4','J1','C17')           # mainboard parts higher than that, or close to it
def load(name):
    b=pcbnew.LoadBoard(os.path.join(P2,name,name+'.kicad_pcb')); o=b.GetDesignSettings().GetAuxOrigin(); ox,oy=mm(o.x),mm(o.y)
    fps={}
    for f in b.GetFootprints():
        cy=f.GetCourtyard(pcbnew.F_CrtYd); c=cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False)
        fps[f.GetReference()]=dict(id=str(f.GetFPID().GetUniStringLibItemName()),x=round(mm(f.GetPosition().x)-ox,3),y=round(mm(f.GetPosition().y)-oy,3),
            pads={p.GetNumber():(round(mm(p.GetPosition().x)-ox,3),round(mm(p.GetPosition().y)-oy,3),p.GetNetname()) for p in f.Pads()},
            box=[round(mm(v)-o_,2) for v,o_ in ((c.GetX(),ox),(c.GetY(),oy),(c.GetRight(),ox),(c.GetBottom(),oy))])
    e=b.GetBoardEdgesBoundingBox()
    return fps,(round(mm(e.GetWidth())-0.1,2),round(mm(e.GetHeight())-0.1,2))
main,msize=load('p2-mainboard'); bad=0
sockets=sorted((r,f) for r,f in main.items() if f['id']=='XP_Port_Mainboard_2x12')
guides=[(f['x'],f['y']) for f in main.values() if f['id']=='XP_Standoff_M3x10_Guide']; screws=[(f['x'],f['y']) for f in main.values() if f['id']=='XP_Standoff_M3x10_Screw']
print('mainboard %g x %g mm: %d ports (%s), %d guide standoffs, %d screw standoffs'%(msize[0],msize[1],len(sockets),', '.join(r for r,_ in sockets),len(guides),len(screws)))
for mod in ('p2-module-lora','p2-module-lte'):
    fps,size=load(mod)
    hdr=[f for f in fps.values() if f['id']=='XP_Port_Module_2x12']; assert len(hdr)==1,mod; hdr=hdr[0]
    gh=[(f['x'],f['y']) for f in fps.values() if f['id']=='XP_Guide_Hole_M3']; cs=[(f['x'],f['y']) for f in fps.values() if f['id']=='PEM_PFK-M3-40']
    for ref,s in sockets:
        dx,dy=s['x']-hdr['x'],s['y']-hdr['y']; msg=[]                  # the module's corner on the mainboard
        off=max(max(abs(s['pads'][n][0]-hdr['pads'][n][0]-dx),abs(s['pads'][n][1]-hdr['pads'][n][1]-dy)) for n in hdr['pads'])
        if off>0.001 or set(s['pads'])!=set(hdr['pads']): msg.append('header pins are up to %.3f mm off the socket pads'%off)
        for name,holes,posts in (('guide hole',gh,guides),('captive screw',cs,screws)):
            for hx,hy in holes:
                d=min(max(abs(hx+dx-px),abs(hy+dy-py)) for px,py in posts)
                if d>0.001: msg.append('%s at (%.2f, %.2f) of the module is %.3f mm off the nearest standoff'%(name,hx,hy,d))
        if len(gh)!=2 or len(cs)!=2: msg.append('%d guide holes, %d captive screws'%(len(gh),len(cs)))
        box=[dx,dy,dx+size[0],dy+size[1]]
        if box[0]<0 or box[1]<0 or box[2]>msize[0] or box[3]>msize[1]: msg.append('reaches over the mainboard edge: %s'%box)
        under=[]; near=[]
        for r,f in sorted(main.items()):
            b=f['box']; ov=min(box[2],b[2])-max(box[0],b[0])>0 and min(box[3],b[3])-max(box[1],b[1])>0
            gap=max(b[0]-box[2],box[0]-b[2],b[1]-box[3],box[1]-b[3])
            if r.startswith(TALL):
                if ov: msg.append('stands over %s, which is higher than the %g mm under a module'%(r,LIFT))
                elif gap<5: near.append('%s %.1f mm'%(r,gap))
            elif ov and f['id'] not in ('XP_Port_Mainboard_2x12','XP_Standoff_M3x10_Guide','XP_Standoff_M3x10_Screw'): under.append(r)
        # the nets of the two connectors, pin by pin: what the module calls a pin against what the mainboard gives it
        print('%-15s %g x %g mm in %s: corner at (%.1f, %.1f) of the mainboard: %s'%(mod,size[0],size[1],ref,dx,dy,'fits' if not msg else 'DOES NOT FIT'))
        for m in msg: print('    '+m)
        print('    beside it: %s; under it: %s'%(', '.join(near) or 'nothing within 5 mm',', '.join(under) or 'nothing'))
        bad+=len(msg)
sys.exit(1 if bad else 0)
