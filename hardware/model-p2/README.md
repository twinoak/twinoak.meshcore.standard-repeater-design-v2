# Model P2 — single board (rev D: a Walter on a socket, for the Gainta HQ011EMS)

Status 20 December 2026, branch `Test-of-using-Walter-in-P2`: **placed and routed by machine, not reviewed.**
Schematic and board are in `p2-repeater/`. The board is routed by the generator's own router; see "Routing".
KiCad's DRC with schematic parity reports no error, no open connection and no parity difference. Nothing is
reviewed by a person, nothing ordered. Read "Check before ordering" before spending money.

P1 (`../model-p1`) is the socketed design: platform board, connector boards, RAK adapter and a Walter
module. P2 rev A (28 November, in git history) was the same repeater as a baseboard with a LoRa card and an
LTE card. Rev B (12 December, in git history, routed) put everything on one 120 × 100 mm board with the battery
holders on the back. Rev C (20 December, commit `9414225`) is the same circuit on a 248 × 147 mm board that
screws straight onto the floor of a Gainta HQ011EMS, with the holders on the front and the cavity filter on the
board. **Rev D is rev C with the management computer taken off the board again: a DPTechnics Walter on a socket,
as on P1, instead of an ESP32-S3 and a GM02S modem built from parts.** Enclosure fit, radio, filter, charger and
cells are rev C's.

## What is on the board

Positions are from the front, origin at the board's top-left corner (the corner itself is cut away).

| Block | Parts | Where |
|---|---|---|
| LoRa | `U7` RAK4630, reset `SW1`, LEDs `D7`/`D8`, USB-C `J5` (vertical), sensor `U9` SHT40 (0x44) | upper left |
| LoRa rail | `U6` TPS63001 with kill FET `Q7`, `JP1` PWM-mode jumper | right of the RAK4630 |
| Cavity filter | `FL1`, sysmocom cf866.5-kt30, screwed on; SMA sockets face right | left, under the RAK4630 |
| Walter | `U11`, a DPTechnics Walter on two 1 × 14 sockets (hand-fitted); reset `SW2`, boot `SW3`, recovery header `J8` (not fitted), LED `D9`, test pads `TP16` (VIN) and `TP17` (3V3 OUT) | upper middle |
| Walter supply | `U10` LM66100 ideal diode from VLOAD+, `C36` 470 µF, `C37` 10 nF | lower left of the Walter, at its VIN pin |
| I²C expansion | `J6` Qwiic/STEMMA QT (opens to the right), `J7` 2.54 mm footprint (not fitted) | open middle |
| Panel input | `J1` screw terminal (wire comes in from the left), `D1` SMBJ26A, `D2` SS54, `RS1` 0R10, `D3` SS54 + `R3` | bottom, left part |
| Master switch | `J2` JST XH 4-pin for an external switch, `R1`/`R2` 0 Ω 2512 links | bottom |
| MPPT charger | `U1` BQ24650, `Q1`/`Q2` Si4840, `L1` 10 µH IHLP-4040, `RS2` 0R02 — P1's circuit | bottom |
| Battery path, telemetry | `J3` JST PH (external pack), `F7` 3 A PTC, `RS3` 0R02, `RS4` 0R05, `U4` INA3221 (0x42), `U5` MCP1700 | bottom, right part |
| Onboard cells | holders `BT1`, `BT2` (not fitted), fuses `F1`–`F6`, protection `U2`/`U3`, `Q3`–`Q6`, NTC `RT1` | right |

Power, radio and cells are rev C's, part for part and net for net. The Walter's pins are the ones P1 uses and
the Walter firmware expects, so that firmware runs on this board as it is.

## Changes from rev C: the Walter

**Gone from the board**: the ESP32-S3 module with its decoupling, EN and boot parts; the 3.3 V converter
(TPS63001, inductor, capacitors) and the 1.8 V regulator; the ESP32's vertical USB-C socket with its ESD array
and the Schottky from VBUS; the GM02S with its capacitors and pull resistors; the nano-SIM holder with its
card-detect circuit; the LTE U.FL socket; the test pads `TP1`–`TP8` and the modem's service pads
`TP18`–`TP24`; the VSYS region in inner layer 2. The Walter carries all of that itself.

**On the board instead**, as on P1's Walter adapter (`../model-p1/INTERCONNECT.md`, "Walter USB / local
flashing" and "Adapter bulk storage"):

