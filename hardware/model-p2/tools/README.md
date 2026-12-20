# How model-p2 was generated

Everything in `model-p2` comes from one description of the circuit, `p2_design.py` (parts, pins, nets,
LCSC numbers), and one description of the placement, `boards.py`. The scripts turn those into KiCad
files. They are kept here so that it can be seen where each file came from; they are not a supported
tool.

They ran on Linux with KiCad 10.0.6 installed in a separate root (`/opt/kc/root`, seen from inside as
`/`, work directory `/work`). The paths `/opt/kc/root/work` and `/work` are written into several
scripts and have to be changed to run them elsewhere. `mklib.py` also reads P1's library (`hardware/pcb/lib`),
including the battery module's holder footprint, which it copies without the M2.5 screw holes.

| Step | Script | Result |
|---|---|---|
| 1 | `mklib.py`, `mkfp_esp32.py` | `lib/TwinOak.kicad_sym`, `lib/TwinOak.pretty` |
| 2 | `build_sch.py` (`gensch2.py`, `gensch.py`, `build_sch_plan.py`, `design.py`, `symlib.py`) | schematic sheets, project file, library tables; exports the netlist and compares it pin by pin, by net name, with `p2_design.py`; runs ERC. `gensch2.py` draws the wired style: each IC is a hub whose small parts hang off its pin lanes, supplies listed in `POWER` (`build_sch_plan.py`) are power symbols, other nets that leave a block get global labels; blocks are shelf-packed and the smallest paper (A3…A0) that fits is chosen. `gensch.py` (the older label-per-pin style) still provides the shared sheet and project writer |
| 3 | `run_mkboard.py` (`mkboard.py`, `boards.py`) | board with outline (a polygon: the cut corners), footprints, nets, mounting holes, the mechanical footprint of the cavity filter, the reference drawing of the enclosure on `User.Drawings`; `p2-repeater.pads.json` (pads and courtyards, for the checks and the router) |
| 4 | `router.py rep` (`rcore.c`, `routespec.py`) | `p2-repeater.routes.json` — **not run for rev C** (the file is empty; the board is routed by hand) |
| 5 | `finish.py rep` | stored tracks and vias (none), planes, pours and keep-outs from `routespec.py` in the board, zones filled |
| 5b | `center.py <board> A3` | sheet size set, board moved to the middle of the sheet (corner at 86, 75 mm); drill/place and grid origin on the board's top-left corner |
| 6 | `drc.py rep` | KiCad DRC with schematic parity, summary |
| 7 | `docs.sh` | `docs/`: schematic PDF, layout PDF, front and back views, placement with airwires |

`p2.sh rep nr` runs steps 3 and 5 to 6; without `nr` it runs the router too. Helpers: `chkplace.py` lists
courtyard overlaps, parts off the board or in a cut corner, parts on the back, parts on mounting holes,
through-hole pins over a boss of the enclosure and anything in the SIM card's way; `plotplace.py [out.png]`
draws the placement with its airwires and lists the longest nets and the two-pin parts that are far from what
they connect to; `fpsize.py` prints each part's courtyard size; `plotroute.py x0 y0 x1 y1 out.png` draws pads,
routed tracks and the connections the router could not make in a window of the board. `rcore.c` is compiled with
`gcc -O2 -shared -fPIC -o rcore.so rcore.c`.

## Rev C (20 December 2026)

`boards.py` holds the enclosure's dimensions (Gainta HQ011EMS: cavity, bosses, corner posts), the cavity filter's
(sysmocom cf866.5-kt30), and the placement. The placement keeps rev B's arrangement in two blocks: block A (radio,
ESP32, modem) and block B (power). Inside a block the coordinates are rev B's and an offset moves the block
(`A`, `B`), so a part is found where it was on the 120 × 100 mm board; the parts that moved inside a block and
the holders, fuses, protection and `FL1` are written out with their reasons. `mklib.py` adds the footprint
`Sysmocom_cf866.5-kt30_Mount` (four M3 holes on 48 × 48 mm, the body as courtyard, a rule area that leaves only a
pour on the front copper under the body). `routespec.py` holds the VSYS region of inner 2 and the B1−/B2− areas
on the front.

**The generator rebuilds `p2-repeater.kicad_pcb` from scratch.** It was right for laying the board out; once
tracks are drawn in KiCad it must not be run on that file again (`finish.py` removes all tracks and zones).

## Rev B's routing (history)

How the stored result was made: `router.py rep` (via cost 30, 16 rounds) left one connection open, LTE_RX2 from
the modem to `TP23`, fenced in by LTE_RX1. `repair.py p2-repeater.routes.json LTE_RX2 86 20 116 50` routed it
with a plain A* search after taking LTE_RX1 out and putting it back. `prune.py` then removes stubs and splits
tracks where another track of the net ends on them (KiCad counts such ends as dangling); `p2.sh` runs it after
the router.

After the vertical USB-C and the holders' move to the board's centre line (12 December, evening) the board was
routed from scratch again with via cost 45 (`RVAR='{"via_cost":45}'`): everything routed, no repair needed.

Earlier, after the hole and holder change of 12 December the board was routed again from scratch (`router.py rep`, via cost
30): it left one modem ground pad (U15.52) without a via, joined with `REPAIR_FROM=U15.52 REPAIR_TO=copper repair.py
... GND`. By hand in `p2-repeater.routes.json`: two same-net via pairs pushed 0.1 mm apart (drill spacing), and a GND
stub at U6's exposed pad joined to the pad.

Before that, the NTC change of 12 December (connector `J4` removed, `RT1` moved to the front) was made on the stored routes
instead of routing again: `prune.py <routes.json> TS` with `PRUNE_ANCHOR` removed the dead branch to `J4`, and
`repair.py` with `REPAIR_FROM=RT1.1 REPAIR_TO=copper` (and the same for `RT1.2` on GND) joined the moved part
to the copper already there.

Environment variables of `router.py`: `RVAR='{"via_cost":30}'` runs one setting only, `ROUT=.x` writes
`p2-repeater.x.routes.json` (to run settings side by side and keep the better one).

## The router

`router.py` is a grid router written for these boards: 0.05 mm grid, front and back layer, 45-degree
moves, through vias. Nets with a plane (GND; VSYS on inner 2) are not routed pad to pad: each pad gets a
short track to a via, and groups such as a regulator with its capacitors are first joined on the surface.
A connection that finds no way is routed across what is in its way; the nets it crossed are taken out and
routed again, and places that had to give way become more expensive so that the nets spread out.

It keeps the clearances and widths in `routespec.py`. It does not match lengths, does not know about
impedance or return paths, and does not tidy its tracks. All generator data (`boards.py`, `*.pads.json`, `*.routes.json`) is in board coordinates with the origin at the
board's top-left corner; `center.py` moves only the finished `.kicad_pcb`. Edits made to a board in KiCad are lost when
`finish.py` runs again: it removes all tracks and zones and puts the stored routes back (for rev C: none).
