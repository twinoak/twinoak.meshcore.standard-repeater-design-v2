# TwinOak Standard Repeater v2 — Project Knowledge

*Map and memory of this repo for whoever (or whatever) picks it up next. Authoritative detail lives
in the files it points to; keep this one short and current. Last updated 2026-11-18 — the battery module is ordered: 10 boards, JLCPCB hand-solders the holder (`hardware/pcb/BATTERY-MODULE.md` §7); 2026-11-16 — the stackable 3×18650 battery module designed, and Walter adapter v1.2 (CE fix on the copper, C1/C2 SMD and placed by JLCPCB), not ordered; 2026-11-07 — the unit at Walter and repeater v0.1.1, link 1.2 written (piles Walter 9 / repeater 3.9 / meshmaster.dk 4.27); before that the first update attempt (pile 8 / 3.8 / 4.25, link 1.1); grid-powered units considered (`hardware/pcb/GRID-POWER.md`); the Walter adapter's U3 still needs a rework.*

## 1. Status (2026-10-10)

- **Hardware: FIRST BATCH ORDERED FROM JLCPCB 2026-10-10 (evening).** Five boards (platform ×2 per
  repeater bare; conn-A, conn-B, RAK4630 adapter, Walter adapter SMT-assembled) from the `production/`
  exports of 2026-10-10 (platform/Walter 17:45–17:47, RAK/conn-B/conn-A 20:53–21:01), after the
  via-in-pad rework (81 → 2 vias in SMD pads, both QFN thermal pads; all different-net clearances
  ≥ 0.2 mm; zones repoured). As-ordered deviations from the schematic intent:
  - **RAK adapter U5 (RV-3028-C7 RTC) + C7/C8 backup caps NOT placed (DNP)** — RV-3028-C7 is on
    worldwide allocation (LCSC/Mouser/DigiKey 0, Arrow 16 wk, Mouser QA first delivery 2027-04); no
    pin-compatible substitute exists (RV-3032-C7 and RV-8263-C7 have different pinouts). Footprint
    kept; hand-fit later if stock returns. **Firmware consequence: the Walter must set the RAK's time
    after every boot and every kill cycle** (it needed to anyway — MLCC backup was ~1 h).
  - conn-A J3 (J_ENV) export flags fixed (08-20 preflight A1) — not in BOM/POS.
  - Walter C1 (470 µF polymer) hand-fit on this batch (through-hole: Panasonic 16SEPG470M or Honor Elec
    RYHT16V470UF8*11). From Walter adapter v1.2, C1 and C2 are SMD and placed by JLCPCB (next bullet).
- **Walter adapter v1.2 (2026-11-16, designed, not ordered):** `hardware/pcb/adapter-walter`. U3's CE is on
  `WALTER_VIN` in the schematic and on the copper (the v1.1 change of 2026-11-05, checked again 2026-11-16: pad 3
  runs to pad 6, nothing of it is left on GND), so USB 5 V on the Walter no longer back-feeds the battery rail.
  New in v1.2: C1 and C2 are SMD parts on the top side and in the JLCPCB assembly. C1 is a Honor Elec
  HV1C477M0810PZ (470 µF 16 V polymer, 8 × 10.5 mm, LCSC C5246530), C2 a 10 nF 0603 (C57112) under the Walter
  next to its VIN/GND pins. Nothing is fitted on the back any more. Silk reads "Walter adapter v1.2"; the built
  boards read v1.0 and have CE on GND. Interface rows untouched (`check_interfaces.py` PASS). `production/`
  exported; nothing built. Detail: `INTERCONNECT.md`, *2026-11-16*; checks at the order: §7 item 23.
- **Battery module (designed 2026-11-16; 10 boards ordered from JLCPCB, order SMT026111665412, hand soldering
  of the holder agreed 2026-11-18; not yet received):** `hardware/pcb/battery-module`, rev 1.2, a 68 × 104 mm
  upright board (cells along the long side, connectors at the lower right; M3 holes on 60 × 96 mm) with a
  three-cell 18650 SMT holder (MYOUNG BH-18650-B5BA016), one 3 A PTC per cell and a BQ29700 + 2× FS8205A
  protector. No temperature sensor on it: the charger's NTC stays on connector board B.
  Two stack on M3 standoffs (about 50 mm from the mounting plate) for 21 Ah with 3500 mAh cells.
  It is a pack only: connector board B charges it through J7 (a JST PH pigtail, as the header fitted at J7 on the first unit;
  J1's orientation checked by Thomas against the board B boards and battery leads; a meter check still comes
  before the first connection,
  `BATTERY-MODULE.md` §3), and no
  frozen interface is touched. ERC and DRC clean in KiCad 10.0.6, `production/` exported; nothing built or
  measured. Sized from the first measured load: 21–24 mA through the night on TwinOak Bellevue, 14–16 November
  (about 0.54 Ah a day; the 8–15 mA and 35–40 days in §5 predate that measurement). JLCPCB held the order on
  2026-11-17 because it rates the holder as not heat-resistant for its 240 °C reflow (the datasheet says PA46
  and gives no soldering profile; JLCPCB did not say what its rating rests on). It hand-solders the holder on
  this batch and does that for at most 20 pieces, so a larger batch needs another holder and a new layout.
  Circuit, cells, stack height, the holder question (§7) and the checks: `hardware/pcb/BATTERY-MODULE.md`.
- **Firmware:** the repeater runs **custom MeshCore-based firmware** on the RAK4630; stock-MeshCore compatibility is
  not a design constraint. In this repository: NoiseScope (`software/firmware/noisescope-rak4630`) and the Walter
  SWD bench tool (`software/firmware/walter-swd-bench`, below). The two firmwares proper are their own repositories:
- **State 2026-10-22 (all host-tested; only the bench tool has run on a board):** repeater firmware phases 0–3.3
  merged, pile 3.4 task 01 merged (the base vendored and carried in every release), task 02 (the first board) waits
  for the bench; Walter firmware phases 0–3 and 5 (`rak provision`, S-5a) merged, phase 4 (the agent) running again
  since 2026-10-22 on `agent-core` v0.3.0, phase 6 (the bench: sessions drive the rig through `tools/bench/`)
  written; meshmaster.dk piles 4.14–4.16 merged (the unit, catalogue, update jobs; the unit before its repeater, the
  base in the catalogue, the guest door); exit-node firmware pile 1.6 merged and tagged `v0.3.0`. **The run order with every person step: `software/FIRST-UNIT.md`.**
- **S-5a (decided 2026-10-20):** a factory radio gets its base (MBR + S140 6.1.1 + bootloader + UICR) from the Walter
  only by a person's typed `rak provision <DEVICEID>|locked confirm`; `UICR.APPROTECT = 0x5A` only for build code F.
  The base is a `use: provision` Intel HEX file in the repeater's release (`FIRMWARE-MANIFEST.md` §4a, checked by
  `manifestref.validate_provision`). Proposal 04 accepted in that form.
- **Firmware planned 2026-10-11:** two new repositories, `twinoak.meshcore.repeater-firmware`
  (RAK4630: upstream MeshCore's repeater plus the link to the Walter and the radio half of an exit node) and
  `twinoak.meshcore.walter-firmware` (ESP32-S3: supervisor, SWD flasher, signed updates with rollback, LTE uplink).
  What the two must agree on is specified here, in `software/spec/` — start with `software/spec/SYSTEM.md`.
  MeshMaster is the backend. **Decided 2026-10-14:** its three proposals (`software/spec/proposals/`) are accepted —
  built in MeshMaster's core (its D-45), the unit a `mesh` agent bolted to its repeater; the work is `meshmaster.dk`
  pile 4.14, the exit-node firmware's pile 1.5 and the Walter's phase 4 (`software/spec/SYSTEM.md` §8–§9).
- **Removed 2026-10-10:** `MeshCore.FleetManager` (spec) and `MeshCore.NightCrawler` (C# PoC) —
  deprecated; the management system is the separate MeshMaster project (meshmaster.dk).
- **DECISION 2026-10-11: inter-board interfaces are FROZEN** (`hardware/pcb/INTERFACE-FREEZE.md`) —
  D-subs, ribbon, platform J1 map, adapter rows, rails/polarities on those pins. Machine-checked by
  `hardware/pcb/tools/check_interfaces.py` against `tools/interface-freeze.json` (as-ordered state);
  run it before every export/commit. Changes = a new, dated interface revision; new adapters conform.
- **First article, 2026-10-20 (in progress):** conn-A and conn-B *partly* validated. Confirmed: charger starts,
  CV termination at 4.2 V, CHG→DONE LEDs, TS window with a 10 k stand-in. Not yet shown: MPPT and the 2 A charge
  current, because the bench supply on J7 cannot sink (needs resistor/e-load/real cell). RAK adapter boots
  (3–5 mA burst, then ~1 mA) and enumerates on USB, but the stamps ship with **RUI3**, not the Arduino/UF2
  bootloader. The first flash must be done over SWD (bootloader + S140 6.1.1), see `BRING-UP.md` step 5.
- **The first unit online, 2026-10-23** (lab supply, no battery, LoRa on a dummy load): the Walter
  firmware flashed over USB and provisioned by hand, `lte up` on TDC (band 20, LTE-M, ~8 s), `agent
  probe` and `agent wake` answered 200 by meshmaster.dk (agent 5, "LTE test node", `native`); the
  radio's key went up with the heartbeat and the repeater was registered from it, linked. The radio
  runs the repeater firmware's `main` at MeshCore 1.18.0 (phase 3.5, merged in the night). Six
  Walter firmware fixes came out of the morning, none visible to a host test, uncommitted in one
  working tree for one PR (the Walter firmware's `tasks/phase-6/FOLLOWUPS.md` lists them): the main
  task's stack (16 KB), the agent runner taken before the stack, `AT+CPIN?` polled, no
  `AT+CGATT=1`, one TLS root per request, `+CME ERROR: 4` to `AT+SQNSRECV` read as "not yet". Heap
  after boot: 29 KB free, 27.8 KB the least ever. Still open: root 1 (USERTrust ECC, github.com)
  refused by the modem; the U3 rework; phase 6 with `"radio": "keep"` so this radio keeps its key.
- **The unit at v0.1.1, 2026-11-07** (Walter v0.1.1; repeater v0.1.1 its golden image, installed by the Walter over
  SWD in about 15 minutes):
  - Works: four HTTPS connections in a row, telemetry of its own repeater through the local door, a result kept and
    resent after a lost answer; sleep at about 8 mA and a timer wake every 5 minutes (`wake.interval 5`).
  - Faults: a `config.read` of its own repeater resets the Walter (a busy wait in agent-core starves the task
    watchdog); a stall or refused dial after several connections; an admin job of its own repeater wants a stored
    admin password nobody reads; a console `agent wake` keeps the Walter awake 20 minutes from boot after the
    cable is pulled.
  - The repeater stays *stale* on meshmaster.dk and has only telemetry graphs: the link had no request for its
    status or neighbours. **Link protocol 1.2** (`LOCAL_REQUEST`, §5.9) answers status, neighbours, the access
    list and owner info with MeshCore's own bytes (Thomas's decision: exact bytes, not parsed CLI text); 1.0 and
    1.1 fixtures keep their bytes.
  - Piles: Walter 9 (v0.1.2), repeater 3.9 (the lost key, link 1.2, v0.1.2), meshmaster.dk 4.27, the exit-node
    firmware's 1.10 tasks 40/41 (agent-core: a local job needs no airtime and no password).
- **The first update attempt, 2026-11-06** (Walter v0.1.0 and repeater v0.1.0 released 5 November; Walter's USB through
  a lab supply, U3 not reworked):
  - Five Walter faults, none visible to a host test:
    - `rak update` starves the task watchdog, so no image can be flashed;
    - `walterctl push` frames are LF→CRLF-converted;
    - a late `+SQNSH` URC ends the next HTTPS connection;
    - a console `agent wake` without `rak hello` cannot tell a local job;
    - with no golden image the state has no band.
  - Link protocol **1.1** (`HELLO`/`EV_BOOT` end with `band`) written the same evening; the 1.0 fixtures keep their bytes.
  - The radio, left half-written by the watchdog loop, recovered over its own USB-C with the `.uf2`. Its key was
    **not** kept (found 7 November): it came back as a new node, re-registered on meshmaster.dk as repeater 41.
  - meshmaster.dk: *Read now* on a unit's repeater wanted a guest pair with itself, a lost claim answer killed a
    one-attempt job, and the unit cannot read its own repeater's status through the box link yet (Thomas's decision,
    repeater pile 3.8 FOLLOWUPS).
  - Piles: Walter 8 (v0.1.1), repeater 3.8 (v0.1.1), meshmaster.dk 4.25. The order of `FIRST-UNIT.md` §3 is corrected there.
- **Bench 2026-10-22** (unit assembled, lab supply 3.7 V on J7, the Walter running `walter-swd-bench`):
  - **The Walter adapter's U3 back-feeds — rework it before a cell and the Walter's USB ever meet.** With the USB-C
    in, the battery rail rose to 5.0 V and the supply's current fell to 0: U3's CE is on GND, which per TI makes the
    LM66100 an always-on switch; reverse blocking needs CE on VOUT. Rework: `BRING-UP.md` step 6; the fix for the
    next board: `INTERCONNECT.md`, 2026-10-22 correction.
  - SWD through both D-subs and the ribbon: DPIDR 0x2BA01477 at 125, 250 and 500 kHz (500 is the tool's top step);
    `probe`: nRESET/SWDIO held HIGH, SWCLK held LOW, RAK TX held HIGH.
  - The first RAK4630: `INFO.VARIANT` **AAD0** — revision 2, legacy APPROTECT, so the RAK bootloader 0.4.4 cannot
    close its debug port. As shipped: RUI3's bootloader at 0xE0000, S140 7.2.0, UICR.APPROTECT 0xFFFFFFFF,
    UICR.REGOUT0 3.3 V (the base carries only NRFFW[0]/[1], so REGOUT0 returns to its default).
  - RUI3 answers nothing on D-sub 8/9: those are TX1/RX1, which RUI3 leaves in Custom Mode. Walter → RAK on the UART
    is first tested with the radio's first image.
  - Kill line: `power off` → nRESET, SWCLK, SWDIO and RAK TX all held LOW (the RAK unpowered); `power on` → back, DPIDR
    good.
  - **The first RAK4630 provisioned** (`provision yes`, 125 kHz): ERASEALL 183 ms, 46331 words written and verified
    (CRC32 0x9FDAF5F2), one pin reset, 53 s in all — **port after reset: open**. `info` after: NRFFW[0] 0x000F4000,
    S140 6.1.1, APPROTECT 0xFFFFFFFF, REGOUT0 0xFFFFFFFF (the default).
- **Provisioning fixture (2026-10-20):** each RAK4630 gets bootloader + S140 once over SWD. That is done through a
  female DE-9 on connector B J1 (in place of the LTE box) wired to a Pi Zero running OpenOCD, so it runs on a closed
  unit through the Walter's own chain at 100 kHz to start. `hardware/pcb/PROVISIONING-FIXTURE.md`,
  `tools/openocd-pizero-dsub-fixture.cfg`, `tools/provision-rak.sh`. No interface change.
- **Walter SWD bench tool (2026-10-20):** `software/firmware/walter-swd-bench` (PlatformIO espressif32 6.9.0,
  Arduino) provisions a factory RAK from the Walter's own socket through the production chain. Console: `probe`,
  `idcode`, `info`, `provision yes` (CTRL-AP ERASEALL → bootloader + S140 → UICR.APPROTECT = 0x5A only for build
  code F → verify → one pin reset), ~1 min at 100 kHz. The image is `images/*.hex`, built in by
  `tools/hex2image.py` (refuses a bootloader-only hex). Host-tested (15 scenarios against a bit-level simulated
  nRF52840, `host-test/run.sh`); **not yet run on hardware**. Its `swd.cpp`/`nrf52.cpp` seed the production Walter
  firmware's SWD engine.
- **Next step: first-article validation when the boards arrive** (§9 B) — and, while waiting, the
  pre-order items in §9 A that are still useful: the Walter bring-up sketch and the bulkhead I2C/SWD
  bench test on the breadboard rig, plus sourcing the hand-fit parts (§7).
- Recent docs: `hardware/pcb/BENCH-BREADBOARD.md` (Walter + RAK4631/RAK19001 bench rig),
  `hardware/pcb/CURRENT-SENSE.md` (shunt design, decided: keep mixed shunts, per-channel values in firmware).

## 2. Purpose and architecture

Built after repeated OTA bricking of remote repeaters. Goals: (1) remote management over LTE-M
(management only, no mesh data over LTE), (2) RF-clean LoRa receiver — shielded boxes, proper coax,
(3) integrated cavity filter by default, (4) modularity — swap just the radio, panel or battery.

**Topology:** two Gainta G103-IP67 alu RF boxes inside one IP67 diecast enclosure. LoRa box =
`[LoRa module] – [LoRa adapter] – [platform board]`; LTE box = `[Walter] – [LTE adapter] – [platform board]`.
Each box exits through a filtered Amphenol FCE17-E09SM-250 DE-9 bulkhead (1000 pF/line). Outside
the boxes: **connector board A** (behind the LoRa D-sub: TPS63001 3V3_LORA buck-boost, kill
circuit, 470 R series protection, BME280) and **connector board B** (behind the LTE D-sub: BQ24650
MPPT charger, INA3221 telemetry, MCP1700 always-on LDO, master switch), linked by a 10-wire ribbon
(TE 8-215570-0).

**Level model:** Power → Platform/Platform-mgmt → Adapter → Radio module. Platform boards are
identical dumb pass-throughs; only adapters and connector boards give pins meaning.

**Radio choices:** LoRa = RAK4630-8-SM-I stamp (u.FL variant, no RF on PCB) — chosen for radio
chain + battery life + MeshCore support; E220/LLCC68 ruled out (no 62.5 kHz BW). Management =
QuickSpot Walter (ESP32-S3 + Sequans GM02SP LTE-M/NB-IoT); whether it is worth its cost vs. a
cheaper MCU was questioned in 2026-09 and is still open. Heltec V3 adapter exists but its PCB is
stale vs. its schematic (don't order); T096 adapter is an empty stub.

**DK channel:** 869.618 MHz, BW 62.5 kHz, SF8, CR8, +22 dBm (EU Narrow).

## 3. Board set (as exported 2026-08-21, not yet ordered)

| Board | Path | Rev / state | Assembly plan | Key parts |
|---|---|---|---|---|
| Platform baseboard | `hardware/pcb/platform-board` | v1.1 (J1 interleave remap 08-14) | Bare PCB, all THT hand-solder, **2 per repeater** | J1 10-pin IDC (82155700 fp), J2–J5 4×5 header rows |
| Connector board A | `hardware/pcb/connector-board-a` | 1.1 + BME280 (08-20) | JLC SMT **Standard** (BME280 forces it) | U4 TPS63001, L2 LPS4018 2.2 µH, Q3 2N7002 kill FET, R1–R5 470 R, U5 BME280 (0x76), J3 J_ENV 1×4 hand-fit |
| Connector board B | `hardware/pcb/connector-board-b` (flattened 2026-10-10; lib tables fixed to `../lib`) | 1.1 (08-14 spine widening, D4/D5, SH→GND) | JLC SMT; J2 MX126, J6 JST-PH (NTC), J7 JST-EH (batt), SW1 CAX toggle hand-fit | U1 BQ24650, U2 INA3221, U3 MCP1700-3.3, Q1/Q2 SI4840DY, L1 IHLP4040 10 µH, D4 SS54, D5 SMBJ26A, F1 3 A PTC, RS1/RS3 20 mΩ, RS2 100 mΩ, RS4 50 mΩ |
| RAK4630 adapter | `hardware/pcb/adapter-rak4630` | post-08-14 | JLC SMT; U2 interface headers, J4/J5 jumpers hand-fit | U4 RAK4630, U5 RV-3028-C7 (rot 180°), U3 USBLC6 (rot +90°), J3 USB-C XUNPU TYPEC-303-ACP16, SW1 Kinghelm reset, C7/C8 2×100 µF RTC backup, R1/R2 1 k I2C pull-ups |
| Walter adapter | `hardware/pcb/adapter-walter` | 1.2 (2026-11-16: U3 CE on VOUT, C1/C2 SMD), **designed, not ordered**; the built boards are 1.0 (2026-10-10, CE on GND) | JLC SMT, top side only: C1 470 µF polymer 8 × 10.5 mm (C5246530), C2 10 nF 0603, C3, SW1, U3 LM66100DCKT; J1 1×6 recovery header, U1 socket, U2 interface hand-fit (on 1.0 also C1 and C2, through-hole) | "USB-C THIS END" silk at socket pin-1/VIN end |
| Battery module 3×18650 (1S3P) | `hardware/pcb/battery-module` | 1.2 (2026-11-16, 68 × 104 mm upright), **10 ordered by 2026-11-17, not received** | JLC SMT **Standard** (the holder forces it; JLCPCB hand-solders BT1, at most 20 per order); J1 JST-PH through-hole; W1 pigtail hand-fit | BT1 BH-18650-B5BA016 (C19184086), F1–F3 3 A PTC, U1 BQ29700, Q1/Q2 FS8205A; `BATTERY-MODULE.md` |

Shared libs: `hardware/pcb/lib/TwinOak.kicad_sym` + `TwinOak.pretty/`, referenced from every
project via `${KIPRJMOD}/../lib/...` in its `fp-lib-table` / `sym-lib-table` — **if a project
folder moves, fix those two files.** Design rules: 0.2 mm clearance (own rule; JLC min 0.127),
0.254 mm min track, 0.6/0.3 vias, 1.6 mm 2-layer, all SMD front side. KiCad 10 file format.
`outputs/` folders hold stale July gerbers — only `production/` (Fabrication Toolkit) is current.
Stock to re-check at order time: RAK4630 (47 pcs on 08-14), LPS4018 L2 (12 pcs), SI4840DY, CAX
toggle (zero JLC stock — LCSC/TME), BME280.

## 4. Interconnect essentials (full detail: `hardware/pcb/INTERCONNECT.md` — **FROZEN 2026-10-10**, see `INTERFACE-FREEZE.md`)

**D-subs are deliberately NOT identical:**

| Pin | LoRa box | LTE box |
|---|---|---|
| 1 | GND | GND |
| 2 | 3V3_LORA (from A-board) | VLOAD+ (raw battery, INA ch3) |
| 3 | LORA_nRESET | ← Walter IO1 |
| 4 | LORA_SWDCLK (V3: PRG/GPIO0) | ← Walter IO2 |
| 5 | LORA_SWDIO | ↔ Walter IO4 |
| 6 | I2C_SCL | LORA_PWR_KILL ← Walter IO5 |
| 7 | I2C_SDA | spare / NC (Walter IO6) |
| 8 | LORA_UART_RX | WALTER_TX (IO7) |
| 9 | LORA_UART_TX | WALTER_RX (IO8) |

**A↔B ribbon (1:1):** 1 GND · 2 VBAT_RAW/VLOAD+ (unfused) · 3 nRESET · 4 SWDCLK · 5 SWDIO · 6 KILL
· 7 SDA · 8 WALTER_TX · 9 WALTER_RX · 10 SCL.

**Platform J1 → D-sub cups (v1.1):** conductor n lands on the n-th physical cup: **1,6,2,7,3,8,4,9,5**
(conductor 10 unused). Red stripe at the pin-1/pin-6 end; same map as a crimp-on IDC DE-9. Rows
A‖C and B‖D are paralleled on the platform.

**I2C:** RAK is the single master; RV-3028 @0x52 (RAK adapter), INA3221 @0x42 (B-board, A0→SDA),
BME280 @0x76 (A-board). **One pull-up set only: 1 k on the LoRa adapter** — because SDA/SCL cross
the 1000 pF bulkhead (τ ≈ 1.3 µs); keep ≤ 100 kHz. No pull-ups on A or B → a bare A- or B-board
I2C scan fails without the RAK adapter or temporary pull-ups.

**UART:** 115200 8N1 through 2×1000 pF — fine. RAK Serial1 = P0.15/P0.16 (J4/J5 jumpers 1-2,
MeshCore default); Serial2 = P0.19/P0.20 (2-3). Naming trap: RAK's datasheet calls these
"UART2/UART1" the other way round.

**SWD:** Walter bit-bangs through 470 R + ~2.2 nF → keep ≤ ~300 kHz, start at 100 kHz. nRESET is
open-drain only (OUTPUT LOW / INPUT, never OUTPUT HIGH).

**Kill line:** Walter IO5 → R12 10 k → Q3 gate (R13 100 k pull-down, R14 pull-up to VBAT_RAW) →
TPS63001 EN. **Floating / Walter unpowered = LoRa rail ON; HIGH = OFF.** Firmware rule: tristate
nRESET/SWD/UART before asserting kill; 470 R caps backfeed at ~7 mA.

## 5. Power tree

Panel (Cellevia CL-SM10P 10 W, Vmp 18.2 V, Voc ≈ 21.6 V, cold ≈ 24–25 V) → J2 `PANEL_IN` → D4 SS54
→ `PANEL_RAW` → SW1 → `PANEL+` → RS2 → `VIN` (BQ24650: MPPT 17.83 V via 499k/36k, VFB regulation
at **VCC** = 4.200 V via 499k/499k, 2.0 A fast charge from RS1 20 mΩ, precharge/termination 200 mA,
recharge 4.15 V, TS window ≈ 0.5…41 °C, NTC unplugged = charge suspended) · battery (Meshnology
10 Ah 1S LiPo) `BAT_RAW` → SW1 → `BAT+` → F1 → `VBAT` → RS3 → `VCC` → RS4 → `VLOAD+` → LTE D-sub 2
+ ribbon 2. **The load hangs on VCC between RS1 and RS3**, so the charger sees battery + load
current; termination only when both sum below 200 mA. INA3221 ch1 = panel (PANEL+→VIN over RS2
100 mΩ), ch2 = battery (VCC→VBAT over RS3 20 mΩ, positive = charging), ch3 = load (VCC→VLOAD+ over
RS4 50 mΩ); bus voltages read at VIN, VBAT, VLOAD+. MCP1700 always-on 3.3 V feeds the INA3221.
Master switch SW1 (2-pole) kills panel + battery → everything dead except RTC on backup caps.

A-board: `VBAT_RAW` → TPS63001 → `3V3_LORA` (≈1.2 A capability, LoRa side draws ≤ ~0.3 A). Walter:
`VCC` → LM66100 ideal diode → `WALTER_VIN` (+470 µF polymer); with U3's CE on VOUT, USB-C 5 V on the
Walter wins the rail and cannot back-charge the LiPo (**the boards of 2026-10-10 have CE on GND and do: rework,
`BRING-UP.md` step 6**). Walter LTE bursts up to 1.5 A on VIN. Series drop pack→Walter at
an 1.8 A burst ≈ 0.25–0.35 V (RS3+RS4+F1+SW1+JST+LM66100) — check against the Walter's VIN minimum
at an empty pack. RTC backup 2×100 µF MLCC → hold-up tens of minutes to ~1.5 h, **only if firmware
sets RV-3028 TCE=1 and BSM=LSM (factory default OFF)**.

Energy: always-listening MeshCore node ≈ 8–15 mA at 3.3 V; 10 Ah → ~35–40 days no-sun autonomy for
a single-RAK unit.

**Grid (2026-11-06, considerations only):** a fixed 24 V supply on J2 in place of the panel works as the board
stands — window 19–25 V at J2 (below ≈ 18.5 V the MPPT point stops charging; above 26 V U2's INA3221 inputs pass
their absolute maximum, and D5 does not protect them). Floating (Class II) output, never a float charger. The pack
stays (no power path) and sits at 4.15–4.20 V; the NTC window still stops charging below 0.5 °C. Options (4.10 V
via R3 → 475k, 12 V via R2 → 64.9k, panel + supply diode-OR) and what an awake Walter opens up:
`hardware/pcb/GRID-POWER.md`.

## 6. Design decisions and the reasons (lore worth keeping)

- 3V3_LORA regulator moved from B to A-board (B ran out of room; also keeps switching noise out of
  the LoRa box — the regulator sits outside the box, the rail enters through the filter).
- Ribbon VBAT_RAW feed deliberately **unfused** (F2 dropped). PTC C438898 is the option if wanted.
- **Shunts (CURRENT-SENSE.md):** RS1 20 mΩ is the BQ24650 sense (40 mV → 2 A); RS2 100 mΩ / RS3
  20 mΩ / RS4 50 mΩ are INA3221 shunts each sized to its channel's max current (1.64 A / ±8.2 A /
  3.28 A full scale; 0.4 / 2 / 0.8 mA per LSB). All valid; kept mixed, firmware carries per-channel
  values. RS3 was kept low for battery-path impedance at the price of 2 mA/LSB. RS2 is a 0.25 W
  thick-film (±800 ppm/°C); RS1/RS3/RS4 are 1 W Milliohm sense parts.
- **Battery NTC (2026-10-19):** conn-B's TS divider (R5 5k23 / R6 30k1, TI values) assumes a 10 k / B≈3435 K
  NTC (103AT class) → charge window 0.5…40.7 °C, cut-off 44 °C while charging. A generic B3950 NTC shifts it to
  3.5…38.6 °C (no charging on 1–3 °C winter days). Chosen part: muRata NXFT15XH103FEAB050 (LCSC C17314387,
  B25/85 3434 K, 50 mm leads), taped to the pack face. No NTC on J6 = charging suspended (cold fault).
- RV-3028 footprint saga: the 08-11 preflight claimed it was mirrored; TH proved via Micro Crystal
  eval-board photos that the **original footprint was correct**; restored 08-13, U5 rerouted twice,
  rotation offset 180° verified against the JLC pink-dot preview. Lesson: trust physical
  photos/STEP over datasheet text extraction.
- RAK4630 stamp chirality verified by TH against the datasheet (USB pins in the right place).
- Fabrication Toolkit reads the field name **`FT Rotation Offset`** (not "JLCPCB Rotation
  Offset"). Offsets: RAK U3 +90°, RAK U5 180°, conn-B U1 −90°, battery module J1 180° (JST B2B-PH-K-S,
  C131337: JLCPCB's model is turned 180° against KiCad's footprint; seen in the placement preview 2026-11-16),
  Walter adapter U3 90° (as built) and C1 180° (2026-11-16: it cancels the 180° the toolkit adds to every
  `CP_Elec_*` footprint, because JLCPCB's footprint for C5246530 has plus on the same side as KiCad's; not yet
  seen in a preview). JLCPCB's zero position read from the part's EasyEDA footprint agrees with both known
  cases, U3 as built and the battery module's J1 in the preview.
- D-sub shield pads tied to GND on both connector boards (uniform shield-bond scheme).
- USB-C receptacle (drawn for 0.8 mm PCB) kept on 1.6 mm board — shell tabs solder from the top;
  maintenance-port duty only.
- MPPSET 36 k (36k5 unobtainable) → V_MPP 17.8 V; with D4's drop the panel sits ≈ 18.2 V ≈ Vmp.
- Walter has no DTR/RTS auto-reset and native USB only on its own connector → J1 recovery header
  (VIN/TX0/RX0/nRST/IO0/GND) for esptool via dongle.
- ESP32-S3 power-up glitch (~60 µs low on GPIO1–14, 17, 18) passes straight through to nRESET →
  **a Walter power-cycle reboots the RAK in the field. Not a bug; GPIO38–42 are glitch-free if a
  future rev moves nRESET.**
- Two RAK resets < 0.5 s apart = UF2 bootloader (double-tap). Space Walter resets ≥ 1 s.
- nRF52840 rev 3 (`INFO.VARIANT` = AAF0) may ship with **APPROTECT enabled** → Walter SWD sees the
  DP but AHB-AP refuses; only CTRL-AP ERASEALL opens it, after which bootloader+SoftDevice must be
  reflashed and `UICR.APPROTECT = 0x5A` written. Module-batch property — read `INFO.VARIANT` first.
- Never chip-erase the RAK in service (kills bootloader, SoftDevice, MeshCore identity/config in
  InternalFS, and UICR → REGOUT0 drops to 1.8 V on a bare core). Application-range erase only.
- **Via-in-pad (2026-10-10):** the first layouts had ~80 vias inside SMD pads (0.3/0.6 mm). An open
  via barrel (~0.11 mm³) can swallow a 0603/0805 joint's solder; all were moved out except the QFN
  thermal pads. Working rules since: vias tented (board default); dog-bone vias with the ring ≥ 0.2 mm
  from any different-net copper and the hole edge ≥ 0.2 mm from the pad opening; one via per pad end;
  ≥ 0.25 mm hole-to-hole. A 0.6 mm ring does not fit between 0.65 mm-pitch QFN pads or 0.5 mm-pitch
  USB-C rows at 0.2 mm — route out first, via further away.
- Dual-RAK adapter (`DUAL-RAK4630-FEASIBILITY.md`): feasible with zero adapter firmware —
  TS5A23157 analog muxes + 2-bit shift register clocked by "SWDCLK while nRESET low"; segmented I2C
  (second RAK gets a private bus; INA3221 visible to RAK-A only); same-channel omni + yagi bridge is
  the planned use; ERP on the yagi chain needs asymmetric TX power. Deferred: layout density study.
- Remote admin over the mesh at 2–3 hops is unreliable in practice (observed 2026-08) — one
  motivation for LTE management.

## 7. Open items

**Decided by the order (2026-10-10):** Walter adapter ordered as-is (the cheaper-MCU question is
deferred to a later rev); J3 flags fixed; RV-3028 DNP (see §1).
1. Meshnology pack's protection-board charge-current limit vs. the 2 A charger — still to confirm.
2. RTC: watch RV-3028-C7 stock (LCSC C3304278 / C3019759); hand-fit when available, or respin U5 to
   an in-stock RTC with backup switchover (Epson RX8130CE, ADI DS3231 — not verified) in rev 2.0.

**First-article inspection:**
4. Rotations: RAK U5 (RV-3028, 180°), RAK U3 (USBLC6), conn-B U1 (BQ24650), conn-A U4 (TPS63001,
   no offset field), **conn-A U5 BME280 (LGA-8, no offset field)**, all diodes (B: D1–D5; RAK: D1/D2).
5. USB-C shell tab seating on the 1.6 mm RAK adapter.
6. Hand-fit parts to source: TE 8-215570-0 headers, L717DFE09PT PCB D-subs, FCE17 bulkheads,
   Walter socket (Würth 61301411821-class), platform headers, conn-A J3, conn-B J2/J6/J7/SW1,
   Walter C1/C2 (v1.0 boards only; placed by JLCPCB from v1.2).
7. Harness pin-1 discipline when fanning the ribbon onto the D-sub cups.

**Firmware-dependent:**
8. **The Walter firmware has never run on a board.** SWD-over-D-sub, the UART link, kill sequencing and the
   LM66100 behaviour are the Walter's phase 6 (sessions on the rig) and `docs/bench.md` there; the bench tool
   here is the stopgap for SWD and provisioning.
9. Custom MeshCore build must carry per-channel INA3221 shunts (stock MeshCore applies one
   `TELEM_INA3221_SHUNT_VALUE` = 0.1 Ω to all channels — wrong for ch2/ch3 here).
10. RV-3028 TCE=1 / BSM=LSM must be written once (EEPROM) or the backup caps do nothing.
11. Heltec V3 MeshCore RS232-bridge builds default to GPIO5/6 — override to 44/43 if the V3 adapter
    is ever used.

**Predicted but unproven:**
12. I2C through the bulkhead: rise time with 1 k + ~1.2 nF at 100 kHz ("workable, drop clock if flaky").
13. SWD bit-bang ceiling through 470 R + 2.2 nF (predicted ≤ ~300 kHz; SWDIO turnaround is the tight spot). **2026-10-22: DPIDR reads clean at 125, 250 and
    500 kHz; provisioning runs at 125 kHz.**
14. Walter power-up glitch resetting the RAK (expected in production).
15. Kill-line default-ON with Walter unpowered; backfeed through 470 R when one side is dead.
16. B-board thermals on the 2 A charge spine (widened to 40 mil → predicted ~+7 °C).
17. LM66100 drop (20–90 mV) and no back-charge with USB plugged into a live Walter. **2026-10-22: back-charge
    FAILED on the unreworked board (CE on GND) — recheck after the rework.**
18. Noise floor inside the shielded assembly with charger switching and LTE bursts active vs. quiet
    (NoiseScope, through the real cavity filter) — the point of goals 2/3.
19. RTC hold-up through a kill cycle; "dead-battery dawn" recovery (precharge 200 mA vs. a booting
    Walter); ch1 common mode at cold-dawn Voc (~25 V vs. INA3221 26 V abs-max).

**For a next revision of connector board B:**
20. **The panel input never reads 0 V** (Thomas, 2026-11-15; seen on the first unit). With the panel dark or
    taken off, the pack feeds VIN backwards through L1 and the body diode of Q1, and VIN sits a diode drop
    under the pack: 3.72 V with the panel off and the pack at 4.14 V, 3.66 V in the dark at 4.12 V
    (telemetry, 14 November; ch1's bus voltage is read at VIN). D4 blocks it at J2, where a meter still
    reads nearly the same through D4's reverse leakage and nothing can be drawn. Harmless as built: the
    charger sleeps with VIN under the pack, and the night's cost through that node is estimated at well
    under 0.1 mA. But *panel voltage* on this board bottoms at *pack minus a diode* where other builds
    read 0 V in the dark. **To consider: how to get the panel input to 0 V during dark.** A bleed across
    J2 changes only what a meter shows at the terminal. ch1 cannot simply move to the J2 side of D4: D4 is
    there so that a reversed panel never reaches the INA3221's inputs (preflight 2026-08-11, F5). So it
    takes something that blocks between ch1's node and the charger's input, or between the charger and
    the pack.

**Battery module (10 boards ordered, order SMT026111665412; `BATTERY-MODULE.md` §7–§9):**
21. On arrival: the holder's solder joints (JLCPCB hand-solders BT1 on this batch) and a flat-top cell in each
    bay (contact at both ends, the height of a fitted cell): the desk check of §8 item 1, if it was not done
    before the order. J1's orientation is settled (Thomas, 2026-11-16: as drawn, cut-out wall towards the fuses); the
    polarity meter check (`BATTERY-MODULE.md` §3) still comes before the first connection.
    Then: thresholds, over-current trip, a reversed cell, the 2 A charge
    through board B and the switch-on inrush against the protector's short-circuit trip.
    For more than 20 boards in one order the holder has to change (JLCPCB's limit for hand soldering;
    candidates in `BATTERY-MODULE.md` §7, none confirmed by JLCPCB for reflow).

**Connector board B as built, first unit (Thomas, 2026-11-16):**
22. J7 carries a JST **PH** header (B2B-PH-K-S, 2.0 mm, 2 A contacts) in the holes of its EH footprint: the
    Meshnology pack's lead ends in a JST 2.0 plug. The NTC has no connector: its lead is soldered straight to
    J6's pads. The board file, the README's parts list, `BRING-UP.md` and `CURRENT-SENSE.md` ("JST-EH 3 A
    contact rating") still say EH for J7. The 2.0 A charge is exactly the PH contact rating. Which pin of the
    fitted header is plus is fixed by no file (a 2-pin header fits the holes either way round). For a next
    revision: a PH footprint at J7, or EH with the pack's lead re-terminated.

**Walter adapter v1.2 (designed 2026-11-16, `INTERCONNECT.md` *2026-11-16*):**
23. At the order: C1's plus in JLCPCB's placement preview (chamfered base corners and the silk + towards
    header B, the black mark on the can towards U3), U3's dot as on the first batch, and stock (2026-11-16:
    LM66100DCKT C2832141 217 pcs, C1 C5246530 1753 pcs; the 25 V sister C5246546 fits the same pads).
    On the first board: `BRING-UP.md` step 6 without the rework; its step 3 is the proof that USB no longer
    lifts the battery rail. The v1.0 boards still need the rework or the cable without VBUS.

## 8. Software map

| Item | Path | State |
|---|---|---|
| NoiseScope (RAK4630 SX1262 scanner, RX-only, NDJSON over Serial1@115200, UF2/SWD flashable, 8 s WDT, reports INA3221 + RTC) | `software/firmware/noisescope-rak4630` | v0.1.0, PlatformIO, pinned to MeshCore's Adafruit core fork + RadioLib commit. Per-channel shunts since 2026-10-10. |
| Walter SWD bench tool (provisions a factory RAK4630 with bootloader + S140 over the production chain; console) | `software/firmware/walter-swd-bench` | 2026-10-20. Host test passes; untried on hardware. A bench tool, not the Walter firmware. |
| software-goals.md | `software/` | Must-haves: A/B OTA with health-gated rollback, autonomous watchdog/power-cycle, power telemetry + alerts, remote console tunnel to MeshCore CLI, continuous RF health + NoiseScope on demand. Should: boot-loop detection, store-and-forward, LTE self-monitoring, enclosure environment. |
| System specification: the plan and decisions (`SYSTEM.md`), the UART link between the boxes (`LINK-PROTOCOL.md` 1.2), the signed release manifest and image descriptor (`FIRMWARE-MANIFEST.md`), reference code and fixtures, MeshMaster proposals | `software/spec/` | Written 2026-10-11. **Edited only here**; each firmware repo carries a hash-checked copy (`tools/specsync.py`). |
| Repeater firmware (MeshCore-based; roles repeater / scanner / later bridge) | repo `twinoak.meshcore.repeater-firmware` | Phases 0–3.3 merged 2026-10-18 (host-tested, both images build, never on a board; `tools/bench/` for sessions); pile 3.4 written 2026-10-20. NoiseScope lives there as the `scanner` role; the copy here stays as the original. No release key yet. |
| Walter firmware (ESP-IDF) | repo `twinoak.meshcore.walter-firmware` | Phases 0–3 merged 2026-10-15 (SWD, nRF52, flasher with the settings page, image store, updates, supervisor, modem, HTTPS, wake cycle — host-tested only); phase 4 (agent) stopped at 01; phases 5–6 written 2026-10-20. |
| Exit-node firmware + `agent-core` | repo `twinoak.meshmaster.exitnode-firmware` | `agent-core` v0.2.0 tagged; v0.3.0 closes with pile 1.6 task 24. |
| FleetManager / NightCrawler | removed 2026-10-10 | Deprecated → MeshMaster (separate repo). |

LTE providers tested: Lebara (cheapest plan works), NexCon (25 MB/month ≈ 1 €/month, good portal,
possibly business-only).

## 9. Validation plan

### A. Before the boards arrive (was: before ordering)

1. **Desk review of behaviour, not nets** (the preflights covered nets): charger/load interaction
   (termination, recharge cycling, precharge at dawn), Walter VIN drop budget at an empty pack, ch1
   common mode in winter, RTC backup, kill/backfeed paths. `CURRENT-SENSE.md` is the first of
   these; the same treatment for the A-board rail + kill circuit and the Walter power path is pending.
2. **Bench the two signal-integrity bets with real parts before paying for PCBs:** two
   FCE17-E09SM-250 bulkheads back-to-back (or one plus 1 nF caps) on the breadboard rig — I2C at
   100 kHz with 1 k pull-ups and 2.2 nF, scope the rise time; SWD bit-banged from the Walter through
   470 R + 2.2 nF, find the real clock ceiling; UART at 115200. `BENCH-BREADBOARD.md` specifies the
   rig; this needs the first Walter bring-up sketch (GPIO control of nRESET/SWD/KILL + UART passthrough).
3. Resolve the Walter-vs-cheaper-MCU question — if the Walter goes, the Walter adapter and the LTE
   D-sub map change before the order.
4. Re-run the 08-14/08-20 pre-order procedures (fresh exports, DRC, JLC preview rotations, live stock).

### B. First article (after boards arrive)

**Power-on order, expected readings and stop conditions: `hardware/pcb/BRING-UP.md`** (2026-10-17). The list
below is the checklist; that file is the procedure.

0. Incoming inspection, unpowered — rotation/polarity items (§7.4–5); ohmmeter: every rail to GND
   (3V3_LORA, VBAT/VCC/VLOAD+, WALTER_VIN), D-sub SH→GND, platform J1 fan-out 1,6,2,7,3,8,4,9,5,
   row A‖C / B‖D paralleling, adapter-to-platform grid fit.
1. Connector board B alone — bench PSU as panel (CC-limited, 18–21 V) + real LiPo or simulator +
   NTC: MCP1700 3.3 V; MPPT point ≈ 17.8 V; CC 2.0 A → CV 4.200 V → terminate ≈ 200 mA → DONE;
   CHG/DONE LEDs; NTC unplug stops charge; master switch kills all; reverse panel survives; spine
   temperature at 2 A; INA3221 offsets, sign and calibration on all three channels (needs an I2C
   master with pull-ups — B has none). Full list in `CURRENT-SENSE.md` §6.
2. Connector board A alone — VBAT_RAW 2.8–4.2 V via J2; 3V3_LORA on D-sub pin 2 at 0–500 mA,
   ripple; kill floating → ON, HIGH → OFF; JP1 forced-PWM; BME280 at 0x76 with temporary pull-ups.
3. Platform + harness — buzz every conductor through the bulkhead; 1000 pF per line to shell.
4. RAK adapter — USB-C enumerates, UF2 on double-tap, flash NoiseScope; `info` shows RTC=1; read
   `INFO.VARIANT`; set TCE/BSM; LEDs; Serial1 via J4/J5; idle/RX/TX current; RTC hold-up through a kill.
5. Walter adapter — the U3 rework first (boards of 2026-10-10); LM66100 drop; USB plugged into a live system → zero current into battery;
   reset switch; J1 header flash via dongle; socket orientation vs. silk.
6. Integration — UART both ways at 115200; nRESET pulse → one RAK reboot; SWD: DP IDCODE
   0x2BA01477 → FICR → flash → verify; I2C scope at the RAK end with INA3221 + BME280 + RTC
   answering; kill cycle with tristate rule; Walter power-cycle → observe RAK reset.
7. System/RF — assemble in the RF boxes with cavity filter; NoiseScope sweep/hist/dwell with
   charger idle vs. charging vs. LTE active; compare against the Heltec prototype's −115/−100 dBm
   pattern; multi-day solar log.

## 10. Mechanical / BOM (external)

Antenna Vinnant CC868/8-PEL 10 dBi (Høeg Teknik) · LTE antenna SR Passives 5 dBi N · LMR240 N-N
80 cm · 1" galvanised pipe 2 m + 60 mm clamps · diecast alu IP67 enclosure · Cellevia 10 W panel ·
M16 vent valve · 2× Gainta G103-IP67 RF boxes · Sysmocom CF866.5KT30 cavity filter · Meshnology
10 Ah LiPo · pigtails U.FL→SMA, N-f→SMA, SMA→SMA · Amphenol FCE17-E09SM-250 ×2, L717DFE09PT ×2 ·
Panasonic 16SEPG470M, AISHI 100 µF ×2, 10 nF ×2. Brackets (DXF/STEP/PDF, 2026-08-15) in
`hardware/brackets/`: enclosure bracket (Z-profile 41.2×37.2, two 90° bends) and solar panel
holder parts A/B (A: 338.9 mm, 70°+90°+90° bends). Total ≈ 3,250 DKK + PCBs + consumables.
