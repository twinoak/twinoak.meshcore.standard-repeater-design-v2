# Model P2 — single board (rev C, for the Gainta HQ011EMS)

Status 25 December 2026: **placed, being routed by hand.** The board stands upright (147 × 248 mm, the way it
sits in the enclosure), every part has a place and, since 25 December, a 3D model ("3D models" below), the pours
are drawn, and Thomas is routing it in KiCad: as saved on 25 December at 00:01 it has 873 track segments and 95
vias, and KiCad's DRC with schematic parity reports no parity difference and no error other than 81 open
connections. Schematic and board are in `p2-repeater/`. Nothing is reviewed by a person, nothing ordered. Read
"Check before ordering" before spending money.

**Rev E, modular (25 December 2026, a trial beside rev C):** the same circuit as a mainboard with two identical
expansion ports and two plug-in modules, LoRa and LTE/management, one either side of the cavity filter. Sheets and
placed boards are in `p2-mainboard/`, `p2-module-lora/` and `p2-module-lte/`; the port is described in
[`XP-PORT.md`](XP-PORT.md), the rest in "Rev E: mainboard and two modules" below. Rev C in `p2-repeater/` is what
rev E was made from and is unchanged. Everything else in this file is about rev C. (The letter D is taken: rev D is the test with a Walter on a
socket, on the branch `Test-of-using-Walter-in-P2`.)

**On the board since 24 December** (until then in the schematic only): the status LEDs, the STATUS button with its
rail LEDs, the amber CHG LED and card detect (23 December; "Status LEDs, STATUS button and card detect" below), and
`U10`'s CE on the USB input so that USB never feeds the battery (22 December; `R52`).

**What in this file is current.** Revised on 24 December, with the rail names of 21 December (`VPANEL_RAW`,
`VPANEL`, `VCHG_IN`, `VMAIN`, `VBAT`, `VCELL`, `VLOAD`, `VSYS`, `3V3_LORA`, `3V3_MGMT`, `3V3_AON`): "Placement of
24 December", "What is on the board", "Enclosure and mounting", "Cavity filter", "Batteries", "Master switch",
"Mechanics", "3D models" (25 December), "Layers, planes and pours", "Routing", "What has been checked".
Everything dated 20 December below, and the whole of "Changes from rev B", is the history of the layout that lay
on its side and was routed by machine; its coordinates are that layout's. The clean-up of 21 December (parts
that went: `J6`, `JP1`, `R1`, `R2`, `R6`, `C8`, the service pads `TP18`–`TP24`; headers `J12`–`J14` that came) is
in the tables here, not described.

Changed on the saved files in the evening of 20 December (without re-routing; `tools/README.md`, "Working on the
saved files"):
- **No external battery**: the connector `J3` is gone; the onboard cells are the only battery.
- **Master switch on the board**: `SW4`, a DPDT toggle switch (CAX MTS202YB-10.8, LCSC C56132233), in the place of
  the connector `J2` for an external switch, with OFF and ON on the silkscreen. The links `R1`/`R2` are not fitted
  any more. **Not routed.** See "Master switch".
- **Three support holes** `H11`–`H13` (M3, for 8 mm standoffs) at the left ends of the holders. See "Enclosure and
  mounting".
- **One value per part number** in the BOM, so that JLCPCB's BOM tool no longer stops at "multiple lines matched to
  the same part": the LEDs are `RED`/`GRN`/`BLU`, the push buttons `KH-6X6X5H-STM`, both USB sockets `USB-C`, both
  kinds of PTC `3A PTC`. What a part is for (CHG, DONE, RESET LoRa, RESET ESP, BOOT, USB-C LoRa, USB-C ESP32,
  MASTER) is the field `Function`, shown on the sheet under the value and on the fabrication layer instead of it.

Changed later on 20 December, after the routing: the two cell holders `BT1` and `BT2` are **fitted by the
assembler** (they were DNP), and their footprint has **one hole for the holder's one locating peg** instead of
four, so that the holder has one direction on the board. See "Batteries" and item 9 of "Check before ordering".
Only the two footprints and the ground fill around the six holes that went have changed on the board; no part
and no track has moved.

P1 (`../model-p1`) is the socketed design: platform board, connector boards, RAK adapter and a Walter
module. P2 rev A (28 November, in git history) was the same repeater as a baseboard with a LoRa card and an
LTE card. Rev B (12 December, in git history, routed) put everything on one 120 × 100 mm board with the battery
holders on the back. **Rev C is the same circuit on a 248 × 147 mm board that screws straight onto the floor of
a Gainta HQ011EMS**, with the holders on the front and the cavity filter on the board.

## Rev E: mainboard and two modules (25 December 2026)

Status: **sheets drawn and checked against rev C, boards placed, routing carried over from rev C where it still
fits, the rest open. Nothing built.** Which of rev C and rev E goes on is not decided.

Why: the two radios become parts that can be changed in the field without a soldering iron, and the mainboard
no longer depends on which radio or modem is used. A module is located by two guide pins before its connector
touches (on V1 the card had to be lowered onto its pins by eye) and held by two captive screws that are turned by
hand. The port, its rules and its mechanics are in [`XP-PORT.md`](XP-PORT.md).

![Mainboard with both modules](docs/p2-rev-e-assembly.png)

**What is where**

| Board | Size | On it | Parts in the schematic |
|---|---|---|---|
| `p2-mainboard/` | 147 × 248 mm, rev C's outline and holes | panel input, charger, protection, cells, master switch, shunts, INA3221, `3V3_AON`, SHT40 and the I2C header, the cavity filter, the STATUS button, two ports `J21`/`J22` with eight standoffs `H14`–`H21` | 93 |
| `p2-module-lora/` | 43 × 88 mm | RAK4630, its 3.3 V converter `U6` with the kill input, USB-C, reset button, SWD header, LEDs | 46 |
| `p2-module-lte/` | 43 × 112 mm | ESP32-S3, GM02S, SIM holder, U.FL, USB-C with the power path `U10`/`D9`, 3.3 V converter `U11`, 1.8 V, buttons, the recovery and modem headers, LEDs | 74 |

**What is different from rev C's circuit.** Everything else is rev C pin for pin (`tools/p2m_check.py` compares it):

1. The port between the boards, 24 pins, cross-wired on the mainboard so that either module works in either port.
2. Seven series resistors `R64`–`R70` (470R) on the LTE module's port lines. Rev C had them at the RAK4630's end
   only; now each module protects its own pins.
3. The I2C bus with the INA3221 and the SHT40 stays on the mainboard, pulled up there with 4k7 to `3V3_AON`
   (`R21`, `R22`; they were 2k2 to `3V3_LORA`). Each module joins it through two BSS138 (`Q8`/`Q9` with
   `R62`/`R63` on the LoRa module, `Q10`/`Q11` with `R38`/`R39` on the LTE module), so that a module that is off
   does not hold the bus down. The series resistors `R32`/`R33` are gone, and the ESP32's IO11 (`I2C_PU`) is not
   connected: the ESP32's pull-ups are on `3V3_MGMT`.
4. The SHT40 and the I2C header `J7` run from `3V3_AON`, not from `3V3_LORA`: the sensor answers with the LoRa
   module off or out.
5. Rail LEDs: each module has its own (`D15` on the LoRa module; `D14`, `D16` on the LTE module), their cathodes
   come back through the port to the STATUS button, which stays on the mainboard with two LEDs of its own (`D17`
   `VLOAD`, `D18` `3V3_AON`). Still hardware only: no firmware involved.

**The boards** were made by script from rev C's board as saved on 25 December (`tools/README.md`, "Rev E"), so
that what was routed there is not lost. A group of parts is moved as it stands, with every track that lies
wholly inside it; a track that led out of the group is taken back to the last pad or branch.

| Board | Carried over from rev C | Open connections (KiCad) |
|---|---|---|
| LoRa module | the whole LoRa block as one piece: 162 of its 210 track pieces, 15 of 18 vias | 23 |
| LTE module | six groups (USB input and power path; 3.3 V converter; modem with its headers, turned half a turn so that its UART side faces the ESP32; SIM holder, slot at the module's end; ESP32, turned a quarter, antenna at the module's end; LED rows): 243 of 302 track pieces, 21 of 31 vias | 85 |
| Mainboard | rev C's board less the two blocks: 275 track pieces and 44 vias, the power area as it was | 73 (rev C: 81) |

New on the modules: the header, the bus switches, the rail LEDs, and on the LTE module a column right of the
modem with the port resistors, the buttons and the recovery header. New on the mainboard: the sockets and
standoffs, the sensor, the bus pull-ups and `J7` in the open middle (they were where the left module now stands),
and inner layer 2: the `VLOAD` plane reaches both sockets, the `VSYS` plane is gone with `VSYS`.
**Nothing was routed by the script.** DRC with schematic parity: no error and no parity difference on any of the
three; the open connections above are what is left to draw.

To do before an order, besides the routing: `XP-PORT.md`, "Open before ordering".

## Placement of 24 December

**Coordinates in this file**: from the front, origin at the top-left corner of the board's bounding box (the
corner itself is cut away), x to the right 0…147, y down 0…248, mm. KiCad's grid and drill origin are at that
corner, (75, 86) on the A3 portrait sheet; the board is in the middle of the sheet. It is the frame of 20 December
turned a quarter turn counter-clockwise: that frame's point (x, y) is (y, 248 − x) here, and its 0° is 90°.

