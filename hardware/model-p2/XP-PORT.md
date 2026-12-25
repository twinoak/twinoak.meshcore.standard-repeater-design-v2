# XP: the expansion port of P2 rev E

Status 25 December 2026: **drawn and placed, not routed to the end, nothing built.** The pinout and the
mechanics below are in the three KiCad projects `p2-mainboard/`, `p2-module-lora/` and `p2-module-lte/` and have
been checked against each other by script (see "What has been checked"). No port has been plugged together in
hardware yet, and one part, the module's header, is not chosen (see "Open before ordering").

Rev E is rev C's circuit cut in three. The mainboard keeps the panel input, charger, cells, telemetry and the
cavity filter and gets two identical ports. Everything of the LoRa radio is on one module, everything of the
ESP32 and the LTE modem on another, each with its own 3.3 V converter. **Any module goes into either port.**
(The letter D is taken: rev D is the test with a Walter on a socket, on the branch `Test-of-using-Walter-in-P2`.)

![Mainboard with both modules](docs/p2-rev-e-assembly.png)

## Pins

2 × 12, 2.54 mm. Names are what a module sees. Pin 1 is at the lower left when the module is held with the
header at the top, odd pins in the lower row.

| Pin | Name | What it is | LoRa module | LTE module |
|---|---|---|---|---|
| 1, 2 | `VLOAD` | Battery rail behind the master switch and the load shunt. The only supply of a module | input of `U6` (3.3 V buck-boost) | `U10` → `VSYS` → `U11` |
| 3, 4, 8, 12, 24 | `GND` | | | |
| 5 | `SDA` | I2C bus of the mainboard: INA3221 (0x42) and SHT40, pulled up there with 4k7 to `3V3_AON` | RAK P0.13 through `Q8` | ESP32 IO9 through `Q10` |
| 6 | `SCL` | as pin 5 | RAK P0.14 through `Q9` | ESP32 IO10 through `Q11` |
| 7 | `STATUS_K` | Cathodes of the module's amber rail LEDs. The STATUS button on the mainboard pulls it to ground | `D15` (3V3_LORA) | `D14` (VSYS), `D16` (3V3_MGMT) |
| 9 | `TX` | UART out of this module, into the other port's `RX` | RAK P0.16, `R31` | ESP32 IO7, `R64` |
| 10 | `RX` | UART into this module, from the other port's `TX` | RAK P0.15, `R30` | ESP32 IO8, `R65` |
| 11 | `AUX` | One line straight between the ports, either direction | RAK P0.17, `R34` | ESP32 IO6, `R66` |
| 13 | `CTL_nRST` | This module resets its neighbour (low) | not used | ESP32 IO1, `R67` |
| 14 | `TGT_nRST` | This module is reset by its neighbour | `R27` 2k2 → nRF reset | not used |
| 15 | `CTL_KILL` | This module switches its neighbour's supply off (high) | not used | ESP32 IO5, `R68` |
| 16 | `TGT_KILL` | High switches this module's converter off | `R17` 10k → `Q7` → `U6` EN | not used |
| 17 | `CTL_SWDIO` | This module programs its neighbour (SWD) | not used | ESP32 IO4, `R69` |
| 18 | `TGT_SWDIO` | This module's own SWD port | `R29` → nRF SWDIO | not used |
| 19 | `CTL_SWCLK` | as 17 | not used | ESP32 IO2, `R70` |
| 20 | `TGT_SWCLK` | as 18 | `R28` → nRF SWDCLK | not used |
| 21, 22, 23 | `SP1`–`SP3` | Spare, straight between the ports, connected to nothing else | not used | not used |

**What the mainboard does between port A (`J21`) and port B (`J22`):**

| Mainboard net | Port A pin | Port B pin |
|---|---|---|
| `A_TX` / `B_TX` | 9 / 10 | 10 / 9 |
| `AB_nRST`, `AB_KILL`, `AB_SWDIO`, `AB_SWCLK` (A controls B) | 13, 15, 17, 19 | 14, 16, 18, 20 |
| `BA_nRST`, `BA_KILL`, `BA_SWDIO`, `BA_SWCLK` (B controls A) | 14, 16, 18, 20 | 13, 15, 17, 19 |
| `XP_AUX`, `XP_SP1`–`XP_SP3` | 11, 21, 22, 23 | the same |
| `I2C_SDA`, `I2C_SCL`, `STATUS_K`, `VLOAD`, `GND` | as in the table above | the same |

So a "controller" (today the LTE module) drives its `CTL` pins and leaves `TGT` open, a "target" (the LoRa
module) does the opposite, and the two find each other whichever port each is in. Two controllers, or two
targets, do each other no harm: they just do not talk.

## Rules for a module

