# How model-p2 was generated

Everything in `model-p2` comes from one description of the circuit, `p2_design.py` (parts, pins, nets,
LCSC numbers), and one description of the placement, `boards.py`. The scripts turn those into KiCad
files. They are kept here so that it can be seen where each file came from; they are not a supported
tool.

They ran on Linux with KiCad 10.0.6 installed in a separate root (`/opt/kc/root`, seen from inside as
`/`, work directory `/work`). The paths `/opt/kc/root/work` and `/work` are written into several
scripts and have to be changed to run them elsewhere. `mklib.py` also reads P1's library (`hardware/pcb/lib`),
including the battery module's holder footprint, which it copies without the M2.5 screw holes and with one peg
hole instead of four (see "Working on the saved files").

| Step | Script | Result |
|---|---|---|
| 1 | `mklib.py`, `mkfp_esp32.py` | `lib/TwinOak.kicad_sym`, `lib/TwinOak.pretty` |
| 2 | `build_sch.py` (`gensch2.py`, `gensch.py`, `build_sch_plan.py`, `design.py`, `symlib.py`) | schematic sheets, project file, library tables; exports the netlist and compares it pin by pin, by net name, with `p2_design.py`; runs ERC. `gensch2.py` draws the wired style: each IC is a hub whose small parts hang off its pin lanes, supplies listed in `POWER` (`build_sch_plan.py`) are power symbols, other nets that leave a block get global labels; blocks are shelf-packed and the smallest paper (A3…A0) that fits is chosen. `gensch.py` (the older label-per-pin style) still provides the shared sheet and project writer |
| 3 | `run_mkboard.py` (`mkboard.py`, `boards.py`) | board with outline (a polygon: the cut corners), footprints, nets, mounting holes, the mechanical footprint of the cavity filter, the reference drawing of the enclosure on `User.Drawings`; `p2-repeater.pads.json` (pads and courtyards, for the checks and the router) |
| 4 | `router.py rep` (`rcore.c`, `routespec.py`) | `p2-repeater.routes.json`: tracks and vias (about ten minutes) |
| 4b | `prune.py <routes.json>` | stubs removed, tracks split where another track of the net ends on them, track ends that stop in the cut corner of a custom-shaped pad led on to the pad's centre |
| 4c | `widen.py <routes.json>` | supply paths (the paths between the `heavy` parts of a net in `routespec.py`) widened where the clearances allow; a second via where such a path changes layer between tracks of 0.8 mm or more |
| 5 | `finish.py rep` | stored tracks and vias, planes, pours and keep-outs from `routespec.py` in the board, zones filled |
| 5b | `center.py <board> A3` | sheet size set, board moved to the middle of the sheet (corner at 86, 75 mm); drill/place and grid origin on the board's top-left corner |
| 6 | `drc.py rep` | KiCad DRC with schematic parity, summary |
| 7 | `docs.sh` | `docs/`: schematic PDF, layout PDF, front and back views, placement with the nets as straight lines |

`p2.sh rep` runs steps 3 to 6; `p2.sh rep nr` leaves out 4 to 4c and puts the stored routes back as they are. Helpers: `chkplace.py` lists
courtyard overlaps, parts off the board or in a cut corner, parts on the back, parts on mounting holes,
through-hole pins over a boss of the enclosure and anything in the SIM card's way; `plotplace.py [out.png]`
draws the placement with its airwires and lists the longest nets and the two-pin parts that are far from what
they connect to; `fpsize.py` prints each part's courtyard size; `plotroute.py x0 y0 x1 y1 out.png` draws pads,
routed tracks and the connections the router could not make in a window of the board. `rcore.c` is compiled with
`gcc -O2 -shared -fPIC -o rcore.so rcore.c`.

## Rev E: mainboard and two modules (25 December 2026)

Rev E is not generated from `p2_design.py`. It is **made from rev C's saved files**, so that what was drawn and
routed there by hand is kept; `p2-repeater/` is only read. `python3 tools/p2m.py` runs all steps, `p2m.py sch`,
`p2m.py pcb` … one of them. Like the rest of this folder it ran on Linux with KiCad 10.0.6 in a separate root
(`KICAD_ROOT`, default `/opt/kc/root`; set it to nothing where KiCad is installed in the system itself). Work
files go to a temporary folder, nothing is written beside the projects.

