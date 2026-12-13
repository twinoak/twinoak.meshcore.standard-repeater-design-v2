# Model P2 — single board (rev B)

Status 12 December 2026: **complete design, not reviewed by a person, nothing ordered.**
Schematic and routed 4-layer board are in `p2-repeater/`. KiCad's DRC with schematic parity reports
0 errors and 0 unconnected items (warnings: silkscreen only, plus two deliberate ones, see below).
Read "Check before ordering" before spending money.

P1 (`../model-p1`) is the socketed design: platform board, connector boards, RAK adapter and a Walter
module. P2 rev A (28 November, in git history) was the same repeater as a baseboard with a LoRa card and an
LTE card. **Rev B puts everything on one 120 × 100 mm board** and adds an onboard battery option.

## What is on the board

| Block | Parts | Where (front, origin top left) |
|---|---|---|
| Panel input | `J1` screw terminal, `D1` SMBJ26A, `D2` SS54, `RS1` 0R10, `D3` SS54 + `R3` 100 k bleed | bottom left |
| Master switch | `J2` JST XH 4-pin for an external switch, `R1`/`R2` 0 Ω 2512 links | bottom left |
| MPPT charger | `U1` BQ24650, `Q1`/`Q2` Si4840, `L1` 10 µH IHLP-4040, `RS2` 0R02 — P1's circuit | lower left |
| Battery | `J3` JST PH (external pack), two onboard 3 × 18650 packs (below), `F7` 3 A PTC, charger NTC `RT1` | bottom, back; `RT1` front, middle |
| Telemetry | `U4` INA3221 (0x42), `RS3` 0R02 battery, `RS4` 0R05 load, `U5` MCP1700 always-on 3.3 V | lower middle |
| LoRa rail | `U6` TPS63001 with kill FET `Q7`, `JP1` PWM-mode jumper | left middle |
| LoRa | `U7` RAK4630, reset `SW1`, LEDs `D7`/`D8`, USB-C `J5` (vertical, near the top edge) | upper left |
| Sensor, I²C | `U9` SHT40 (0x44), `J6` Qwiic/STEMMA QT, `J7` 2.54 mm footprint (not fitted) | bottom, between `J3` and the test pads |
| ESP32 supply | `U10` LM66100 from VLOAD+, `D9` Schottky from USB, `U11` TPS63001 3.3 V, `U12` XC6206 1.8 V | middle |
| ESP32-S3 | `U13` WROOM-1-N16R2, antenna at the top edge; reset `SW2`, boot `SW3`, USB-C `J9` (vertical, near the top edge), recovery `J8` (not fitted) | top middle |
| Modem | `U15` Sequans **GM02S**, U.FL `J10` at the right edge, nano-SIM `J11`, service test pads `TP18`–`TP24` on the back | right |

The circuits are those of P1 and rev A; the changes are listed below. Pin use of the ESP32 and the RAK4630
is unchanged from rev A, so the Walter firmware's and the repeater firmware's pin assignments still hold
(apart from the RTC and the sensor, below).

## Changes from rev A

- **One board.** The card slots, card headers, standoffs between the boards, and the per-line 100 pF and
  ferrite at the LoRa card header are gone. The 2k2 / 470 Ω series resistors between the ESP32 and the
  RAK4630 stay (`R27`–`R34`), as does the 220 nF on LORA_nRESET (`C32`).
- **SHT40 instead of BME280** (decided 12 December): `U9` SHT40-AD1B-R2, LCSC C2909890, I²C 0x44, on
  3V3_LORA. Placed at the bottom edge, away from the charger, the regulators and the bulk capacitor.
  Firmware: `ENV_INCLUDE_SHT4X` instead of the BME280 flag.
- **No RTC** (decided 12 December): RV-3028-C7, its supercapacitor and charge parts removed. Time comes from
  the network through the ESP32 and the UART link, and from MeshCore's own time sync. After a power loss or a
  LoRa rail cycle the RAK4630 has no time until the ESP32 sends it. Firmware and `software/spec/` change needed
  (see "Firmware consequences").
