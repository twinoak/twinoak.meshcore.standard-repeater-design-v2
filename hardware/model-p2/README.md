# Model P2 — baseboard with a LoRa card and an LTE card

Status 28 November 2026: **complete first design, not reviewed by a person, nothing ordered.**
Schematics and routed boards for all three PCBs are here. KiCad's DRC with schematic parity reports
0 errors and 0 unconnected items on each board. Read "Check before ordering" before spending money.

P1 (`../model-p1`) is the socketed design: platform board, connector boards, RAK adapter and a Walter
module. P2 is the same repeater on three boards, with the Walter replaced by its own parts.

## The three boards

| Board | Folder | Size | Layers | Parts | BOM lines |
|---|---|---|---|---|---|
| Baseboard | `baseboard/` | 120 × 100 mm | 4 | 85 | 42 |
| LoRa card (RAK4630) | `card-lora-rak4630/` | 54 × 70 mm | 4 | 34 | 19 |
| LTE card (ESP32-S3 + GM02SP) | `card-lte-gm02sp/` | 54 × 70 mm | 4 | 68 | 30 |

- **Baseboard**: panel input, power switch, BQ24650 charger, INA3221 telemetry, the always-on 3.3 V,
  the switched LoRa rail (TPS63001 with kill input), BME280, 470 µF bulk capacitor, the two card slots
  and the series resistors between them.
- **LoRa card**: RAK4630 with its USB-C, reset button, LEDs and the RV-3028 RTC with supercapacitor.
- **LTE card**: ESP32-S3-WROOM-1-N16R2 and Sequans GM02SP placed directly, nano-SIM, U.FL, USB-C,
  3.3 V buck-boost. It is the Walter's circuit (schematic v1.6) with the changes listed below.

The battery is not part of P2. It connects exactly as in P1: 2-pin JST PH `J7` (pin 1 −, pin 2 +) or the
solder-wire pads `W1` beside it, and the NTC on `J6`/`W2`. The P1 battery module fits unchanged.

### Mechanics

- The cards sit side by side above the baseboard, component side up: LoRa card over x 4…58 mm,
  LTE card over x 62…116 mm, both over y 2…72 mm (baseboard coordinates, origin top left).
- Each card has four M3 holes at 3.5 mm from its corners. The baseboard has holes at the same places,
  so one screw and standoff stack holds mounting plate, baseboard and card. Baseboard hole centres:
  (7.5, 5.5) (54.5, 5.5) (7.5, 68.5) (54.5, 68.5) for the LoRa card, (65.5, 5.5) (112.5, 5.5)
  (65.5, 68.5) (112.5, 68.5) for the LTE card, and (4, 96) (116, 96) for the baseboard alone.
  All mounting pads are on GND.
- Connector: SMD socket 2×8, 2.54 mm, 8.5 mm high on the baseboard (LCSC C22436156); ordinary
  through-hole pin header 2×8 on the **back** of the card (C68234). Board-to-board distance 11 mm,
  so M3 × 11 mm standoffs (or 12 mm with the header not fully seated).
- Height: baseboard 1.6 + 11 + card 1.6 + the vertical USB-C socket (about 10.5 mm) ≈ 25 mm above the
  underside of the baseboard. With 3–5 mm under the baseboard for its through-hole leads the stack is
  28–30 mm. Not measured on real parts.

### Slot pinout

Pin numbers are those of the socket; the card header has the same number on the same pin.
A card in the wrong slot gets no supply.

| Pin | LoRa slot `J10` | LTE slot `J11` |
|---|---|---|
| 1, 2 | GND | GND |
| 3, 4 | 3V3_LORA (switched) | not connected |
| 5 | LORA_nRESET | MGMT_nRESET |
| 6 | GND | GND |
| 7 | LORA_SWDCLK | MGMT_SWDCLK |
| 8 | LORA_SWDIO | MGMT_SWDIO |
| 9 | LORA_UART_RX | MGMT_UART_TX |
| 10 | LORA_UART_TX | MGMT_UART_RX |
| 11 | I2C_SDA | MGMT_SDA |
| 12 | I2C_SCL | MGMT_SCL |
| 13 | LORA_AUX (RAK P0.17) | MGMT_AUX |
| 14 | GND | LORA_PWR_KILL |
| 15, 16 | not connected | VLOAD+ (battery side, after the load shunt) |

