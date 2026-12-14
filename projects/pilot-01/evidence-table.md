[← PILOT-01 case](README.md)

# PILOT-01 | Evidence table

Paths refer to files in the private design repository (available on request). Electrical sweep values below use the final BOM run unless a row names an earlier revision.

| Claim | Value | Label | Source file | Notes |
|---|---|---|---|---|
| Design requirements and approved input range | 4.75–5.5 V input, 3.3 V ±3% output at 25 °C (model ran at 27 °C), 0–300 mA load | Planned | `requirements.md` | Accuracy requires at least 4.3 V at the regulator input. |
| Rev A startup | Threshold crossing unavailable | Simulated | `sim/runs-revA/20261206T211155Z-80caac1d/check-report.md` | The run reports a blocked startup measurement. |
| Rev B startup after bypass-capacitor change | Startup passed | Simulated | `DOSSIER.md`, `sim/runs-revB/20261206T211214Z-e57995a5/check-report.md` | Design change: bypass capacitor 10 nF → 1 nF. |
| Rev B → C load-step dip | 100.227 → 72.920 mV worst case | Simulated | `sim/runs-revB/20261206T211214Z-e57995a5/check-report.md`, `sim/runs-revC/20261206T211254Z-0aa44e7f/check-report.md`, `DOSSIER.md` | Second output capacitor added. Both runs use the earlier input range and a 100 mV limit. |
| Final regulator input minimum | 4.39612 V | Simulated | `sim/runs-bomB/20261207T135022Z-2f07b74c/check-report.md` | Minimum sampled value in the input check window. |
| Final output voltage at the sampled no-load (2.9 ms) and full-load (4.9 ms) times | 3.28577–3.30102 V | Simulated | `sim/runs-bomB/20261207T135022Z-2f07b74c/check-report.md` | Extremes across no-load and full-load readings. |
| Final load application / release | 72.673 mV maximum dip / 44.602 mV maximum overshoot | Simulated | `sim/runs-bomB/20261207T135022Z-2f07b74c/check-report.md` | Rounded from the final electrical sweep. |
| Final startup | 1.743–1.790 ms | Simulated | `sim/runs-bomB/20261207T135022Z-2f07b74c/check-report.md` | Time from simulation start to the first rising crossing of 3.2 V, with a 1 ms input ramp; rounded. |
| Regulator power used in thermal model | 0.626 W | Calculated | `reviews/response.md`, `thermal/thermal-report.md` | Includes regulator ground-pin current. |
| Junction temperature, Rev C → D | 87.2–123.9 °C → 83.8–96.0 °C | Simulated | `thermal/rev-c-30x20/thermal-report.md`, `thermal/thermal-report.md` | Regulator and input diode dissipating power, 40 °C ambient, 12 scenarios per board. |
| Schematic electrical rules and exported netlist | 0 errors, 0 warnings, parity passed | CAD-checked | `kicad/reports/final-verify.txt`, `reviews/response.md` | Checked pin-to-net connectivity and values. Symbol pin typing limits ERC coverage. |
| Layout Rev D | 0 rule violations, 0 unconnected items, 0 schematic-parity findings | CAD-checked | `fab/rev-d/drc-g7.json` | Native board report against project rules. |
| Fabrication outline | 40 × 30 mm | CAD-checked | `fab/rev-d/gerber-check.json` | Independent parser checked the exported outline and drill data. |
| Physical verification | Planned / not yet measured | Planned | `bringup/BRINGUP-PLAN.md` | Load-step traces and package temperature rise are outstanding. |
