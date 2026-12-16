[← Agent network](README.md) · [Portfolio](../../README.md)

# Agent network: case studies and tooling

Detail pages for the [AI agent network](README.md). Nothing here has been built or measured on a real board yet. Every result is labeled **calculated**, **simulated**, **CAD-checked**, or **reviewed**.

## Verification tooling built in the project
| Tool | Purpose |
|---|---|
| `ee_calc.py` | engineering calculator that emits **validity warnings** when a simplification's numeric criterion is violated |
| `kicad_from_design.py` | `design.json` → KiCad schematic; parity checked against a fresh KiCad XML netlist export |
| `thermal_board.py` + `kicad_copper_raster.py` | 2-layer finite-difference thermal model on the *real* copper geometry, calibrated against datasheet θ_JA tables |
| `grid_router.py` | grid router; pre-routed RF nets act as obstacles, and isolated ground islands are healed |
| `gerber_check.py` | independent Gerber/Excellon parser that cross-checks outline, drills, paste, and copper between revisions |
| `jlc_fab.py` | KiCad BOM/position files → JLCPCB BOM/CPL with a consistency check |
| `bringup_eval.py` | evaluates bring-up measurements against pre-declared limits and against simulation (PASS / FAIL / UNDECIDED) |

## Case 1 · PILOT-01: 5 V → 3.3 V / 300 mA regulator
Gate G2 partly open (datasheet and MLCC checks), G7 completed for the bare PCB (assembly items open), G8 bring-up planned.

<img src="img/pilot-01-pcb.png" width="420" alt="PILOT-01 PCB render, 40 x 30 mm">

- **Simulation:** three LTspice iterations until the Rev C run passed all checks declared for the main electrical case ([case study](../pilot-01/README.md)).
  - Rev A failed soft-start.
  - Rev B's simulated load-step dip exceeded the 100 mV limit by 0.227 mV.
  - Rev C added an output capacitor and passed.
- **Independent review:** 0 blockers, 4 major and 14 minor findings; the responses and remaining open items are documented.
- **Thermal model:**
  - The calibrated model showed that the original **30 × 20 mm board misses the junction-temperature limit** (T_J up to 123.9 °C; 87.2–123.9 °C across all 12 scenarios).
  - I chose the fix, a 40 × 30 mm board, from options the system quantified.
  - Result: T_J 83.8–96.0 °C across 12 scenarios (*simulated*).
- **Outputs:**
  - KiCad 10: ERC 0/0, DRC 0 violations / 0 unconnected, schematic–layout parity 0.
  - Gerber X2 and Excellon files, checked by the independent parser.
  - JLCPCB BOM/CPL with LCSC part numbers.
  - A 19-quantity bring-up protocol with limits fixed *before* measurement.

## Case 2 · AUDIO-LINK-433: analog audio radio link at 433.92 MHz

<img src="img/audio-link-tx-pcb.png" width="420" alt="AUDIO-LINK-433 transmitter PCB"> <img src="img/audio-link-rx-pcb.png" width="420" alt="AUDIO-LINK-433 receiver PCB">

- **Design:**
  - Transmitter: pulse-width audio modulation, a SAW-stabilized Butler oscillator, and an output stage.
  - Receiver: 3-stage discrete LNA, Schottky envelope detector, pulse regeneration, filter DAC.
  - **Size:** 81 + 100 parts, 8 hierarchical sheets.
  - 50 Ω coplanar waveguide traces with stitching vias.
- **Simulated results:**
  - End-to-end audio SINAD 35.8 dB.
  - Receiver sensitivity ≈ −51 dBm at 0 bit errors.
  - TX output ≈ 0 dBm.
  - Oscillator loop gain |G| ≥ 1.58 across **64 tolerance corners**.
- **Debugging highlight:**
  - Transient and small-signal analyses disagreed on whether the oscillator starts.
  - Cause: LTspice silently adds a default parallel resistance to inductors in transient runs, which destroyed the quality factor of the SAW resonator model (≈ 590 Ω extra loss).
  - With the parasitic removed, the transient and the Middlebrook loop-gain method agreed.
  - The finding is now a documented rule for every RF simulation.
- **Also:** KiCad ERC 0/0, parity PASS, DRC 0 errors. The design was exported to Altium with netlist parity.
- **Open:**
  - SAW part number and footprint.
  - Replacement for a last-time-buy transistor.
  - Real inductor Q.
  - Radio regulations.

<img src="img/audio-link-tx-oscillator-ltspice.png" width="760" alt="LTspice schematic of the SAW-stabilized Butler oscillator and output stage (German annotations)">

## Case 3 · USB-3V3: workflow pilot with session-log metrics

<img src="img/usb-3v3-pcb.png" width="420" alt="USB-C to 3.3 V module PCB">

- **Autonomous trade-off:** the network rejected the LDO it had first considered because its junction temperature would reach 108 °C > 105 °C. It switched to a buck converter (TI TPS629210) and logged 20 design decisions with rationale.
- **Outputs:**
  - Schematic: ERC 0/0, parity 17/17.
  - Layout: 35 × 25 mm, DRC 0 errors.
  - Cost table for 5/10/100 units.
  - A 15-page design tutorial with 21 worked problems.
- **Honest limits:**
  - The vendor SPICE model download was blocked, so a proxy model was simulated and the stability check stays `BLOCKED`.
  - Live prices could not be fetched.

## Session-log metrics: RF project vs. USB-3V3 run

I instrumented the system with scripts that parse the session logs. The table compares the large RF project (before the efficiency rules) with the USB-3V3 run (after). The projects differ greatly in size, so this is **not a controlled A/B test**.

| Metric | Before | After |
|---|---|---|
| Context per response (median tokens) | 339k – 710k (daily medians) | **137k** (median over the whole run) |
| Tool-error rate | 7 % | **3.7 %** |
| Specialist roles actually used | few (6 calls) | **all 9** (25 starts) |
| Incomplete simulation runs | 13 of 928 | 2 of 46 |

**Still weak:** the coordinator's context (242k) is above the 150k target, and the roles rarely batch tool calls.

## What I learned
- **Verification beats generation.** The agents produce plausible circuits quickly. The value is in independent checks: netlist parity, a calibrated thermal model, and a second simulation method when two methods disagree.
- **Simulator defaults can be silent failure modes**, as the LTspice inductor parasitic showed.
- **Write the acceptance limits before the result exists.** Otherwise both people and models move the goalposts.
- **Context was the dominant cost in these projects.** The USB-3V3 run used a median of 137k context tokens per response, versus 339k–710k in the RF project; project size and workflow both differed, so this is an observation, not an isolated effect.

*The full repository (rules, agent definitions, tools, design files) is private and available on request.*
