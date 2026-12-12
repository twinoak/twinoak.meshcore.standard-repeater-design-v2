import sys,os,json,math
sys.path.insert(0,'/work/tools')
import p2_design,boards,mkboard,build_sch_plan
d=p2_design.repeater(); spec=boards.repeater()
sheet_of={b:fn for _,fn,bl in build_sch_plan.PLAN[d.name][1] for b in bl}
out='/work/p2/%s/%s.kicad_pcb'%(spec['dir'],d.name)
dump=mkboard.build(d,spec,sheet_of,out)
print('built',out,'pads',len(dump['pads']))