Between the slots on the baseboard: 2k2 in the reset line, 470 Ω in SWDCLK, SWDIO, both UART lines,
SDA, SCL and AUX.

ESP32 pins are the Walter firmware's: IO1 nRESET, IO2 SWDCLK, IO4 SWDIO, IO5 LORA_PWR_KILL, IO6 AUX,
IO7 UART TX, IO8 UART RX. New: IO9/IO10 read the I²C bus through the 470 Ω resistors, with 10 k
pull-ups switched by IO11; IO39 LED; IO3 on a test pad. Modem: IO48 TX0, IO14 RX0, IO21 RTS0,
IO47 CTS0, IO45 reset, IO46 wake — as on the Walter.

## What P1 taught, and where it went

- Panel voltage did not read 0 V in the dark: Schottky `D6` and a 100 k bleed `R9` now sit between the
  panel shunt and the charger input.
- Battery connector: `J7` is a JST PH footprint with the pigtail's polarity, plus wire pads in parallel.
- Power switch footprint: frame-tab slots corrected (12.65 mm from the inner pin row, ±2.5 mm).
- RTC: RV-3028-C7 is back in stock at JLCPCB (C3019759) and fitted on the LoRa card.
- The ESP32's power-up glitch on the reset line: 2k2 in series on the baseboard and 220 nF on the LoRa
  card, so the firmware's pin assignment stays as it is.
- USB can never charge or back-feed the battery: on the LTE card an LM66100 ideal diode feeds VSYS
  from the slot and a Schottky feeds it from VBUS.
- No via in a pad anywhere; vias 0.6/0.3 mm; clearance 0.2 mm; copper 0.5 mm from the board edge.
- UART select jumpers dropped (RAK Serial1 on P0.15/P0.16 directly).
- Per-line 100 pF and a ferrite in the 3.3 V entry at the LoRa card's header.

## LTE card against the Walter

Copied: the modem's connections and strap resistors, the SIM circuit with card-detect transistor,
the 0 Ω + two unfitted shunt pads in the antenna feed, the ESP32 pin use.

Changed:
- TPS63001 buck-boost (C28060, inductor C4354938) instead of TPS6208833; XC6206P182MR for the 1.8 V
  pull-up rail.
- GNSS input not fitted (pad 94 open).
- Added: BOOT button, recovery header `J5` (VSYS, TXD0, RXD0, EN, IO0, GND), modem service header `J6`
  (UART1, UART2, 1V8), test pads for the modem's JTAG, PS_STATUS and FFF/FFH, LED. Both headers are
  left unfitted.
- ESP32 module footprint is `TwinOak:ESP32-S3-WROOM-1_EdgeAntenna_NoVias`: no thermal vias in the
  ground pad, courtyard is the module body, keep-out only under the antenna end. The module's antenna
  end is at the top edge of the card.

## Layers and rules

- All boards: front = signals and ground pour, inner 1 = ground plane, back = signals and ground pour.
- Inner 2: ground on the baseboard and the LoRa card. On the LTE card it is the power layer:
  VSYS everywhere except a +3V3 area (top left, plus a strip to the pull-ups below the modem).
- Track widths: 0.2/0.25 mm signals, 0.35 mm antenna feed, 0.5–0.8 mm rails, 1.0–1.5 mm in the
  charger and battery path. Ground pads of the power parts have a wide stub and, where there was room, two vias.
- Project rules are P1's, with one change: thermal reliefs may have a single spoke (header pins next
  to each other on the outer layers; the inner planes carry the rest).

## What has been checked

