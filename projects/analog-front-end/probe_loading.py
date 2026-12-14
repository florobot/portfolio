"""Predict the loading of an RC node by lumped oscilloscope probe models."""

import argparse
import csv
import math
from pathlib import Path
from typing import Iterator

R_SOURCE = 100_000.0
C_SHUNT = 1e-9
CASES = (
    ("unloaded", math.inf, 0.0),
    ("1x_probe", 1e6, 100e-12),
    ("10x_probe", 10e6, 12e-12),
)


def transfer(frequency_hz: float, resistance: float, capacitance: float) -> complex:
    """Node voltage / ideal source voltage for a parallel R-C probe input."""
    return 1 / (
        1 + R_SOURCE / resistance
        + 2j * math.pi * frequency_hz * R_SOURCE * (C_SHUNT + capacitance)
    )


def predict() -> Iterator[tuple[str, str, str, str]]:
    for name, resistance, capacitance in CASES:
        dc_gain = 1 / (1 + R_SOURCE / resistance)
        effective_resistance = R_SOURCE * dc_gain
        pole_hz = 1 / (2 * math.pi * effective_resistance * (C_SHUNT + capacitance))
        gain_at_1khz = abs(transfer(1000, resistance, capacitance))
        yield (name, f"{dc_gain:.6f}", f"{pole_hz:.3f}", f"{gain_at_1khz:.6f}")


def main(output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("case", "dc_gain_v_per_v", "pole_hz", "gain_at_1khz_v_per_v"))
        writer.writerows(predict())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=Path("probe-loading-results.csv"))
    main(parser.parse_args().output)
