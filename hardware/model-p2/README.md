# Model P2 — single board (rev C, for the Gainta HQ011EMS)

Status 20 December 2026, evening: **placed and routed by machine, then changed on the saved files and not
routed again: four connections are open** (the master switch `SW4`, see below). Schematic and board are in
`p2-repeater/`. Thomas routes the open connections, and adjusts the board, by hand in KiCad. KiCad's DRC with
schematic parity reports those four open connections, two vias left from the removed connector `J3`, and otherwise
no error and no parity difference. Nothing is reviewed by a person, nothing ordered. Read "Check before ordering"
before spending money.

**In the schematic since, and not yet on the board** (the board has had no "Update PCB from Schematic"):
status LEDs, a STATUS button with rail LEDs, an amber CHG LED and card detect (23 December; "Status LEDs, STATUS
button and card detect" below), and `U10`'s CE on the USB input so that USB never feeds the battery (22 December;
`R52`). The rest of this file describes the state of 20 December: the rail names and the clean-up of 21 December
are not written in here yet.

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

## What is on the board

Positions are from the front, origin at the board's top-left corner (the corner itself is cut away).

| Block | Parts | Where |
|---|---|---|
| LoRa | `U7` RAK4630, reset `SW1`, LEDs `D7`/`D8` (and `D11`, 23 December), USB-C `J5` (vertical), sensor `U9` SHT40 (0x44) | upper left |
| LoRa rail | `U6` TPS63001 with kill FET `Q7`, `JP1` PWM-mode jumper | right of the RAK4630 |
| Cavity filter | `FL1`, sysmocom cf866.5-kt30, screwed on; SMA sockets face right | left, under the RAK4630 |
| ESP32-S3 | `U13` WROOM-1-N16R2 at the top edge; reset `SW2`, boot `SW3`, USB-C `J9` (vertical), recovery `J8` (not fitted) | top middle |
| ESP32 supply | `U11` TPS63001 3.3 V, `U12` XC6206 1.8 V, `D9` Schottky from USB | under the ESP32 |
| Modem | `U15` Sequans **GM02S**, U.FL `J10`, service pads `TP18`–`TP24`, nano-SIM `J11` (card goes in from below) | right of the ESP32 |
| I²C expansion | `J6` Qwiic/STEMMA QT (opens to the right), `J7` 2.54 mm footprint (not fitted) | open middle |
| Panel input | `J1` screw terminal (wire comes in from the left), `D1` SMBJ26A, `D2` SS54, `RS1` 0R10, `D3` SS54 + `R3` | bottom, left part |
| Master switch | `SW4` DPDT toggle switch (not routed), `R1`/`R2` 0 Ω 2512 links (not fitted) | bottom |
| MPPT charger | `U1` BQ24650, `Q1`/`Q2` Si4840, `L1` 10 µH IHLP-4040, `RS2` 0R02 — P1's circuit | bottom |
| Battery path, telemetry | `F7` 3 A PTC, `RS3` 0R02, `RS4` 0R05, `U4` INA3221 (0x42), `U5` MCP1700, `U10` LM66100 to VSYS | bottom, right part |
| Onboard cells | holders `BT1`, `BT2` (fitted, hand-soldered by JLCPCB), fuses `F1`–`F6`, protection `U2`/`U3`, `Q3`–`Q6`, NTC `RT1` | right |

The circuit, the parts list and every net are those of rev B: the schematic did not change apart from the
revision in the title block. Pin use of the ESP32 and the RAK4630 is unchanged, so the firmware's pin
assignments still hold.

## Changes from rev B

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

The board is the cavity less 2 mm all round. Holes, board coordinates in mm:

| Hole | x | y | | Hole | x | y |
|---|---|---|---|---|---|---|
| `H1` | 32.9 | 5.0 | | `H5` | 8.9 | 35.4 |
| `H2` | 215.1 | 5.0 | | `H6` | 8.9 | 73.5 |
| `H3` | 32.9 | 142.0 | | `H7` | 8.9 | 111.6 |
| `H4` | 215.1 | 142.0 | | `H8` | 239.1 | 35.4 |
| | | | | `H9` | 239.1 | 73.5 |
| | | | | `H10` | 239.1 | 111.6 |

