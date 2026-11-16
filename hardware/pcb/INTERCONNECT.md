# TwinOak Standard Repeater v2 — Interconnect Reference

> **FROZEN 2026-10-10 — first JLCPCB batch ordered, hand-fit parts bought.** The D-sub pinouts, the
> A↔B ribbon, the platform J1 map and the adapter interface rows below are an interface revision, not
> a working document: they change only through a dated decision in `INTERFACE-FREEZE.md`, and
> `python3 tools/check_interfaces.py` must pass before any export or commit that touches a board.

Single source of truth for every pin and net between the boards.
Updated 2026-08-14 (platform J1 ribbon remap; previously 2026-08-09 connection-audit + A/B power move).

## Topology

```
[LoRa module] ─ [LoRa adapter] ─ [platform board] ─ ribbon+IDC ─ (filtered D-sub bulkhead, LoRa box)
                                                                        │  ← connector board A (outside, D-sub male + 3V3 regulator)
                                                                   10-wire ribbon (A↔B)
                                                                        │  ← connector board B (outside, D-sub male + charger + telemetry)
[Walter]      ─ [LTE adapter]  ─ [platform board] ─ ribbon+IDC ─ (filtered D-sub bulkhead, LTE box)
```

* Both **platform boards are identical** (dumb 9-line pass-through; J1 order is permuted for flat ribbon fan-out — see the platform-board section). Only the adapters and connector boards give pins meaning.
* Bulkheads: Amphenol **FCE17-E09SM-250** filtered D-sub, **1000 pF** per line, **solder cup** — the internal harness fans the ribbon **flat across the solder cups in physical order**: conductor → D-sub pin **1, 6, 2, 7, 3, 8, 4, 9, 5** (conductor 10 unused). Red stripe (conductor 1) at the **pin-1/pin-6 end**; never split the ribbon into per-row bundles. This is the same map as a crimp-on IDC DE-9, so a crimped IDC socket on the ribbon gives the identical pinout for bench harnesses. *(Platform J1 was remapped 2026-08-14 to make this work — any pre-remap platform board needs the old 1:1-by-pin-number harness instead.)*
* Power architecture: solar → BQ24650 charger (B) → 1S LiPo. Raw battery feeds the Walter box (LTE D-sub pin 2) and, over the A↔B ribbon, the **TPS63001 3V3_LORA buck-boost on the A-board**. The Walter can kill 3V3_LORA remotely (LORA_PWR_KILL, default = ON when the kill line floats).

## D-sub pinouts (both are 9-pin, but NOT identical)

| Pin | LoRa box (A-side)  | LTE box (B-side)             |
|----:|--------------------|------------------------------|
| 1   | GND                | GND                          |
| 2   | **3V3_LORA** (from A-board regulator) | **VLOAD+** (raw battery, INA ch3-measured) |
| 3   | LORA_nRESET        | LORA_nRESET (Walter IO1)     |
| 4   | LORA_SWDCLK ¹      | LORA_SWDCLK (Walter IO2)     |
| 5   | LORA_SWDIO ¹       | LORA_SWDIO (Walter IO4)      |
| 6   | I2C_SCL            | **LORA_PWR_KILL** (Walter IO5) |
| 7   | I2C_SDA            | — spare / NC                 |
| 8   | LORA_UART_RX       | WALTER_TX (Walter IO7)       |
| 9   | LORA_UART_TX       | WALTER_RX (Walter IO8)       |

¹ On the Heltec V3 adapter pin 4 is the **PRG/GPIO0 boot strap** and pin 5 is unused (ESP32 has no SWD).

Pins 3, 4, 5, 8, 9 are straight-through Walter↔LoRa links (via B-board). Pins 6, 7 differ per side; pin 2 carries a different rail per side.

## A↔B ribbon (10-wire, TE 8-215570-0 header both ends, 1:1)