| Step | Script | What it does |
|---|---|---|
| `lib` | `mkport.py` | The symbol `XP_Port` and the footprints `XP_Port_Module_2x12`, `XP_Port_Mainboard_2x12`, `XP_Guide_Hole_M3`, `PEM_PFK-M3-40`, `XP_Standoff_M3x10_Guide`, `XP_Standoff_M3x10_Screw` in `lib/`. The pin table and the pad pattern in this file are the port's definition (`../XP-PORT.md` puts it in words). `mklib.py` calls it at its end, because it writes the symbol library anew. |
| `sch` | `p2m_sch.py` (`sheetkit.py`, `rails.py`) | The sheets of the three projects from rev C's sheets. A symbol that stays keeps its identifier, so rev C's footprint still belongs to it; a part that went to another board is taken out with the wires that then lead nowhere; the port, the bus switches, the LTE module's series resistors and the rail LEDs are drawn in. `sheetkit.py` is the editing kit (take out, copy a part, wire, label, power symbol), working on the text of a saved sheet. The output is the same on every run. |
| `pcb` | `p2m_dump.py`, `p2m_plan.py`, `p2m_pcb.py` | The three boards from rev C's board. **`p2m_plan.py` is where the placement is written down**: the module standard (`MOD_W`, `PORT`, `GUIDE`, `SCREW`, `PORT_A`, `PORT_B`) and, per board, the *groups* (an area of rev C's board with a rigid move: the parts in it go along, and every track piece and via wholly inside it), the parts placed singly and the parts added. It decides which of rev C's copper stays (the rules are in its head comment: loose ends are taken back as KiCad's own check counts them, a piece of copper takes the net of the pads it stood on, anything too near a new part, another group or the edge goes) and writes a plan and a picture of it. `p2m_pcb.py`, inside KiCad, carries the plan out on a copy of rev C's board, compares every pad's place with the plan, sets every pad's net and every part's symbol link from the new netlist, draws outline, planes and texts. **No tracks are drawn.** |
| `silk` | `silkrefs.py` | Designators: on the mainboard only those of the parts that are new or were placed singly, on the modules every one that is no longer clear (`place()` has a parameter for that now). |
| `check` | `p2m_check.py`, `p2m_mech.py`, KiCad's DRC | `p2m_check.py`: the three netlists are rev C's with exactly the changes written out in the script, pin by pin; ERC; then every pin of the ESP32 and the RAK4630 followed through signal nets, series resistors, bus switches and both ports, with the modules in either port, against what it reaches on rev C. `p2m_mech.py`: header pins over socket pads, guide holes and captive screws over their standoffs, outline on the board and off the tall parts, for both modules in both ports. DRC with schematic parity on the three boards. |

Also new: `p2m_drawing.py` (the two dimension drawings in `docs/`, from the numbers in `p2m_plan.py`). `mk3d.py`
draws the port's header, socket, captive screw and the two kinds of standoff; `set3d.py` covers all four boards.

**`p2m.py pcb` writes the three boards anew from rev C's board.** That is its use as long as rev E is a trial:
route on in `p2-repeater`, run it again, and the modules have the new tracks. Once a rev E board has been worked
on in KiCad, do not run it for that board any more; from then on rev E is changed on its saved files, as rev C
is.

Result on 25 December 2026, from rev C's board with 875 track pieces and 95 vias: mainboard 275 and 44 kept, LoRa
module 162 and 15 (of the 210 and 18 in its group), LTE module 243 and 21 (of 302 and 31 in its groups). Checks:
netlists as expected (93 parts / 307 pins, 46 / 189, 74 / 384), ERC clean, 84 MCU pins the same through the
ports in both arrangements, both modules fit both ports, DRC without error or parity difference; open
connections 73, 23 and 85. KiCad reads and writes each of the three boards back byte for byte.

## Rev C (20 December 2026)

`boards.py` holds the enclosure's dimensions (Gainta HQ011EMS: cavity, bosses, corner posts), the cavity filter's
(sysmocom cf866.5-kt30), and the placement. The placement keeps rev B's arrangement in two blocks: block A (radio,
ESP32, modem) and block B (power). Inside a block the coordinates are rev B's and an offset moves the block
(`A`, `B`), so a part is found where it was on the 120 × 100 mm board; the parts that moved inside a block and
the holders, fuses, protection and `FL1` are written out with their reasons. `mklib.py` adds the footprint
`Sysmocom_cf866.5-kt30_Mount` (four M3 holes on 48 × 48 mm, the body as courtyard, a rule area that leaves only a
pour on the front copper under the body and for 1.5 mm around it). `routespec.py` holds the VSYS region of
inner 2 and the B1−/B2− areas on the front.