**Support under the holders** (20 December): the board rests on the bosses at its edges only, and the left ends of
the holders are 70–100 mm from the nearest boss, so pushing a cell in would bend the board. Three M3 holes
(3.2 mm, 6.4 mm GND pad) for **8 mm standoffs** standing on the enclosure floor, screwed from the front:
`H11` (140.0, 33.5), `H12` (140.0, 76.5), `H13` (140.0, 113.5), between the holders' contact tabs. `H12` is 3 mm
below the board's middle because the NTC's track (TS, back) crosses the gap between the holders at y 72.45; its
pad keeps 0.75 mm from that track. Every cell end is within 13 mm of a support. 8 mm is the bosses' height from the
drawing; standoff and boss both stand on the floor, so the board lies flat if the floor is flat under the holders.

- **Hole 4.3 mm in an 8.6 mm pad on GND**, both sides. 4.2 mm is ISO 273's coarse clearance hole for M3.5; with
  ten cast bosses at ±0.3 mm a closer fit would not go on. The same hole takes M4, if the 3.2 mm cast holes are
  tapped M4 instead of taking M3.5 thread-forming screws.
- **The board is bonded to the enclosure** at every screw (bare pad on the boss). The panel's minus is GND, so
  the enclosure is on panel minus.
- **Corners cut 10 × 10 mm.** The corner posts end 8 mm from the board's corner, so the board does not rest on
  them and does not depend on their height. They stay free, for instance for an earth lead.
- A reference drawing of the cavity, the posts, the bosses' tabs, the SMA sockets with the space their plugs
  need, the SIM card's path and the panel wire's path is on the layer `User.Drawings`.

## Cavity filter

sysmocom **cf866.5-kt30**, 863–870 MHz, from its data sheet: body 54 × 54 × 40 mm (45 mm with the tuning
screws), 220 g, four M3 threads in the base on a 48 × 48 mm square, two SMA sockets on one face, 32 mm apart,
11 mm from the corners, 26 mm above the base.

- `FL1` is the body and four 3.2 mm holes in 6.4 mm ground pads. The body covers x 16…70, y 49…103. Under it
  and for 1.5 mm around it the front copper is a ground pour only: a rule area forbids tracks and vias there
  (x 14.5…71.5, y 47.5…104.5; tracks on the back are free). The margin is there because the body sits where its
  screws let it and solder mask is no insulation against a metal edge.
- **Screwed on from the back with four M3 screws, before the board goes into the enclosure.** The data sheet
  does not give the thread depth; M3 × 6 leaves about 4.4 mm of thread in the filter.
- The SMA sockets face right, at y 60 and y 92, and end at about x 83, 26 mm above the board. Nothing taller
  than 10 mm stands in front of them; the plugs and leads have the open middle of the board.
- From the RAK4630 to the end of the nearer SMA socket is about 6 cm in a straight line. A straight SMA plug
  adds its own length and a bend back: a 15 cm U.FL to SMA-plug lead is comfortable, 10 cm with a right-angle
  plug. The other socket goes to the antenna bulkhead.
- The mounting pattern is square, so the filter can also be fitted a quarter turn round without changing the
  board: with the sockets facing up they stand right over the RAK4630 (shortest lead), but then also over the
  LoRa reset button and LEDs.
- The data sheet rates the filter for −10 to +50 °C and IP50 ("not suitable for outdoor environments"). The
  enclosure takes care of the IP50; the temperature range is narrower than a winter night.

## Batteries

The battery is the onboard cells only (the connector `J3` for an external pack was removed on 20 December): the
holders `BT1`/`BT2` (MYOUNG BH-18650-B5BA016, LCSC C19184086) on the front, fitted by the assembler, with 18650
cells in one or both, 1S3P each, 1S6P with both, on the node `BAT_RAW` (pack +) and GND (pack −).

Each onboard pack has the protection of the battery module (P1 battery module rev 1.2), all parts fitted by
JLCPCB:

| | Pack 1 (`BT1`, upper) | Pack 2 (`BT2`, lower) |
|---|---|---|
| 3 A PTC per cell, cell + to BAT_RAW (1812, LCSC C702820) | `F1`–`F3` | `F4`–`F6` |
| BQ29700 protector (LCSC C183096) | `U2` | `U3` |
| 330 Ω VDD feed (in the fuse column), 100 nF VDD to B− (at the IC) | `R13`, `C13` | `R15`, `C15` |
| 2k2 V− to GND (at the IC), 100 nF pack +/− (in the fuse column) | `R14`, `C14` | `R16`, `C16` |
| FS8205A ×2 in the B− path (LCSC C2830320) | `Q3`, `Q4` | `Q5`, `Q6` |

The holders are centred at (184, 42.8) and (184, 104.2), symmetric about the board's middle, 4 mm apart, the
middle boss of the right wall level with the gap. `+` is at the left, `−` at the right (silkscreen under each
holder: "3 x 18650: + left, − right"). A front copper area on B1− and on B2− joins the three − pads of a holder
and reaches pin 1 of its two FETs.

**The holder's direction** (20 December): the holder has one locating peg, 1.5 mm across, 36.00 mm from its
centre along the cells and 25.85 mm across them (MYOUNG's data sheet). The footprint has one 1.8 mm hole for
it, beside pad 1: the upper left corner at 0°, and the lower right corner on this board, where both holders stand
at 180° — (220, 68.65) for `BT1` and (220, 130.05) for `BT2`. A silkscreen ring is drawn round the hole and a dot
outside the body at that corner. Electrically the direction does not matter: the holder has six terminals of one
kind and no polarity of its own, and the `+`/`−` on the silkscreen are for the cells. The one hole is there so
that the assembler has one answer: P1's battery module has holes at all four mirror positions, and JLCPCB held
that order on 19 November to ask which way round the holder goes (`../model-p1/BATTERY-MODULE.md` §7). The
corner is taken from the data sheet (its bottom view, end view and front view agree) and is the corner where
JLCPCB's own footprint for C19184086 has its hole; it has not been tried on a part (item 9 of "Check before
ordering"). The footprint in P1's library is unchanged: four holes.

**NTC**: the charger's TS input has one NTC, `RT1`, on the board: 10 k ±1 %, B 3450 K, 0805 (Sunlord
SDNT2012X103F3450FTF, LCSC C316395). It sits at (150, 73.5) in the gap between the two holders, so it reads the
board between the two packs. The TS divider (`R10` 5k23, `R11` 30k1) is P1's, calculated for B 3435; B 3450 shifts the thresholds by
well under 1 °C.

**Empty holders**: with no cells in a holder, its BQ29700 is still powered from BAT_RAW through its 330 Ω
and returns through the FETs' body diode to GND, so each empty pack circuit draws the protector's supply current
(a few µA, datasheet value, not measured). That is harmless.

## Master switch

`SW4` (20 December; it was the connector `J2` for an external switch): a DPDT toggle switch on the board, CAX
MTS202YB-10.8 (LCSC C56132233; 137 in stock at JLCPCB on 20 December, $0.99; through-hole, wave soldered). From
CAX's drawing: ON-ON, 5 A 125 VAC / 2 A 250 VAC, body 12.8 × 11.5 mm, lever 3 mm across, 28.4 mm above the board;
six flat pins 0.7 × 2.0 mm, 4.7 mm apart in a row, rows 4.8 mm apart. One pole breaks the panel path (pin 2 PANEL+
to pin 1 PANEL_RAW), the other the battery path (pin 5 BAT+ to pin 4 BAT_RAW); pins 3 and 6, the second position,
stay open, so that position is off. It stands at (73.0, 140.5), where `J2` and `J3` were, lever moving left–right;
the silkscreen says **OFF** at the left and **ON** at the right.

- **Which way is ON** is taken from the usual toggle switch rule (the lever pushed towards one end closes the
  common to the pin at the other end: lever right closes 1–2 and 4–5), not from CAX's drawing, which does not show
  it. Check it on a part with a meter before ordering; if it is the other way, swap the two texts.
