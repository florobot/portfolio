[← Portfolio](../../README.md)

# AI agent network for electronics development
**October – December 2026 · personal project · Claude Code, Codex, LTspice, KiCad 10, Python**

## Goal

Make electronics development and testing much easier. The network is meant to do three things at once:

1. **Produce electronics:** take a product description through requirements, circuit, schematic, PCB layout and fabrication data.
2. **Check its own proposals:** simulations and independent reviews test what the AI suggests, so a plausible circuit is not accepted on trust.
3. **Teach me:** work as a mentor that explains each design with real formulas and numbers, so that I understand this electronics and can later work without the AI.

> **Authorship, stated plainly.** The agents (Anthropic's Claude via Claude Code, plus Codex for some tasks) did most of the drafting, simulation runs and CAD scripting. **My part:** the system architecture and role split, the written rules and gate contracts, the verification strategy, the key requirement and trade-off decisions (for PILOT-01: input range, board size, release of the fabrication-data step), and reviewing the results.
>
> Nothing shown here has been built or measured on a real board yet. Every result is labeled **calculated**, **simulated**, **CAD-checked**, or **reviewed**.

## How the network changed over time

| Date | What changed | Measured or checked result | Evidence |
|---|---|---|---|
| Oct 2026 | Coordinator with four roles (researcher, schematic designer, simulation analyst, reviewer) for KiCad schematics | 143-part, 8-sheet hierarchical schematic: BOM matched 143/143 against a fresh KiCad export, 0 ERC errors | CAD-checked |
| 31 Oct 2026 | Simulation role: LTspice/ngspice runner with automatic evaluation of measurements and hashed raw data | 31 software tests passed; a deliberately violated limit was reported as FAIL | Tested |
| 1–2 Nov 2026 | PCB-layout role | 5 V module shrunk from 60 × 40 mm to 35 × 25 mm (**−63.5 % area**); native DRC clean; independent review closed | CAD-checked |
| Nov – early Dec 2026 | RF project AUDIO-LINK-433 | Oscillator loop gain ≥ 1.58 over 64 tolerance corners; an LTspice default that silently broke the RF simulation was found | Simulated |
| 4–6 Dec 2026 | NEXUS control deck (live view of agents and token use), engineering handbook with validity criteria for every simplification, gated product flow G0–G8 | Every hand-off is a written contract with acceptance limits fixed in advance | Process |
| 6–7 Dec 2026 | PILOT-01 run through the gates | Load-step dip 100.2 → 72.9 mV; board enlarged after the thermal model showed T_J up to 123.9 °C | Simulated |
| 9 Dec 2026 | Efficiency rules, nine specialist roles with playbooks and case logs | Median context per response **339–710k → 137k** tokens; tool errors **7 % → 3.7 %** | Session logs, not a controlled test |
| **16 Dec 2026** | **NEXUS 2.0:** each task is routed to a model by expected total cost, including review, rework and follow-up risk; a step counts only after an independent check; reopening a step marks dependent steps stale. **Gemma 4** (12B, local) added as a local assistant that proposes tasks. | 13 integration tests with simulated answers, no production model calls. First Gemma pilot: 4 of 4 runs passed, **no saving shown** (Claude +26 % cost, Codex −0.6 % input) | Tested, pilot (n = 1 per cell) |

## Headline measurements

| Question | Result | Evidence |
|---|---|---|
| Does the independent check catch real errors? | PILOT-01 review: 0 blockers, 4 major, 14 minor findings. The thermal model showed the original 30 × 20 mm board missing its junction limit; the 40 × 30 mm board gives 83.8–96.0 °C | Simulated |
| Do simulation and CAD agree? | PILOT-01: ERC 0/0, DRC 0 violations, schematic–layout parity 0 findings, Gerber outline confirmed by an independent parser. USB-3V3: ERC 0/0, parity 17/17, DRC 0 errors | CAD-checked |
| Can the network find subtle simulation faults? | Transient and small-signal analyses disagreed on oscillator start-up. Cause: LTspice adds a default parallel resistance to inductors in transient runs (≈ 590 Ω extra loss on the SAW model). After removal both methods agreed | Simulated |
| Is it getting cheaper to run? | Median context per response fell from 339–710k to 137k tokens; the USB-3V3 run used all nine roles (25 starts) | Session logs |
| Does the local Gemma 4 save tokens? | **Not shown.** One task, four runs. The hand-off already contained the finished answer, so the test shows that the connection works, not that it saves anything | Pilot |
| Does the mentor role work? | Output exists (a 15-page tutorial with 21 worked problems for USB-3V3). **Learning gain is not measured.** | Not measured |

## Open points

- No board has been built or measured yet. The next step is to build PILOT-01 or USB-3V3 at JLCPCB and close the bring-up gate with real measurements.
- The token-saving test for Gemma 4 (it only condenses context, the cloud agent answers) is prepared but not yet run. The cost weights in the router are set assumptions until enough completed tasks have been recorded.
- The before/after metrics compare projects of different size. They are observations, not a controlled A/B test.

## Architecture in brief

- **Coordinator plus nine specialist roles,** at most two running in parallel, each in a fresh context.
- **Gated flow G0–G8:** requirements → architecture → part selection → frozen design → simulation → schematic → layout → fabrication data → bring-up plan.
- **One design source** generates the LTspice netlist, the KiCad schematic and the PCB; parity checks confirm they match.
- **Evidence discipline:** every claim carries its evidence type, ERC/DRC passes are never treated as proof of function, and unverifiable items stay `BLOCKED` or `OPEN`.

[Case studies and verification tooling →](case-studies.md) · [PILOT-01 review case →](../pilot-01/README.md)

*The full repository (rules, agent definitions, tools, design files) is private and available on request.*
