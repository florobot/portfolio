# Engineering Portfolio
**Electrical engineering · Board design & review · AI-assisted hardware workflows · Robotics integration**

I'm an electrical engineering student seeking a **Summer 2027 internship** in board design and review, hardware validation, or robotics integration.

> **Note:** This portfolio is continuously updated and expanded as projects progress.

Labeled results on these pages carry their evidence type: **Calculated**, **Simulated**, **CAD-checked** (ERC/DRC/parity), **Historical team measurement**, or **Planned**. The custom PCB designs await bench bring-up, which is marked as planned wherever it appears. GripperX includes historical encoder and telemetry results recorded by the team on its robot.

## Start here: three paths

| If you are looking for… | Start with | What you will find |
|---|---|---|
| **Board review & debugging** | [PILOT-01 PCB review case](projects/pilot-01/README.md) → [AI hardware workflow](projects/ai-hardware-agents/README.md) | A requirement traced through review findings, design revisions, and re-checks; an RF simulation fault found and explained |
| **Hardware validation & Python** | [Reproduce the studies](#reproduce-the-studies) → [Buck-converter timing](projects/buck-converter/README.md) · [Probe loading](projects/analog-front-end/README.md) | One command re-runs the Python experiments and checks stored LTspice results, input hashes, and relative Markdown file links |
| **Robotics integration for developers** | [GripperX integration guide](projects/gripperx/INTEGRATION-GUIDE.md) → [GripperX architecture](projects/gripperx/README.md) | How a navigation goal becomes wheel motion and encoder feedback on a ROS 2 / micro-ROS robot |

---

## AI agent network for hardware design

<img src="projects/ai-hardware-agents/img/audio-link-tx-pcb.png" width="380" alt="CAD rendering of the 433 MHz transmitter PCB produced by the agent workflow" align="right">

A multi-agent system on Claude Code that takes a board from a product description through requirements, simulation, KiCad schematic and layout, independent review, and Gerber/BOM output. The design goal is **verifiability**:
- gated hand-offs with acceptance limits fixed in advance;
- one design source that feeds both simulation and CAD;
- schematic–netlist parity checks;
- every result labeled by evidence type.

**Results so far:**
- CAD checks completed on three designs: a 3.3 V regulator and a 433 MHz transmitter and receiver. Fabrication files prepared and verified for the regulator *(CAD-checked)*.
- The 433 MHz oscillator's loop-gain magnitude stayed at or above 1.58 across 64 tolerance corners *(Simulated)*.
- An LTspice default that silently broke the RF simulation was found and documented *(Simulated)*.

**My part:** I designed the workflow and its verification rules, made key design decisions such as the input range and board size, approved the fabrication-data step, and reviewed the results. The agents proposed most target values and ran most simulations and CAD scripts. [Read the case study →](projects/ai-hardware-agents/README.md) · [PILOT-01 review case →](projects/pilot-01/README.md)

<br clear="right">

## Robotics integration · GripperX

A mobile litter-collection robot built in a student team. ROS 2 navigation on a Raspberry Pi 5 drives an ESP32-S3 swerve drivetrain over micro-ROS, with LiDAR localization and a servo arm.

**My contribution:** electronics and wiring, demonstration recording, and training a machine-learning model for the arm.

- [Integration guide](projects/gripperx/INTEGRATION-GUIDE.md): follow one signal path from goal to wheel and back, with the first checks to make at each interface.
- [Architecture case study](projects/gripperx/README.md): hardware interfaces, navigation stack, and encoder-feedback rework *(team-recorded encoder and telemetry measurements)*.

## Circuit and sensing studies

| Study | Engineering focus | Result to inspect |
|---|---|---|
| [Buck-converter gate timing](projects/buck-converter/README.md) | Switching logic, PMOS/NMOS gate drive, LTspice transient analysis | Dead times of **19.90 ns** (rising PWM edge) and **40.49 ns** (falling edge) *(Simulated, nominal models)* |
| [Oscilloscope probe loading](projects/analog-front-end/README.md) | Analog measurement, transfer functions, AC analysis | The 1× probe model reduces amplitude by **9.1 %** while leaving the pole frequency unchanged *(Calculated + Simulated)* |
| [Pulse-radar range estimation](projects/radar-ranging/README.md) | Signal processing, Python, controlled experiments | At a normalized echo amplitude of 0.90, **284 of 300** matched-filter estimates (94.7 %) fell within two samples of the true delay *(Simulated, synthetic echoes)* |

The circuit studies build on university lab coursework. Each page states its assumptions, results, and limits.

## Reproduce the studies

With **Python 3.13**, from the repository root:

```sh
python tools/verify.py
```

Expected ending:

```text
PASS analog-front-end: reference CSV reproduced
PASS analytical RC cases and all 176 noiseless echo positions
PASS circuit input hashes, gate-trace crossings, and independent AC comparison
PASS 55 local links in 10 Markdown pages and 5 SVG images
INFO Fresh circuit simulations are optional: supply --ltspice PATH
Portfolio verification passed.
```

**Scope:** re-runs both Python experiments, compares them with stored reference data, checks the stored LTspice results and input hashes, checks relative Markdown file links, and validates SVG structure. It does not re-run LTspice unless you pass `--ltspice PATH`, and it does not cover physical hardware. [Reproduction guide](REPRODUCING.md)