| Check | Baseboard | LoRa card | LTE card |
|---|---|---|---|
| Netlist exported from the schematic equals the design data (pins compared) | 247, 0 differ | 123, 0 differ | 291, 0 differ |
| ERC | 1 warning (BME280 SDO on GND) | clean | clean |
| DRC with schematic parity: errors / unconnected | 0 / 0 | 0 / 0 | 0 / 0 |
| DRC warnings | 8 (silkscreen) | 10 (silkscreen) | 13 silkscreen, 1 track stub 0.2 mm long |
| Tracks / vias | 1058 / 217 | 272 / 70 | 1699 / 239 |

Card on baseboard: every header pin lands on its socket contact with the same net, every card hole on
a baseboard hole (`tools/check_mate.py`, deviation 0.000 mm).

Every fitted part has an LCSC number in the field `LCSC Part #`. Stock was looked up at JLCPCB on
27–28 November 2026. Thin stock then: Si4840 equivalent C558269 (123), toggle switch C55159901 (174),
RAK4630 C32315253 (250), BME280 C92489 (549), inductor C4354938 (651), 5k23 C17739 (840).
GM02SP comes through JLCPCB's Global Sourcing and needs Standard PCBA with X-ray.

## Check before ordering

1. **The routing is machine-made by a simple router written for this job** (`tools/router.py`), not by
   a person and not by a mature autorouter. It satisfies the rules; it does not optimise. Tracks wander,
   via count is high, nothing is length-matched. Look at least at: the charger's switching loop
   (Q1, Q2, C1–C4, L1) and its ground return, the two TPS63001 stages, the USB pairs.
2. **LTE antenna feed**: 0.35 mm on the front over the inner-1 ground, about 10 mm in two sections
   (modem pad to the 0 Ω, 0 Ω to the U.FL). 50 Ω only if the
   stack-up is JLCPCB's 7628 4-layer (0.21 mm prepreg). Check with their impedance calculator.
3. **GM02SP land pattern** is JLCPCB's own (EasyEDA part C9900161376), entered by hand in
   `tools/mklib.py`. Compare with Sequans' current drawing.
4. **ESP32 antenna**: the copper-free area is the module's antenna end only, with a grounded mounting pad
   2.7 mm from the module's corner. Expect reduced Wi-Fi/BLE range. If the firmware never uses the radio this does not
   matter; if it does, test, or move to the U.FL variant of the module.
5. **SIM card-detect polarity** of the SHOU HAN holder (C7529384) is taken from the Walter's circuit, not
   measured. `R20` (unfitted 0 Ω) forces "card present".
6. **Reset filter**: 2k2 + 220 nF needs a reset pulse of 2–3 ms or longer from the Walter firmware.
7. **1.8 V modem outputs into 3.3 V ESP32 inputs**: as on the Walter, thin margin on paper.
8. **Two LCSC numbers were not looked up again**: C8598 (B5819W) and C21120 (220 nF 0603).
9. **Header on the back of the cards**: a through-hole part on the second side. Either JLCPCB fits it
   (may count as double-sided assembly) or it is hand-soldered — 16 pins, 2.54 mm.
10. **Rotation offsets**: `FT Rotation Offset` is set for `J7` only. Check every polarised part in
    JLCPCB's placement preview.
11. **Stack height** against the 30 mm limit, with real standoffs.
12. No production files are exported. After review, export from KiCad with Fabrication Toolkit as for P1.

Known cosmetic points: the schematics are generated — one label per pin, no drawn wires, not the
datasheet-like style of P1. Designators of resistors, capacitors and test pads are on the fabrication
layer, not on the silkscreen. The upper third of the baseboard is empty; the board could be shorter.

## Files

```
lib/                  TwinOak.kicad_sym, TwinOak.pretty (P1's parts plus GM02SP, nano-SIM, ESP32 variant, switch)
baseboard/            p2-baseboard.kicad_pro/.kicad_sch/.kicad_pcb, sheets power, rails-slots
card-lora-rak4630/    p2-card-lora-rak4630.*, sheets lora, usb-rtc
card-lte-gm02sp/      p2-card-lte-gm02sp.*, sheets mcu, modem
docs/                 schematic and layout PDFs, a front view of each board
tools/                the generator (see tools/README.md)
```

`*.routes.json` beside each board is the router's output; `tools/finish.py` puts it into the board.