| Wire | Net            | Notes                                        |
|-----:|----------------|----------------------------------------------|
| 1    | GND            |                                              |
| 2    | VLOAD+ / VBAT_RAW | raw battery from B-board (`VLOAD+`, measured by INA ch3) → A-board regulator input (`VBAT_RAW`). Currently **unfused** — F2 was dropped; consider a PTC (C438898) in this feed if you want the ribbon protected. |
| 3    | LORA_nRESET    | pass-through to both D-subs                  |
| 4    | LORA_SWDCLK    | pass-through                                 |
| 5    | LORA_SWDIO     | pass-through                                 |
| 6    | LORA_PWR_KILL  | LTE D-sub 6 → A-board kill circuit (Q3/EN)   |
| 7    | I2C_SDA        | LoRa D-sub 7 ↔ INA3221 on B-board            |
| 8    | WALTER_TX / LORA_UART_RX | pass-through                       |
| 9    | WALTER_RX / LORA_UART_TX | pass-through                       |
| 10   | I2C_SCL        | LoRa D-sub 6 ↔ INA3221 on B-board            |

## Platform board (identical everywhere)

J1 conductor map (remapped 2026-08-14, board rev v1.1 — interleaved so the ribbon fans flat onto the D-sub cups):

| J1 pad / ribbon conductor | → D-sub pin | Rail / header row |
|--:|--:|---|
| 1 | 1 | GND (all row pins 1) |
| 2 | 6 | IO4 (rows B/D pin 2) |
| 3 | 2 | VBAT (rows A/C pin 2) |
| 4 | 7 | IO5 (B/D pin 3) |
| 5 | 3 | IO1 (A/C pin 3) |
| 6 | 8 | IO6 (B/D pin 4) |
| 7 | 4 | IO2 (A/C pin 4) |
| 8 | 9 | IO7 (B/D pin 5) |
| 9 | 5 | IO3 (A/C pin 5) |
| 10 | — | NC (unused conductor) |

By construction J1's **top header row (odd conductors) = D-sub top row, pins 1–5 in order**, and the **bottom row (even) = D-sub bottom row, pins 6–9 in order**. D-sub pin *meanings* are unchanged — only which ribbon conductor carries them.
Adapter interface = 4×5-pin rows; rows A‖C and B‖D are paralleled pin-for-pin (unchanged).
Note: platform J1 uses a 9-pin symbol on the 10-pad 82155700 footprint — pad 10 (unused IDC conductor) has no net. Cosmetic only.

## Adapter pin maps (platform IO → module pin)

| IO (D-sub) | Platform_LoRa name | RAK4630 adapter | Heltec V3 adapter | Platform_LTE name | Walter adapter |
|---|---|---|---|---|---|
| VBAT (2) | 3V3 | VBAT_NRF etc. (3.3 V in) | 3V3 header pins | VBAT | VIN (raw batt) |
| IO1 (3) | nRESET | P0.xx NRF_RESET (pin 17) + SW1 | RST | nRESET | Walter IO1 |
| IO2 (4) | SWDCLK | SWDCLK (pin 18) | **GPIO0 / PRG strap** | SWDCLK | Walter IO2 |
| IO3 (5) | SWDIO | SWDIO (pin 19) | — (NC) | SWDIO | Walter IO4 |
| IO4 (6) | SCL | P0.14 I2C_SCL + RV-3028 | GPIO34 (SCL) *LoRa side only — LTE side pin 6 = KILL* | PWR_KILL | Walter IO5 |
| IO5 (7) | SDA | P0.13 I2C_SDA + RV-3028 | GPIO33 (SDA) | SPARE | Walter IO6 |
| IO6 (8) | UART_RX | P0.15 Serial1 RX / P0.19 Serial2 RX (via J4) | GPIO44 U0RXD | UART_TX | Walter IO7 |
| IO7 (9) | UART_TX | P0.16 Serial1 TX / P0.20 Serial2 TX (via J5) | GPIO43 U0TXD | UART_RX | Walter IO8 |

