[← Portfolio](../../README.md)

# Oscilloscope probe loading
**Analog measurement · Circuit modeling · Python and LTspice**

> **Goal:** quantify how a scope probe loads a high-impedance RC node.
> **Result:** a 1× probe lowers the amplitude by **9.1 %** while the pole stays at 1.592 kHz; a 10× probe causes about 1.0 %.
> **Evidence:** Calculated + Simulated.

A scope probe becomes part of the circuit it measures. This study quantifies that loading at a high-impedance RC node and shows how an unchanged pole can coexist with a substantial amplitude error. It builds on measurement topics from a university analog electronics lab.

## Model and method

An ideal source drives a **100 kΩ series resistor** and a **1 nF shunt capacitor**. Each probe adds an input resistance and capacitance across the capacitor.

![RC low-pass with probe resistance and capacitance connected across the output](probe-equivalent.svg)

For probe resistance `Rp` and capacitance `Cp`, the transfer function is

```text
H(s) = 1 / [1 + R/Rp + sR(C + Cp)]

DC gain       = Rp / (R + Rp)
Pole frequency = 1 / [2π(R || Rp)(C + Cp)]
```

The selected 1× and 10× parameters are illustrative lumped probe models. The output voltage is referred to the circuit node, including any scope attenuation correction.

## Results

| Probe model | DC gain (V/V) | Pole (Hz) | Gain at 1 kHz (V/V) |
|---|---:|---:|---:|
| Unloaded | 1.000000 | 1591.549 | 0.846733 |
| 1× · 1 MΩ, 100 pF | 0.909091 | 1591.549 | 0.769757 |
| 10× · 10 MΩ, 12 pF | 0.990099 | 1588.404 | 0.837880 |

![Frequency response showing the unloaded circuit and two probe loads](frequency-response.svg)

The 1× parameters compensate exactly in the RC time constant, preserving the pole at **1.592 kHz**. The amplitude still falls by **9.1%**. For the 10× model, the relative amplitude error at 1 kHz is about **1.0%**.

Python evaluates the closed-form transfer function. An independent LTspice AC run agrees at 1 kHz within **1 µV/V** after converting the log values from dB. On a bench, interpreting this comparison requires the actual probe specifications, attenuation setting, source impedance, and component values.

## Reproduce

From the repository root, run

```sh
python projects/analog-front-end/probe_loading.py probe-loading-results.csv
```

Compare the generated file with the [reference results](probe-loading-results.csv). Run [probe-loading.cir](probe-loading.cir) in LTspice for the AC cross-check. The [recorded simulation results](simulation-results.json) include the input hash and the three simulated AC gains. [Automated reproduction](../../REPRODUCING.md)

*Codex-assisted model study. The reported values describe the selected idealized circuit and probe parameters.*

[Back to the portfolio](../../README.md)