- **GM02S instead of GM02SP**: same land pattern and pinout; the GNSS pad (94) was already unused.
- **Modem service port as test pads**: the 1 × 8 service header of rev A could not be routed from the modem's
  pin field to a board edge. UART1 and UART2 and the 1.8 V reference are now test pads on the **back**, behind
  the modem: `TP18` TX1, `TP19` RX1, `TP20` RTS1, `TP21` CTS1, `TP22` TX2, `TP23` RX2, `TP24` 1V8 (GND on `TP9`).
  They lie under holder `BT2`'s floor, so they can only be reached with that holder not fitted (or removed).
  The footprint is a 1.5 mm pad without a courtyard, so that it may lie under the holder.
- **Onboard battery option**: two 3 × 18650 holders on the back, each with the battery module's protection
  (below). Holders **not fitted** (DNP).
- **External master switch**: the CAX toggle switch does not fit beside the two holders (it needs 18.6 mm of
  board edge; the holders leave about 12 mm strips). See "Master switch".
- **I²C expansion**: `J6` Qwiic / STEMMA QT (JST SH 4-pin, SM04B-SRSS-TB, LCSC C160404, fitted) and `J7`,
  a 1 × 4 2.54 mm SMD header footprint beside it (not fitted).
- **USB-C receptacles vertical and fully through-hole**: Korean Hroparts **TYPE-C-31-D-16B** (LCSC C22464500,
  10.0 mm above the board, USB 2.0 with CC and both D+/D- pairs). The cable plugs in from above, which is easier in
  the field. All 12 contacts and the 4 shell legs go through the board with 1.5–2.2 mm legs, so it suits a 1.6 mm
  board. The vertical part used on P1 (XUNPU TYPEC-303-ACP16, and its look-alikes HRO TYPE-C-31-D-06 and XYECONN
  TYPE-C-F08-2TDW) has 0.95 mm shell legs and a land pattern drawn for **0.8 mm** boards — that is why it did not sit
  right on P1. Other heights in the same series: D-16 8.8 mm, D-16A 9.3 mm (C22464499), D-16C 10.5 mm, up to 18.5 mm.
  The footprint `TwinOak:USB_C_Receptacle_HRO_TYPE-C-31-D-16_Vertical_THT` is drawn from HRO's drawing (2023-10-27).
- **Left out (12 December)**: the battery wire pads `W1`; the Walter's DNP capacitor on the modem's RESETN; the
  Walter's pi-match footprint in the LTE feed (0 Ω + two DNP shunts) — the modem's antenna pad now runs straight to
  the U.FL; the DNP 0 Ω that forced "SIM present" (not on the Walter). The SIM parts are now `C52`, `R50`–`R52`.
- **Bulk capacitor on VLOAD+** `C17`: 470 µF 10 V polymer, 6.3 × 7.7 mm (LCSC C46550459), was 8 × 10.5 mm.

## Batteries

Three ways to run it, all on the same node `BAT_RAW` (pack +) and GND (pack −):