**The generator rebuilds `p2-repeater.kicad_pcb` from scratch**, from `boards.py` and the stored routes. Once
tracks are drawn or moved in KiCad it must not be run on that file again (`finish.py` removes all tracks and
zones and puts the stored ones back).

### Working on the saved files (20 December 2026, the holders)

Once the board is touched in KiCad the generator cannot be run on it again, and it also writes every identifier
in the board anew and the footprints in another order, so even an untouched board comes out as a different file.
A change that starts in the design or in the library is therefore brought into the saved files by three
scripts, which change what they are told to and nothing else:

| Script | What it does |
|---|---|
| `updatefp.py <board> REF …` | Brings the named footprints of an existing board up to the library and to `p2_design.py`, in place: pads the library no longer has are taken off, new drawings put on, description, value, fields and the fitted / in-BOM flags set; the footprint keeps its identifier, position, rotation and designator, the remaining pads keep their identifiers and nets. Zones are filled again. A pad the board does not have yet is refused (it would need a net). Loading and saving a board that pcbnew wrote leaves every other line as it was. |
| `fitted.py <sheet> <out> REF=yes\|no … [--note OLD NEW]` | Sets the "do not populate" flag of the named symbols in a sheet saved by KiCad and replaces a field text, byte for byte (line endings included). |
| `chkrepo.py <project folder>` | Checks saved sheets and board against `p2_design.py` without writing: netlist pin by pin, the fitted flag of every part, ERC, DRC with schematic parity. |
| `updatesym.py <sheet> <out> REF …` | Brings named symbols of a saved sheet up to `p2_design.py`: value, footprint, fields. A new field `Function` is shown one line beyond the value; other new fields are hidden. Byte for byte. |
| `sheetedit.py replace <sheet> <out> OLD NEW LIB_ID DX DY` | Puts another symbol in the place of `OLD`, moved by DX, DY, as `NEW`; its pins must land on `OLD`'s pins (or on nothing). Adds it to the sheet's library cache. |
| `sheetedit.py remove <sheet> <out> REF …` | Takes symbols out, with the wires, power symbols, labels and junctions that then lead nowhere; stops if more would go than a removed part can explain. |
| `silkrefs.py <board>` | One rule for all parts' texts: the designator on F.Silkscreen (0.8 mm / 0.15 mm, upright, beside the part, clear of pads, holes, other silkscreen, the board edge and other parts' bodies), one `${REFERENCE}` and the value (or `Function`) on F.Fab. Designators already clear on the silkscreen stay where they are. Needs shapely on the host. |
| `addholes.py <board>` | Puts on the board the holes of `boards.py` it does not have yet (`H11`…), on their net; never moves a hole. |
| `placeparts.py <board> [--remove REF …] [--drop-text TEXT …] [--add REF …] [--texts]` | Takes parts off (and the tracks and vias that then lead nowhere), takes silkscreen texts off, puts new parts on at `boards.py`'s place with nets and fields, and `boards.py`'s new texts. Not routed. |

The holder change: `mklib.py` (footprint with the one hole at −36.0 / −25.85, a silkscreen ring round it, a dot
outside the body, the peg on the fabrication layer), `p2_design.py` (holders fitted), then
`updatefp.py p2-repeater.kicad_pcb BT1 BT2` and `fitted.py power.kicad_sch … BT1=yes BT2=yes --note …`.
Result in the board file: the two footprints (three holes off, three circles on, description, note, flag) and
the fill of the four GND zones; in `power.kicad_sch` four lines. `chkrepo.py`: 631 pins, no mismatch; 192 parts'
flags as in the design; ERC clean; DRC no error, no open connection, no parity difference, the same 26
silkscreen warnings as before. `p2-repeater.pads.json` has the six holes less. `p2.sh rep nr` on a scratch copy
gives a board with the same DRC result, so the generator and the saved board still describe the same thing.

Where the peg is, and how that was found, is in the comment at the holder in `mklib.py` and in `../README.md`
("Batteries").

