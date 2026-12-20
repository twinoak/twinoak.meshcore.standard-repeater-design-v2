#!/bin/sh
# p2.sh rep [nr] : board from the design and boards.py, routing, planes and pours, sheet, DRC.
# The board is routed by tools/router.py (rev C about ten minutes, rev D about four), with the setting in RVAR below.
# After it: prune.py (stubs out, track ends led onto custom pads), widen.py (supply paths widened, second vias).
# "nr" = no router: the tracks already in p2-repeater.routes.json are put back as they are (after a change that
#        moves no pad). A connection the router leaves open is repaired with tools/repair.py.
# NOTE: this rebuilds p2-repeater.kicad_pcb from the generator data. Tracks drawn or moved in KiCad are not kept.
cd /opt/kc/root/work
R=p2/p2-repeater/p2-repeater.routes.json
chroot /opt/kc/root python3 /work/tools/run_mkboard.py $1 | tail -1
[ "$2" = "nr" ] || { RVAR=${RVAR:-'{"via_cost":60}'} timeout ${TMO:-3300} python3 -u tools/router.py $1 2>&1 | tee tmp/route-$1.log | tail -${3:-4}; python3 tools/prune.py $R; python3 tools/widen.py $R; }
chroot /opt/kc/root python3 /work/tools/finish.py $1 2>&1 | grep -v "memory leak" | tail -2
chroot /opt/kc/root python3 /work/tools/center.py /work/p2/p2-repeater/p2-repeater.kicad_pcb A3 2>&1 | grep "board corner"
python3 tools/drc.py $1 ${4:-3}