- **Not routed**: PANEL_RAW, PANEL+, BAT_RAW and BAT+ to `SW4` are open (four in KiCad's DRC). The old tracks to
  `J2` and `J3` were taken off back to where they branch; two BAT_RAW vias near (79, 133) are left from `J3`'s track.
  Width as before: 1.5 mm for these paths (they carry the 2 A charge current).
- `R1`/`R2` (0 Ω 2512 across the two poles) are kept on the board but **not fitted**: fitted, they would bridge the
  switch. Fit them only on a board without `SW4`.

The onboard packs connect to BAT_RAW, i.e. *before* the switch's battery path. The switch breaks the battery to
the electronics, not the cells to the PTCs and protection; that is the same as P1.

## Status LEDs, STATUS button and card detect

In the schematic since 23 December 2026; not on the board yet. The reason: with the lid off there was no sign that
a unit has power or is doing anything.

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
- **On the board**: place the six as one block, a row for LoRa and a row for the ESP32, columns green, blue, red,
  with the legend on the silkscreen.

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

- Board 248 × 147 mm, 4 layers, 1.6 mm, corners cut 10 × 10 mm. Drawn on an A3 sheet in KiCad, in the middle.
- Heights above the board: filter 45 mm (SMA sockets at 26 mm), master switch `SW4` 28.4 mm to the lever's tip,
  holders with cells about 20 mm, `J1` and the vertical USB-C about 10 mm, `C17` 7.7 mm, tactile switches 5 mm.
- Vertical connectors (plug from above): USB-C `J5`, `J9`; U.FL `J10`. From the side: `J1` (wire from
  the left), `J6` (plug from the right), SIM card (from below, in the picture).
- The top and bottom strips beside the holders (x 140…228, 14 mm high) and the lower left corner are empty.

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
| Front | tracks; GND pour; **B1−** and **B2−** areas at the holders' − pads; no pour under the RAK4630; pour only (no tracks, no vias) under the filter and 1.5 mm around it |
| Inner 1 | GND plane, whole board |
| Inner 2 | **VSYS** under the ESP32 supply and the modem (x 69.5…131.5, y 17…64) with a leg down to `U10` (x 104…116, to y 113); GND elsewhere |
| Back | tracks; GND pour; no tracks and no vias on the ten boss tabs |

The VSYS region has no pad of its own (every VSYS pad is surface-mount); it is reached through 16 vias at the
VSYS pads (`U10`, `U11`, the modem, their capacitors, `D9`, `J8`, `TP16`). The inner layers carry no tracks.

Rules, as on rev B: clearance 0.2 mm, tracks from 0.2 mm, vias 0.6/0.3 mm, copper 0.5 mm from the board edge.
Widths: 0.2/0.25 mm signals, 0.35 mm LTE antenna feed, 0.3–1.0 mm rails, 1.5 mm in the charger and battery path,
0.8–1.2 mm per cell.

## Routing

Routed on 20 December by `tools/router.py` (front and back layer, 0.05 mm grid, via cost 60): all connections
made in two rounds, none repaired by hand. 2607 track pieces, 2.27 m on the front and 2.05 m on the back; 443
vias, all 0.6/0.3 mm: 143 to the ground planes, 16 to VSYS, 284 in tracks. Two steps follow the router
(`tools/README.md`): `prune.py` leads six track ends that stopped inside the outline of a custom-shaped pad
(inductors, the solder jumper, exposed pads) but beside or at the edge of its copper on to the pad's centre, and `widen.py` widens the supply paths where there is room (63 pieces) and sets a second
via at 24 places where a supply path changes layer between wide tracks.

It is a machine's routing: it keeps the rules, it is not tidy, and nobody has looked at it track by track. What
it did with the nets that matter:

| Net | Routed | Note |
|---|---|---|
| BAT_RAW | 181 mm; 1.5 mm between the fuses and the connectors | bus down the fuse column (pin 1 of `F1`–`F6`), then to `R2`/`SW4` along the bottom edge (to `SW4`: not routed) |
| Charger and battery path (PANEL…, VIN, PH, SRP, VCC, VBAT, BAT+) | 1.5 mm between the power parts; PANEL+ 1.0 mm for 11 mm | thin branches (0.2–0.4 mm) only to sense pins, dividers and the INA3221 |
| VLOAD+ | 1.0 mm for 100 mm, mostly on the front | feed from `RS4` up to the LoRa converter's input capacitors `C22`/`C23`; 0.4 mm for the last millimetre into `U10`'s and `U6`'s pins |
| 3V3_LORA | 0.8 mm to the module's bulk capacitors and pins 20/21 | **0.25 mm for about 10 mm** between `U6` with its output capacitors and the module's pins 43/44, through the column `R27`–`R34` (about 20 mΩ: a few millivolts at the module's transmit current). 0.4 mm to `J6`/`J7` |
| +3V3 | 0.6 mm from `U11` to the ESP32 | the last 1–2 mm at `U11`'s pins 0.25–0.4 mm |
| B1−, B2− | 1.2 mm, 0.8 mm at the FET pins | besides the front areas at the holders' − pads |
| CELLn_m | 1.2 mm | fuse to holder + pad, 2 mm |
| I2C_SDA, I2C_SCL | 210 and 185 mm, 0.2 mm | RAK4630 to the sensor, to `J6`/`J7` and down to the INA3221; 2k2 pull-ups |
| TS | 128 mm, 0.2 mm | `RT1` between the holders to the charger, mostly on the back |
| PVDD1, PVDD2 | 105 mm each, 0.2 mm, front | from `R13`/`R15` across the board under the holder's plastic to `U2`/`U3`; microamps |
| LTE_ANT | 3.7 mm, 0.35 mm, front only | modem pad to `J10` |
| USB (both ports) | 7–43 mm a piece, 0.2 mm, up to two vias a line | not length-matched, not impedance-controlled; both ports are full speed (12 Mbit/s) |

Known weak points of this routing:

- **Single vias in a supply path** that `widen.py` could not double (no room beside them): VIN at (77.8, 121.9),
  PH at (66.8, 115.3), VCC at (101.6, 122.0), VBAT at (112.4, 119.5), 3V3_LORA at (28.4, 34.0), board
  coordinates. One 0.3 mm hole carries the charger's 2 A, but warm; add a via by hand or accept it.
- The converters' capacitors are joined to the converter pins by tracks as narrow as the pins (0.25 mm) plus
  their ground vias, not by copper areas. It is the same on rev B, and untested there too.
- A few thin nets take long ways round: VCC's thin branches (charger IC, INA3221, the always-on regulator, the
  test pad) add up to 143 mm.
- Tracks run under the holders on the front (PVDD1, PVDD2) and under the filter on the back. The back is clear:
  the board stands about 8 mm off the floor on the bosses, and back tracks and vias keep off the boss tabs. Under
  the holders the tracks are covered by solder mask only; check on a holder that nothing metal of its underside
  comes down on the board between the pins.

## What has been checked

| Check | Result |
|---|---|
| Netlist exported from the schematic equals the design data (pins compared) | 629 pins, 0 differ |
| ERC | 0 errors, 0 warnings |
| DRC with schematic parity: parity differences | 0 |
| DRC errors (clearances, courtyards, holes, edge, rule areas) | 0 |
| DRC open connections | 4 (`SW4`, not routed) |
| DRC warnings | 24 silkscreen (overlaps, clipped by mask), 2 vias left from `J3`'s track |
| The same DRC with the project file and schematic sheets as they are in the repository | same result |
| Back tracks or vias on a boss tab | none |
| Front tracks or vias under the filter or within 1.5 mm of it | none |
| Narrowest track on each supply path between its power parts (`tools/widen.py`, table above) | as listed under "Routing" |
| Placement check (`tools/chkplace.py`): overlaps, off board or in a cut corner, parts on the back, parts on mounting holes, through-hole pins over a boss, anything in the SIM card's way | none |
| Parts / fitted by JLCPCB / BOM lines / nets | 191 / 160 / 65 / 127 |

Not fitted (DNP): `R6`/`C8` (charger snubber, as on P1), `J7`, `J8`, `R1`/`R2` (links across the master switch). Not in the BOM: test
pads, `JP1` (solder jumper), the mounting holes and `FL1`.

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

1. **Routed by a machine and not reviewed.** Look at least at: the charger's switching loop (`Q1`, `Q2`,
   `C1`–`C4`, `L1`) and its ground return, both TPS63001 stages, the USB pairs, the B1−/B2− paths from the
   holders through the FETs, and the weak points listed under "Routing".
