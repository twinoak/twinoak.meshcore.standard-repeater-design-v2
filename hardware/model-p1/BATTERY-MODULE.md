# Battery module 3×18650 (1S3P): `hardware/pcb/battery-module`

*Designed 2026-11-16. **Ordered from JLCPCB: 10 boards, assembled, order SMT026111665412; hand soldering
of the holder agreed with JLCPCB on 2026-11-18 (§7); not yet received.** Schematic and board pass KiCad 10.0.6 ERC and DRC with no
errors and no warnings; nothing here has been measured on hardware. §8 lists what was to be checked before ordering.*

*Rev 1.1, the same day: the board stands upright (68 × 104 mm) with the cells along its long side and the
connectors at the lower right, to fit an 80 × 110 mm space with board B at that corner. The optional NTC of
rev 1.0 is gone (Thomas: connector board B has its own solution). Rev 1.0 was 100 × 78 mm with the
connectors along a long side; it is in the history.*

*Rev 1.2, the same evening: J1 is a JST PH header. The first connector board B carries a PH header
(B2B-PH-K-S) at J7, not the EH one its footprint is drawn for, and J1 has to take the same plug.
Thomas checked J1 against the connector B boards and a couple of battery leads the same evening: as drawn
it is right, cut-out wall towards the fuses. JLCPCB's model of the header is turned 180° against the footprint,
so J1 carries a placement offset (§7). The meter check in §3 still comes before the first connection.*

A stackable pack board that replaces the 10 Ah flat LiPo. One module carries three 18650 cells in parallel
with their own protection. Two modules stacked give six cells: about 21 Ah with 3500 mAh cells.

It is a pack, not a charger. Connector board B charges it through J7 exactly as it charges the LiPo today
(BQ24650, 4.20 V, 2.0 A, NTC window on J6). No interface in `INTERFACE-FREEZE.md` is touched.

## 1. Why this size

Measured on TwinOak Bellevue (meshmaster.dk, 14–16 November 2026, the unit deployed with the 10 Ah LiPo):
the battery gives 21–24 mA through the night, about 0.54 Ah or 2.1 Wh per 24 hours. A clear November day
gave 20 Wh from the 10 W panel; a gray one about 0.5 Wh by early afternoon.

| Pack | Without any charging, using 80 % |
|---|---|
| 10 Ah LiPo (today) | about 15 days |
| One module, 10.5 Ah | about 15 days |
| Two modules, 21 Ah | about 31 days |

The charger does not charge below 0.5 °C, so a cold spell is the case the pack has to carry alone.

## 2. The circuit

```
BT1 cell 1 + ──F1──┐
BT1 cell 2 + ──F2──┼── PACK+ ─────────────────────────── J1.2, W1.2
BT1 cell 3 + ──F3──┘      │
                          R1 330R ── VDD ── U1 BAT        C2 100n PACK+ to PACK-
                                      C1 100n to B-
BT1 cells − ───── B- ── Q1A‖Q2A (discharge) ── Q1B‖Q2B (charge) ── PACK- ── J1.1, W1.1
                 U1 VSS      gate DSG ← U1 DOUT    gate CHG ← U1 COUT
                                                   U1 V- ── R2 2k2 ── PACK-
```

- **F1–F3**, one 3 A resettable fuse per cell (SMD1812P300TF/16, the part board B uses as F1). A cell fitted
  reversed, or at a different voltage from the others, sees a loop through two fuses, not a dead short.
- **U1 BQ29700** (TI), the pack protector:

  | Function | Threshold | Delay | Comes back when |
  |---|---|---|---|
  | Over-charge | 4.275 V | 1.25 s | the cells fall to 4.175 V |
  | Over-discharge | 2.80 V | 144 ms | a charger is connected (the IC powers down, 0.1 µA) |
  | Over-current, discharge | 100 mV across the FETs | 20 ms | the load is removed |
  | Over-current, charge | 100 mV across the FETs | 8 ms | the charger is removed |
  | Short circuit | 0.5 V across the FETs | 250 µs | the load is removed |

  4.275 V is 75 mV above the charger's 4.200 V and 54 mV above its reference tolerance (+0.5 %), so the two
  do not meet in normal charging. Board B's 1 % feedback divider can add up to about 40 mV more in the worst
  case, so check VCC at the end of charge on each board B (the first article measured 4.200 V).
  Supply current 4 µA.
- **Q1, Q2**, two FS8205A in parallel (dual N-FET, common drain, SOT-23-6). About 25–32 mΩ from B- to PACK-
  for the pair, so the 100 mV over-current threshold is about 3.1–4 A. Board B charges at 2.0 A at most and
  the Walter's bursts are 1.5 A, both through one module in the worst case.
