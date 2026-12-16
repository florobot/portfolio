[← Portfolio](../../README.md)

# PILOT-01 | PCB review of a sensor supply

> **Goal:** take a 3.3 V / 300 mA sensor-supply regulator from requirement to a checked PCB fabrication package, with every step independently reviewed.
> **Result:** two failed checks changed the design: a second output capacitor (load-step dip 100.2 → 72.9 mV against a 100 mV limit) and a larger board (junction temperature up to 123.9 °C → at most 96.0 °C).
> **Evidence:** Simulated · Calculated · CAD-checked. Not yet measured on hardware.

**Bench testing is pending; nothing on this page has been measured on hardware.** The project followed a sensor-board regulator from its first circuit simulation through a checked PCB fabrication package. Two design decisions came directly from failed checks: an added output capacitor brought the simulated voltage dip within the 100 mV limit, and a larger board reduced the modeled junction temperature. Source paths refer to files in the private design repository (available on request). [Evidence table](evidence-table.md) · [AI hardware workflow](../ai-hardware-agents/README.md)

## What the supply had to deliver

**Planned.** The sensor rail had to stay at 3.3 V ±3% (at 25 °C; the simulation model ran at 27 °C) from no load to 300 mA. Applying or removing that load could disturb the output by at most 100 mV. At full load, with 5.5 V at the connector and 40 °C ambient, the regulator junction had to stay at or below 100 °C. Source: `requirements.md`.

## Why the circuit changed from Rev A to Rev C

**Simulated.** In Rev A the output rose too slowly for the startup check to record a threshold crossing. Reducing the bypass capacitor from 10 nF to 1 nF fixed startup in Rev B. A different check then failed: the worst load-step dip was 100.227 mV. Rev C added a second output capacitor and retained the original acceptance limit. Repeating the same sweep reduced the worst dip to 72.920 mV. Sources: `DOSSIER.md`, `sim/runs-revA/20261206T211155Z-80caac1d/check-report.md`, `sim/runs-revB/20261206T211214Z-e57995a5/check-report.md`, `sim/runs-revC/20261206T211254Z-0aa44e7f/check-report.md`.

The independent review found a condition that checking the output alone would miss. **Simulated:** at 4.5 V at the connector, the model gave 4.157 V at the regulator input. **Calculated:** a worst-case diode-drop estimate gave about 4.12 V. Both fell below the 4.3 V datasheet condition for output accuracy. **Planned.** The approved input range became 4.75–5.5 V. **Simulated.** In the final electrical sweep the regulator input stayed above 4.396 V in the checked window. Sources: `reviews/response.md`, `requirements.md`, `sim/runs-bomB/20261207T135022Z-2f07b74c/check-report.md`.

## Why layout Rev D needed more board area

**Calculated.** Review raised the regulator loss estimate to 0.626 W after accounting for its ground-pin current. The datasheet thermal resistance came from a larger test board. The layout gained top-side ground copper, direct connections to the regulator ground pins and additional stitching vias. Source: `reviews/response.md`.

**Simulated.** A steady-state thermal model in still air, calibrated against the datasheet and run on the actual copper geometry, still predicted up to 123.9 °C on the 30 × 20 mm Rev C board. The design owner chose a 40 × 30 mm board to preserve the rated load. On Rev D the nine scenarios with fixed still-air heat-transfer coefficients (10–20 W/(m²·K)) predicted **86.1–96.0 °C**; all 12 scenarios, including three fitted coefficients the documentation rates as implausible for still air, span 83.8–96.0 °C. The modeled margin to the limit is 4.0 °C either way. Sources: `thermal/README.md`, `thermal/rev-c-30x20/thermal-report.md`, `thermal/thermal-report.md`.

![Top copper and component placement on the revised regulator board](pilot01_3v3-top-zoom.png)

*CAD-checked. Rev D top-side fabrication view. The input diode is on the left, the regulator is in the center, and the output capacitors sit beside the output connector. Source: `fab/rev-d/pilot01_3v3-top-zoom.png`.*

## What the re-check established

**CAD-checked.** Schematic ERC recorded 0 errors and 0 warnings. The exported schematic netlist matched the design. On layout Rev D the board report recorded 0 design-rule violations, 0 unconnected items, and the PCB netlist matched the schematic. A separate Gerber and drill parser confirmed the board outline. Electrical pin types still limit what ERC can detect. Sources: `kicad/reports/final-verify.txt`, `fab/rev-d/drc-g7.json`, `fab/rev-d/gerber-check.json`, `reviews/response.md`.

**Planned.** Bench work starts with polarity and current-limited power-up. The decisive comparisons are the regulator input at minimum supply and full load, an oscilloscope trace at the output capacitor during a load step, and the package-top temperature rise in still air. The bring-up plan specifies how to interpret that surface measurement against the junction-temperature limit. Assembly rotation and LED polarity also remain open. Sources: `bringup/BRINGUP-PLAN.md`, `fab/rev-d/G7-REPORT.md`, `DOSSIER.md`.

[Evidence table](evidence-table.md) · [Back to the portfolio](../../README.md)
