#!/bin/sh
# p2.sh rep [nr] : board from the design, route (skipped with nr: the stored routes are used), planes, DRC
# connections the router leaves open: tools/repair.py <routes.json> <net> x0 y0 x1 y1, then p2.sh rep nr
cd /opt/kc/root/work
chroot /opt/kc/root python3 /work/tools/run_mkboard.py $1 | tail -1
[ "$2" = "nr" ] || { timeout ${TMO:-3300} python3 -u tools/router.py $1 2>&1 | tee tmp/route-$1.log | tail -${3:-4}; python3 tools/prune.py p2/p2-repeater/p2-repeater.routes.json; }
chroot /opt/kc/root python3 /work/tools/finish.py $1 2>&1 | grep -v "memory leak" | tail -2
chroot /opt/kc/root python3 /work/tools/center.py /work/p2/p2-repeater/p2-repeater.kicad_pcb 2>&1 | grep "board corner"
python3 tools/drc.py $1 ${4:-3}