- **No charger, no fuel gauge, no balancing**: the cells are in parallel and are one cell electrically.

The protector sits in the negative lead. PACK+ is the cells' positive behind the fuses.

### Resistance the module adds

About 60–80 mΩ per module from cell to connector (holder contacts, fuses, FETs), so about 35 mΩ for two
modules in parallel. At an 1.8 A burst that is 60–70 mV on top of the 0.25–0.35 V that `PROJECT-KNOWLEDGE.md`
§5 counts from J7 to the Walter.

## 3. Connectors and stacking

| Ref | Part | Left pin or pad, marked `-` | Right pin or pad, marked `+` | Use |
|---|---|---|---|---|
| J1 | JST B2B-PH-K-S (PH, 2.0 mm), the header fitted at J7 on the first board B | PACK- | PACK+ | takes the pigtail of the module above |
| W1 | two wire pads with strain-relief holes | PACK- | PACK+ | 50 mm pigtail with a JST PHR-2 plug |

- Bottom module: W1 goes to J7 on connector board B.
- Upper module: W1 goes to J1 of the module below. The modules are then in parallel.
- JST PH contacts are rated 2 A and take AWG24 wire at most. J1 and W1 of the lower module carry only the
  upper module's share. The bottom pigtail and J7 carry everything: the 2.0 A charge is exactly the contact
  rating, as it is with the LiPo's own PH lead today.

**The pigtail** is hand-fitted: two AWG24 wires, 50 mm, crimped into a PHR-2 housing (SPH-002T-P0.5S
contacts) or cut from a ready-made PH 2.0 lead. Thread each wire through its relief hole from the side it will
leave on, run it 5 mm along the other side and solder it into its pad. On the upper module the pigtail
leaves downwards; on the bottom module it leaves towards board B.

**Join modules only at the same voltage** (within about 0.1 V). Joined at different voltages the fuller
module trips on over-current, releases and trips again until the two have levelled: harmless but slow, and
the fuses get warm.

### Polarity

Fixed by this board: at J1 and at W1 the left pin or pad is PACK- and the right one PACK+, marked `-` and
`+` in the silkscreen on both sides.

Fixed by no file:

- **J7 on connector board B.** Its footprint is JST EH with pad 1 GND and pad 2 BAT_RAW. The first unit has a
  PH header in those holes, and a 2-pin header fits them either way round. Which pin of that header is plus
  is known only from the board.
- **Which way round J1 sits.** One pigtail has to fit both J7 and J1, so J1 must be turned the same way,
  relative to plus, as the header on J7. As drawn in rev 1.2 the header's pin 1 is on the `-` pad: seen from
  above with the housing wall that lies farther from the pins towards you, `-` is the left pin and `+` the
  right, and the wall with the cut-outs (slits) faces the fuses. Thomas examined the connector B boards and a
  couple of battery leads on 2026-11-16: this matches the header on J7 and the polarity of the batteries'
  plugs.
- **The pigtail.** It is hand-made. Wire colours prove nothing: a buyer's note on the Meshnology pack's
  page says its plug came with the polarity reversed.

Connector board B has no reverse protection on J7, so meter it before the first connection:

1. Board B, nothing plugged in: find the J7 pin with continuity to GND (the D-sub shell, or J6's GND pad)
   and mark it.
2. Module with cells fitted: measure at the pigtail's plug. The cavity that meets the marked pin must be the
   negative one.
3. Stacking: with cells in the lower module, measure the pins of its J1 and check the upper module's plug
   against them in the same way.

The battery lead in use today is a second reference: the same plug held the same way up has plus in the same
cavity.

## 4. The cells

- **Unprotected, flat top, 65 mm.** Protected cells are about 4 mm longer and button tops may not seat.
- Checked at NKON on 2026-11-16: **Molicel INR18650-M35A**, 3500 mAh, 10 A, 18.3 × 65.05 mm, 48 g, flat
  top, €3.99 (€3.79 from 30). LG INR18650-MJ1 (3500 mAh, 10 A) is the alternative: take the flat-top
  version, NKON also lists a button-top one.
- Fit the three cells of a module at the same voltage, `+` end down, towards the connectors, as the
  silkscreen shows. The
  holder itself takes a cell either way round: only the silkscreen and F1–F3 guard against a reversed cell.
- 2 A of charge shared by six cells is 0.33 A per cell, about 0.1 C.

## 5. The temperature sensor

None on the module. The charger's NTC stays on connector board B (J6) with its own lead, as today. The
charge window (0.5 to 41 °C) is only as good as that sensor's contact with the cells: on a frosty morning a
sensor in free air warms faster than 145 g of cells per module do.

## 6. Mechanics

- Board **68 × 104 mm**, upright (68 across, 104 along the cells), 1.6 mm, corner radius 3 mm. Space asked
  for: 80 × 110 mm.
- The cells stand along the long side, `-` ends at the top, `+` ends at the bottom. Fuses, protector, J1 and
  the pigtail pads are in the 13 mm strip below the cells; J1 and W1 are towards the lower right corner, W1
  nearest to it.
- Four M3 holes (3.2 mm), 4 mm in from each edge: **a 60 × 96 mm pattern**. No copper within 3.7 mm of a hole
  centre, on either side, so a metal standoff touches no net.
- Holder: MYOUNG BH-18650-B5BA016 (LCSC C19184086), one SMT part for three cells at 18.5 mm pitch, body
  77.6 × 56.8 mm, 14.8 mm high. A fitted cell stands **about 20 mm** above the board (the holder's floor is
  not dimensioned in the drawing: measure it on the first holder).
- Under the holder: peg holes at all four mirror positions, so the holder seats in either rotation, and four
  3.0 mm holes under the holes in the holder's floor for optional M2.5 screws.

### Stack height, from the mounting plate

| Layer | mm |
|---|---|
| Standoff under the bottom board (through-hole pins stand 1.8 mm proud; 3 mm is the least) | 5.0 |
| Bottom board | 1.6 |
| Standoff between the boards (cells are about 20 mm; 20 mm standoffs are too short) | 22.0 |
| Upper board | 1.6 |
| Upper cells | about 20 |
| **Total** | **about 50** |

With 25 mm standoffs between the boards the total is about 53 mm. Both are inside the 55 mm limit.

## 7. Assembly at JLCPCB

`production/` is a Fabrication Toolkit export (the plugin's own code, run from the command line against
KiCad 10.0.6): Gerbers and drill files, `bom.csv`, `positions.csv`, `designators.csv`, `netlist.ipc`.
Run the plugin once more from your own KiCad before ordering, as for every other board.

| Refs | Part | LCSC | Note |
|---|---|---|---|
| BT1 | BH-18650-B5BA016 | C19184086 | Extended, **Standard PCBA only**; JLCPCB will not reflow it and hand-solders it, at most 20 per order (below); 418 in stock on 2026-11-17 |
| F1–F3 | SMD1812P300TF/16 | C702820 | as F1 on board B |
| U1 | BQ29700DSER | C183096 | WSON-6 1.5 × 1.5 mm |
| Q1, Q2 | FS8205A (TECH PUBLIC), SOT-23-6 | C2830320 | |
| R1 | 330R 0805 | C17630 | Basic |
| R2 | 2k2 0805 | C17520 | Basic |
| C1, C2 | 100n 0805 | C49678 | Basic, as on the other boards |
| J1 | B2B-PH-K-S(LF)(SN) | C131337 | through-hole; `FT Rotation Offset` 180 |

Not in the BOM or the position file: W1 (pigtail), TP1–TP3, H1–H4.

Rotations in `positions.csv`: U1 and Q1/Q2 agree with the pin-1 corner of the LCSC footprints for C183096
and C2830320 (the SOT-23-6 is turned 180° by the plugin). BT1's footprint has the origin, pad numbers and 0°
orientation of the LCSC footprint and sits at 270° on this board.

J1 carries `FT Rotation Offset` = 180. JLCPCB's model of B2B-PH-K-S is turned 180° against KiCad's
`JST_PH_B2B-PH-K` footprint: with rotation 0 the placement preview showed the body about 1 mm off its
silkscreen outline, cut-out wall towards the board edge (Thomas, 2026-11-16). With the offset the body must
fill the outline with the cut-out wall towards the fuses. The same part on any other board needs the same
offset if JLCPCB fits it.

### The holder and reflow (first order, 2026-11-17 and 18)

JLCPCB put the first order (SMT026111665412, 10 boards) on hold on 2026-11-17: C19184086 "is not
heat-resistant", against its standard reflow of 240 °C ± 5 °C. It offered low-temperature paste (about 180 °C,
USD 82.09 extra, weaker joints, and for the whole board), another part, or leaving the holder off.

What the documents say: the datasheet gives the housing as PA46 black (ordering code 5B) and an operating
range of −25 to +85 °C, and no soldering profile. LCSC lists the part as "SMT PA46 Reflow Solder Compatible".
"SMT 180° TYPE" in the ordering code is the mounting style, an angle, not a temperature. Thomas asked JLCPCB
on 2026-11-17 what its note rests on; it did not say. On 2026-11-18 it offered to **hand-solder the holder**,
with the remark that hand soldering is not for more than 20 pieces, and Thomas accepted that for this batch.

So: up to 20 boards in one order, JLCPCB hand-solders the holder (or it is left off and soldered here: six
pads of 5.2 × 7.4 mm). A larger batch needs another holder, and with it a new layout: nothing else in
JLCPCB's stock fits this footprint (every 18650 holder and clip in stock looked through on 2026-11-17; this
is the only three-cell SMD one). What a new layout could use:

| Part | LCSC | In stock 2026-11-17 | Note |
|---|---|---|---|
| BH-18650-B6AA002, one cell, SMD | C7525438 | 560 | housing PA46 UL94 V-0 (datasheet); "Economic and Standard" on JLCPCB's parts page, no difficulty flag; three side by side are about 62 mm wide |
| BH-18650-B6AA007, two cells, SMD | C51885781 | 186 | PA46 by its ordering code (6A); together with one single-cell holder |
| BH-18650-A1BJ035, three cells, through-hole | C49215507 | 132 | PA66 by its ordering code (1B) |

None of these is confirmed by JLCPCB for its standard reflow: the question was put for the first two on
2026-11-17 and not answered. Ask again before a redesign. The only indication is in JLCPCB's parts data: the
SMD holders coded 1B and 5B (this one) are of a product type that the parts page shows as "Standard only,
assembly difficulty high", and those coded 6A are not.

JLCPCB held the same order once more on 2026-11-19: it could not tell BT1's direction. The holder has none:
the datasheet lists one terminal type, six pieces, and both ends are alike, so it may sit either way round,
and the board has a hole for its locating peg in both positions. The + and − on the silkscreen are for the
cells. Write "BT1 has no polarity, either direction" in the order remark next time.

## 8. Before ordering

*The first order went out on 2026-11-17. If item 1 was not done before it, its checks come first in §9.*

1. **Order one holder and three cells first** and check: a flat-top cell makes contact at both ends, the
   height of a fitted cell, the peg position, the floor holes against the board's 3.0 mm holes.
2. In JLCPCB's placement preview check BT1, U1, Q1, Q2 and J1 (pin 1, pink dot). J1 must fill its
   silkscreen outline with the cut-out wall towards the fuses (§7).
3. Re-export `production/` from KiCad after any change and look at the placement preview again. The
   committed export was made with the plugin's command line on Linux; the project opens in KiCad 10 on
   Windows (Thomas, 2026-11-16).

## 9. First-article checks

**On arrival, before anything else:** the holder's six solder joints (hand-soldered by JLCPCB on the first
batch): each pad wetted, the holder flat on the board and on its pegs, no heat marks on the plastic. Then a
flat-top cell in each bay: contact at both ends, and the height of a fitted cell (§6).

1. No cells: 3.6 V from a bench supply on B- / PACK+ (the holder pads), then raise it: charge FETs open at
   4.275 V, close again at 4.175 V. Lower it: discharge FETs open at 2.80 V and stay open until a supply is
   put on J1.
2. With cells: an electronic load on J1, stepped up, to find the over-current trip (expect 3–4 A). A short
   on J1 through an ammeter shunt must open the pack at once and come back when the short is removed.
3. One cell reversed with two good ones fitted: F1–F3 must hold the current down and nothing may get hot.
   Do this once, outdoors, with the pack disconnected.
4. On board B: the charge profile of `CURRENT-SENSE.md` §6 item 4, now through the module: 2.0 A, 4.200 V
   at VCC, DONE at about 200 mA. Then two modules.
5. "Dead-battery dawn" (`CURRENT-SENSE.md` §6 item 5) with the module: after an over-discharge trip the
   BQ29700 waits for the charger, and the BQ24650 only gives 200 mA below 3.10 V.
6. Switch-on: with the module on J7, turn SW1 on and plug the LTE box in a few times. The inrush into the
   470 µF on the Walter adapter must not trip the protector: estimated at about 11 A for under 0.2 ms,
   against a short-circuit trip of about 18 A for 250 µs. If it does trip, the pack comes back when the load
   is unplugged or the charger starts.

## 10. Design files

| File | What |
|---|---|
| `battery-module/battery-module.kicad_sch`, `.kicad_pcb`, `.kicad_pro` | the project (KiCad 10) |
| `lib/TwinOak.kicad_sym` | new symbols `BatteryHolder_3x18650_1S3P` and `FS8205A_SOT-23-6` |
| `lib/TwinOak.pretty/BatteryHolder_MYOUNG_BH-18650-B5BA016_3x18650.kicad_mod` | the holder, from the datasheet and the LCSC footprint |
| `lib/TwinOak.pretty/SolderWire_Pigtail_1x02_P4.6mm_D1.0mm_Relief.kicad_mod` | the pigtail pads |

Rules as on the other boards: 0.2 mm clearance, 0.6/0.3 mm vias, 2 layers, all SMD on the front. The back is
one B- plane. Power tracks are 2.0 mm (PACK+ and B- buses) and copper zones (PACK+, PACK-).