| Part | What | Note |
|---|---|---|
| `U11` | footprint `walter-socket` from P1's library, unchanged | two 1 × 14 sockets, 2.54 mm, 8.5 mm high (Würth 61301411821, Multicomp 2212S-14SG-85 or Samtec SSW-114-01-T-S), 17.78 mm between the rows; not fitted by JLCPCB |
| `U10` | LM66100 ideal diode, VLOAD+ to `WALTER_VIN`, **CE on VOUT** | the Walter's USB-C VBUS and its VIN pin are one node: with CE on VOUT, 5 V from a PC wins the rail and cannot reach the cells through `RS4` (P1's correction of 22 October) |
| `C35` | 100 nF on the diode's input | |
| `C36` | 470 µF 16 V polymer, 8 × 10.5 mm (Honor Elec HV1C477M0810PZ, LCSC C5246530) | P1's part; it stands beside the Walter, not under it |
| `C37` | 10 nF 0603 | between `C36` and the VIN pin |
| `SW2` | reset, `WALTER_nRST` to GND | in parallel with the Walter's own button (10 k pull-up and 1 µF are on the Walter) |
| `J8` | recovery header 1 × 6, 2.54 mm, not fitted | pin 1 `WALTER_VIN`, 2 TX0 (IO43), 3 RX0 (IO44), 4 reset, 5 IO0, 6 GND: P1's order |

**Kept from rev C**, on pins that the Walter also brings out: the series resistors `R27`–`R34` to the RAK4630, a
second I²C master on IO9/IO10 with its pull-ups `R35`/`R36` fed from IO11, the LED `D9` on IO39 with `R37`, a
boot button `SW3` (IO0 to GND) and the test pad `TP16`. `TP17` is now on the Walter's 3V3 output (pin 26), which
feeds nothing else.

| Walter pin | GPIO | Net | Goes to |
|---|---|---|---|
| 1 | reset | `WALTER_nRST` | `SW2`, `J8` pin 4 |
| 2 / 3 | RX0 IO44 / TX0 IO43 | `WALTER_RX0` / `WALTER_TX0` | `J8` pins 3 / 2 |
| 4 | IO0 | `WALTER_IO0` | `SW3`, `J8` pin 5 |
| 6 | IO11 | `I2C_PU` | `R35`, `R36` (10 k to IO9, IO10) |
| 9 | IO39 | `LED` | `R37`, `D9` |
| 13 | IO2 | `MGMT_SWDCLK` | `R28` 470 Ω, RAK4630 SWDCLK |
| 14 | IO1 | `MGMT_nRESET` | `R27` 2k2, RAK4630 reset |
| 15 | IO4 | `MGMT_SWDIO` | `R29` 470 Ω, RAK4630 SWDIO |
| 16 | IO5 | `LORA_PWR_KILL` | `R17`, kill FET `Q7` (high = LoRa rail off) |
| 17 | IO6 | `MGMT_AUX` | `R34` 470 Ω, RAK4630 P0.17 |
| 18 | IO7 | `MGMT_UART_TX` | `R30` 470 Ω, RAK4630 UART RX |
| 23 | IO8 | `MGMT_UART_RX` | `R31` 470 Ω, RAK4630 UART TX |
| 24 / 25 | IO9 / IO10 | `MGMT_SDA` / `MGMT_SCL` | `R32` / `R33` 470 Ω, the I²C bus |
| 26 | 3V3 OUT | `WALTER_3V3` | `TP17` |
| 27 / 28 | GND / VIN | GND / `WALTER_VIN` | `U10`, `C36`, `C37`, `TP16`, `J8` pin 1 |

Pins 5, 7, 8, 10, 11, 12 and 19–22 (IO12, IO13, IO38, IO40–IO42, IO15–IO18) are not connected. IO1, 2, 4, 5,
6, 7 and 8 are the seven pins of the Walter firmware (`docs/ARCHITECTURE.md` §2 in its repository) and of P1.

**Designators.** Everything up to `U10`, `R34`, `C34`, `D8`, `J7`, `Q7`, `L2` and `TP15` is the part it was on
rev C. `U11`, `C35`–`C37`, `R35`–`R37` and `D9` are new parts under numbers that rev C used for something else;
`SW2`, `SW3`, `J8`, `TP16` and `TP17` do the same job as before. `U12`–`U15`, `J9`–`J11`, `C38` and up, `R38` and
up, `D10`, `Q8`, `L3`, `TP1`–`TP8` and `TP18`–`TP24` no longer exist.

**Counts.** 137 parts (rev C: 192), 120 of them fitted by JLCPCB (161), 63 BOM lines (71), 413 connected pins
(631). No part needs consigning any more.