1. **Power only from `VLOAD`**, through the module's own converter. Nothing on a module feeds `VLOAD`: a USB
   socket may supply the module itself, never the port. On the LTE module that is `U10` with its CE on the USB
   input (`R52`); **CE must not be moved back to `VSYS`** (the flaw found on P1 on 22 December).
2. **A series resistor on the module in every signal pin of the port** (470R here; 2k2 on reset, 10k on kill).
   A dead module, a module in the wrong company or two outputs against each other then cost a few milliamps.
3. **I2C through a switch**: an n-channel FET (BSS138) per line, gate on the module's own 3.3 V, source on the
   module's side with a 10k pull-up to that rail, drain on the port. A module whose supply is off, or that is
   switched off by its neighbour, does not load the bus, and the two rails (the bus is at `3V3_AON`, which
   follows a low battery down) stay apart. No bus pull-ups on a module's port side: they are on the mainboard.
4. **Inputs must be at rest when nothing drives them**: the neighbour may be absent, off, or have its outputs
   tristated. `TGT_KILL` has its pull-down (`R18`), reset its pull-up. A UART input needs a pull-up in firmware.
5. **Tristate before kill** stays the controller's rule (firmware): let go of `TX`, `AUX`, reset and SWD before
   raising `CTL_KILL`.
6. `STATUS_K` takes LED cathodes and nothing else. Released it floats, and a rail LED draws nothing.
7. 3.3 V logic. `SP1`–`SP3` are not to be used without writing down here what for.
8. **No hot plugging.** The mainboard has 470 µF on `VLOAD`; switch the master switch off first.

## Mechanics

![Module](docs/xp-module.svg)

A module is 43 mm wide and at least 88 mm long (the LoRa module), at most 112 mm (the LTE module), 1.6 mm thick,
components on the front only. Measured from its top-left corner, x to the right, y down:

| | x, y (mm) | |
|---|---|---|
| Header, middle | 21.5, 12.0 | pin 1 at 7.53, 13.27; pin 24 at 35.47, 10.73 |
| Guide holes | 7.0, 4.5 and 36.0, 4.5 | 3.1 mm, not plated; nothing on the back within 3.7 mm (the standoff) |
| Captive screws | 7.0, 80.0 and 36.0, 80.0 | PEM PFK-M3-40: hole 6.73 +0.08 mm, not plated (drawn 6.77); no copper on any layer within 4.4 mm |

The numbers are in `tools/p2m_plan.py` (`MOD_W`, `PORT`, `GUIDE`, `SCREW`) and in the footprints that
`tools/mkport.py` writes; change them there.

![Ports on the mainboard](docs/xp-mainboard.svg)

On the mainboard a module's top-left corner is at (1.5, 126.0) for port A and (102.5, 126.0) for port B, which
puts the sockets' middles at (23, 138) and (124, 138). A module is 1.5 mm inside the board's side edge, 2.0 mm
from the cavity filter's body and 3.0 mm from the cell holders. The longest module ends at y = 238, where the
board's corner cuts begin.

**The stack**, heights above the mainboard's front:

| | mm |
|---|---|
| Socket on the mainboard, top | 8.5 |
| Module, underside (on four M3 × 10 standoffs) | 10.0 |
| Module, front | 11.6 |
| Header pins, tips (6.9 below the module, 5.4 into the socket) | 3.1 |
| Guide pins, tips | 23.4 |
| Captive screw, head (screwed in) | 20.7 |

**Putting a module on.** The two guide pins are M3 threads standing 13.4 mm out of the standoffs beside the
socket. The module is threaded onto them first; they hold it square and in place while the header's pins are
still 8 mm above the socket, so the pins cannot be bent by a module that comes down crooked or one row off
(the V1 problem). Pushed home, it rests on four standoffs, and the two captive screws at its other end are
turned in by hand. A module turned half round does not go on: its captive screws come down on the guide pins.

**Hardware per port**

| Where | Part | Note |
|---|---|---|
| Mainboard | socket 2 × 12, 2.54 mm, 8.5 mm high, gold | `J21`, `J22`. LCSC C7499347 (Megastar) is in the BOM field; stock and price not looked up |
| Mainboard | 4 hexagonal standoffs M3 × 10, internal thread | `H14`–`H21`, on ground pads |
| Mainboard | 2 screws M3 × 25 from the back (guide pins) | through the standoff, which is tightened down on the board like a nut |
| Mainboard | 2 screws M3 × 4 from the back (screw standoffs) | not longer: the captive screw takes up to 6.8 mm of the standoff's 10 |
| Module | header 2 × 12, 2.54 mm, gold, posts 8 to 9 mm below the plastic | `J20`. **No part chosen** (see below) |
| Module | 2 × PEM PFK-M3-40 | `H3`, `H4`. Pressed in after soldering: the retaining ring is nylon, limit 93 °C. Stainless, turned by hand or with a screwdriver |

