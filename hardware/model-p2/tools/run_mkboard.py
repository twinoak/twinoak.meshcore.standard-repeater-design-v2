import sys,os,json,math
sys.path.insert(0,'/work/tools')
import p2_design,boards,mkboard,build_sch_plan
which=sys.argv[1]
d={'base':p2_design.baseboard,'lora':p2_design.card_lora,'lte':p2_design.card_lte}[which]()
spec=getattr(boards,which)()
sheet_of={b:fn for _,fn,bl in build_sch_plan.PLAN[d.name][1] for b in bl}
out='/work/p2/%s/%s.kicad_pcb'%(spec['dir'],d.name)
dump=mkboard.build(d,spec,sheet_of,out)
print('built',out,'pads',len(dump['pads']))
