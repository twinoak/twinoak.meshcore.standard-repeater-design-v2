# How model-p2 was generated

Everything in `model-p2` comes from one description of the circuit, `p2_design.py` (parts, pins, nets,
LCSC numbers), and one description of the placement, `boards.py`. The scripts turn those into KiCad
files. They are kept here so that it can be seen where each file came from; they are not a supported
tool.

They ran on Linux with KiCad 10.0.6 installed in a separate root (`/opt/kc/root`, seen from inside as
`/`, work directory `/work`). The paths `/opt/kc/root/work` and `/work` are written into several
scripts and have to be changed to run them elsewhere. `mklib.py` also reads P1's library.

| Step | Script | Result |
|---|---|---|
| 1 | `mklib.py`, `mkfp_esp32.py` | `lib/TwinOak.kicad_sym`, `lib/TwinOak.pretty` |
| 2 | `build_sch.py` (`gensch.py`, `build_sch_plan.py`, `design.py`, `symlib.py`) | schematics, project files, library tables; exports the netlist and compares it pin by pin with `p2_design.py`; runs ERC |
| 3 | `run_mkboard.py <base\|lora\|lte>` (`mkboard.py`, `boards.py`) | board with outline, footprints, nets; `<board>.pads.json` for the router |
| 4 | `router.py <board>` (`rcore.c`, `routespec.py`) | `<board>.routes.json` |
| 5 | `finish.py <board>` | tracks, vias, planes and keep-outs in the board, zones filled |
| 6 | `drc.py <board>` | KiCad DRC with schematic parity, summary |

`p2.sh <board>` runs steps 3 to 6; `p2.sh <board> nr` reuses the stored routes. `check_mate.py`
checks that the card headers and holes land on the baseboard's sockets and holes; `chkplace.py` lists
courtyard overlaps. `rcore.c` is compiled with `gcc -O2 -shared -fPIC -o rcore.so rcore.c`.

## The router

`router.py` is a grid router written for these three boards: 0.05 mm grid, front and back layer,
45-degree moves, through vias. Nets with a plane (GND everywhere; VSYS and +3V3 on the LTE card) are
not routed pad to pad: each pad gets a short track to a via, and groups such as a regulator with its
capacitors are first joined on the surface. A connection that finds no way is routed across what is in
its way; the nets it crossed are taken out and routed again, and places that had to give way become
more expensive so that the nets spread out.

It keeps the clearances and widths in `routespec.py`. It does not match lengths, does not know about
impedance or return paths, and does not tidy its tracks. Edits made to a board in KiCad are lost when
`finish.py` runs again: it removes all tracks and zones and puts the stored routes back.