## The Walter on the board

- **Where and which way round.** Centre of the two pin rows at (112.0, 45.0), turned so that the **USB-C end
  points down the board** (y 71.2) and the aerial and SIM end points at the top wall (y 16.2). Seen from the
  front, the left row (x 103.1) is pins 15–28 from the top, IO4 first and VIN last; the right row (x 120.9) is
  pins 14–1 from the top, IO1 first and reset last. The silkscreen under the USB-C end says "WALTER: USB-C THIS
  END", as P1's adapter does.
- **Height.** The sockets are 8.5 mm, the body of the Walter's own pin strips 2.5 mm: the Walter's underside is
  about 11 mm above the board and its highest parts about 16 mm (from the data sheets, not measured). Nothing
  is placed under it: P1's footprint claims the whole 24.8 × 55 mm as courtyard, and what is under it cannot be
  reached with the Walter in.
- **USB-C.** The Walter's own socket is the only USB of the management computer: the ESP32's USB lines are not
  on the Walter's pins, so rev C's vertical socket `J9` could not be kept. A plug goes in horizontally, about
  11 to 18 mm above the board, from the open middle: the 40 mm below the Walter (x 105…119, y 71…111) hold no
  parts. That space is drawn on `User.Drawings`.
- **USB and battery together.** With `U10` in place (CE on VOUT) a PC on the Walter's USB-C and cells on the
  board are safe together; that is the whole purpose of the part. Without it they are not: VBUS and VIN are
  one node on the Walter.
- **SIM.** The Walter's nano-SIM holder is on its underside at the aerial end, and the card goes in from that
  end: from the top of the board, where the enclosure wall is 18 mm away and the card is 12.3 mm long. Nothing
  stands in that strip (x 106…118, y 2…16), but it is easier to lift the Walter off its sockets, fit the card
  and plug it back.
- **Aerials.** LTE and GNSS are the Walter's own U.FL sockets beside its USB-C socket; the lead to the LTE
  bulkhead starts there. The ESP32's PCB aerial ends 18 mm from the top wall; the Walter firmware never starts
  Wi-Fi or Bluetooth. P1's footprint keeps all copper away from under that end (x 99.6…124.4, y 16.2…22.2, all
  four layers), and that is left as it is.
- **Buttons.** `SW2` (reset) and `SW3` (boot) stand right of the USB plug's space, `J8` above them beside the
  pins it serves. Hold `SW3` and tap `SW2` for the ROM bootloader. IO0 also switches the Walter's 3V3 output
  (pin 26); only `TP17` is on it.
- **The filter's upper SMA socket** (y 60, 26 mm above the board) points at the Walter's lower left corner. `C36`
  (10.5 mm high) and the Walter (16 mm) are under the plug's path, not in it: about 5 mm of air, on paper,
  between the Walter's parts and the underside of an SMA plug's nut. A right-angle plug, or the filter turned a
  quarter turn (see "Cavity filter"), takes the lead away from the Walter altogether.

## Rev C's layout, as far as it still stands

- **Board 248 × 147 mm, ten holes on the enclosure's bosses, corners cut 10 × 10 mm** — see "Enclosure and
  mounting".
- **Nothing on the back.** The back lies 8 mm or so above the enclosure floor and cannot be reached once the
  board is in. Only the heads of the four M3 screws that hold the filter are there.
- **Holders on the front**, at the right: cells lying left–right, `+` ends at the left, `−` ends at the right.
  A fuse stands at each `+` pad in a column at x 136.5; the protection circuits sit at the `−` pads in the
  pockets between the bosses of the right wall. `R13`/`R15` (330 Ω supply of each protection IC) and `C14`/`C16`
  are in the fuse column, so that the long thin line across the holder to each IC is behind 330 Ω.
- **Cavity filter on the board** (`FL1`, a footprint that is not in the schematic) — see "Cavity filter".
- **The radio keeps its rev B arrangement**, moved as one block (14.5 mm to the right). Inside it:
  - USB-C `J5` with its parts stands clear of the boss on the top wall, close to the RAK4630's USB pins;
  - the LoRa rail (`U6` and its parts) is turned a quarter turn and stands right of the RAK4630, its output
    capacitors facing the module's supply pins;
  - the sensor `U9` is left of the RAK4630.