- **Outline**: 147 × 248 mm, corners cut 10 × 10 mm, every corner rounded **R1** (eight outside, four inside).
- **Locked** in KiCad: the holders `BT1`, `BT2`, the master switch `SW4`, the filter `FL1` and the ten boss holes
  `H1`–`H10` (the enclosure fixes them). The supports `H11`–`H13` are not locked.
- **Three bands**: power above the cells (y 0…35), the cells (y 35…123) with the master switch in the gap between
  the holders, radio below (y 123…248) with the filter on the centre line, LoRa left of it, ESP32 and modem right
  of it.
- **No tracks.** Parts, outline, pours, rule areas, silkscreen and the reference drawing only.

What stands where is in the table under "What is on the board". Why:

- **Charger as a hairpin with both ends at the gap.** Input row above (`D3`, `C2`, `C1`, `C3`, `Q1`; y 17…22),
  output row below (`Q2`, `L1`, `C9`, `C10`, `RS2`; y 23…34), `U1` at the far end with its gate side towards the
  FETs. `Q1` (high side) is above `Q2` (low side), both at 0°, which is the order of `U1`'s pins HIDRV, PH,
  LODRV: the three lines run 7 to 9 mm straight across and do not cross. The boot diode `D4` stands across them
  (they pass under it, between its pads), the boot capacitor `C5` above it at `Q1`'s source.
- **The switch node** is `Q1`'s source (left pads) and `Q2`'s drain (right pads): join them under the two SO-8
  bodies, through the 2.9 mm between the pads of the two packages. `L1`'s pad is 1 mm from `Q2`'s drain pads.
- **The hot loop** (`C3`/`C1`/`C2` – `Q1` – `Q2` – back) closes through the inner-1 ground plane: ground vias at
  the three capacitors' ground pads and at `Q2`'s source pads. On the front the two are about 10 mm apart.
- **Measurement round the INA3221.** `U4` has one channel on each of three sides, so each shunt stands at its
  side: `RS4` (load) above, `RS3` (battery) right, `RS1` (panel) below. The Kelvin net ties `NT1`–`NT8` sit on
  the shunt pads' inner edges facing the IC; every sense pair is 2 to 3 mm long, in the right order, crossing
  nothing. `VMAIN` comes from `RS2`, goes through `RS4` to `VLOAD` (down to the inner-2 `VLOAD` area) and through
  `RS3` and `F7` to `VBAT`, which runs straight down the gap to the switch.
- **The NTC `RT1`** stands against the wall of the left holder (pack 1, the one that always has cells), 10 mm above
  the switch and clear of the tracks through the gap.
- **Fuses** beside the + pad of their cell, as Thomas placed them; the pack protection above the outer − pad of
  each holder, as Thomas placed it, with `R14`/`R16` and `C13`/`C15` at the IC. The 330 Ω feeds `R13`/`R15` are at
  the other end of their line, at `VCELL` beside the fuses: the line from there to the protection IC is 90 mm long
  and runs under or beside a holder, and behind 330 Ω a short on it is 13 mA instead of the cells' short-circuit
  current.
- **RAK4630 turned** (270°, LoRa RF end down) so that every pin faces what it connects to: reset and SWD on top
  (the header `J14` above them has the same pin order, the series resistors `R27`–`R29` beside it), USB, I²C, UART
  and AUX on the right (series resistors `R30`–`R34`, pull-ups `R21`/`R22`, `U8`, USB-C `J5` below), the LED pins
  on the left, the supply pins 20/21 under the LoRa converter and 43/44 at `C28`/`C29`.
- **ESP32 with the antenna along the right edge**, away from the filter, the RAK4630 and the cells. Its 3.3 V
  converter is above its supply pins, USB-C `J9` above its USB pins, the modem under the pins that talk to it, the
  recovery header `J8` at the edge beside the UART0 pins.
- **Modem block as Thomas arranged it** (`U15`, `R43`–`R49`, `C51`, `J10`), turned with the board; SIM holder
  beside it with the card going in from below.
- **Status LEDs at their module**, so that six lines are 5 mm long instead of 80: LoRa left of the RAK4630
  (FAULT, ALIVE, ACT from the top, the order of the pins P1.01, P1.03, P1.04), ESP32 under its module (ALIVE, ACT,
  FAULT from the left: IO39, IO40, IO41). Each with its word on the silkscreen. **STATUS** with its three amber
  LEDs is on the centre line under the cells: `LORA`, `VSYS`, `MGMT`.
- **Empty on purpose**: the middle of the band above the filter (the SMA plugs and their leads are there, 26 mm
  above the board; `C17` 7.7 mm and `SW5` 5 mm are the tallest parts under them), the strip under the filter, the
  lower left corner, the right half of the top band, and the SIM card's way.

**Silkscreen** besides the designators: `ON`/`OFF` at the master switch; `+`, `-`, `PANEL` at `J1`; "3 x 18650: - top,
+ bottom" under each holder; `CHG`/`DONE`; `LoRa` with `FAULT`/`ALIVE`/`ACT`; `ESP32` with `ALIVE`/`ACT`/`FAULT`;
`LORA`/`VSYS`/`MGMT` and `STATUS`; `RESET` at `SW1` and at `SW2`, `BOOT` at `SW3`; `LoRa USB` at `J5`, `ESP32 USB` at
`J9`; `SWD` at `J14`, `I2C` at `J7`; the board's name under the filter. All text is 0.8 mm or larger with a stroke
of at least 0.15 mm. Every designator was placed afresh with the rule of `tools/silkrefs.py`; the net ties'
designators stay hidden, as they were.

## What is on the board

