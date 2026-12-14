"""Compare two delay estimators on paired, synthetic single-pulse echoes."""

import argparse
import csv
import math
import random
from pathlib import Path
from typing import Sequence

C = 299_792_458.0
SAMPLE_RATE = 400e6
RECORD_LENGTH = 192
NOISE_STD = 0.45
TRIALS = 300
AMPLITUDES = (0.55, 0.9, 1.4, 2.0)
SEED = 2027
PULSE = tuple(
    (1 - (i / 3) ** 2) * math.exp(-0.5 * (i / 3) ** 2)
    for i in range(-8, 9)
)
CENTER = len(PULSE) // 2
BIN_M = C / (2 * SAMPLE_RATE)


def estimate_delays(samples: Sequence[float]) -> tuple[int, int]:
    """Return pulse centers from a common window where the full pulse fits."""
    if len(samples) < len(PULSE):
        raise ValueError("The receive record must contain at least one full pulse.")
    starts = range(len(samples) - len(PULSE) + 1)
    raw_peak = max(starts, key=lambda start: samples[start + CENTER])
    correlated_peak = max(starts, key=lambda start: sum(
        value * samples[start + offset] for offset, value in enumerate(PULSE)
    ))
    return raw_peak + CENTER, correlated_peak + CENTER


def simulate_echo(
    rng: random.Random, amplitude: float, delay: int, noise_std: float
) -> list[float]:
    """Insert a centered pulse into independent additive Gaussian noise."""
    if not CENTER <= delay < RECORD_LENGTH - CENTER:
        raise ValueError("The full pulse must fit inside the receive record.")
    if noise_std < 0:
        raise ValueError("Noise standard deviation must be nonnegative.")
    samples = [rng.gauss(0, noise_std) for _ in range(RECORD_LENGTH)]
    for offset, value in enumerate(PULSE, start=delay - CENTER):
        samples[offset] += amplitude * value
    return samples


def evaluate() -> list[dict[str, object]]:
    """Use identical targets and noise across methods and amplitude settings."""
    results = []
    for amplitude in AMPLITUDES:
        rng = random.Random(SEED)
        errors: dict[str, list[int]] = {"raw_peak": [], "matched_filter": []}
        for _ in range(TRIALS):
            delay = rng.randrange(28, 160)
            samples = simulate_echo(rng, amplitude, delay, NOISE_STD)
            for name, estimate in zip(errors, estimate_delays(samples)):
                errors[name].append(abs(estimate - delay))
        for name, bins in errors.items():
            results.append({
                "echo_amplitude": amplitude,
                "method": name,
                "trials": TRIALS,
                "within_two_bins": sum(error <= 2 for error in bins),
                "rmse_m": f"{BIN_M * math.sqrt(sum(error ** 2 for error in bins) / TRIALS):.3f}",
            })
    return results


def main(output: Path) -> None:
    rows = evaluate()
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=Path("radar-results.csv"))
    main(parser.parse_args().output)