- **Power area keeps its rev B arrangement**, moved as one block to the bottom, its right end at the battery
  bus. `J2` and `J3` stand 4 mm in from the edge (room for fingers between plug and enclosure wall); `J1` is
  turned so that the panel wire comes in from the free area at its left instead of from the wall; the test pads
  `TP9`–`TP13` and `TP15` are at their nets.
- **Parts turned half a turn** against rev B because the pad that carries the signal was on the far side:
  `R27`–`R30`, `R32`–`R34`, `R9`, `R10`, `R7`, `RS2`, `C12`, `F7`, `C17`, `C21`, `C32`, `C33`.
- **The nine parts moved by hand on 13 December** (`C30`, `C31`, `R23`, `R24`, `R6`, `C8`, `D2`, `R1`, `R2`)
  are where they were put, relative to their neighbours.

## Enclosure and mounting

From Gainta's drawing HQ011B of 2007-11-21 (the PDF covers HQ011, HQ011S and HQ011EMS; base, seen from above).
Not measured on an enclosure.

- Cavity at the floor: **252 × 151 mm** (outside 274 × 173 over the flange, base 80 mm high, lid 20 mm).
- **Ten bosses** for the board, "DIA 3.2 mm × 8 mm deep, accept M3.5 × 6 mm" (the note says 12 places; the
  drawing shows ten): two on each long wall, 7.0 mm from the wall, 34.9 mm from the short walls; three on each
  short wall, 10.9 mm from it, 37.4 mm from the long walls, 38.1 mm apart.
- **Four corner posts**, 10 × 10 mm, 4.5 mm hole for M5 × 10, centres 5 mm from both walls.
- The height of the bosses is not dimensioned. It scales to about 8 mm above the floor; bosses and posts look
  equally high. General tolerance ±0.3 mm.

The board is the cavity less 2 mm all round. Holes, board coordinates in mm:

| Hole | x | y | | Hole | x | y |
|---|---|---|---|---|---|---|
| `H1` | 32.9 | 5.0 | | `H5` | 8.9 | 35.4 |
| `H2` | 215.1 | 5.0 | | `H6` | 8.9 | 73.5 |
| `H3` | 32.9 | 142.0 | | `H7` | 8.9 | 111.6 |
| `H4` | 215.1 | 142.0 | | `H8` | 239.1 | 35.4 |
| | | | | `H9` | 239.1 | 73.5 |
| | | | | `H10` | 239.1 | 111.6 |

- **Hole 4.3 mm in an 8.6 mm pad on GND**, both sides. 4.2 mm is ISO 273's coarse clearance hole for M3.5; with
  ten cast bosses at ±0.3 mm a closer fit would not go on. The same hole takes M4, if the 3.2 mm cast holes are
  tapped M4 instead of taking M3.5 thread-forming screws.
- **The board is bonded to the enclosure** at every screw (bare pad on the boss). The panel's minus is GND, so
  the enclosure is on panel minus.
- **Corners cut 10 × 10 mm.** The corner posts end 8 mm from the board's corner, so the board does not rest on
  them and does not depend on their height. They stay free, for instance for an earth lead.
- A reference drawing of the cavity, the posts, the bosses' tabs, the SMA sockets with the space their plugs
  need, the space for the Walter's USB-C plug, the SIM card's path and the panel wire's path is on the layer
  `User.Drawings`.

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
- The SMA sockets face right, at y 60 and y 92, and end at about x 83, 26 mm above the board. In front of the
  upper one stand `C36` (10.5 mm high) and, from x 99.6, the Walter (about 16 mm): both are lower than the plug.
  The lower one has the open middle of the board, which it shares with the Walter's USB cable.
- From the RAK4630 to the end of the nearer SMA socket is about 6 cm in a straight line. A straight SMA plug
  adds its own length and a bend back: a 15 cm U.FL to SMA-plug lead is comfortable, 10 cm with a right-angle
  plug. The other socket goes to the antenna bulkhead.
- The mounting pattern is square, so the filter can also be fitted a quarter turn round without changing the
  board: with the sockets facing up they stand right over the RAK4630 (shortest lead), but then also over the
  LoRa reset button and LEDs. That also takes both plugs out of the Walter's corner of the board.
- The data sheet rates the filter for −10 to +50 °C and IP50 ("not suitable for outdoor environments"). The
  enclosure takes care of the IP50; the temperature range is narrower than a winter night.

## Batteries

Three ways to run it, all on the same node `BAT_RAW` (pack +) and GND (pack −):