RAK UART selection: 2.54 mm 3-pin headers **J4 (RX) / J5 (TX)** — jumper **1–2 = Serial1 (P0.15/P0.16, Arduino/MeshCore default)**, jumper 2–3 = Serial2 (P0.19/P0.20). The RAK adapter's SCL/SDA sit on the B-row platform pins (7/8) — electrically identical to the D-row (rows are paralleled on the platform board).

## I2C bus (LoRa is the single master)

* Members: RAK/V3 MCU (master), RV-3028-C7 RTC on the RAK adapter (**0x52**), INA3221 on B-board (**0x42**, A0 tied to SDA — deliberate).
* Pull-ups: **one set only — 1 k to +3V3 on the LoRa adapter** (RAK: R1/R2, V3 adapter: R2/R3). The B-board pull-ups were removed. With the rail killed the bus sits low and nothing backfeeds.
* Why 1 k: SDA/SCL cross the LoRa bulkhead filter (1000 pF/line ≈ 1.2 nF total with wiring). τ ≈ 1.3 µs → reaches V_IH in ~1.5 µs. Workable at 100 kHz (rise-time spec technically exceeded; drop the clock if flaky). 10 k would make the bus unusable (τ ≈ 12 µs).
* Sink current at 1 k ≈ 3.3 mA: within INA3221/RV-3028 limits; on nRF52 prefer high-drive (H0D1) pin config if VOL margin is tight.

## UART link (LoRa ↔ Walter)

Push-pull lines through two 1000 pF bulkhead filters (~2.2 nF) — fine at 115200. Recommended default 115200 8N1.
Heltec V3: the link lands on **UART0 (GPIO43/44)** so the Walter can run esptool-style flashing using nRESET + PRG (GPIO0). MeshCore RS232-bridge builds default to GPIO5/6 — override `WITH_RS232_BRIDGE_RX/TX` to 44/43 for this hardware (and mind the UART0 console).
RAK4630: SWD flashing via Walter (pins 3/4/5) stays the primary update path; UART is the data/management link (Serial1).

## Kill line behaviour

`LORA_PWR_KILL` (Walter IO5) → A-board R12 → Q3 gate (R13 100 k pull-down) → pulls TPS63001 EN low.
* Walter pin floating / Walter unpowered → **LoRa rail ON** (safe default).
* Drive HIGH to kill the LoRa 3V3 rail. RTC on the RAK adapter rides through on its backup caps.
* **Firmware rule: tristate nRESET/SWD/UART pins before asserting kill.** The A-board's 470 R series resistors (R1–R5) on pins 3/4/5/8/9 limit backfeed current into the unpowered radio to ~7 mA as a hardware backstop (swap to 0R if they ever bother SWD speed; bit-banged SWD is fine up to ~300 kHz).


## Walter USB / local flashing (added after USB analysis)

The Walter's USB-C VBUS and its VIN header pin are **directly tied** (datasheet: "DO NOT power Walter with both
the USB-C connection and the VIN-pin!"), and the S3's native USB (GPIO19/20) is not on the headers. The adapter
therefore now has:

* **U3 LM66100 ideal diode** (SC-70-6, LCSC C2869734) between the platform battery rail (`VCC`) and the Walter's
  VIN (`WALTER_VIN`), C3 100 nF on the input, **CE tied to VOUT (`WALTER_VIN`)** (*the boards of 2026-10-10 have
  it on GND and back-feed: see the 2026-10-22 correction below; fixed in the design files as
  **Walter adapter v1.1**, 2026-11-05*). Bulk C1 (470 µF) + C2 (10 nF) sit on the Walter side
  of the diode (from **v1.2**, 2026-11-16, both SMD on the top side and placed by JLCPCB: note below). Result (CE on VOUT): a PC on the onboard USB-C (5 V) simply wins the rail and **cannot back-charge the LiPo**
  through RS4 — hot-plug is safe with the system live. Drop ≈ 20–90 mV; INA ch3 still reads battery-sourced Walter
  current. (Boards built before this change, and the boards of 2026-10-10 until U3 is reworked: flip SW1 OFF before connecting USB — 5 V would otherwise force-charge
  the battery past the BQ24650's 4.2 V limit.)
* **J1 recovery header** (1×6, 2.54 mm): 1 = WALTER_VIN (5 V from a dongle is fine once U3's CE is on VOUT — the diode then isolates the battery),
  2 = TX0 (GPIO43), 3 = RX0 (GPIO44), 4 = nRST, 5 = IO0 (boot strap, doubles as the module's 3V3_SW enable — unused
  here), 6 = GND. Any USB-UART dongle + esptool can flash the Walter if the native USB ever wedges.

## Board change log (this revision)

* **Bug fixed:** B-board had I2C SCL on ribbon wire 9 while the RAK adapter had SCL on D-sub 6 — SCL never reached the INA3221 and was instead shorted to Walter IO5 through the pin-6 pass-through. SDA happened to line up. New map above is consistent end-to-end (machine-verified netlist walk across all five boards).
* B-board: 3V3_LORA stage (TPS63001 + kill circuit) **moved to the A-board**; B-board pull-ups R9/R10 deleted; J1.7 now NC; every remaining part carries an `LCSC Part #` field. (F2 later removed in your rail rework — ribbon feed is unfused, see ribbon table.)
* A-board: was a dumb 1:1 adapter, now hosts the 3V3_LORA regulator, kill circuit and series protection resistors. Ribbon J2 is now the proper 10-pin 8-215570-0 symbol.
* RAK adapter: labels renamed to real signal names; Serial1/Serial2 selectable via J4/J5 pin-header jumpers; I2C pull-ups 10 k → 1 k.
* Walter adapter: symbol/labels renamed only — **no wire changes**. Firmware: KILL moves from IO8 → IO5; IO7 = TX to LoRa, IO8 = RX from LoRa; IO6 spare.
* Heltec V3 adapter: rebuilt for the real V3 (ESP32-S3) with a pinout-verified module symbol (was a V2 symbol with I2C/UART on input-only GPI36-38, and the module's 3V3 pins were not even connected). Physical 2×18 footprint reused (Heltec: V2→V3 pin layout unchanged) — verify mechanically against a real module before ordering.
* T096 adapter: still an unwired stub — TODO (nRF52840: same SWD+UART+I2C pattern as RAK; MeshCore T096 variant uses P0.07/P0.08 as Wire SDA/SCL, Serial1 on P0.23/P0.25).
* **2026-08-11 preflight fixes:** RV-3028-C7 **footprint pad numbering corrected** — the library footprint was mirrored (top row read 4-3-2-1); pads renumbered in `TwinOak.pretty` and in the U5 copy embedded in the RAK PCB, silk pin-1 dot moved to the true pin-1 corner. **U5 tracks must be rerouted** (nets stayed with their pad numbers, so four signal pads changed sides). B-board **STAT LEDs D2/D3 flipped** so the anode faces the VREF resistors — the 2026-08-09 note above claimed this fix but it was not in the files. B-board **input protection added**: new net `PANEL_IN` (J2.1) → D4 SS54 → `PANEL_RAW`; D5 SMBJ26A TVS from `PANEL_IN` to GND. MPPT setpoint left at 17.83 V — the panel now sits one diode drop above it (≈18.2 V ≈ Vmp), which lands the operating point even closer to the panel's maximum-power voltage. Part swaps for delisted JLC catalog entries: A-board R13–R15 100 k C17407 → **C149504** (Basic), B-board L1 C511353 → **C845066**. D4/D5 have no PCB placements yet — run *Update PCB from Schematic* on the B-board and place/route them at J2. *(Done 2026-08-13 — TH redrew the protection with direct wires; input net is unnamed but topology identical.)*
* **2026-08-13 JLC-import cleanup:** all hand-fitted parts are now excluded from BOM+position exports (Walter C1/C2/J1 + **U1/U2 set DNP**; RAK J4/J5; A-board JP1/J1/J2; B-board J1/J5), and the already-DNP parts (RAK U2, A D4, B C13/R11) carry explicit exclude attributes — Fabrication Toolkit exports now import to JLC without unmatched lines regardless of the Exclude-DNP option. RAK U3 and U5 carry an `FT Rotation Offset` field (+90° / 180°; field renamed 2026-08-14 — `FT Rotation Offset` is the name Fabrication Toolkit actually reads, `JLCPCB Rotation Offset` is not recognized) for the CPL; verify the pink-dot-on-white-dot alignment in the JLC preview each order (FT versions with issue #195 ignore the field — correct in the JLC editor if so). **U5/RV-3028 orientation re-verified against Micro Crystal's datasheet (top row 1-2-3-4, dot top-left): the board is correct — the JLC part model is what needs rotating.** SW1 (C55159901): valid+assemblable but zero JLC warehouse stock — use JLC Global Parts Sourcing (LCSC has stock) or hand-solder. Bottom-silk mirroring checked on A and B: identical flags, both correct.
* **2026-08-13 CORRECTION — RV-3028-C7 footprint restored to ORIGINAL numbering (pin 1 top-right).** The 2026-08-11 preflight claimed the footprint was mirrored; that claim was wrong — it came from text-layer extraction of the datasheet's Pin Connections figure, which lists the corner labels in misleading order. Visual read of the figure (top view: #1 bottom-left with index dot, numbering CCW) plus TH's Micro Crystal eval-board photos confirm the ORIGINAL footprint chirality was correct all along; JLCPCB's C3304278 model agrees. Pads renumbered back in the shared lib and in the U5 copy on the RAK PCB; U5's rotation offset stays **180°** (an earlier note here said "zeroed" — that was wrong; TH re-verified the 180° offset against the JLC pink-dot preview 2026-08-14). **U5 must be rerouted a second time** (the 2026-08-12 reroute matched the wrong numbering). After rerouting, verify in the JLC preview that their pink pin-1 dot sits on the silk dot at the chosen rotation.
* **2026-08-14 — platform J1 remapped for flat ribbon fan-out (board rev v1.1).** The old harness rule (conductor n → D-sub cup n) forced splitting the ribbon into a top-row and a bottom-row bundle at the solder cups, because the cups physically interleave (1,6,2,7,3,8,4,9,5 walking across the connector). J1's schematic wiring and PCB breakout were permuted so conductor n now lands on the n-th physical cup: J1 pads 2–9 now carry IO4, VBAT, IO5, IO1, IO6, IO2, IO7, IO3 (in pad order). D-sub pinouts (both boxes), the adapter-row pinout, connector boards A/B and the A↔B ribbon are all untouched — the change lives entirely on the platform board, and one board serves both boxes as before. Bonus: the ribbon map now equals a standard crimp-on IDC DE-9, and J1's top/bottom header rows correspond 1:1 to the D-sub's top/bottom cup rows. Silk bumped to "Platform baseboard v1.1" with the fan-out order printed next to J1. Edits machine-verified (full connectivity walk sch+pcb, expected-netlist match, 0.2 mm clearance pass); the GND stitch zone's cached fills were stripped — **open in KiCad 10, refill zones (B), run DRC, re-export gerbers** before ordering. A platform board built from pre-remap files needs the old 1:1 harness.
* **2026-08-14 preflight-2 fixes:** conn-A VBAT_RAW clearance at the TPS63001 rerouted (was 0.111 mm — under JLC's 0.127 mm minimum — now ≥ 0.2 mm, re-verified). Walter U3 ideal diode LCSC swapped **C2869734 → C2832141** (LM66100DCKT, same part/footprint — DCKR fell to 9 pcs JLC stock). Rotation-offset fields unified everywhere to the FT-recognized name `FT Rotation Offset`, schematic and PCB in agreement: RAK U3 = **+90°**, RAK U5 = **180°**, conn-B U1 = **−90°** (all verified against the JLC pink-dot preview; conn-B U1's field added to the schematic so a future field re-sync can't drop the PCB value). Walter adapter: **"USB-C THIS END" silk hint** added at the socket's pin-1/VIN end (USB-C end of the module — the 2×14 socket is unkeyed). Fabrication Toolkit `EXCLUDE DNP` now ticked on all four assembled boards. Stock watch at order time: RAK4630 47 pcs, LPS4018 (conn-A L2) 12 pcs, SI4840DY 152 pcs, CAX toggle via Global Sourcing. USB-C receptacle vs 1.6 mm board: **decided 2026-08-14 — keeping the TYPEC-303-ACP16 (C720628) on the standard 1.6 mm board as-is** (shell tabs solder from the top into the slots; maintenance-port duty). Same-day layout polish: conn-B spine widened to 40 mil (2 A path) / 30 mil (panel chain); conn-A TPS63001 input caps moved tight to VIN; RAK I2C pull-ups moved onto the live bus (U2 pins 7/8, vacated D-row pins NC'd); the GND via near the RAK USB-C shell slot relocated (1.49 mm hole-edge gap now); **D-sub SH shield pads tied to GND on both connector boards** (SH pin added to the DE9 symbol, pads picked up by the GND pours). All five boards re-verified: zero opens, fills fresh, no different-net spacing under 0.2 mm outside the accepted RAK USB pair region.
* **2026-10-22 CORRECTION — U3 LM66100: CE must be tied to VOUT, not GND.** Found on the first bench: unit assembled, lab supply 3.7 V / 0.1 A on J7, the Walter's USB-C plugged into a laptop → the battery rail rose to 5.0 V and the supply's current fell to 0. TI's datasheet: CE is an *active-low chip enable* compared against VIN; reverse current blocking works by connecting CE to VOUT (the switch turns off when VOUT exceeds VIN by ~80 mV, t_OFF ≈ 2 µs, and on again when VOUT falls back below VIN). CE to GND is the datasheet's *stand-alone, always on* connection, and it conducts both ways. The 2026-08-11 preflight's *no sneak paths* line was wrong on this point. Nothing on the rails was at risk at 5 V (TPS63001 5.5 V operating / 7 V abs, MCP1700 6 V, INA3221 26 V, BQ24650 sense pins); a cell on the rail would have been charged from USB with nothing to stop it at 4.2 V. **Built boards:** the rework in `BRING-UP.md` step 6 (lift pin 3, wire it to pin 6 or C1 +). **Next board revision:** schematic U3 pin 3 GND → `WALTER_VIN`; on the PCB pad 3 is joined to pad 2 and to C3's GND pad by F.Cu tracks and sits in the GND pour — remove those, route pad 3 to `WALTER_VIN` (pad 6 or its track towards the socket) clear of pad 5 (ST) and pad 4 (NC), refill, DRC. Internal to the adapter: no interface change (`INTERFACE-FREEZE.md`). Intended side effect: with USB in, USB powers only the Walter (on the unreworked board it powers the whole unit through U3).
* **2026-11-16 — Walter adapter v1.2: CE fix checked, C1 and C2 SMD and in the JLCPCB assembly.** *The fix:* the design files carry the 2026-10-22 correction (v1.1, 2026-11-05) and were checked again: schematic U3 pin 3 is on `WALTER_VIN`; on the PCB, pad 3 has its own F.Cu track round pads 4 and 5 to pad 6, the old tracks to pad 2 and C3 are gone and the GND pour clears the pad; DRC shows no short and nothing unconnected. No board has been built from these files yet: the boards of 2026-10-10 (silk "v1.0") still have CE on GND. *New in v1.2:* nothing is fitted on the back or by hand except the socket and the headers. **C1** is an SMD polymer can, Honor Elec HV1C477M0810PZ (470 µF 16 V, 8 × 10.5 mm, ESR ≤ 28 mΩ, 2.9 A ripple, 105 °C / 2000 h; LCSC C5246530; footprint `CP_Elec_8x10`), where the through-hole C1 stood, plus towards header B, 1 mm lower than the old part. The 25 V sister HV1E477M0810PZ (C5246546) fits the same pads. 16 V is kept although the rail never exceeds 5.5 V: a polymer part's leakage limit is given at rated voltage (0.2·C·V, 1.5 mA here) and at a third of the rating it is normally a small fraction of that; not measured. **C2** is a 10 nF 50 V X7R 0603 (FH 0603B103K500NT, C57112) on the top side under the Walter, between its VIN and GND pins (28/27), about 0.6 mm clear of the socket strip's body. Copper that changed with them: old C2's pad 1 was also the layer change for the `WALTER_VIN` feed to J1 pin 1 and is now a via at (154.0, 72.5); old C1's pad 2 tied the back-side ground tracks to the top and is now two vias beside C1's minus pad; the ground stub to old C2 is removed. Silk: "Walter adapter v1.2". **Assembly:** BOM and positions hold C1, C2, C3, SW1, U3, all on the top side. C1 carries `FT Rotation Offset` 180: Fabrication Toolkit adds 180° to every `CP_Elec_*` footprint, but JLCPCB's footprint for C5246530 has plus on the same side as KiCad's, so the two cancel and the position file says 270°, as the board. (JLCPCB's zero position read from the part's EasyEDA footprint agrees with both known cases: U3 here, 270°, as built, and the battery module's J1, 180°, confirmed in the preview.) **Check plus in the placement preview at the first order.** Checks: ERC as before the edit (two power-flag errors, two library-copy warnings); schematic and board agree; DRC 12 messages: eight pad-to-edge and two silk-at-edge on the interface footprint and one silk-over-pad at SW1, as before, plus one courtyard overlap C2/U1, which is C2 sitting under the Walter on purpose (it replaces the two through-hole-in-courtyard messages of old C2). `check_interfaces.py` PASS. Internal to the adapter: no interface change.


## Shared libraries (from this revision)

All custom symbols and footprints live in **`hardware/pcb/lib/`**:
`TwinOak.kicad_sym` (Platform_interface / Platform_LoRa / Platform_LTE, RAK4630, RV-3028-C7, DPT_Walter,
WiFi_LoRa_32_V3, 8-215570-0, TPS63001) and `TwinOak.pretty/` (platform-adapter-footprint, 82155700, RAK4630,
RV-3028-C7, CPH3225A, USB-C XUNPU, Kinghelm switch, CAX toggle, walter-socket/-solder, Heltec module, TI VQFN).
Every project has its own `sym-lib-table`/`fp-lib-table` pointing at them via `${KIPRJMOD}` relative paths, so the
repo is self-contained — no global-library registration needed. Superseded per-project `.pretty` dirs and the old
`hardware/TwinOak-standard-repeater-layout.kicad_sym` are parked in `hardware/pcb/_superseded/` (delete when happy;
also remove their entries from KiCad's global library tables if you had added them there).
Conventions: power symbols are the standard `power:GND` / `power:+3V3` / `power:VCC` / `power:VIN` / `power:VBAT`
everywhere; every unused pin carries an explicit no-connect flag (T096 adapter excluded — still an unwired stub).

## B-board rail names (your rename, kept)

`PANEL_IN` (J2) → **D4 SS54** (reverse-panel blocking, added 2026-08-11) → `PANEL_RAW`→switch→`PANEL+`→RS2→`VIN` (charger input; **D5 SMBJ26A** TVS clamps `PANEL_IN` to GND) · `BAT_RAW`→switch→`BAT+`→F1→`VBAT`→RS3→`VCC`
(battery rail) · `VCC`→RS4→`VLOAD+` (feeds LTE D-sub pin 2 and ribbon wire 2). INA3221: ch1 = panel (RS2),
ch2 = battery (RS3), ch3 = total load (RS4). Fixed during review: IN-1 rejoined to `VIN`, IN-3 label typo
(`VLOAD`→`VLOAD+`), and both STAT LEDs were reversed (anode must face the VREF/resistor side, cathode the STAT pin).

## Adapter bulk storage (verified)

Each radio adapter buffers its rail at the box entry, per the BOM: Walter = **470 µF 16 V polymer**
(Panasonic 16SEPG470M on the v1.0 boards; SMD Honor Elec HV1C477M0810PZ from v1.2) + 10 nF (CCT-10N/100V-S; an 0603 from v1.2); Heltec V3 = **100 µF** (AISHI EWH1CM101E11OT) + 10 nF;
RAK = 2×100 µF MLCC on the 3V3 rail. For the Walter this is sound: LTE-M bursts (~1 A class) ride on the module's
own buck input caps + 470 µF low-ESR, and the 10 Ah battery is close by — no change recommended. If field logs ever
show brown-outs during TX bursts, double C1 to 2×470 µF; don't go polymer→tantalum here.
The Walter adapter also gained a reset micro-switch (SW1, Kinghelm KH-6X6X5H-STM, C2837531) — `WALTER_nRST` to GND,
safe against the module's onboard 10 k pull-up/RC.

## JLCPCB / BOM notes (checked 2026-08-09)

Substitutions vs. previous values (all in stock at LCSC):

| Ref (B-board) | Was | Now | LCSC |
|---|---|---|---|
| R2 (MPPSET) | 36k5 (out of stock everywhere) | **36k** → V_MPP = 17.8 V (was 17.6 V; panel Vmp 18.2 V — still fine) | C4360 |
| F1 | Bourns MF-MSMF300 (not at LCSC) | RUILON SMD1812P300TF/16, 3 A hold | C702820 |
| F2 | generic 0.35 A | PTTC SMD1206P035TF/30 PTC | C438898 |
| C1/C2 (solar input) | 10u 25 V-class | Samsung CL32B106KBJNNNE **50 V** (panel Voc ≈ 21.6 V) | C138687 |
| Q1/Q2 | Si4840BDY (LCSC OOS) | VBsemi SI4840DY-T1-E3-VB (low stock, 131) — check JLCPCB's own stock of C222446 first | C558269 |
| L1 | IHLP4040DZER100M**5A** (C511353 — delisted from the JLC assembly catalog) | IHLP4040DZER100M**11** (same land pattern, Isat 7.1 A) | C845066 |
| D2/D3 | unspecified LEDs | CHG = red C84256, DONE = green C2297 | — |
| R13–R15 (A-board) | 100k C17407 (NRND, delisted at JLC) | same UNI-ROYAL 0805W8F1003T5E re-listed, Basic | C149504 |
| D4 (new, B-board) | — | SS54 5 A/40 V SMA reverse-panel blocking diode in the PANEL_IN feed | C22452 |
| D5 (new, B-board) | — | SMBJ26A 26 V-standoff 600 W SMB TVS, PANEL_IN → GND | C123820 |

Not machine-assemblable (hand-solder, source at Mouser/TME): TE 8-215570-0 ribbon headers, Amphenol L717DFE09PT PCB D-subs, FCE17-E09SM-250 bulkheads. THT JST/screw-terminal parts have LCSC numbers in the schematic if you want JLC THT assembly.
Low-LCSC-stock flags: C13585 (10 µF 1206, JLC Basic stock is separate), C17710 (470 R, same), C2903502 (20 mΩ shunt, 2.6 k pcs), C558269 (see above).
