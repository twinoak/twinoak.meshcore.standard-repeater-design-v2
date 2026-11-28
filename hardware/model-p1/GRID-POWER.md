# Grid-powered units

*Written 2026-11-06 for the couple of sites where mains is available. These are considerations:
nothing here is decided, and nothing changes a board. Sources: `connector-board-b.kicad_pcb`, the
BQ24650 and INA3221 datasheets, `CURRENT-SENSE.md`, the Walter firmware's `interval_policy.h`,
`software/spec/LINK-PROTOCOL.md` §7–8, and the bench of 2026-10-23.*

**In short:** a 24 V DC supply on J2, in place of the panel, works with today's connector board B.
The unit stays a battery unit, and the supply only keeps the pack full. What changes is mostly what
the Walter may do with the energy, plus a few rules for installation.

## 1. What a grid unit is

The supply goes where the panel goes: J2 `PANEL_18V` → D4 → SW1 → RS2 → VIN of the BQ24650
(U1). Nothing else in the power tree changes:

- **The pack stays fitted.** The BQ24650 has no power path. The load hangs on VCC, which is the
  pack's node between RS1 and RS3. The pack carries the LTE bursts (up to 1.5 A on `WALTER_VIN`) and
  the charger refills it. The charger is not made to run the load without a pack.
- **An outage is a night without sun.** The unit runs on the pack until the grid comes back, with
  the same autonomy a panel unit has in the dark.
- **The master switch, the NTC and the telemetry work as they do with a panel.** INA3221
  channel 1 ("panel") reads the supply.

## 2. The supply

### 2.1 The window at J2: 19–25 V

| At J2 | What happens | Set by |
|---|---|---|
| below ≈ 18.5 V | U1 holds VIN at its MPPT point (17.83 V, R1/R2 = 499k/36k) by reducing the charge current. A stiff supply below it gives no charge at all. Nothing is harmed; the pack just runs down | U1 MPPSET |
| 19–20 V | works, but VIN is only ≈ 0.5 V above the MPPT point after D4 and RS2, which leaves little margin for the setpoint's tolerance | |
| **24 V** | **the choice: ≈ 6 V above the MPPT point and ≈ 2 V below the first limit** | |
| above 26 V | the inputs of U2 (INA3221) pass their **absolute maximum of 26 V**. They are channel 1's IN+/IN−, on PANEL+ and VIN. D4 drops almost nothing once charging has stopped, and D5 (SMBJ26A) does not conduct before 28.9 V, so nothing protects U2 here | **U2: the binding limit** |
| 28 V | top of U1's recommended VCC range | U1 |
| 31–33 V | U1's input overvoltage detection stops charging | U1 |
| 40 V / 50 V | D4 (SS54) and Q1 (Si4840BDY) / C1–C4 | |

A cold panel already reaches 24–25 V open circuit. A 24 V supply adds no stress the board was not
designed for.

### 2.2 What to buy, and how to install it

- **A regulated, fixed 24 V supply.** If it has a trim pot (DIN-rail units usually do), set it to
  at most 24.5 V, measured at J2.
- **Never a "24 V" battery-charging or float supply** (27.6 V, 28.8 V): those are above U2's limit.
- **At least 15 W.** 2.0 A into the pack at 4.2 V plus the load is ≈ 9 W, which is ≈ 0.4 A at
  24 V. At that current the cable's voltage drop does not matter.
- **A floating output (Class II, SELV).** The unit's GND reaches the RF boxes through the D-sub
  shells (the shield pads are tied to GND on both connector boards), and through the coax shields
  it reaches the antennas on the mast. A supply with an earthed output negative would tie mains PE
  to all of that through connector B's GND.
- **Surge.** D5 is the only surge protection on J2, as it is for the panel cable. A long cable
  from a building picks up more than a panel lead does, and it brings the building's transients
  with it. Whether a long run gets an SPD at the building end is the installer's call.
- **Where it lives.** The supply sits indoors or in an IP-rated box of its own. Its cable enters
  the enclosure where the panel lead does. Reverse polarity is survived (D4), as with the panel.