| Block | Parts | Where (x, y in mm) |
|---|---|---|
| Panel input | `J1` screw terminal (the wire comes in from below, from the cells' side), `D1` SMBJ26A, `D2` SS54 | top right: `J1` (122.5…127.5, 6.5), `D1` right of it, `D2` (114.5, 17.6) |
| MPPT charger | `U1` BQ24650 (33, 22.5), `Q1` (44, 19.2), `Q2` (44, 26.5) Si4840, `L1` 10 µH (54.5, 28.8), `C1`–`C3`, `D3` SS54, `C9`/`C10`, `RS2` 0R02, LEDs `D5` CHG, `D6` DONE | top band, x 14…72 |
| Battery path, telemetry | `U4` INA3221 (76.3, 32.5) with `RS4` 0R05 above, `RS3` 0R02 right, `RS1` 0R10 below; `F7` 3 A PTC; `U5` MCP1700 (3V3_AON); `R3`; test pads `TP10`–`TP12`, `TP15` | top band, at the mouth of the gap: x 62…85, y 21…42 |
| Pack protection | `U2`, `Q3`, `Q4`, `R14`, `C13` / `U3`, `Q5`, `Q6`, `R16`, `C15` | above the outer − pad of each holder: x 11…22 and x 123…134, y 22…33 |
| Onboard cells | holders `BT1` (33.5, 79), `BT2` (113.5, 79), fitted by the assembler; fuses `F1`–`F6` at the + pads (y 120.15); `R13`, `R15`, `C14`, `C16`, `TP13` at the inner ends of the fuse rows | y 35…127 |
| Master switch | `SW4` DPDT toggle switch | (73.5, 79), between the holders |
| NTC | `RT1` | (63.2, 62), against the left holder |
| Supports | `H11` (5.5, 123), `H12` (73.5, 123), `H13` (141.5, 123) | under the + ends of the holders |
| STATUS | `SW5` (73.5, 142), `D15`/`D14`/`D16` with `R57`/`R56`/`R58` | centre line, y 128…145 |
| LoRa rail | `U6` TPS63001 (14, 136.5), `L2`, kill FET `Q7` | left, y 127…141 |
| LoRa | `U7` RAK4630 (24, 161), SWD header `J14` (not fitted), reset `SW1`, LEDs `D11`/`D7`/`D8`, USB-C `J5` (36.5, 180; vertical), `U8`, sensor `U9` SHT40 (43, 170.9), I²C header `J7` (not fitted), `TP14` | left of the filter: x 2…45, y 127…192 |
| Cavity filter | `FL1`, sysmocom cf866.5-kt30, screwed on; SMA sockets face up | (73.5, 197), on the centre line |
| VLOAD to VSYS | `C17` 470 µF, `C18`, `U10` LM66100 (97.5, 130.2), `R52`, `D9` Schottky from USB, `C37`, `TP16` | x 84…104, y 127…140 |
| ESP32 supply | `U11` TPS63001 3.3 V (131, 131.6), `L3`, USB-C `J9` (111.5, 130.6; vertical), `U14`, `TP17` | right, y 126…139 |
| ESP32-S3 | `U13` WROOM-1-N16R2 (134, 150), antenna along the right edge; reset `SW2`, boot `SW3`; LEDs `D10`/`D12`/`D13`; recovery header `J8` (not fitted) at the right edge | right, y 140…176 |
| Modem | `U15` Sequans **GM02S** (114, 176), U.FL `J10`, nano-SIM `J11` (134.5, 181.8; the card goes in from below), `U12` XC6206 1.8 V, headers `J12` LTE UART and `J13` LTE JTAG (not fitted) | right of the filter: x 101…142, y 160…200 |

194 parts from the schematic, 13 holes and `FL1`: 208 footprints, all on the front. Pin use of the ESP32 and the
RAK4630 is that of rev B plus the three LED pins a side (23 December).

## Changes from rev B

*History: the layout of 20 December, in that layout's coordinates (board lying on its side). The placement of
24 December replaced it.*

- **Board 248 × 147 mm, ten holes on the enclosure's bosses, corners cut 10 × 10 mm** — see "Enclosure and
  mounting". The six M3 holes of rev B are gone.
- **Nothing on the back.** The back lies 8 mm or so above the enclosure floor and cannot be reached once the
  board is in. Only the heads of the four M3 screws that hold the filter are there.
- **Holders on the front**, at the right: cells lying left–right, `+` ends at the left, `−` ends at the right.
  A fuse stands at each `+` pad in a column at x 136.5; the protection circuits sit at the `−` pads in the
  pockets between the bosses of the right wall. `R13`/`R15` (330 Ω supply of each protection IC) and `C14`/`C16`
  moved to the fuse column, so that the long thin line across the holder to each IC is behind 330 Ω.
- **Cavity filter on the board** (`FL1`, a footprint that is not in the schematic) — see "Cavity filter".
- **Radio, ESP32 and modem keep their rev B arrangement**, moved as one block (14.5 mm to the right). Inside it:
  - USB-C `J5` with its parts moved 14.75 mm to the right, clear of the boss on the top wall and closer to the
    RAK4630's USB pins;
  - the LoRa rail (`U6` and its parts) turned a quarter turn and stood between the RAK4630 and `J8`: its old
    place is under the filter. Its output capacitors face the module's supply pins, the kill circuit faces the ESP32;
  - the sensor `U9` is left of the RAK4630 (its old place is under the filter too);
  - the ESP32's decoupling `C45`/`C46` and the EN parts `R36`/`C47` are at pins 1–3 (they were in the row under
    the module, 20 mm away); `R37`–`R39`, `R40`/`D10`, `TP1` moved to the pins they belong to;
  - `U12` (1.8 V) with its capacitors is beside the modem's pull-ups that it feeds; `D9` is beside USB-C `J9`;
  - `U10` (LM66100, VLOAD+ to VSYS) with `C37` and `TP16` moved down to the load shunt `RS4`; VSYS reaches the
    ESP32 supply and the modem through its plane (below);
  - the SIM holder is turned so that the card goes in from the open middle of the board. On rev B it went in
    from the right edge, where a holder now stands;
  - the modem service pads `TP18`–`TP24` are a row at 2.54 mm on the front, between the modem and the SIM holder.
- **Power area keeps its rev B arrangement**, moved as one block to the bottom, its right end at the battery
  bus. `J2` and `J3` stand 4 mm further from the edge (room for fingers between plug and enclosure wall); `J1` is
  turned so that the panel wire comes in from the free area at its left instead of from the wall; the test pads
  `TP9`–`TP13` and `TP15` are at their nets.
- **Parts turned half a turn** because the pad that carries the signal was on the far side: `R27`–`R30`,
  `R32`–`R34`, `R9`, `R10`, `R7`, `RS2`, `C12`, `F7`, `C17`, `C21`, `C32`, `C33`, `C48`, `R41`, `R43`, `R49`.
- **The ten parts moved by hand on 13 December** (`C30`, `C31`, `R23`, `R24`, `R6`, `C8`, `D2`, `R1`, `R2`, `J10`)
  are where they were put, relative to their neighbours.

## Enclosure and mounting

From Gainta's drawing HQ011B of 2007-11-21 (the PDF covers HQ011, HQ011S and HQ011EMS; base, seen from above).
Not measured on an enclosure.

- Cavity at the floor: **252 × 151 mm** (outside 274 × 173 over the flange, base 80 mm high, lid 20 mm).
- **Ten bosses** for the board, "DIA 3.2 mm × 8 mm deep, accept M3.5 × 6 mm" (the note says 12 places; the
  drawing shows ten): two on each long wall, 7.0 mm from the wall, 34.9 mm from the short walls; three on each
  short wall, 10.9 mm from it, 37.4 mm from the long walls, 38.1 mm apart.