1. **External pack on `J3`** (JST PH 2.0, pin 1 −, pin 2 +, the P1 battery module's pigtail).
2. **Onboard cells**: solder one or both holders `BT1`/`BT2` (MYOUNG BH-18650-B5BA016, LCSC C19184086) on the
   front and fit 18650 cells. 1S3P each, 1S6P with both.
3. Both: the onboard packs and an external pack are in parallel. Only do this with packs at the same state of
   charge when they are connected (as with any parallel Li-ion packs).

Each onboard pack has the protection of the battery module (P1 battery module rev 1.2), all parts fitted by
JLCPCB whether or not the holder is soldered:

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

**NTC**: the charger's TS input has one NTC, `RT1`, on the board: 10 k ±1 %, B 3450 K, 0805 (Sunlord
SDNT2012X103F3450FTF, LCSC C316395). It sits at (150, 73.5) in the gap between the two holders, so it reads the
board between the two packs. With an external pack only, the charger sees the board's temperature, not the
pack's. The TS divider (`R10` 5k23, `R11` 30k1) is P1's, calculated for B 3435; B 3450 shifts the thresholds by
well under 1 °C.

**Unpopulated holders**: with no holder fitted, each BQ29700 is still powered from BAT_RAW through its 330 Ω
and returns through the FETs' body diode to GND, so each empty pack circuit draws the protector's supply current
(a few µA, datasheet value, not measured). That is harmless; for an external-pack-only batch the pack parts
(`U2`/`U3`, `Q3`–`Q6`, `R13`–`R16`, `C13`–`C16`, `F1`–`F6`) can be ordered as not fitted.

## Master switch

`J2` (JST XH 4-pin, vertical): pin 1 PANEL_RAW, 2 PANEL+, 3 BAT_RAW, 4 BAT+. A DPDT switch wired to it breaks
the panel path (1–2) and the battery path (3–4) at once, as the toggle switch on P1 did.

- **No switch**: fit the links `R1` (panel) and `R2` (battery), 0 Ω 2512. They are in the BOM and fitted by
  JLCPCB, so a board works out of the box.
- **With a switch**: remove `R1` and `R2` (or order with them not fitted) and wire the switch to `J2`.
  The switch must carry the charge current (2 A) and the panel voltage (up to 26 V).

The onboard packs connect to BAT_RAW, i.e. *before* the switch's battery path. The switch breaks the battery to
the electronics, not the cells to the PTCs and protection; that is the same as P1.

Rev B took the switch off the board because it did not fit beside the holders. Rev C has the room for it again;
it was left as it is.

## Mechanics

- Board 248 × 147 mm, 4 layers, 1.6 mm, corners cut 10 × 10 mm. Drawn on an A3 sheet in KiCad, in the middle.
- Heights above the board: filter 45 mm (SMA sockets at 26 mm), holders with cells about 20 mm, the Walter on
  its sockets about 16 mm, `C36` 10.5 mm, `J1`, `J2` and the vertical USB-C `J5` about 10 mm, `C17` 7.7 mm,
  tactile switches 5 mm.
- Vertical connectors (plug from above): USB-C `J5`; `J2`, `J3`; the Walter's U.FL sockets. From the side: `J1`
  (wire from the left), `J6` (plug from the right), the Walter's USB-C (plug from below, in the picture) and
  its SIM card (from above, in the picture).
- The top and bottom strips beside the holders (x 140…228, 14 mm high), the lower left corner and now most of
  the middle of the board are empty.

## Firmware consequences

None from rev D: the Walter, its pins and its supply are P1's, and the Walter firmware is written for exactly
that. The modem is a GM02SP again (with GNSS, which nothing here uses). From rev B, still open:

- **Repeater firmware**: remove the RV-3028 path (`src/roles/repeater/clock/BoardClock.cpp`,
  `src/common/board/target.*`); sensor flag `ENV_INCLUDE_SHT4X` instead of BME280.
- **Time over the UART link** from the Walter to the RAK4630: a change to `software/spec/` (edited only in this
  repository, then copied to both firmware repositories with `software/spec/tools/specsync.py`).

## Layers, planes and pours

