[← Portfolio](../../README.md)

# Pulse-radar range estimation
**Signal processing · Python · Synthetic-data evaluation**

A known pulse shape provides more information about echo delay than a single noisy sample. This experiment compares peak picking with matched filtering using the same synthetic receive records for both methods.

## Experiment design

| Quantity | Setting |
|---|---|
| Signal | One positive-amplitude pulse with a known, sampled shape |
| Receive record | 192 samples at 400 MS/s |
| Pulse | 17-sample Ricker wavelet |
| Noise | Independent Gaussian samples, standard deviation 0.45 |
| Echo amplitudes | 0.55, 0.9, 1.4, 2.0 in normalized units |
| Evaluation | 300 paired trials at each amplitude, fixed seed 2027 |
| Error tolerance | Within ±2 samples, about ±0.749 m |

Both methods search the same valid pulse-center interval. The baseline selects the largest positive sample. The matched filter selects the alignment with the highest pulse correlation.

Range is derived from the round-trip delay using `R = cτ/2`. At 400 MS/s, the range sampling increment is **0.375 m**. Pulse width and bandwidth also affect how well nearby targets can be resolved.

## Results

![Within-two-sample rate and range RMSE for raw peak picking and matched filtering](ranging-accuracy.svg)

At amplitude **0.9**, the matched filter places **284/300 estimates (94.7%)** within the tolerance. Peak picking reaches **151/300 (50.3%)**. Range RMSE falls from **16.67 m to 4.09 m**.

| Echo amplitude | Peak picking within ±2 samples | Matched filter within ±2 samples | Peak RMSE (m) | Matched-filter RMSE (m) |
|---|---:|---:|---:|---:|
| 0.55 | 70/300 | 177/300 | 20.897 | 14.823 |
| 0.90 | 151/300 | 284/300 | 16.666 | 4.091 |
| 1.40 | 266/300 | 300/300 | 7.639 | 0.110 |
| 2.00 | 298/300 | 300/300 | 1.890 | 0.048 |

The two metrics expose different behavior. The tolerance count measures how often the estimate stays near the true echo. RMSE remains sensitive to occasional large errors. The paired experiment holds the noise realizations and target positions constant between methods.

## Reproduce

With Python 3.13, run from the repository root.

```sh
python projects/radar-ranging/radar.py radar-results.csv
```

The program uses the standard library. Compare the output with the [reference CSV](radar-results.csv), or use the [repository verification command](../../REPRODUCING.md). Verification includes noiseless echoes at both boundaries of the search window.

This model assumes an echo is present and its pulse shape is known. False-alarm evaluation requires noise-only trials and a detection threshold. Multiple reflectors, Doppler, waveform mismatch, and measured sensor data would extend the experiment.

*Codex-assisted study inspired by automotive sensing coursework, using synthetic data.* [MIT matched-filter receiver notes](https://ocw.mit.edu/courses/6-661-receivers-antennas-and-signals-spring-2003/ab61e474d94704d2ca85b0a3a89a45b0_lecture20.pdf)

[Back to the portfolio](../../README.md)
