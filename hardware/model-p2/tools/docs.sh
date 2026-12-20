#!/bin/sh
# docs.sh : schematic PDF, layout PDF, front/back views and the placement picture of the P2 board into p2/docs
cd /opt/kc/root/work; D=p2/p2-repeater; N=p2-repeater
mkdir -p p2/docs
chroot /opt/kc/root sh -c "cd /work/$D && kicad-cli sch export pdf -o /work/p2/docs/$N-schematic.pdf $N.kicad_sch >/dev/null 2>&1"
chroot /opt/kc/root sh -c "cd /work/$D && kicad-cli pcb export pdf --mode-multipage --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Silkscreen,B.Silkscreen,F.Fab,B.Fab,Dwgs.User --common-layers Edge.Cuts -o /work/p2/docs/$N-layout.pdf $N.kicad_pcb >/dev/null 2>&1"
# front: copper, silkscreen, fabrication layer and the reference drawing of the enclosure (Dwgs.User)
sh tools/render.sh $D $N p2/docs/$N-front.png 2400 F.Cu,F.SilkS,Edge.Cuts,F.Fab,Dwgs.User
chroot /opt/kc/root sh -c "cd /work/$D && kicad-cli pcb export svg --mode-single --page-size-mode 2 --exclude-drawing-sheet --mirror --layers B.Cu,B.SilkS,Edge.Cuts,B.Fab -o /work/tmp/_b.svg $N.kicad_pcb >/dev/null 2>&1"
rsvg-convert -w 2400 -b white tmp/_b.svg -o p2/docs/$N-back.png
# placement with the nets as straight lines (drawn from the pads; it looks the same routed or not)
python3 tools/plotplace.py p2/docs/$N-placement.png
ls -la p2/docs | grep $N
