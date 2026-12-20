"""center.py <board.kicad_pcb> [A4|A3]: set the sheet size if one is given, move a finished board to the middle of its
landscape sheet and put the drill/place
origin and the grid origin on the board's top-left corner. All generator data (boards.py, pads.json, routes.json) stays
in board coordinates with the origin at that corner; in KiCad, choose the grid or drill/place origin as the display
origin to read the same numbers. Run after finish.py (p2.sh does); it refills the zones."""
import sys,pcbnew
MM=pcbnew.FromMM
import re
# everything is moved in the file text: this pcbnew build cannot iterate a board's tracks or drawings from Python
p=sys.argv[1]
PAPER={'A4':(297.0,210.0),'A3':(420.0,297.0)}
paper=sys.argv[2] if len(sys.argv)>2 else None
t0=open(p,encoding='utf-8').read()
if paper:                                             # the sheet the board is drawn on (a 248 mm board needs A3)
    t1=re.sub(r'\(paper "[^"]*"\)','(paper "%s")'%paper,t0,count=1)
    if t1!=t0: open(p,'w',encoding='utf-8').write(t1)
else: paper=re.search(r'\(paper "([^"]*)"\)',t0).group(1)
b=pcbnew.LoadBoard(p)
bb=b.GetBoardEdgesBoundingBox(); x0,y0=pcbnew.ToMM(bb.GetX()),pcbnew.ToMM(bb.GetY()); W,H=pcbnew.ToMM(bb.GetWidth()),pcbnew.ToMM(bb.GetHeight())
PW,PH=PAPER[paper]                                   # landscape
dx,dy=round((PW-W)/2-x0,3),round((PH-H)/2-y0,3)
f6=lambda v:('%.6f'%v).rstrip('0').rstrip('.')
def sh(q): return '(%s %s %s'%(q.group(1),f6(float(q.group(2))+dx),f6(float(q.group(3))+dy))
PAT=r'\((start|end|mid|at|center|xy) ([-\d.]+) ([-\d.]+)'
if abs(dx)>1e-3 or abs(dy)>1e-3:
    t=open(p,encoding='utf-8').read()
    def block(m):
        blk=m.group(0); kind=m.group(1)
        if kind=='footprint':
            # the footprint's own position, and the rule areas inside it (their outlines are stored in board coordinates);
            # everything else in a footprint is relative to it
            blk=re.sub(r'\((at) ([-\d.]+) ([-\d.]+)',sh,blk,count=1)
            return re.sub(r'\n\t\t\(zone\b.*?(?=\n\t\t\(|\n\t\)\s*$)',lambda z:re.sub(PAT,sh,z.group(0)),blk,flags=re.S)
        if kind in ('segment','via','arc','zone','gr_line','gr_rect','gr_circle','gr_arc','gr_poly','gr_text','gr_text_box','dimension','target','image','generated'):
            return re.sub(PAT,sh,blk)
        return blk
    t=re.sub(r'\n\t\(([a-z_]+)\b.*?(?=\n\t\(|\n\)\s*$)',block,t,flags=re.S)
    open(p,'w',encoding='utf-8').write(t)
    b=pcbnew.LoadBoard(p)
cx,cy=round(x0+0.05+dx,3),round(y0+0.05+dy,3)      # the outline's corner: the bounding box includes half the 0.1 mm edge line
corner=pcbnew.VECTOR2I(MM(cx),MM(cy))
ds=b.GetDesignSettings(); ds.SetAuxOrigin(corner); ds.SetGridOrigin(corner)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(p,b)
print('board corner at (%.2f, %.2f) mm on the sheet (moved by %.2f, %.2f)'%(cx,cy,dx,dy))