The changes of 20 December, evening, were made the same way, on the saved files and without routing:
`p2_design.py` (one value per part number and the field `Function`; `SW4` for `J2`; `J3` gone; `R1`/`R2` not
fitted), `boards.py` (`SW4`'s place, the ON/OFF texts, the support holes `SUPPORT`), `mklib.py` (`SW_DPDT_Toggle`
symbol, `SW_Toggle_CAX_MTS202_DPDT` footprint), `mkboard.py` and `gensch2.py` (the field `Function` shown where the
value is), then `updatesym.py` on the three sheets, `sheetedit.py replace … J2 SW4 TwinOak:SW_DPDT_Toggle 7.62 0`
and `sheetedit.py remove … J3` on `power.kicad_sch`, `fitted.py … R1=no R2=no`, and on the board `updatefp.py`
(the eight parts with new values, `R1`, `R2`), `addholes.py`, and `placeparts.py --remove J2 J3 --drop-text
"P- P+ B- B+" "- BAT +" --add SW4 --texts`. `chkrepo.py`: 629 pins, no mismatch; flags as in the design; ERC clean;
DRC no error but the four open connections to `SW4`, no parity difference. The generator (`p2.sh rep nr`) is no
longer in step with the board: its stored routes run where `SW4` now stands.

### 3D models (25 December 2026)

| Script | What it does |
|---|---|
| `mk3d.py [folder]` | Builds `lib/TwinOak.3dshapes`: the STEP models of the parts that have none in KiCad's library (holder and cells, filter, toggle switch, RAK4630, GM02S, SIM holder, vertical USB-C, tactile switch, VQFN-16 3.5 mm, screw terminal, PTC 1812, LPS4018, SHT4x, the screws and standoffs of the mounting holes; for rev E the expansion port's header, socket, captive screw and standoffs). Needs CadQuery (`pip install cadquery`); runs anywhere, no paths to change. Each model is drawn in its footprint's frame; the helpers take footprint coordinates and turn y over, because KiCad's 3D y points up. |
| `set3d.py [--check]` | The one list of which footprint gets which model. Sets the `(model …)` entries of the boards (`p2-repeater` and, where they exist, rev E's three) and of `lib/TwinOak.pretty` to that list and changes nothing else in those files (line ends kept); `--check` only reports. Refuses while the board is open in KiCad. `mklib.py` calls it for the library at its end. |

Why `set3d.py` and not the library alone: six kinds of KiCad's own footprints on this board (`Fuse_1812_4532Metric`,
`L_Coilcraft_LPS4018`, the SHT4x, the MX126 terminal, `Texas_DRC0010J`, `Texas_RGV0016A_…`) name a model that
KiCad's library does not contain, and the mounting holes get their screws; those entries exist in the board file
only. After "Update footprints from library" in KiCad on such a footprint, run `set3d.py` again. Checked on
25 December: the board after `set3d.py` differs from the board before in model entries only, KiCad's own
`SaveBoard` writes it back byte for byte, and DRC gives the same result; all 192 entries name an existing file.

### Rev C's routing (20 December 2026)

`router.py rep` with via cost 60 (`RVAR='{"via_cost":60}'`, the setting in `p2.sh`): everything routed in two
rounds, 547 s, no repair. Via cost 45 routed everything too, with more vias (463 against 419) and more track
(4.55 m against 4.29 m). 80 and 140 were tried on earlier versions of the rules: 80 routed everything once;
otherwise both were stopped early with connections still open. What was changed for this board:

- `routespec.py`: the router takes the board for a rectangle, so the four cut corners are keep-outs for it
  (`_corners`); the enclosure's boss tabs are keep-outs for back tracks and for vias (`_bosses`); both are for the
  router only and make no rule area in the board. The VSYS group at `U10` is `U10`, `C37`.
- `routespec.py`, `heavy`: the lists for VLOAD+ and 3V3_LORA named each other's capacitors (harmless on rev B,
  where everything was close). VLOAD+ now has `C22`/`C23` (the LoRa converter's input capacitors) and not `U6`: a
  wide track cannot end on a 0.25 mm pin, and with `U6` as the heavy end the router drew the whole 100 mm feed at
  0.25 mm. Now the feed is 1.0 mm to the capacitors and the pins hang on them.
- `mkboard.py` writes the outline of custom-shaped pads into `pads.json` (`poly`); `prune.py` uses it. The router
  works with pad boxes and had ended LXL2 in the cut corner of `L2`'s pad, beside the copper.
- `widen.py` is new (step 4c).
- `mklib.py`: the filter's rule area is 1.5 mm larger than the body all round. The result before that had
  three vias 0.0–0.05 mm and two tracks 0.15–0.2 mm from the body's edge.

Checks that are not in `drc.py`: no back track or via on a boss tab, nothing on the front within 1.5 mm of the
filter, and the narrowest track on each supply path (printed by `widen.py`; the result is in `../README.md`).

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
`finish.py` runs again: it removes all tracks and zones and puts the stored routes back.