PEM's figures for the PFK-M3-40 (catalogue, "Captive Screws, Broaching for PC Boards – Metric Type PFK"): board
at least 1.53 mm, hole 6.73 +0.08, knurl 7.19, head 7.92, thread 6.4 mm below the board when screwed in (allow
± 0.4) and flush when released, 9.14 mm above the board screwed in, 13.72 released.

**The same boards with standard parts only.** If no long-pin header is to be had: an ordinary 2 × 12 header
(6.1 mm pins) put in from the *back* of the module, its plastic under the board, with M3 × **12** standoffs.
Then the plastic ends 0.96 mm above the socket, the pins go 5.1 mm into it, the lower screws of the screw
standoffs may be M3 × 6, and the guide pins still lead by 6 mm. The pad pattern is the same; only the header is
soldered from the other side (by hand, or as a second assembly side).

All three boards are four layers, 1.6 mm, with the stackup and colours of rev C. Inner layer 1 is ground
everywhere; inner layer 2 is ground on the LoRa module, `VSYS` on the LTE module and, on the mainboard, `VLOAD`
from the load shunt down to both sockets (their pins 1 and 2 stand in that plane).

## Under and beside the modules

- The enclosure screws `H1` and `H3` are under the modules, and `H5` or `H7` is half under a 112 mm module:
  **the modules come off before the mainboard does.**
- The ESP32's antenna is at the far end of the LTE module, 10 mm above the mainboard's ground planes, inside an
  aluminium box. `software/spec` uses the LTE modem as the uplink and does not mention Wi-Fi or BLE on this
  MCU; if that changes, the antenna needs another look.
- The SIM holder's slot is at the far end of the LTE module, 12 mm from the enclosure wall. A nano-SIM is
  12.3 mm long: it goes in at an angle, or with the module out.

## What has been checked

`tools/p2m.py check` (KiCad 10.0.6):

- **Sheets**: the netlists of the three projects are rev C's netlist with exactly the changes written out in
  `tools/p2m_check.py`, pin by pin (mainboard 93 parts / 307 pins, LoRa 46 / 189, LTE 74 / 384); ERC clean.
- **Plugged together**: from each of the 84 connected pins of the ESP32 and the RAK4630, what it reaches
  through signal nets, series resistors, the bus switches and the ports is what it reaches on rev C, with the
  modules in either arrangement. (IO11 is left out: it fed rev C's bus pull-ups and is not connected now.)
- **Mechanics** (`tools/p2m_mech.py`): in both ports, for both modules, every header pin is over the socket
  pad with the same number, the guide holes are over the guide standoffs, the captive screws over the screw
  standoffs, and the module's outline is on the board and off the filter and the holders.
- **Boards**: DRC with schematic parity: no error, no parity difference on any of the three.

Not checked: anything in hardware, the header's insertion depth with a real part, the PFK's hold in 1.6 mm FR4,
the hand force of 24 gold pins, stock and prices at JLCPCB.

## Open before ordering

1. **The module's header.** No JLCPCB part was found with 8 to 9 mm posts. Find one, or build the
   standard-parts variant above and change the standoffs to 12 mm (and the 3D models, `tools/mk3d.py`
   `XP_LIFT`).
2. **Routing.** The boards are placed; what rev C had routed inside each group was carried over, the rest is
   ratsnest: 73 connections on the mainboard, 23 on the LoRa module, 85 on the LTE module.
3. **Floating UART input** when the neighbour is out: a firmware pull-up on both sides (rule 4).
4. Parts whose stock was not confirmed: BSS138 (C78284), the socket (C7499347); the 4k7 bus pull-ups' number
   (C17673) is from memory.
5. Whether a third standoff under the far end of the 112 mm module is wanted (it stands 32 mm out beyond its
   screws; the SIM holder and the ESP32 are there).

## Files

```
p2-mainboard/     mainboard: sheets power (as rev C) and ports (telemetry, sensor, the two sockets, STATUS)
p2-module-lora/   LoRa module: sheet lora
p2-module-lte/    LTE and management module: sheets mcu and modem
lib/              symbol XP_Port; footprints XP_Port_Module_2x12, XP_Port_Mainboard_2x12, XP_Guide_Hole_M3,
                  PEM_PFK-M3-40, XP_Standoff_M3x10_Guide, XP_Standoff_M3x10_Screw; their 3D models
docs/             p2-rev-e-assembly.png, xp-module.svg, xp-mainboard.svg
tools/            p2m.py and what it runs (tools/README.md, "Rev E")
```

`p2-repeater/` is rev C, the one board, as Thomas left it on 25 December. Rev E was made from it and does not
change it.