1. **External pack on `J3`** (JST PH 2.0, pin 1 −, pin 2 +, the P1 battery module's pigtail). The solder-wire
   pads of rev A (`W1`) are gone. Same as P1; the P1 battery module fits unchanged, and so does a larger flat pack.
2. **Onboard cells**: solder one or both holders `BT1`/`BT2` (MYOUNG BH-18650-B5BA016, LCSC C19184086) on the
   back and fit 18650 cells. 1S3P each, 1S6P with both.
3. Both: the onboard packs and an external pack are in parallel. Only do this with packs at the same state of
   charge when they are connected (as with any parallel Li-ion packs).

Each onboard pack has the protection of the battery module (P1 battery module rev 1.2), all parts fitted by
JLCPCB whether or not the holder is soldered:

| | Pack 1 | Pack 2 |
|---|---|---|
| 3 A PTC per cell, cell + to BAT_RAW (1812, LCSC C702820) | `F1`–`F3` | `F4`–`F6` |
| BQ29700 protector (LCSC C183096) | `U2` | `U3` |
| 330 Ω VDD feed, 100 nF VDD to B− | `R13`, `C13` | `R15`, `C15` |
| 2k2 V− to GND, 100 nF pack +/− | `R14`, `C14` | `R16`, `C16` |
| FS8205A ×2 in the B− path (LCSC C2830320) | `Q3`, `Q4` | `Q5`, `Q6` |

The holders' − contacts are at the top of the board, + at the bottom (silkscreen on the back:
"3 x 18650: − top, + bottom"). The protection parts sit on the front near the − contacts. On the back, a
copper area on B1− and B2− joins the three − contacts of each holder.

**NTC**: the charger's TS input has one NTC, `RT1`, fitted on the board: 10 k ±1 %, B 3450 K, 0805 (Sunlord
SDNT2012X103F3450FTF, LCSC C316395, extended part, 53,302 in stock on 12 December). It sits on the front at (60, 49),
in the gap between the two holders, so it reads the board between the two packs. There is no NTC connector any more
(`J4` is gone; the number is left unused so the other connectors keep theirs). With an external pack only, the charger
therefore sees the board's temperature, not the pack's. The TS divider (`R10` 5k23, `R11` 30k1) is P1's, calculated
for B 3435; B 3450 shifts the thresholds by well under 1 °C.

**Unpopulated holders**: with no holder fitted, each BQ29700 is still powered from BAT_RAW through its 330 Ω
and returns through the FETs' body diode to GND, so each empty pack circuit draws the protector's supply current
(a few µA, datasheet value, not measured). That is harmless; for an external-pack-only batch the pack parts
(`U2`/`U3`, `Q3`–`Q6`, `R13`–`R16`, `C13`–`C16`, `F1`–`F6`) can be ordered as not fitted to save cost and those µA.

## Master switch

`J2` (JST XH 4-pin, vertical): pin 1 PANEL_RAW, 2 PANEL+, 3 BAT_RAW, 4 BAT+. A DPDT switch wired to it breaks
the panel path (1–2) and the battery path (3–4) at once, as the toggle switch on P1 did.

- **No switch**: fit the links `R1` (panel) and `R2` (battery), 0 Ω 2512. They are in the BOM and fitted by
  JLCPCB, so a board works out of the box.
- **With a switch**: remove `R1` and `R2` (or order with them not fitted) and wire the switch to `J2`.
  The switch must carry the charge current (2 A) and the panel voltage (up to 26 V).

Note that the onboard packs connect to BAT_RAW, i.e. *before* the switch's battery path. The switch breaks the
battery to the electronics, not the cells to the PTCs and protection; that is the same as P1, where the
switch sits between the battery connector and the electronics.

## Mechanics

- Board 120 × 100 mm, 4 layers, 1.6 mm. **Six M3 holes in a 2 × 3 pattern**: x 5 / 60 / 115, y 5 / 95, i.e.
  55 mm and 90 mm pitch, 110 × 90 mm overall, 5 mm from every edge; all on GND (DIN 965 pad, 5.6 mm copper).
  The holders sit centred on the board's height (y 50, so the cells are symmetric top to bottom) and at x 31 and
  x 89 (1 mm in from a symmetric 30/90) so that the corner standoffs clear their − contacts by about 1 mm; check this with your standoffs (a hex M3 standoff is up to 6.4 mm across corners).
  The holders' pegs use four NPTH holes each; the holders' own M2.5 screw
  holes were left out of the footprint (the ESP32 sits over one of them), so the holders are held by their
  solder joints and pegs only.
