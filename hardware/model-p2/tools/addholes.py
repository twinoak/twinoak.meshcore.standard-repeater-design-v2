"""addholes.py <board.kicad_pcb>: put on an existing board the mounting holes of boards.py that it does not have yet
(H1, H2 ... in the order of boards.py's list), and leave the rest of the board as it is. Runs inside the KiCad root
(pcbnew). A hole the board has already must stand where boards.py says; a hole is never moved or taken off here.
Board coordinates (boards.py) are turned into sheet coordinates by the offset center.py gave the board, read from H1. Zones are filled again."""
import sys,os,gc
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pcbnew
gc.disable()
import boards,mkboard
MM=pcbnew.FromMM
def run(path):
    b=pcbnew.LoadBoard(path); spec=boards.repeater()
    have={f.GetReference():f for f in b.GetFootprints()}
    # the offset is taken from H1, which every board of boards.py has (the edge's box would include the line width)
    p1=have['H1'].GetPosition(); ox=pcbnew.ToMM(p1.x)-spec['holes'][0][0]; oy=pcbnew.ToMM(p1.y)-spec['holes'][0][1]
    added=0
    for i,h in enumerate(spec['holes']):
        x,y,fpname,netname=h[:4]; ref='H%d'%(i+1)
        if ref in have:
            p=have[ref].GetPosition(); assert abs(pcbnew.ToMM(p.x)-ox-x)<1e-3 and abs(pcbnew.ToMM(p.y)-oy-y)<1e-3,(ref,'not where boards.py has it')
            continue
        f=pcbnew.FootprintLoad(mkboard.fp_path('MountingHole'),fpname); assert f is not None,fpname
        f.SetFPID(pcbnew.LIB_ID('MountingHole',fpname)); f.SetReference(ref); f.SetValue(h[4] if len(h)>4 else 'M3')
        f.SetPosition(pcbnew.VECTOR2I(MM(x+ox),MM(y+oy))); b.Add(f)
        net=b.FindNet(netname) if netname else None
        for p in f.Pads():
            if net is not None and p.GetNumber()=='1': p.SetNet(net)
        f.SetAttributes(f.GetAttributes()|pcbnew.FP_BOARD_ONLY|pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        f.Reference().SetTextSize(pcbnew.VECTOR2I(MM(0.8),MM(0.8))); f.Reference().SetTextThickness(MM(0.12))
        added+=1; print('  %s %s at (%.2f, %.2f) on the board, net %s'%(ref,fpname,x,y,netname))
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(path,b); print('  %d hole(s) added'%added)
if __name__=='__main__': run(sys.argv[1])