- **Four corner posts**, 10 × 10 mm, 4.5 mm hole for M5 × 10, centres 5 mm from both walls.
- The bosses are 8 mm high (the drawing's side view). General tolerance ±0.3 mm.

The board is the cavity less 2 mm all round and stands upright in it: long walls left and right, short walls at the
top and bottom. Holes, board coordinates in mm:

| Hole | x | y | | Hole | x | y |
|---|---|---|---|---|---|---|
| `H1` | 5.0 | 215.1 | | `H5` | 35.4 | 239.1 |
| `H2` | 5.0 | 32.9 | | `H6` | 73.5 | 239.1 |
| `H3` | 142.0 | 215.1 | | `H7` | 111.6 | 239.1 |
| `H4` | 142.0 | 32.9 | | `H8` | 35.4 | 8.9 |
| | | | | `H9` | 73.5 | 8.9 |
| | | | | `H10` | 111.6 | 8.9 |

**Support under the holders**: the board rests on the bosses at its edges only, so pushing a cell in would bend
it. Three M3 holes (3.2 mm, 6.4 mm GND pad) for **8 mm standoffs** standing on the enclosure floor, screwed from
the front: `H11` (5.5, 123), `H12` (73.5, 123), `H13` (141.5, 123), in a row just below the + ends of the holders,
where Thomas put them on 24 December (made symmetric about the centre line then: they moved by 1.3 mm at most).
The − ends of the holders are 5 to 30 mm from the bosses `H2`, `H4` and `H8`–`H10`. 8 mm is the bosses' height
from the drawing; standoff and boss both stand on the floor, so the board lies flat if the floor is flat under the
holders.

- **Hole 4.3 mm in an 8.6 mm pad on GND**, both sides. 4.2 mm is ISO 273's coarse clearance hole for M3.5; with
  ten cast bosses at ±0.3 mm a closer fit would not go on. The same hole takes M4, if the 3.2 mm cast holes are
  tapped M4 instead of taking M3.5 thread-forming screws.
- **The board is bonded to the enclosure** at every screw (bare pad on the boss). The panel's minus is GND, so
  the enclosure is on panel minus.
- **Corners cut 10 × 10 mm.** The corner posts end 8 mm from the board's corner, so the board does not rest on
  them and does not depend on their height. They stay free, for instance for an earth lead.
- A reference drawing of the cavity, the corner posts, the bosses' tabs and the SIM card's path is on the layer
  `User.Drawings`; the SMA sockets are drawn in `FL1`'s fabrication graphics.

## Cavity filter

sysmocom **cf866.5-kt30**, 863–870 MHz, from its data sheet: body 54 × 54 × 40 mm (45 mm with the tuning
screws), 220 g, four M3 threads in the base on a 48 × 48 mm square, two SMA sockets on one face, 32 mm apart,
11 mm from the corners, 26 mm above the base.

- `FL1` is the body and four 3.2 mm holes in 6.4 mm ground pads, **on the board's centre line** at (73.5, 197),
  locked. The body covers x 46.5…100.5, y 170…224. Under it and for 1.5 mm around it the front copper is a ground
  pour only: a rule area in the footprint forbids tracks and vias there (x 45…102, y 168.5…225.5; tracks on the
  back are free). The margin is there because the body sits where its screws let it and solder mask is no
  insulation against a metal edge.
- **Screwed on from the back with four M3 screws, before the board goes into the enclosure.** The data sheet
  does not give the thread depth; M3 × 6 leaves about 4.4 mm of thread in the filter.
- **The SMA sockets face up**, towards the cells, at x 57.5 and x 89.5, and end at about y 157, 26 mm above the
  board. The band between them and the cells (y 123…157) is kept low for the plugs and leads: `C17` (7.7 mm) and
  the STATUS button (5 mm) are the tallest parts there; the cells in their holders are about 20 mm high, so a lead
  can go over them to a bulkhead in the top wall.
- From the RAK4630's lower end to the end of the nearer SMA socket is about 4 cm in a straight line. A straight
  SMA plug adds its own length and a bend back: a 15 cm U.FL to SMA-plug lead is comfortable, 10 cm with a
  right-angle plug. The other socket goes to the antenna bulkhead.
- The mounting pattern is square, so the filter can be fitted a quarter turn round without changing the board,
  but not usefully: with the sockets to the left they stand over the LoRa USB socket, to the right over the modem.
- The data sheet rates the filter for −10 to +50 °C and IP50 ("not suitable for outdoor environments"). The
  enclosure takes care of the IP50; the temperature range is narrower than a winter night.

## Batteries

The battery is the onboard cells only (the connector `J3` for an external pack was removed on 20 December): the
holders `BT1`/`BT2` (MYOUNG BH-18650-B5BA016, LCSC C19184086) on the front, fitted by the assembler, with 18650
cells in one or both, 1S3P each, 1S6P with both, on the node `VCELL` (pack +) and GND (pack −).

Each onboard pack has the protection of the battery module (P1 battery module rev 1.2), all parts fitted by
JLCPCB:

| | Pack 1 (`BT1`, left) | Pack 2 (`BT2`, right) |
|---|---|---|
| 3 A PTC per cell, cell + to `VCELL` (1812, LCSC C702820), beside each + pad | `F1`–`F3` | `F4`–`F6` |
| BQ29700 protector (LCSC C183096), above the outer − pad | `U2` | `U3` |
| 330 Ω VDD feed (at the `VCELL` end of its line, beside the fuses), 100 nF VDD to B− (at the IC) | `R13`, `C13` | `R15`, `C15` |
| 2k2 V− to GND (at the IC), 100 nF `VCELL` to GND (at the inner end of the fuse row) | `R14`, `C14` | `R16`, `C16` |
| FS8205A ×2 in the B− path (LCSC C2830320) | `Q3`, `Q4` | `Q5`, `Q6` |

The holders are centred at (33.5, 79) and (113.5, 79), **symmetric about the board's centre line** (x 73.5),
locked, cells standing upright in the picture: **− ends at the top, + ends at the bottom** (silkscreen under each
holder: "3 x 18650: - top, + bottom"). The gap between them is 23 mm wide; the master switch stands in its
middle. A front copper area on B1− and on B2− joins the three − pads of a holder and reaches pin 1 of its two
FETs.

**The holder's direction** (20 December): the holder has one locating peg, 1.5 mm across, 36.00 mm from its
centre along the cells and 25.85 mm across them (MYOUNG's data sheet). The footprint has one 1.8 mm hole for
it, beside pad 1: the upper left corner at 0°, and the upper right corner on this board, where both holders stand
at 270° — (59.35, 43.0) for `BT1` and (139.35, 43.0) for `BT2`. A silkscreen ring is drawn round the hole and a dot
outside the body at that corner. Electrically the direction does not matter: the holder has six terminals of one
kind and no polarity of its own, and the `+`/`−` on the silkscreen are for the cells. The one hole is there so
that the assembler has one answer: P1's battery module has holes at all four mirror positions, and JLCPCB held
that order on 19 November to ask which way round the holder goes (`../model-p1/BATTERY-MODULE.md` §7). The
corner is taken from the data sheet (its bottom view, end view and front view agree) and is the corner where
JLCPCB's own footprint for C19184086 has its hole; it has not been tried on a part (item 9 of "Check before
ordering"). The footprint in P1's library is unchanged: four holes.

**NTC**: the charger's TS input has one NTC, `RT1`, on the board: 10 k ±1 %, B 3450 K, 0805 (Sunlord
SDNT2012X103F3450FTF, LCSC C316395). It sits at (63.2, 62) in the gap between the two holders, against the wall
of the left one (pack 1, the pack that always has cells), 10 mm above the master switch. The TS divider (`R10` 5k23, `R11` 30k1) is P1's, calculated for B 3435; B 3450 shifts the thresholds by
well under 1 °C.

**Empty holders**: with no cells in a holder, its BQ29700 is still powered from `VCELL` through its 330 Ω
and returns through the FETs' body diode to GND, so each empty pack circuit draws the protector's supply current
(a few µA, datasheet value, not measured). That is harmless.

## Master switch

`SW4` (20 December; it was the connector `J2` for an external switch): a DPDT toggle switch on the board, CAX
MTS202YB-10.8 (LCSC C56132233; 137 in stock at JLCPCB on 20 December, $0.99; through-hole, wave soldered). From
CAX's drawing: ON-ON, 5 A 125 VAC / 2 A 250 VAC, body 12.8 × 11.5 mm, lever 3 mm across, 28.4 mm above the board;
six flat pins 0.7 × 2.0 mm, 4.7 mm apart in a row, rows 4.8 mm apart. One pole breaks the panel path (pin 2
`VPANEL` to pin 1 `VPANEL_RAW`), the other the battery path (pin 5 `VBAT` to pin 4 `VCELL`); pins 3 and 6, the
second position, stay open, so that position is off.

It stands at **(73.5, 79), in the middle between the two holders** and on the board's centre line, locked, lever
moving up–down; the silkscreen says **ON** above it and **OFF** below it. The panel pole is the left column of
pins, the battery pole the right column, pins 1 and 4 at the bottom.

- **Which way is ON** is taken from the usual toggle switch rule (the lever pushed towards one end closes the
  common to the pin at the other end: lever up closes 1–2 and 4–5), not from CAX's drawing, which does not show
  it. Check it on a part with a meter before ordering; if it is the other way, swap the two texts.
- The lever's tip is 28.4 mm above the board, the cells beside it about 20 mm: it stands 8 mm proud of them.
- Width for these four paths: 1.5 mm or more (they carry the 2 A charge current).

The onboard packs connect to `VCELL`, i.e. *before* the switch's battery path. The switch breaks the battery to
the electronics, not the cells to the PTCs and protection; that is the same as P1.

## Status LEDs, STATUS button and card detect

In the schematic since 23 December 2026, on the board since 24 December. The reason: with the lid off there was no
sign that a unit has power or is doing anything.

### Firmware LEDs: one colour, one meaning, on both MCUs

| LED | Colour | Pin | Shows |
|---|---|---|---|
| `D7` | green | RAK4630 P1.03 (`LED1`, Arduino pin 35) | alive: a short flash every few seconds |
| `D8` | blue | RAK4630 P1.04 (`LED2`, Arduino pin 36) | activity: a flash for a packet received, a longer one on transmit |
| `D11` | red | RAK4630 P1.01 (Arduino pin 33, stamp pin 25) | fault: a number of flashes, then a pause |
| `D10` | green | ESP32 IO39 | alive: on while awake, with a short dip every two seconds |
| `D12` | blue | ESP32 IO40 | activity: blinks while attaching, flickers on data |
| `D13` | red | ESP32 IO41 | fault: a number of flashes, then a pause |

All six are pin high = on, 1k in series (`R23`, `R24`, `R53`, `R40`, `R54`, `R55`), LED to GND.

- **Power**: nothing is lit steadily on the battery. A 20 ms flash every 4 s at 2 mA is 10 µA on average; a
  four-flash fault code every 5 s is about 60 µA. A sleeping unit draws about 8 mA (P1, measured 7 November).
- **The ESP32 sleeps between check-ins**, and its three LEDs are dark then: IO39–IO41 are not RTC pins and float in
  deep sleep. To see its state, press RESET ESP (`SW2`) and watch it come up. So that a dead management side still
  shows on an open unit, the radio's red LED has a code for it.
- **P1.01 for the red LED**: MeshCore's RAK4631 board leaves that pin alone unless `PIN_USER_BTN` is defined (the
  repeater firmware does not define it). The pin beside it, P1.02, is driven high at boot (`WB_IO2`), and
  P0.02/P0.03/P0.26/P0.28–P0.30 are the variant's QSPI flash pins. RAK says its bootloader reads no button.
  **Check on the first board** that the radio starts its application with `D11` fitted.