- Connectors at the bottom edge, left to right: `J1` panel, `J2` switch, `J3` battery, `J6` I²C,
  `J7`, test pads `TP9`–`TP13` (GND, PANEL_SNS, VCC, VLOAD+, BAT_RAW). Vertical USB-C `J5` (LoRa) and `J9` (ESP32) near the top edge,
  in the gaps between the holders' − contacts. U.FL `J10` at the right edge.
- **Depth**: front side up to about 10 mm (screw terminal `J1`, XH `J2`, the vertical USB-C), 7.7 mm `C17`, 6 mm the PH connectors.
  Back side: nothing taller than an 0805 without the holders; with holders and cells about 21 mm.
  - External pack only: about 12 mm plus standoffs under the board.
  - Onboard cells: about 21 + 1.6 + 10 ≈ **33 mm**, i.e. 3 mm over the 30 mm wish. The tallest front parts are
    the vertical terminal block and XH; right-angle versions would bring it to about 29–30 mm. Not measured.
- The board is mounted with the holders facing the mounting plate, on standoffs of at least 22 mm.

## Firmware consequences

- **Repeater firmware**: remove the RV-3028 path (`src/roles/repeater/clock/BoardClock.cpp`,
  `src/common/board/target.*`); sensor flag `ENV_INCLUDE_SHT4X` instead of BME280.
- **Time over the UART link** from the ESP32 to the RAK4630: a change to `software/spec/` (edited only in this
  repository, then copied to both firmware repositories with `software/spec/tools/specsync.py`).
- **Walter firmware**: none for the modem (GM02S and GM02SP share the AT interface); pins as on rev A.
- The ESP32 reaches the I²C bus (sensor, INA3221, Qwiic devices) through `R32`/`R33` as on rev A.

## Layers and rules

- Front: signals and ground pour. Inner 1: ground plane. Inner 2: VSYS under the ESP32 supply and the modem,
  ground elsewhere. Back: signals, ground pour, and the B1−/B2− areas joining each holder's − contacts.
- Track widths: 0.2/0.25 mm signals, 0.35 mm LTE antenna feed, 0.5–1.0 mm rails, 1.0–1.5 mm in the charger
  and battery path, 0.8–1.2 mm per cell. No via in a pad; vias 0.6/0.3 mm; clearance 0.2 mm; copper 0.5 mm
  from the board edge.

## What has been checked

| Check | Result |
|---|---|
| Netlist exported from the schematic equals the design data (pins compared) | 631 pins, 0 differ |
| ERC | 0 errors, 0 warnings |
| DRC with schematic parity: errors / unconnected | 0 / 0 |
| DRC warnings | 36 silkscreen (overlaps, clipped by mask or edge), 2 "NPTH inside courtyard" (SIM pegs under `BT2`, deliberate) |
| Placement check (`tools/chkplace.py`): overlaps, off board, through-hole under a holder, parts on holes | none |
| Parts / fitted by JLCPCB / BOM lines / nets | 192 / 161 / 71 / 128 |
| Tracks / vias | 3539 / 558 |

Not fitted (DNP): `BT1`, `BT2` (holders), `R6`/`C8` (charger snubber, as on P1), `J7`, `J8`. Not in the BOM: test
pads and `JP1` (solder jumper).

## Sourcing (JLCPCB stock, looked up 12 December 2026)

Every fitted part has an LCSC number in the field `LCSC Part #`. Stock seen today for the new or thin parts:

| Part | LCSC | Stock |
|---|---|---|
| SHT40-AD1B-R2 | C2909890 | 9,475 |
| BQ29700DSER | C183096 | 422 (2 per board: 20 boards' worth) |
| FS8205A | C2830320 | 128,657 |
| 3 A PTC 1812 | C702820 | 6,629 (7 per board) |
| Holder BH-18650-B5BA016 (DNP) | C19184086 | 1,124 |
| NTC 10 k B3450 0805 (`RT1`) | C316395 | 53,302 |
| HRO TYPE-C-31-D-16B (vertical USB-C, 2 per board) | C22464500 | 500 (about $0.53 each at 10+) |
| SM04B-SRSS-TB | C160404 | 109,500 |
| JST XH B4B-XH-A | C594232 | 17,192 |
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

## Check before ordering

1. **Routing is machine-made** by the router in `tools/` (see `tools/README.md`), not by a person. It keeps the
   rules; it does not optimise. Look at least at: the charger's switching loop (`Q1`, `Q2`, `C1`–`C4`, `L1`) and
   its ground return, both TPS63001 stages, the USB pairs, the B1−/B2− paths from the holders through the FETs.
2. **LTE antenna feed**: 0.35 mm on the front over inner-1 ground; 50 Ω only with JLCPCB's 7628 4-layer stack-up
   (0.21 mm prepreg). Check with their impedance calculator.
3. **GM02S land pattern** is JLCPCB's own (EasyEDA C9900161376), entered by hand in `tools/mklib.py`. Compare with
   Sequans' current drawing.
4. **ESP32 antenna** is at the top edge, just above holder BT2's − contact (metal) on the back (now about 0.5 mm
   further away since the holders moved down). Expect reduced
   Wi-Fi/BLE range when a holder is fitted. Irrelevant if the firmware never uses the radio. No holder position
   avoids it: the gaps between the − contacts are 11–14 mm, the antenna keep-out is 18 mm wide. The module's
   keep-out still forbids tracks, vias and copper pours; it allows pads and footprints so that this holder pad is
   not a DRC error.
5. **Holder footprint** (`BatteryHolder_MYOUNG_BH-18650-B5BA016_3x18650`, from the battery module) without its
   M2.5 screw holes: check that pegs and solder joints are enough for your mounting.
6. **Holders on the back are a second-side through-hole/SMD part**: they are DNP, so JLCPCB places nothing on
   the back. If JLCPCB should solder them later, that is double-sided assembly.
7. **SIM card-detect polarity** of the SHOU HAN holder `J11` (C7529384) is from the Walter's circuit, not measured.
8. **Reset filter**: 2k2 + 220 nF needs a reset pulse of 2–3 ms or longer from the Walter firmware.
9. **1.8 V modem outputs into 3.3 V ESP32 inputs**: as on the Walter, thin margin on paper.
10. **SIM holder pegs under the battery holder**: `J11`'s two 0.8 mm peg holes lie under `BT2`. KiCad's
    "NPTH inside courtyard" check is set to a warning in this project for that reason. Check that the pegs do
    not stand out of the back of a 1.6 mm board.
11. **Rotation offsets**: `FT Rotation Offset` is set for `U1`, `J3` and the USBLC6/LM66100 parts; check
    every polarised part in JLCPCB's placement preview.
12. **Depth** with onboard cells (about 33 mm) against the enclosure.
13. **Vertical USB-C `J5`/`J9`**: the land pattern is drawn from HRO's drawing; the row spacing of the round pins
    (1.65 mm) is measured off the drawing, not printed on it. Check against a part before ordering. JLCPCB lists the
    part under "SMD" but all its pins are through-hole: it is soldered like `J1`–`J3` (through-hole assembly).
14. No production files are exported. After review, export with Fabrication Toolkit as for P1.

Known cosmetic points: the schematics are generated — one label per pin, no drawn wires, not the
datasheet-like style of P1. Designators of resistors, capacitors and test pads are on the fabrication layer,
not on the silkscreen.

## Files

```
p2-repeater/   p2-repeater.kicad_pro/.kicad_sch/.kicad_pcb, sheets power, lora, mcu, modem;
               p2-repeater.routes.json is the router's output, p2-repeater.pads.json its input
lib/           TwinOak.kicad_sym, TwinOak.pretty (P1's parts plus GM02S, nano-SIM, ESP32 variant, holder)
docs/          schematic and layout PDFs, front and back views
tools/         the generator (see tools/README.md)
```
