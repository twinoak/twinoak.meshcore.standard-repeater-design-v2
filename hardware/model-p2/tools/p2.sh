#!/bin/sh
# p2.sh <base|lora|lte> [nr] : board from the design, route (skipped with nr: the stored routes are used), planes, DRC
cd /opt/kc/root/work
chroot /opt/kc/root python3 /work/tools/run_mkboard.py $1 | tail -1
[ "$2" = "nr" ] || timeout 1700 python3 -u tools/router.py $1 2>&1 | tee tmp/route-$1.log | tail -${3:-4}
chroot /opt/kc/root python3 /work/tools/finish.py $1 2>&1 | grep -v "memory leak" | tail -2
python3 tools/drc.py $1 ${4:-3}
