#!/bin/sh
# p2.sh rep [nr] : board from the design and boards.py, planes and pours, sheet, DRC.
# Rev C is routed by hand in KiCad: p2-repeater.routes.json is empty and "nr" (no router) is the normal call.
# Without "nr" the router of rev B runs first (tools/router.py, prune.py; repairs with tools/repair.py) and
# finish.py puts its tracks into the board.
# NOTE: this rebuilds p2-repeater.kicad_pcb from the generator data. Tracks drawn in KiCad are not kept.
cd /opt/kc/root/work
chroot /opt/kc/root python3 /work/tools/run_mkboard.py $1 | tail -1
[ "$2" = "nr" ] || { timeout ${TMO:-3300} python3 -u tools/router.py $1 2>&1 | tee tmp/route-$1.log | tail -${3:-4}; python3 tools/prune.py p2/p2-repeater/p2-repeater.routes.json; }
chroot /opt/kc/root python3 /work/tools/finish.py $1 2>&1 | grep -v "memory leak" | tail -2
chroot /opt/kc/root python3 /work/tools/center.py /work/p2/p2-repeater/p2-repeater.kicad_pcb A3 2>&1 | grep "board corner"
python3 tools/drc.py $1 ${4:-3}