- **Brightness**: with 1k, amber (1.8–2.4 V) and red (about 2 V) get about 1 mA, but green (KT-0805G, 2.6–3.1 V)
  and blue (KT-0805B, 3.1 V) only 0.2 to 0.7 mA from a 3.3 V pin. P1's green DONE LED runs at about that through
  its 2k and was seen working on the bench; for daylight, lower `R23`, `R24`, `R40` and `R54` (330 Ω gives roughly
  1 to 2 mA): a value change, no layout change. Not decided.
- **On the board** (24 December): each trio stands at its module, so that the six lines are a few millimetres
  long. LoRa: a column left of the RAK4630, from the top `D11` FAULT, `D7` ALIVE, `D8` ACT (the order of the
  module's pins). ESP32: a row under the module, from the left `D10` ALIVE, `D12` ACT, `D13` FAULT. The words are
  on the silkscreen beside each LED, with `LoRa` and `ESP32` as headings.

Fault codes as proposed on 23 December (not in `software/spec/` yet; four or five a side, the detail is on the
console and at meshmaster.dk). Red is for a fault that stays, never for one failed attempt.

| Flashes | RAK4630 `D11` | ESP32 `D13` |
|---|---|---|
| 1 | not provisioned | not provisioned |
| 2 | the radio chip does not answer | no SIM card |
| 3 | the power monitor or the sensor does not answer | no network |
| 4 | the management side is silent | the server cannot be reached |
| 5 | — | the radio link is silent |

### STATUS button: power, with no firmware involved

`SW5` (same tactile switch as the others) with `D14`, `D15`, `D16` (amber) and `R56`–`R58` (1k): while the button
is held, one LED each for **VSYS**, **3V3_LORA** and **3V3_MGMT** lights if that rail has power. It works on a
blank board and on a hung one, where no firmware LED says anything: dark firmware LEDs do not mean a healthy unit.
It is on the board's centre line under the cells, at (73.5, 142), the LEDs above it marked `LORA`, `VSYS`, `MGMT`.
Each LED draws about 1 to 3 mA while the button is held. Released, the cathodes float and nothing flows to ground;
an LED on a rail that is off sits in reverse (at most about 3.4 V), where only its leakage flows.

Amber is the colour for power: `D5`, the charger's CHG LED, is amber too since 23 December (it was red; red now
means fault). The part is Hubei KENTO KT-0805Y, LCSC C2296, a JLCPCB basic part sold as yellow (584–594 nm,
1.8–2.4 V); its value in the schematic is `AMB`.

### Card detect

`J11`'s CD contact goes to the modem's `SIM0_DETECT` (net `SIM_DETECT`), with `R51` 100k to `1V8_LTE`. SHOU HAN's
drawing of the holder says "NORMAL: SHORT, INSERTING CARD: OPEN": CD is closed to GND with no card and opens with
a card in. So the pin is low without a card and high with one, which is the level the modem reads as "card
present". No transistor is needed.

- The circuit that was on the board until 21 December (an SI2301 with CD on its gate, after the Walter's) had
  the contact the other way round: it would have told the modem "no card" with a card in. Do not bring it back.
- From the drawing, not measured: on a part, CD to the shell must be closed without a card and open with one.
- If the contact ever fails open, the modem sees a card at all times, which is how the board was between 21 and
  23 December.
- The firmware learns "no SIM" from the modem (`AT+CPIN?`); the ESP32 has no pin on this net.

## Mechanics

- Board 147 × 248 mm, upright, 4 layers, 1.6 mm, corners cut 10 × 10 mm, all corners R1. Drawn on an A3 portrait
  sheet in KiCad, in the middle.
- Heights above the board: filter 45 mm (SMA sockets at 26 mm), master switch `SW4` 28.4 mm to the lever's tip,
  holders with cells about 20 mm, `J1` and the vertical USB-C about 10 mm, `C17` 7.7 mm, tactile switches 5 mm.
- Vertical connectors (plug from above): USB-C `J5` (LoRa, left of the filter), `J9` (ESP32, under the right
  holder); U.FL `J10`; the RAK4630's own U.FL sockets. From the side: `J1` (wire from below), SIM card (from
  below).
- Nothing is on the back. Empty on the front: the middle of the band above the filter, the strip under the
  filter, the lower left corner and the right half of the top band.

## 3D models

