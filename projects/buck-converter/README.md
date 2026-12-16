[← Portfolio](../../README.md)

# Buck-converter gate timing
**Power electronics · Switching logic · LTspice**

> **Goal:** understand how cross-coupled logic creates a break-before-make interval in a synchronous buck converter.
> **Result:** dead time of **19.90 ns** at the rising and **40.49 ns** at the falling PWM edge.
> **Evidence:** Simulated (LTspice, nominal models).

This study examines how cross-coupled logic creates a break-before-make interval in a synchronous buck converter. It connects to a university voltage-converter lab, which uses a supplied power-stage board and introduces analog and digital regulation.

## Model and method

| Parameter | Value |
|---|---:|
| Power supply and logic level | 5 V |
| PWM frequency and duty cycle | 50 kHz, 50% |
| Output inductor and capacitor | 100 µH, 47 µF |
| Load | 10 Ω |
| Gate propagation-delay parameter | 9 ns |
| Gate-drive threshold used for timing | 1.5 V |

A high-side PMOS and low-side NMOS switch the output node. The cross-coupled logic creates a delay between the outgoing and incoming gate drives. Timing is evaluated at a fixed threshold on **PMOS source-to-gate voltage** and **NMOS gate-to-source voltage**, so both traces use a positive turn-on convention.

![LTspice gate-drive traces for both PWM transitions with the threshold-based dead-time intervals shaded](gate-transition.svg)

## Results

| Measurement | LTspice 24.1.8 result |
|---|---:|
| Dead time at the selected rising PWM edge | **19.90 ns** |
| Dead time at the selected falling PWM edge | **40.49 ns** |
| Peak of the lower of the two gate-drive voltages, 20–40 µs | **7.79 mV** |

Different paths through the logic network produce different delays on the two edges. Checking both directions exposes that asymmetry.

The third measurement is the maximum of `min(VSG_P, VGS_N)` over one PWM period. It remains below the selected 1.5 V threshold, supporting the threshold-overlap check for this nominal model. Device-current overlap, hardware propagation delay, and tolerance behavior require further characterization.

The short transient focuses on switching transitions. Output regulation and steady-state converter efficiency are outside the simulated scope.

## Reproduce

Open [buck-deadtime.cir](buck-deadtime.cir) in LTspice with [buck-fets.lib](buck-fets.lib) beside it, run the simulation, and inspect the SPICE Error Log. The three `.meas` statements define the reported quantities. [LTspice download and documentation](https://www.analog.com/en/resources/design-tools-and-calculators/LTspice-simulator.html)

The [recorded results](simulation-results.json) identify the engine, input hashes, and measurement values. The [waveform extract](gate-transitions.csv) contains the two windows plotted above. [Automated reproduction](../../REPRODUCING.md)

*Prepared with Codex assistance from lab-preparation models. Results are nominal simulations using generic MOSFET models.*

[Back to the portfolio](../../README.md)