2. **Enclosure dimensions are from the drawing, not from an enclosure.** Before ordering boards, check on a real
   HQ011EMS: the ten boss positions, that all bosses are equally high, the cavity at boss height (the board
   leaves 2 mm), and the height of the corner posts.
3. **Filter**: thread depth for the M3 screws; the temperature rating (−10 to +50 °C).
4. **`J1` wire side**: the terminal block is placed on the assumption that the wire enters at the footprint's
   +y side (KiCad's convention). Check with a part that the opening faces left.
5. **SIM card side**: the holder is placed on the assumption that the card enters at the end away from the
   contact pads (as on rev B). `J11`'s card-detect contact is taken from SHOU HAN's drawing (closed to GND with no
   card, open with a card in), not measured: check it with a meter on a part.
6. **LTE antenna feed**: `J10` is 4 mm from the modem's antenna pad. 0.35 mm on the front over inner-1 ground is
   50 Ω only with JLCPCB's 7628 4-layer stack-up (0.21 mm prepreg). Check with their impedance calculator.
7. **GM02S land pattern** is JLCPCB's own (EasyEDA C9900161376), entered by hand in `tools/mklib.py`. Compare with
   Sequans' current drawing.
8. **ESP32 antenna** lies along the top edge, 2 mm from the enclosure wall. The Walter firmware never starts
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
    every polarised part in JLCPCB's placement preview. Many parts changed their rotation in rev C.
13. **Vertical USB-C `J5`/`J9`**: the land pattern is drawn from HRO's drawing; the row spacing of the round pins
    (1.65 mm) is measured off the drawing, not printed on it. Check against a part before ordering. JLCPCB lists the
    part under "SMD" but all its pins are through-hole: it is soldered like `J1` and `SW4` (through-hole assembly).
14. **`p2-repeater/production/` must be exported again** with Fabrication Toolkit ("Exclude DNP" ticked) after
    the changes of 20 December (holders fitted, one value per part, `SW4` in for `J2`/`J3`, `R1`/`R2` not fitted,
    three support holes) and after `SW4` is routed. An export made before that does not match this board.
15. **Master switch `SW4`**: which lever position is ON (see "Master switch"), the land pattern against a part
    (slots 1.1 × 2.5 mm for 0.7 × 2.0 mm pins, from CAX's drawing), and that 28.4 mm to the lever's tip fits under
    the lid.

Schematic style: the sheets are generated by `tools/gensch2.py`. Within each functional block the parts are
joined by drawn wires — pull-ups, decoupling capacitors, test pads and series parts hang off the pin they serve,
neighbouring pins on the same net are joined by a short wire — and supplies are power symbols (`GND`, `VCC`,
`VBAT`, `3V3_LORA` …). Global labels remain only where a net leaves its block or sheet. The net names are exactly
those of `tools/p2_design.py`. The schematic shows the circuit, not the board: `FL1` and the mounting holes are
on the board only.

Known cosmetic point: designators of resistors, capacitors and test pads are on the fabrication layer,
not on the silkscreen.

## Files

```
p2-repeater/   p2-repeater.kicad_pro/.kicad_sch/.kicad_pcb, sheets power, lora, mcu, modem;
               p2-repeater.pads.json is the generator's list of pads and courtyards;
               p2-repeater.routes.json is the router's result (tracks and vias) that the generator puts
               into the board;
               production/ is the Fabrication Toolkit export: make it again after any change
lib/           TwinOak.kicad_sym, TwinOak.pretty (P1's parts plus GM02S, nano-SIM, ESP32 variant, holder,
               vertical USB-C, the filter's mounting pattern)
docs/          schematic and layout PDFs, front and back views, placement with the nets as straight lines
tools/         the generator (see tools/README.md)
```

**The board file is rebuilt from `tools/boards.py` and `p2-repeater.routes.json` every time the generator runs.
Tracks drawn or moved in KiCad are not kept by it:** once the routing is touched up in KiCad, change the board in
KiCad from then on, not in the generator. For a change that starts in `tools/p2_design.py` or in the library
after that point there are three scripts that work on the saved files and leave everything else in them as it
is: `tools/updatefp.py` (named footprints of the board brought up to the library and the design),
`tools/fitted.py` (the fitted flag of named symbols in a saved sheet) and `tools/chkrepo.py` (saved sheets and
board checked against the design: netlist, fitted flags, ERC, DRC with parity). The holder change of 20 December
was made with them.