| Layer | Copper |
|---|---|
| Front | tracks; GND pour; **B1−** and **B2−** areas at the holders' − pads; no pour under the RAK4630; pour only (no tracks, no vias) under the filter and 1.5 mm around it |
| Inner 1 | GND plane, whole board |
| Inner 2 | GND plane, whole board (rev C's VSYS region is gone: the Walter takes its supply on one pin, by a track) |
| Back | tracks; GND pour; no tracks and no vias on the ten boss tabs |

The inner layers carry no tracks. No layer has copper under the Walter's aerial end (x 99.6…124.4, y 16.2…22.2):
that keep-out is part of P1's socket footprint.

Rules, as on rev B: clearance 0.2 mm, tracks from 0.2 mm, vias 0.6/0.3 mm, copper 0.5 mm from the board edge.
Widths: 0.2/0.25 mm signals, 0.4–1.0 mm rails, 1.5 mm in the charger and battery path, 0.8–1.2 mm per cell.

## Routing

Routed on 20 December by `tools/router.py` (front and back layer, 0.05 mm grid, via cost 60): all connections
made in the first round, 195 s, none repaired by hand. 1415 track pieces, 1.92 m on the front and 1.54 m on the
back; 298 vias, all 0.6/0.3 mm: 99 to the ground planes, 199 in tracks. Two steps follow the router
(`tools/README.md`): `prune.py` leads five track ends that stopped inside the outline of a custom-shaped pad
(inductors, the solder jumper, exposed pads) but beside or at the edge of its copper on to the pad's centre, and
`widen.py` widens the supply paths where there is room (22 pieces), sets a second via at 26 places where a
supply path changes layer between wide tracks, and prints the width of every supply path.

It is a machine's routing: it keeps the rules, it is not tidy, and nobody has looked at it track by track. What
it did with the nets that matter:

| Net | Routed | Note |
|---|---|---|
| BAT_RAW | 181 mm; 1.5 mm between the fuses and the connectors | bus down the fuse column (pin 1 of `F1`–`F6`), then to `J3`/`R2`/`J2` along the bottom edge |
| Charger and battery path (PANEL…, VIN, PH, SRP, VCC, VBAT, BAT+) | 1.5 mm between the power parts (1.0 mm for the last millimetre at `RS1` and at one pin of `Q1`) | thin branches (0.25–0.4 mm) only to sense pins, dividers and the INA3221 |
| VLOAD+ | 1.0 mm: 56 mm from `RS4` to `C35` at the Walter's ideal diode, 52–62 mm on to `C22`/`C23` at the LoRa converter | mostly on the front; 0.4 mm and less only into `U10`'s and `U6`'s pins |
| `WALTER_VIN` | 1.0 mm from `C36` to the VIN pin (6 mm, on the back, one via); 0.4 mm from `U10` to `C36` (7 mm) and to `J8`, `TP16` | the Walter's bursts are fed from `C36` |
| 3V3_LORA | 0.8 mm from `U6`'s output capacitors to the module's four supply pins and bulk capacitors | 0.25–0.5 mm only for the last 2 mm at `U6`'s pins; 0.4 mm to `J6`/`J7`. Rev C's 0.25 mm neck is gone |
| B1−, B2− | 1.2 mm, 0.8 mm at the FET pins | besides the front areas at the holders' − pads |
| CELLn_m | 1.2 mm | fuse to holder + pad, 2 mm |
| Walter to RAK4630 (`MGMT_…`, `LORA_PWR_KILL`) | 47–67 mm each, 0.2 mm, mostly on the back | from the Walter's left row to `R27`–`R34` beside the RAK4630; 470 Ω in each line |
| I2C_SDA, I2C_SCL | 191 and 188 mm, 0.2 mm | RAK4630 to the sensor, to `J6`/`J7` and down to the INA3221; 2k2 pull-ups |
| TS | 124 mm, 0.2 mm | `RT1` between the holders to the charger, mostly on the back |
| PVDD1, PVDD2 | 105 mm each, 0.2 mm, front | from `R13`/`R15` across the board under the holder's plastic to `U2`/`U3`; microamps |
| USB (LoRa port `J5`) | 7–26 mm a piece, 0.2 mm, up to two vias a line | not length-matched, not impedance-controlled; full speed (12 Mbit/s) |

Known weak points of this routing:

- **Single vias in a supply path** that `widen.py` could not double (no room beside them), board coordinates:
  VIN at (68.8, 123.9), (72.1, 122.0), (78.5, 121.9) and (86.1, 120.8); PH at (66.8, 112.7); SRP at (83.6, 113.3);
  VBAT at (112.4, 121.0) and (108.8, 124.2); 3V3_LORA at (53.5, 25.0) and (29.2, 27.6); `WALTER_VIN` at
  (97.3, 61.0). One 0.3 mm hole carries the charger's 2 A, but warm; add a via by hand or accept it.
- The LoRa converter's capacitors are joined to its pins by tracks as narrow as the pins (0.25 mm) plus their
  ground vias, not by copper areas. It is the same on revs B and C, and untested there too.
- The nine lines between the Walter and the RAK4630 are 5–7 cm long and cross the board on the back. They are
  slow (UART, bit-banged SWD, reset, kill) and each has 470 Ω (reset 2k2) at the radio's end.
- Tracks run under the holders on the front (PVDD1, PVDD2) and under the filter on the back. The back is clear:
  the board stands about 8 mm off the floor on the bosses, and back tracks and vias keep off the boss tabs. Under
  the holders the tracks are covered by solder mask only; check on a holder that nothing metal of its underside
  comes down on the board between the pins.

## What has been checked

| Check | Result |
|---|---|
| Netlist exported from the schematic equals the design data (pins compared) | 413 pins, 0 differ |
| ERC | 0 errors, 0 warnings |
| DRC with schematic parity: parity differences | 0 |
| DRC errors (clearances, courtyards, holes, edge, rule areas) | 0 |
| DRC open connections | 0 |
| DRC warnings | 18 silkscreen (overlaps, clipped by mask) |
| Netlist, ERC and DRC again with the project file as it is in the repository and the sheets as written to it (`power` and `lora` are the repository's own files with the title block and one heading changed) | same result |
| Back tracks or vias on a boss tab | none |
| Front tracks or vias under the filter or within 1.5 mm of it | none |
| Tracks or vias in the Walter's aerial keep-out | none |
| Width of each supply path between its power parts (printed by `tools/widen.py`) | as listed under "Routing" |
| Placement check (`tools/chkplace.py`): overlaps, off board or in a cut corner, parts on the back, parts on mounting holes, through-hole pins over a boss, anything in the SIM card's way or in the space for the Walter's USB-C plug | none |
| Parts / fitted by JLCPCB / BOM lines / nets | 137 / 120 / 63 / 88 |

Not fitted (DNP): `U11` (the Walter and its two sockets), `BT1`, `BT2` (holders), `R6`/`C8` (charger snubber,
as on P1), `J7`, `J8`. Not in the BOM: `U11`, test pads, `JP1` (solder jumper), the mounting holes and `FL1`.

## Sourcing (JLCPCB stock, looked up 12 December 2026)

Every fitted part has an LCSC number in the field `LCSC Part #`. Stock seen on 12 December for the thin parts
that are still on the board:

| Part | LCSC | Stock |
|---|---|---|
| SHT40-AD1B-R2 | C2909890 | 9,475 |
| BQ29700DSER | C183096 | 422 (2 per board: 20 boards' worth) |
| FS8205A | C2830320 | 128,657 |
| 3 A PTC 1812 | C702820 | 6,629 (7 per board) |
| Holder BH-18650-B5BA016 (DNP) | C19184086 | 1,124 |
| NTC 10 k B3450 0805 (`RT1`) | C316395 | 53,302 |
| HRO TYPE-C-31-D-16B (vertical USB-C, `J5`) | C22464500 | 500 (about $0.53 each at 10+) |
| SM04B-SRSS-TB | C160404 | 109,500 |
| JST XH B4B-XH-A | C594232 | 17,192 |
| 0 Ω 2512 | C25469 | 91,433 |
| 470 µF 10 V polymer (`C17`) | C46550459 | 54,748 |
| RAK4630 | C32315253 | 214 |
| TPS63001 (`U6`) | C28060 | 8,890 |
| Inductor LPS4018 2.2 µH (`L2`) | C4354938 | 571 |

New on this board with rev D, all three P1's parts from the Walter adapter v1.2; **stock not looked up again**:
LM66100DCKT C2832141 (`U10`; rev C had C2869734, the DCKR version, which P1 left in August when its stock fell to 9),
470 µF 16 V polymer C5246530 (`C36`), 10 nF 0603 C57112 (`C37`).

Not from JLCPCB: the Walter and its two 1 × 14 sockets, the enclosure, the filter, ten M3.5 × 6 screws (or M4
after tapping), four M3 × 6 screws, the U.FL to SMA lead and the leads to the bulkheads. The bare board is three
times the area of rev B's; its price was not looked up.

## Check before ordering

1. **Routed by a machine and not reviewed.** Look at least at: the charger's switching loop (`Q1`, `Q2`,
   `C1`–`C4`, `L1`) and its ground return, the TPS63001 stage, the USB pair of `J5`, the B1−/B2− paths from the
   holders through the FETs, and the weak points listed under "Routing".
2. **Enclosure dimensions are from the drawing, not from an enclosure.** Before ordering boards, check on a real
   HQ011EMS: the ten boss positions, that all bosses are equally high, the cavity at boss height (the board
   leaves 2 mm), and the height of the corner posts.
3. **Filter**: thread depth for the M3 screws; the temperature rating (−10 to +50 °C).
4. **`J1` wire side**: the terminal block is placed on the assumption that the wire enters at the footprint's
   +y side (KiCad's convention). Check with a part that the opening faces left.
5. **Which way round the Walter goes.** The footprint is P1's, which was built and works, turned half a turn:
   USB-C end towards the middle of the board, pin 1 (reset) lower right, pin 28 (VIN) lower left. Lay a Walter
   on a 1:1 print of the front before ordering. Plugged in the wrong way round, VIN and GND land on IO1 and IO4.
6. **Heights around the Walter** are from data sheets: 11 mm under it, 16 mm over all, an SMA plug's underside
   at about 21 mm, a USB-C plug between 11 and 18 mm. Check with the parts that the upper SMA plug and the USB
   plug both go in with the Walter fitted.
7. **USB and cells together**: the first time a board has both a cell and a PC on the Walter's USB-C, measure
   that BAT_RAW does not rise. `U10`'s CE is on `WALTER_VIN` in the schematic and on the copper; P1's first
   boards had it on GND and back-fed.
8. **SIM**: fit the card before the board goes into the enclosure, or count on lifting the Walter out.
9. **Holder footprint** (`BatteryHolder_MYOUNG_BH-18650-B5BA016_3x18650`, from the battery module) without its
   M2.5 screw holes: the holders are held by their solder joints and four pegs. They are DNP; soldered later they
   are on the same side as everything else.
10. **Reset filter**: 2k2 + 220 nF needs a reset pulse of 2–3 ms or longer from the Walter firmware (it gives
    100 ms).
11. **Rotation offsets**: `FT Rotation Offset` is set for `U1`, `J3`, the USBLC6, the LM66100 and `C36` (180,
    P1's value for the same part and footprint); check every polarised part in JLCPCB's placement preview.
12. **Vertical USB-C `J5`**: the land pattern is drawn from HRO's drawing; the row spacing of the round pins
    (1.65 mm) is measured off the drawing, not printed on it. Check against a part before ordering. JLCPCB lists the
    part under "SMD" but all its pins are through-hole: it is soldered like `J1`–`J3` (through-hole assembly).
13. **`p2-repeater/production/` is rev C's export** (20 December) and does not match this board. Export again
    with Fabrication Toolkit, with "Exclude DNP" ticked.

Schematic style: the sheets are generated by `tools/gensch2.py`. Within each functional block the parts are
joined by drawn wires — pull-ups, decoupling capacitors, test pads and series parts hang off the pin they serve,
neighbouring pins on the same net are joined by a short wire — and supplies are power symbols (`GND`, `VCC`,
`VBAT`, `3V3_LORA` …). Global labels remain only where a net leaves its block or sheet. The net names are exactly
those of `tools/p2_design.py`. The schematic shows the circuit, not the board: `FL1` and the mounting holes are
on the board only. The Walter is one symbol (P1's `DPT_Walter`), drawn as not fitted.

Known cosmetic point: designators of resistors, capacitors and test pads are on the fabrication layer,
not on the silkscreen.

## Files

```
p2-repeater/   p2-repeater.kicad_pro/.kicad_sch/.kicad_pcb, sheets power, lora, mcu (rev C's sheet
               modem.kicad_sch is not part of the schematic any more);
               p2-repeater.pads.json is the generator's list of pads and courtyards;
               p2-repeater.routes.json is the router's result (tracks and vias) that the generator puts
               into the board;
               production/ is rev C's export
lib/           TwinOak.kicad_sym, TwinOak.pretty (P1's parts, among them the Walter and its socket footprint,
               plus holder, vertical USB-C and the filter's mounting pattern; GM02S, nano-SIM and the ESP32
               variant are still in it and no longer used). The Walter's 3D models are P1's files, in
               ../model-p1/adapter-walter/walter-mcu/footprint/kicad/walter.pretty
docs/          schematic and layout PDFs, front and back views, placement with the nets as straight lines
tools/         the generator (see tools/README.md)
```

**The board file is rebuilt from `tools/boards.py` and `p2-repeater.routes.json` every time the generator runs.
Tracks drawn or moved in KiCad are not kept by it:** once the routing is touched up in KiCad, change the board in
KiCad from then on, not in the generator.