### 2.3 Other inputs

- **12 V** (a 12 V site supply, or a 12 V PoE splitter): no charge at today's MPPT point. Changing
  **R2 from 36k to 64.9k** moves the point to 10.4 V, which a 12 V supply clears by ≈ 1.2 V after
  D4. That board is then grid-only: a panel on it would be held far from its maximum-power point.
- **A panel and a supply together:** two external Schottky diodes into J2, one for each source.
  The 24 V supply wins while the grid is up, and the panel takes over when it is not. The MPPT
  point stays as it is; the extra diode puts the panel ≈ 0.4 V above Vmp, which costs a few
  percent at most. Channel 1 then cannot tell grid from sun when the charger is idle on a cold
  morning, because both read ≈ 24 V (§3.3).

## 3. The battery on a grid unit

### 3.1 It sits full

U1 terminates when the current through RS1 (pack plus load) falls below 200 mA, and starts again
50 mV under the regulation voltage. On a grid unit the pack therefore lives between 4.15 and 4.20 V
for years. That is safe, but a LiPo ages fastest when it is held full and warm, and a diecast box in
the sun is warm.

An option for grid-only units: **R3 from 499k to 475k** sets the charge voltage to 4.10 V
(VFB 2.1 V × (1 + 475/499)). The pack gives up roughly a tenth of its capacity, which only matters
during an outage. The Walter's thresholds are not affected, because `kUpperMv` (4000 mV) is below
4.10 V. It is a per-unit BOM variant: one resistor, swapped by hand.

### 3.2 The temperature window still rules

The TS divider (R5/R6 with the muRata NTC on J6) lets U1 charge only from 0.5 °C to ≈ 41 °C.
Below 0.5 °C a grid unit does not charge, grid or no grid, and runs on the pack. That is as it must
be, because a LiPo is not charged below freezing. A Danish cold spell lasts from a few days to a
couple of weeks, so a grid unit's autonomy in a cold spell is the pack's. An awake Walter (§4) must
not take the grid to mean energy.

Options, none decided:

- **Accept it.** The rule in §4.3 falls back to today's duty cycle by itself.
- **A pack heater** fed from the 24 V supply, for grid units only. It is a design of its own:
  measuring the pack's temperature, a cut-out, a fuse, and deciding what happens when it fails on.
  It is not a resistor taped to the cell.

### 3.3 What the telemetry can tell

The three INA3221 channels already say enough on a unit that has only a supply. Each row is a rule
with thresholds, with the median VBAT taken as the Walter's policy already takes it:

| Channel 1 (VIN) | Channel 2 (battery) | Means |
|---|---|---|
| ≈ the supply | charging; or ≈ 0 with VBAT at or above the recharge threshold | normal |
| ≈ the supply | not charging, VBAT a margin below the recharge threshold (e.g. under 4.10 V on a 4.20 V build) | **input present, charge suspended**: the NTC window or a charger fault |
| ≈ 0 | discharging | **grid lost** |

On a unit with both a panel and a supply (§2.3), *grid lost* and *night* read the same. Telling
them apart would need a sense line of its own, which is a board change.

## 4. What a grid unit opens up

### 4.1 Today's limits come from the battery

On a panel unit, energy shapes the Walter's life:

- It wakes, does one thing well, and sleeps (`software/spec/SYSTEM.md` §5). The check-in interval
  follows the battery: from 15 minutes to a day (`interval_policy.h`).
- An awake period is bounded: WakeGuard allows 5 minutes, or 20 after `agent wake`.
- The RAK keeps what it hears for the Walter to pull (`OBS_PULL`, LINK-PROTOCOL §7).
- The RAK allows at most one `EV_ATTENTION` per reason per hour, "because each one costs the
  battery an LTE attach" (§8).
- MeshMaster's commands wait for the next check-in.

### 4.2 With the grid up, most of that can go

