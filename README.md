# Engineering Portfolio
**Electrical engineering · Hardware design · AI-assisted engineering · Robotics · Embedded systems**

I am an electrical engineering student interested in hardware design, AI-assisted engineering, robotics, and embedded systems. I am seeking a **Summer 2027 internship**.

> **Note:** This portfolio is continuously updated and expanded as projects progress.

This portfolio brings together three kinds of work:
- an AI agent system that takes hardware from specification to fab-ready PCB;
- my robotics work;
- reproducible studies in circuit design, measurement, and sensing.

## Featured project · AI agent network for hardware design

<img src="projects/ai-hardware-agents/img/audio-link-tx-pcb.png" width="380" alt="433 MHz transmitter PCB produced by the agent workflow" align="right">

I built a multi-agent system on Claude Code. It drives a board from a product description through requirements, simulation, KiCad schematic and layout, independent review, and Gerber/BOM output. The core design goal is **verifiability**:
- gated hand-offs with acceptance limits fixed in advance;
- one design source that feeds both simulation and CAD;
- schematic–netlist parity checks;
- a thermal model calibrated against datasheet tables;
- every result labeled as calculated, simulated, or checked.

**Results so far:**
- Three boards completed, from a 3.3 V regulator up to a 433 MHz transmitter and receiver.
- The 433 MHz oscillator shows loop gain ≥ 1.58 across 64 tolerance corners (simulated).
- An LTspice default that silently broke the RF simulation was found and documented.
- Per-response context cost fell by about 60–80 %, measured from session logs.

The agents did most of the execution. I designed the system, its rules and checks, and made the engineering decisions. No board has been measured yet. [Read the case study →](projects/ai-hardware-agents/README.md)

<br clear="right">

## Robotics project · GripperX

A mobile robot for collecting plastic litter, developed within a student team project. Its architecture connects ROS 2 navigation on a Raspberry Pi 5 with an ESP32-S3 drivetrain, four independently steered wheels, LiDAR localization, and a servo arm.

**My contribution** — electronics, wiring, demonstration recording, and training a machine-learning model for the arm.

The case study explains the hardware interfaces, the path from a navigation goal to wheel commands, and the encoder feedback path. It includes team-recorded measurements of the telemetry timing and encoder calibration. [Explore the GripperX architecture →](projects/gripperx/README.md)

## Circuit and sensing studies

| Study | Engineering focus | Result to inspect |
|---|---|---|
| [Buck-converter gate timing](projects/buck-converter/README.md) | Switching logic, PMOS/NMOS gate drive, LTspice transient analysis | Modeled dead times of **19.90 ns / 40.49 ns**, with both transitions plotted |
| [Oscilloscope probe loading](projects/analog-front-end/README.md) | Analog measurement, transfer functions, AC analysis | **9.1%** amplitude change with an unchanged pole in the selected 1× probe model |
| [Pulse-radar range estimation](projects/radar-ranging/README.md) | Signal processing, Python, controlled experiments | **94.7%** of matched-filter estimates within two samples at the highlighted test condition |

The circuit studies connect to my university lab coursework. The radar experiment uses synthetic echoes. Each page provides its assumptions, results, and reproduction steps.

## Run the studies

With **Python 3.13**, run from the repository root.

```sh
python tools/verify.py
```

This reruns the two Python experiments, checks their reference results, and verifies local documentation links. The circuit studies also include portable LTspice decks and recorded simulation results. [Reproduction guide](REPRODUCING.md)

