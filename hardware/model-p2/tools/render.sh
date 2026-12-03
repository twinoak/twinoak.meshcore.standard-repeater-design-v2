#!/bin/bash
# render.sh <dir-under-/work> <board-name> <out.png> [width] [layers]
D=$1; N=$2; O=$3; Wd=${4:-1400}; L=${5:-F.Cu,B.Cu,F.SilkS,Edge.Cuts,F.CrtYd,F.Fab,B.Fab}
chroot /opt/kc/root sh -c "cd /work/$D && kicad-cli pcb export svg --mode-single --page-size-mode 2 --exclude-drawing-sheet --layers $L -o /work/tmp/_r.svg $N.kicad_pcb >/dev/null 2>&1"
rsvg-convert -w $Wd -b white /opt/kc/root/work/tmp/_r.svg -o $O