- **Commands in seconds** instead of at the next check-in. The Walter stays attached, and either
  holds a connection MeshMaster can push into or polls often. MeshMaster needs that channel; today
  the agent only polls.
- **The remote console** (`software/software-goals.md` item 4) becomes interactive rather than a
  queued job.
- **Telemetry at a fine grain** (items 3 and 5): power, RF health and NoiseScope samples by the
  minute rather than by the wake.
- **Events at once.** An attention costs no attach, so the hourly limit can be relaxed while the
  Walter is awake. The RAK already pushes events to a Walter that has not announced sleep. The
  limit is the RAK's, so relaxing it is a change to the repeater firmware.
- **Updates** download without being squeezed into wake windows.
- **Packet capture** (item 10, "maybe some sort of MQTT server"), noted only:
  - it is mesh data over LTE, which the purpose excludes today ("management only",
    `PROJECT-KNOWLEDGE.md` §2);
  - it needs a link message the protocol does not have (`OBS_PULL` carries verified adverts only);
  - its data volume has to be weighed against the SIM's plan.

  MeshCore 1.18.0 calls the virtual `Dispatcher::logRxRaw` for every received frame, so the RAK's
  part would be small. Whether it makes sense at all is open.
- **A second radio** (`DUAL-RAK4630-FEASIBILITY.md`) costs no autonomy worth counting while the
  grid is up.

### 4.3 How "awake" would be decided

One proposal, deterministic and built from what already exists:

- **A per-unit setting,** `power.source = panel | grid`. It is set at provisioning and kept in
  MeshMaster's configuration. A unit is never *detected* as grid-powered.
- **The Walter stays awake only while `power.source = grid` and the battery band is `plenty`**:
  above `kUpperMv` (4000 mV) with the existing 60 mV hysteresis, or charging steadily. In every
  other band it runs today's duty cycle, unchanged.

The fallbacks come with the rule. In an outage or a cold spell the unit stays awake while the pack
drains from full to 4.0 V. That is roughly the top fifth of the pack: a day or two at an awake
unit's draw. From there it behaves as a panel unit, with about four fifths of the pack left.

What it touches in the spec:

- SYSTEM §5's duty cycle gets a second mode.
- The WakeGuard bound applies to panel units, and to grid units outside `plenty`.
- An awake Walter simply does not send `SLEEP_NOTICE`.
- S-7 (never both at once) stays.
- The awake mode by itself needs no change to the link protocol.

## 5. RF: an awake Walter transmits more

The design keeps LTE transmissions rare, and an awake unit makes them frequent. TDC's LTE-M at the
bench was on band 20 (2026-10-23), whose uplink is 832–862 MHz: a few megahertz under the 868 MHz
band the repeater listens in. Each LTE transmission is a moment when the LoRa receiver may be
desensitised.

- **Measure before relying on it:** NoiseScope with the Walter attached and sending at an awake
  unit's rate. Step 7 (System/RF) of `PROJECT-KNOWLEDGE.md` §9 B already lists "LTE active".
- **Traffic is what costs.** An attached modem that is idle transmits little, so uploads should be
  batched rather than streamed.
- **Another band.** If the operator offers LTE-M on another band at a site, locking the modem to
  it is a setting, not a board change.

## 6. Open, and whose

1. **Which sites, and their supply** (24 V, fixed, floating, ≥ 15 W; R2 → 64.9k where only 12 V
   exists): Thomas.
2. **The 4.10 V variant** for grid-only units (R3 → 475k): Thomas.
3. **A pack heater:** later, as a design of its own, if autonomy in a cold spell turns out to
   matter.
4. **The awake mode** (§4.3), when a grid site is real. It needs:
   - the setting, the rule and the duty cycle's second mode, as a Walter firmware pile;
   - a MeshMaster configuration key;
   - the attention limit, as a repeater-firmware change.
5. **Packet capture:** open. It needs a decision on "management only", a data budget against the
   SIM plan, and §5's measurement first.
6. **The RF measurement** of §5: with first-article validation, before item 4 is relied on.
