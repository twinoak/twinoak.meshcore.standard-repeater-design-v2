"""TwinOak copy of KiCad's ESP32-S3-WROOM-1 footprint for the LTE card:
- no thermal vias in the ground pad (P1 rule: no via in a pad; 0.2 mm drills are below the board minimum),
- the keep-out is the antenna end of the module only (the stock footprint reserves 48 x 21 mm, more than the card has),
- the courtyard is the module body."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sx
SRC=('/usr/share/kicad/footprints' if os.path.exists('/usr/share/kicad/footprints') else '/opt/kc/root/usr/share/kicad/footprints')+'/RF_Module.pretty/ESP32-S3-WROOM-1.kicad_mod'
NAME='ESP32-S3-WROOM-1_EdgeAntenna_NoVias'
def build(outdir):
    t=sx.parse(open(SRC).read()); out=[]; cy=False
    for it in t:
        if isinstance(it,list):
            k=it[0]
            if k=='pad' and str(it[1])=='41' and str(it[2])=='thru_hole': continue
            if k=='fp_line' and str(sx.first(it,'layer')[1])=='F.CrtYd':
                if not cy:
                    cy=True
                    out.append(sx.parse('(fp_rect (start -9.75 -13.0) (end 9.75 13.45) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))'))
                continue
            if k=='fp_text' and 'KEEP-OUT' in sx.dump(it): continue
            if k=='zone':
                pg=sx.first(it,'polygon'); pts=sx.first(pg,'pts')
                pts[1:]=[sx.parse('(xy %s %s)'%(x,y)) for x,y in ((-9,-6.75),(9,-6.75),(9,-12.75),(-9,-12.75))]
        out.append(it)
    out[1]=sx.Q(NAME) if hasattr(sx,'Q') else NAME
    t=sx.dump(out)
    # P2 rev B: the holder BT2 on the back has a contact pad under the antenna end. The keep-out still forbids
    # tracks, vias and pours there; pads and footprints are allowed so that the (unfitted) holder is not a DRC error.
    # The RF consequence is in the README. Rev C has nothing under the antenna end (the holders are on the front, at
    # the other end of the board); the footprint is left as it is.
    t=t.replace('(pads not_allowed)','(pads allowed)').replace('(footprints not_allowed)','(footprints allowed)')
    open(os.path.join(outdir,NAME+'.kicad_mod'),'w',newline='\n').write(t+'\n')
    return NAME
if __name__=='__main__':
    W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print(build(W+'/p2/lib/TwinOak.pretty'))
