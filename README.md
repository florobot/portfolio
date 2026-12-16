# Engineering Portfolio
**Electrical engineering · Board design & review · AI-assisted hardware workflows**

I'm an electrical engineering student seeking a **Summer 2027 internship** in board design and review, hardware validation, or test automation.

> **Data-release note:** I am currently clarifying with ITQ which data from my project work there I may use publicly. Until that is settled, nothing from that work appears in this portfolio.

> **Work in progress:** this portfolio is updated as the projects progress.

Every result carries its evidence type: **Calculated**, **Simulated**, **CAD-checked** (ERC/DRC/parity), or **Planned**. The custom PCB designs have not yet been built or measured on a bench; that step is marked as planned wherever it appears.

---

## Projects at a glance

| Project | Goal | Key result | Evidence |
|---|---|---|---|
| **[AI agent network for electronics development](projects/ai-hardware-agents/README.md)** | Make electronics development and testing much easier: design boards, check every AI proposal with simulation, and teach me the result | Context per response down from 339–710k to 137k tokens; 3 boards through CAD checks; two design faults caught by independent checks | Simulated · CAD-checked · session-log metrics |
| **[PILOT-01 · 3.3 V sensor supply](projects/pilot-01/README.md)** | Take a regulator from requirement to a checked PCB package with every step reviewed | Two failed checks changed the design: load-step dip 100.2 → 72.9 mV, junction temperature up to 123.9 → 96.0 °C | Simulated · Calculated · CAD-checked |
| **[Buck-converter gate timing](projects/buck-converter/README.md)** | Understand break-before-make in a synchronous buck stage | Dead time **19.90 ns** (rising edge) and **40.49 ns** (falling edge) | Simulated (nominal models) |
| **[Oscilloscope probe loading](projects/analog-front-end/README.md)** | Quantify how a probe loads a high-impedance RC node | A 1× probe lowers the amplitude by **9.1 %** while the pole stays at 1.592 kHz | Calculated + Simulated |

---

## AI agent network for electronics development

<img src="projects/ai-hardware-agents/img/audio-link-tx-pcb.png" width="380" alt="CAD rendering of the 433 MHz transmitter PCB produced by the agent workflow" align="right">

**Goal:** make the whole electronics workflow, from development to testing, much easier. The network should
1. **produce electronics:** requirements, circuit, schematic, layout and fabrication data;
2. **check its own proposals:** simulations and independent reviews test what the AI suggests;
3. **teach me:** act as a mentor so that I understand this electronics well enough to work without the AI.

**Where it stands (16 Dec 2026):**

| Date | Step | Measured result |
|---|---|---|
| Oct 2026 | Schematic workflow with checks | 143-part, 8-sheet schematic: BOM matched 143/143 against a fresh export *(CAD-checked)* |
| 31 Oct – 2 Nov 2026 | Simulation role and PCB-layout role | 5 V module shrunk from 60 × 40 to 35 × 25 mm, **−63.5 % area** *(CAD-checked)* |
| 9 Dec 2026 | Efficiency rules, nine specialist roles | Median context **339–710k → 137k** tokens per response; tool errors **7 % → 3.7 %** *(session logs, not a controlled test)* |
| 16 Dec 2026 | **NEXUS 2.0**: cost-aware routing per project; local Gemma 4 | Four pilot runs passed; **no saving shown yet** (Claude +26 % cost, Codex −0.6 % input) |

**My part:** I designed the architecture, the written rules and the verification strategy, made the key design decisions, and reviewed the results. The agents (Anthropic's Claude via Claude Code, plus Codex for some tasks) did most of the drafting, simulation runs and CAD scripting.

[Full timeline, measurements and limits →](projects/ai-hardware-agents/README.md) · [Case studies →](projects/ai-hardware-agents/case-studies.md)

<br clear="right">

---

## Reproduce the studies

With **Python 3.13**, from the repository root:

```sh
python tools/verify.py
```

Expected ending:

```text
PASS analog-front-end: reference CSV reproduced
PASS analytical RC cases (unloaded pole, 1x probe pole cancellation)
PASS circuit input hashes, gate-trace crossings, and independent AC comparison
PASS 42 local links in 8 Markdown pages and 3 SVG images
INFO Fresh circuit simulations are optional: supply --ltspice PATH
Portfolio verification passed.
```

**Scope:** re-runs the probe-loading experiment and compares it with stored reference data, checks the stored LTspice results and input hashes, checks relative Markdown file links, and validates SVG structure. It does not re-run LTspice unless you pass `--ltspice PATH`, and it does not cover physical hardware. [Reproduction guide](REPRODUCING.md)
