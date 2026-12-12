import sys,os,json
sys.path.insert(0,'/work/tools')
import pcbnew,p2_design,mkboard
d=p2_design.repeater(); out={}
for r in d.order:
    lib,name=d.comps[r].fp.split(':')
    if (lib,name) in out: continue
    f=pcbnew.FootprintLoad(mkboard.fp_path(lib),name)
    cy=f.GetCourtyard(pcbnew.F_CrtYd); bb=cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False)
    out[(lib,name)]=[round(pcbnew.ToMM(v),2) for v in (bb.GetX(),bb.GetY(),bb.GetX()+bb.GetWidth(),bb.GetY()+bb.GetHeight())]
for r in d.order:
    k=tuple(d.comps[r].fp.split(':')); b=out[k]; print(r,name if False else k[1][:38],b,'%.1fx%.1f'%(b[2]-b[0],b[3]-b[1]))