Since 25 December every part on the board has a 3D model: KiCad's 3D view and the board's STEP export show the
whole assembly, with the cells, the filter and the screws. Until then 28 parts were missing in the view: the 13 of
the TwinOak library that had no model, the RAK4630 (its footprint named a file that was never in the repository),
and 14 parts on KiCad's own footprints whose model KiCad's library does not have (the footprint exists, the model
was never drawn: checked against the `3dmodels` folder of KiCad 10.0 on Thomas's PC).

| Parts | Model | From |
|---|---|---|
| `BT1`, `BT2` | holder with its solder tabs and its peg; the three cells as a second model of the same footprint, so that they can be hidden | drawn here |
| `FL1` | cavity filter, black as the part is: lid and tuning screws, gold SMA sockets, type label, and the four M3 screws under the board | drawn here, looks after the photo in sysmocom's data sheet |
| `SW4` | toggle switch, lever in the position marked ON | drawn here |
| `U7` | RAK4630 with shield, castellated pads and its two U.FL sockets (Bluetooth beside pin 15, LoRa beside pin 37) | drawn here |
| `U15` | GM02S, 2.2 mm high | drawn here |
| `J11` | nano-SIM holder, open at the end the card goes in | drawn here |
| `J5`, `J9` | vertical USB-C, 10.0 mm | drawn here |
| `SW1`, `SW2`, `SW3`, `SW5` | tactile switch 6 × 6 × 5 mm | drawn here |
| `U1` | VQFN-16 3.5 × 3.5 mm | drawn here |
| `J1` | screw terminal, wire side towards the cells | drawn here |
| `F1`–`F7` | PTC 1812 | drawn here |
| `L2`, `L3` | LPS4018 | drawn here |
| `U9` | SHT4x | drawn here |
| `U6`, `U11` | VSON-10 3 × 3 mm | KiCad's `VSON-10-1EP_3x3mm_P0.5mm_EP1.65x2.4mm` in place of the missing `Texas_DRC0010J` |
| `U4` | QFN-16 4 × 4 mm | KiCad's `QFN-16-1EP_4x4mm_P0.65mm_EP2.1x2.1mm` in place of the missing `Texas_RGV0016A_…` |
| `H1`–`H10` | M3.5 × 6 screw into the enclosure's boss | drawn here |
| `H11`–`H13` | 8 mm M3 standoff under the board with its screw from the front | drawn here |

All other parts use the models of KiCad's library, as before. Test pads and net ties have no part and no model.
The headers that are not fitted (`J7`, `J8`, `J12`, `J13`, `J14`) have KiCad's models; whether they are shown is
the 3D viewer's switch for parts marked "do not populate".

- **Where they are.** The models drawn here are STEP files in `lib/TwinOak.3dshapes/`; the footprints name them
  as `${KIPRJMOD}/../lib/TwinOak.3dshapes/…`, the way the library tables name the library. KiCad's own are named
  through `${KICAD10_3DMODEL_DIR}`, which needs KiCad's 3D models installed.
- **What they are good for.** They are drawn from the outline dimensions in the parts' data sheets and from the
  footprints, not from the makers' CAD data: length, width, height and the places of pins, sockets and openings
  are right to a few tenths; the detail inside that envelope is schematic. Enough for the view, for the STEP
  export and for checking heights in the enclosure. Drawn without a drawing to go by: the lower bracket and legs
  of the USB-C socket, the lid of the SIM holder, the PTC's height (1.2 mm, the usual figure for its size). The
  filter's screws are placed after the photo and the top view in sysmocom's data sheet (v14); that drawing is not
  to scale (it draws the SMA sockets 27 mm apart and 13.5 mm from the edges and dimensions them 32 and 11 mm), so
  their places are approximate, and the 32 / 11 mm that the footprint and this model use for the sockets want
  measuring on a filter. The GM02S is 2.2 mm high, the
  typical figure of Sequans' product brief of 2025; the footprint's description still says 1.85 mm, from data
  sheet rev 12. A maker's model saved under the same file name replaces ours without any other change.
- **How they are made and assigned.** `tools/mk3d.py` builds the STEP files (CadQuery). `tools/set3d.py` is the
  one place where it is written down which footprint gets which model; it sets the `(model …)` entries in the
  board and in the library and touches nothing else in those files. KiCad's "Update footprints from library" puts
  a footprint's own model entry back, which for the six kinds of KiCad's footprints above is the missing one: run
  `tools/set3d.py` again afterwards, with the board closed in KiCad.
- **Checked** on a copy of the board as saved on 25 December at 00:01: the board file differs from the saved one
  in its model entries only and KiCad writes it back unchanged; DRC is the same before and after; all 192 model
  entries of the board name a file that exists; 18 footprints have none (10 test pads, 8 net ties). In KiCad's
  renderer: the cells' + ends at the fuses, the holders' pegs in their holes, the SMA sockets towards the cells,
  `J1`'s wire side and `J11`'s card side downwards, the RAK4630's LoRa socket at its lower end, the lever towards
  ON; heights as in "Mechanics" (filter 45 mm, lever 28.4 mm, cells 20 mm, `J1` and USB-C 10 mm).

## Firmware consequences

From 23 December (status LEDs and card detect):

- **Repeater firmware**: drive `D7` (pin 35), `D8` (pin 36) and `D11` (pin 33) as in the table under "Status LEDs".
  Nothing drives them today: MeshCore's variant switches both LEDs off at start and no code touches them. The fault
  flash has to work from the halt path too (a radio chip that does not answer stops the firmware before its loop).
- **Walter firmware**: a P2 board profile with IO39, IO40 and IO41 as LED outputs, the fault codes, and "no SIM"
  from `AT+CPIN?`.
- **`software/spec/`**: the place for the two code tables, so that both firmware projects and the service notes
  agree.

From rev B, still open:

- **Repeater firmware**: remove the RV-3028 path (`src/roles/repeater/clock/BoardClock.cpp`,
  `src/common/board/target.*`); sensor flag `ENV_INCLUDE_SHT4X` instead of BME280.
- **Time over the UART link** from the ESP32 to the RAK4630: a change to `software/spec/` (edited only in this
  repository, then copied to both firmware repositories with `software/spec/tools/specsync.py`).
- **Walter firmware**: none for the modem (GM02S and GM02SP share the AT interface); pins as on rev A.

## Layers, planes and pours

| Layer | Copper |
|---|---|
| Front | tracks; GND pour; **B1−** and **B2−** areas over the three − pads of each holder (x 11.2…55.8 and x 91.2…135.8, y 33.6…40.6) with a tab up to pin 1 of the two FETs; no pour under the RAK4630; pour only (no tracks, no vias) under the filter and 1.5 mm around it |
| Inner 1 | GND plane, whole board |
| Inner 2 | **VLOAD**: from the load shunt `RS4` down the gap between the holders (x 64…84), then a strip under the cells' lower ends (y 126.4…131.6) left to the LoRa converter and right to `C17`/`U10`. **VSYS**: under `U10`'s output, the ESP32 supply and the modem (x 98…146.5, y 126.4…138.8 and x 101.5…128.5 down to y 192, with a notch round `J9`'s pins). GND elsewhere |
| Back | tracks; GND pour; no tracks and no vias on the ten boss tabs |

The pours are saved as outlines only (press B in KiCad to fill them). VLOAD and VSYS have no through-hole pad, so
their inner-2 areas are connected by nothing until the first vias are set at the VLOAD and VSYS pads; they are
kept anyway (islands under 25 mm² are removed), and DRC says "isolated copper" for each until then. The VLOAD
area is new on 24 December: VLOAD now has 100 mm to go from the load shunt at the top to the converters at the
bottom. It cuts inner 2's ground in two across the board at y 126…132; inner 1 is the unbroken ground. Delete the
zone if tracks are preferred.

Rules, as on rev B: clearance 0.2 mm, tracks from 0.2 mm, vias 0.6/0.3 mm, copper 0.5 mm from the board edge.

**Finish and stackup** (25 December; in the board file, Board Setup → Board Stackup). Thomas orders the board
with **matt black solder mask, white silkscreen and ENIG**. The board file had no stackup; it has one now, so
that the 3D view shows the board as it will be and the finish is written down where KiCad keeps it:

| | |
|---|---|
| Solder mask, both sides | black, entered as the colour `#121212F2`: KiCad's own "Black" is translucent and renders dark brown over the board's body |
| Silkscreen, both sides | white |
| Copper finish | ENIG |
| Copper | 0.035 mm outside, 0.0152 mm inside |
| Prepreg front–inner 1 and inner 2–back | 0.2104 mm, 7628, εr 4.4 |
| Core | 1.065 mm (εr left at KiCad's FR4 figure, 4.5) |

The thicknesses are those of JLCPCB's 7628 4-layer build (JLC04161H-7628), the one the antenna feed's width
assumes; with 0.01 mm of mask each side they add up to 1.6062 mm, which is what the board file now gives as
its thickness (nominal 1.6 mm). KiCad's 3D viewer follows these colours while "Use board stackup colors" is on
in its appearance panel (it is by default); `kicad-cli pcb render` needs `--use-board-stackup-colors`. Matt or
glossy is a choice on the order, not something the board file knows.

**Net classes** (24 December; in `p2-repeater.kicad_pro`, Board Setup → Net Classes), so that a track started on a
net has that net's width:

| Class | Track | Via | Nets |
|---|---|---|---|
| `Power` | 1.5 mm | 0.8/0.4 | charger and battery path: `VPANEL_IN`, `VPANEL_RAW`, `VPANEL`, `Net-(D3-A)`, `VCHG_IN`, `Net-(U1-PH)`, `Net-(C10-Pad1)`, `VMAIN`, `Net-(F7-Pad1)`, `VBAT`, `VCELL`, `B1-`, `B2-`, `Net-(Q3A-D)`, `Net-(Q5A-D)` |
| `Cell` | 1.2 mm | 0.8/0.4 | fuse to holder + pad: `Net-(BT1-1+)` … `Net-(BT2-3+)` |
| `Rail` | 1.0 mm | 0.8/0.4 | `VLOAD`, `VSYS` |
| `Supply` | 0.6 mm | 0.6/0.3 | `3V3_LORA`, `3V3_MGMT`, `VUSB_LORA`, `VUSB_ESP`, the inductor nets of `U6` and `U11` |
| `Aux` | 0.3 mm | 0.6/0.3 | `3V3_AON`, `1V8_MGMT`, `1V8_LTE`, `VSIM`, `VREF`, the charger's gate and boot nets (`Net-(Q1-G)`, `Net-(Q2-G)`, `Net-(D4-K)`, `Net-(D4-A)`) |
| `RF50` | 0.35 mm | 0.6/0.3 | `Net-(J10-In)`, the LTE antenna feed |
| `Default` | 0.2 mm | 0.6/0.3 | everything else, GND included |

The widths are those of 20 December (0.35 mm for the antenna feed is 50 Ω only over inner-1 ground with JLCPCB's
7628 stack-up). The nets are assigned by name. A net without a label has the name KiCad makes for it
(`Net-(U1-PH)`), and that changes when the part's designator or pin name changes; the net then falls back to
`Default` without a message, so look at the list in Board Setup after a schematic change. For the places where a
wide net ends on a fine pin, the preset track widths 0.2, 0.3, 0.6, 1.0 and 1.5 mm and vias 0.6/0.3 and 0.8/0.4
are in the board setup (W and Shift+W step through them while routing).

## Routing

**By hand, in progress** (25 December: 873 track segments, 95 vias, 81 connections open). The machine's routing
of 20 December (`tools/router.py`, in git history with its weak points) was taken off before the board was
arranged again; Thomas routes this board by hand. What the placement of 24 December expects of the routing:

- **Charger**: the switch node under the bodies of `Q1` and `Q2`; ground vias to inner 1 at `C1`–`C3` and at
  `Q2`'s source; `U1`'s three gate lines straight across, under `D4`. The charge-sense pair (`NT3`/`NT4` at `RS2`
  to `U1` and `C11`) is 37 mm long and passes the switching stage: route it as a pair on the back, under the
  ground plane.
- **Two panel connections cross the charger's output row** and cannot stay on the front: `VPANEL_RAW` from `D2`
  to pin 1 of the switch, and the net between `RS1` and `D3` (`TP10`, `R3`), 20 mm, from the mouth of the gap up to
  the input row. Both carry the panel current (1.5 A); the switch's pins are through-hole, so `VPANEL_RAW` needs
  vias at `D2` only.
- **VBAT** from `F7` straight down the right side of the gap to pin 5 of the switch, **VPANEL** from pin 2 up the
  left side to `RS1`, **VCELL** from the fuse rows up to pin 4: all three can stay on the front.
- **The lines to the protection ICs** (`R13` to `U2`, `R15` to `U3`): 90 mm, microamps, behind 330 Ω; under a
  holder or along the gap. Under the holders the front is covered by solder mask only: check on a holder that
  nothing metal of its underside comes down on the board between the pins, or use the back.
- **Kelvin pairs** of `RS4`, `RS3`, `RS1` go straight from the net ties to the INA3221's pins (2–3 mm). The INA's
  second supply pin (`VPU`, pin 16) is round the corner from the first: one via pair.
- **I²C** has the longest way: RAK4630 – pull-ups – `U9`/`J7`, and up the gap to the INA3221 (about 150 mm).
- **The eight lines between the RAK4630 and the ESP32** cross the band above the filter (80 to 100 mm each); on
  the front they must stay above y 168.5, the filter's rule area.
- **LTE antenna feed** `J10`: 4 mm from the modem's pad, front only, 0.35 mm over inner-1 ground.
- **No back copper on the boss tabs** (drawn on `User.Drawings`): the board lies on the bosses there.

## What has been checked

On 24 December, on the board as saved:

| Check | Result |
|---|---|
| DRC with schematic parity: parity differences (parts, footprints, pad nets) | 0 |
| DRC errors other than open connections (clearances, courtyards, holes, edge, outline, rule areas) | 0 |
| DRC open connections | 325 (no tracks) |
| DRC warnings | 2 "isolated copper" (the VLOAD and VSYS areas, until they have vias), 4 silkscreen over a pad (the tactile switches' own outline over their own pad, in the footprint) |
| Every footprint at its planned place and angle; values, footprints, fitted flags and pad nets as before | 208 of 208, no difference |
| Courtyards overlapping, parts off the board or in a cut corner, through-hole pins over a boss tab, anything in the SIM card's way | none |
| Tracks, vias | none, none |
| Footprints / nets | 208 (194 from the schematic, 13 holes, `FL1`) / 143 |

On 25 December, on the board as saved at 00:01 while it is being routed: no parity difference, no error other
than 81 open connections, the two "isolated copper" warnings as above and 13 silkscreen warnings; 873 track
segments, 95 vias. The 3D model entries added that night change nothing in these results ("3D models"), nor does
the stackup added at midday (875 segments by then; the file differs from the saved one in the stackup block and
the thickness figure only, and KiCad writes it back unchanged).

Not checked: nothing electrical beyond the netlist (the schematic has not changed since the checks of 21 to 23
December), no enclosure, no part in hand.

Not fitted (DNP): the headers `J7`, `J8`, `J12`, `J13`, `J14`. Not in the BOM: test pads, net ties, the mounting
holes and `FL1`.

## Sourcing (JLCPCB stock, looked up 12 December 2026)

Every fitted part has an LCSC number in the field `LCSC Part #`. Stock seen on 12 December for the new or thin parts:

| Part | LCSC | Stock |
|---|---|---|
| SHT40-AD1B-R2 | C2909890 | 9,475 |
| BQ29700DSER | C183096 | 422 (2 per board: 20 boards' worth) |
| FS8205A | C2830320 | 128,657 |
| 3 A PTC 1812 | C702820 | 6,629 (7 per board) |
| Holder BH-18650-B5BA016 (2 per board) | C19184086 | 1,124 (1,090 on 20 December, $2.31; "Standard only", assembly difficulty "high") |
| NTC 10 k B3450 0805 (`RT1`) | C316395 | 53,302 |
| HRO TYPE-C-31-D-16B (vertical USB-C, 2 per board) | C22464500 | 500 (about $0.53 each at 10+) |
| SM04B-SRSS-TB | C160404 | 109,500 |
| Toggle switch CAX MTS202YB-10.8 (`SW4`) | C56132233 | 137 (20 December) |
| 0 Ω 2512 | C25469 | 91,433 |
| 470 µF 10 V polymer | C46550459 | 54,748 |
| RAK4630 | C32315253 | 214 |
| ESP32-S3-WROOM-1-N16R2 | C2913205 | 7,698 |
| TPS63001 | C28060 | 8,890 |
| Inductor LPS4018 2.2 µH | C4354938 | 571 (2 per board) |
| **GM02S** | C5749178 | **0 — consign** |

**GM02S is not stocked by JLCPCB/LCSC.** Buy it elsewhere (DigiKey lists GM02S; GM02SP-GP02RBAQRx also fits the
footprint) and send it to JLCPCB as a consigned part, or let JLCPCB's Global Sourcing find it. The LGA needs
Standard PCBA with X-ray inspection.

Not from JLCPCB: the enclosure, the filter, ten M3.5 × 6 screws (or M4 after tapping), four M3 × 6 screws, the
U.FL to SMA lead and the leads to the bulkheads. The bare board is three times the area of rev B's; its price
was not looked up.

## Check before ordering

1. **Not routed, and the placement is not reviewed by a person.** Placed on 24 December by rule (short paths,
   capacitors at their pins); see "Placement of 24 December" and "Routing". When routing, look at least at: the
   charger's switching loop (`Q1`, `Q2`, `C1`–`C4`, `L1`) and its ground return, both TPS63001 stages, the USB
   pairs, and the B1−/B2− paths from the holders through the FETs.
2. **Enclosure dimensions are from the drawing, not from an enclosure.** Before ordering boards, check on a real
   HQ011EMS: the ten boss positions, that all bosses are equally high, the cavity at boss height (the board
   leaves 2 mm), and the height of the corner posts.
3. **Filter**: thread depth for the M3 screws; the temperature rating (−10 to +50 °C).
4. **`J1` wire side**: the terminal block is placed on the assumption that the wire enters at the footprint's
   +y side (KiCad's convention). Check with a part that the opening faces down, towards the cells.
5. **SIM card side**: the holder is placed on the assumption that the card enters at the end away from the
   contact pads (as on rev B). `J11`'s card-detect contact is taken from SHOU HAN's drawing (closed to GND with no
   card, open with a card in), not measured: check it with a meter on a part.
6. **LTE antenna feed**: `J10` is 4 mm from the modem's antenna pad. 0.35 mm on the front over inner-1 ground is
   50 Ω only with JLCPCB's 7628 4-layer stack-up (0.21 mm prepreg). Check with their impedance calculator.
7. **GM02S land pattern** is JLCPCB's own (EasyEDA C9900161376), entered by hand in `tools/mklib.py`. Compare with
   Sequans' current drawing.
8. **ESP32 antenna** lies along the right edge, 2 mm from the enclosure wall. The Walter firmware never starts
   Wi-Fi or Bluetooth (`sdkconfig.defaults` in the firmware repository), so this does not matter today; it would
   if that changes.
9. **Holders `BT1`, `BT2`, assembled by JLCPCB** (C19184086; DNP until 20 December). Three things:
   - *Hand soldering and its limit.* On the battery module's order JLCPCB first held this part as "not
     heat-resistant" and then offered to hand-solder it, with the remark that hand soldering is not for more than
     20 pieces (`../model-p1/BATTERY-MODULE.md` §7). This board has two: ask JLCPCB whether that means ten boards
     an order before ordering more than ten. Alternative for a larger batch: order the holders as not fitted and
     solder them here (six pads of 5.2 × 7.4 mm each).
   - *The peg's corner.* The footprint has one peg hole (see "Batteries"). If it were at the wrong corner the
     holder could not lie flat at all, so check it on a part before ordering: looking down into the holder with
     the cells lying left–right, the peg must be under the upper left corner (or, turned half round, the lower
     right), never under the other two. A battery module shows the same thing: which of its four holes the peg
     is in.
   - *Placement preview.* The footprint has the origin and 0° orientation of JLCPCB's own, so it carries no
     `FT Rotation Offset`; in the preview the holder's model must cover its outline with the peg at the hole.
   No M2.5 screw holes under the holders: they are held by their solder joints and the peg.
10. **Reset filter**: 2k2 + 220 nF needs a reset pulse of 2–3 ms or longer from the Walter firmware.
11. **1.8 V modem outputs into 3.3 V ESP32 inputs**: as on the Walter, thin margin on paper.
12. **Rotation offsets**: `FT Rotation Offset` is set for `U1` and the USBLC6/LM66100 parts; check
    every polarised part in JLCPCB's placement preview. Every part changed its rotation on 24 December.
13. **Vertical USB-C `J5`/`J9`**: the land pattern is drawn from HRO's drawing; the row spacing of the round pins
    (1.65 mm) is measured off the drawing, not printed on it. Check against a part before ordering. JLCPCB lists the
    part under "SMD" but all its pins are through-hole: it is soldered like `J1` and `SW4` (through-hole assembly).
14. **`p2-repeater/production/` must be exported again** with Fabrication Toolkit ("Exclude DNP" ticked) once the
    board is routed. The export in the repository is of 20 December: another outline, other places, other parts.
15. **Master switch `SW4`**: which lever position is ON (see "Master switch"), the land pattern against a part
    (slots 1.1 × 2.5 mm for 0.7 × 2.0 mm pins, from CAX's drawing), and that 28.4 mm to the lever's tip fits under
    the lid.

Schematic style: the sheets are generated by `tools/gensch2.py`. Within each functional block the parts are
joined by drawn wires — pull-ups, decoupling capacitors, test pads and series parts hang off the pin they serve,
neighbouring pins on the same net are joined by a short wire — and supplies are power symbols (`GND`, `VCC`,
`VBAT`, `3V3_LORA` …). Global labels remain only where a net leaves its block or sheet. The net names are exactly
those of `tools/p2_design.py`. The schematic shows the circuit, not the board: `FL1` and the mounting holes are
on the board only.

## Files

```
p2-repeater/   p2-repeater.kicad_pro/.kicad_sch/.kicad_pcb, sheets power, lora, mcu, modem;
               p2-repeater.pads.json is the generator's list of pads and courtyards;
               p2-repeater.routes.json is the router's result (tracks and vias) that the generator puts
               into the board;
               production/ is the Fabrication Toolkit export: make it again after any change
p2-mainboard/, p2-module-lora/, p2-module-lte/
               rev E (25 December): the mainboard and the two modules, each a KiCad project of its own
               with the same library; XP-PORT.md describes the port between them
lib/           TwinOak.kicad_sym, TwinOak.pretty (P1's parts plus GM02S, nano-SIM, ESP32 variant, holder,
               vertical USB-C, the filter's mounting pattern; for rev E the expansion port XP_Port with
               its socket, header, guide hole, captive screw and standoffs);
               TwinOak.3dshapes: the 3D models drawn here (STEP), built by tools/mk3d.py
docs/          rev C: schematic and layout PDFs, front and back views, placement with the nets as straight
               lines (of 20 December); rev E: p2-rev-e-assembly.png, xp-module.svg, xp-mainboard.svg
tools/         the generator (see tools/README.md); mk3d.py and set3d.py for the 3D models; p2m.py and
               what it runs for rev E
```

**Do not run the generator on this board any more.** `tools/boards.py`, `p2-repeater.pads.json` and
`p2-repeater.routes.json` describe the layout of 20 December; since 24 December the board file is arranged in
KiCad and by hand, and the generator would put the old layout back. For a change that starts in
`tools/p2_design.py` or in the library there are three scripts that work on the saved files and leave everything
else in them as it is: `tools/updatefp.py` (named footprints of the board brought up to the library and the design),
`tools/fitted.py` (the fitted flag of named symbols in a saved sheet) and `tools/chkrepo.py` (saved sheets and
board checked against the design: netlist, fitted flags, ERC, DRC with parity). The holder change of 20 December
was made with them.
