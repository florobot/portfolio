"""Rebuild the scientific SVG figures from recorded data and the probe model."""

import csv
import importlib.util
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
BLUE, TEAL, GRAY = "#3157c8", "#087f78", "#758295"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.titlesize": 14,
    "axes.labelcolor": "#334155", "text.color": "#17283f",
    "xtick.color": "#526078", "ytick.color": "#526078",
    "axes.edgecolor": "#d5dce6", "axes.spines.top": False,
    "axes.spines.right": False, "grid.color": "#e5eaf0",
    "axes.axisbelow": True, "svg.fonttype": "path",
    "svg.hashsalt": "engineering-portfolio",
})


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def save(fig, path, title):
    fig.savefig(path, format="svg", facecolor="white",
                metadata={"Date": None, "Title": title,
                          "Creator": "tools/plot_results.py / Matplotlib"})
    svg = "\n".join(line.rstrip() for line in path.read_text(encoding="utf-8").splitlines()) + "\n"
    path.write_text(svg, encoding="utf-8", newline="\n")
    plt.close(fig)
    print(path.relative_to(ROOT))


def radar_figure():
    source = ROOT / "projects/radar-ranging"
    records = rows(source / "radar-results.csv")
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6), layout="constrained")
    for name, label, color, marker in (
        ("raw_peak", "Peak picking", GRAY, "o"),
        ("matched_filter", "Matched filter", BLUE, "s"),
    ):
        subset = [row for row in records if row["method"] == name]
        x = [float(row["echo_amplitude"]) for row in subset]
        rate = [100 * int(row["within_two_bins"]) / int(row["trials"]) for row in subset]
        rmse = [float(row["rmse_m"]) for row in subset]
        axes[0].plot(x, rate, color=color, marker=marker, lw=2.2, label=label)
        axes[1].plot(x, rmse, color=color, marker=marker, lw=2.2, label=label)
    for ax in axes:
        ax.set(xlabel="Echo amplitude (normalized)", xticks=[0.55, 0.9, 1.4, 2.0])
        ax.grid(axis="y", alpha=0.9)
        ax.axvline(0.9, ls=":", color="#b5bfcc", zorder=0)
    axes[0].set(title="Near-target estimates", ylabel="Within ±2 samples (%)", ylim=(0, 108))
    axes[1].set(title="Range error", ylabel="RMSE (m)", ylim=(0, 23))
    axes[0].annotate("94.7%", (0.9, 94.67), xytext=(8, -17),
                     textcoords="offset points", color=BLUE, weight="bold")
    axes[0].annotate("50.3%", (0.9, 50.33), xytext=(8, -20),
                     textcoords="offset points", color="#526078", weight="bold")
    axes[0].legend(loc="lower right", frameon=False)
    fig.suptitle("Known-pulse ranging in Gaussian noise", fontsize=17, weight="bold")
    save(fig, source / "ranging-accuracy.svg", "Paired synthetic radar ranging: 300 trials per amplitude")


def probe_figure():
    source = ROOT / "projects/analog-front-end"
    spec = importlib.util.spec_from_file_location("probe_loading", source / "probe_loading.py")
    model = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model)
    x = [10 ** (1 + 4 * i / 400) for i in range(401)]
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6), layout="constrained")
    styles = (
        ("Unloaded", GRAY, "-"),
        ("1× probe", BLUE, "-"),
        ("10× probe", TEAL, "--"),
    )
    for (_, resistance, capacitance), (label, color, linestyle) in zip(model.CASES, styles):
        gains = [abs(model.transfer(f, resistance, capacitance)) for f in x]
        axes[0].semilogx(x, [20 * math.log10(gain) for gain in gains],
                        color=color, ls=linestyle, lw=2, label=label)
        if math.isfinite(resistance):
            errors = [100 * (gain / abs(model.transfer(f, math.inf, 0)) - 1)
                      for f, gain in zip(x, gains)]
            axes[1].semilogx(x, errors, color=color, ls=linestyle, lw=2, label=label)
    for ax in axes:
        ax.set(xlabel="Frequency (Hz)", xlim=(10, 100_000))
        ax.grid(alpha=0.9)
        ax.axvline(1000, color="#b5bfcc", ls=":", zorder=0)
    axes[0].set(title="Node transfer function", ylabel="Gain (dB)", ylim=(-40, 2))
    axes[1].set(title="Loading relative to unloaded node", ylabel="Amplitude change (%)", ylim=(-11, 1))
    axes[0].legend(frameon=False, loc="lower left")
    axes[1].legend(frameon=False, loc="center left")
    fig.suptitle("A preserved pole can still hide amplitude error", fontsize=17, weight="bold")
    save(fig, source / "frequency-response.svg", "Analytical frequency response of three lumped probe models")


def buck_figure():
    source = ROOT / "projects/buck-converter"
    records = rows(source / "gate-transitions.csv")
    result = json.loads((source / "simulation-results.json").read_text(encoding="utf-8"))
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6), layout="constrained")
    for ax, edge, origin in zip(axes, ("rising", "falling"), (21e-6, 31e-6)):
        subset = [row for row in records if row["pwm_edge"] == edge]
        time = [(float(row["time_s"]) - origin) * 1e9 for row in subset]
        ax.plot(time, [float(row["pmos_vsg_v"]) for row in subset],
                color=BLUE, lw=2.1, label="PMOS source-to-gate")
        ax.plot(time, [float(row["nmos_vgs_v"]) for row in subset],
                color=TEAL, lw=2.1, label="NMOS gate-to-source")
        ax.axhline(1.5, color=GRAY, lw=1.1, ls="--")
        interval = result["crossings_s"][edge]
        ax.axvspan((interval["off"] - origin) * 1e9, (interval["on"] - origin) * 1e9,
                   color="#e5eafc", zorder=0)
        ns = result["measurements"][f"{edge}_deadtime_s"] * 1e9
        ax.set(title=f"{edge.title()} PWM: {ns:.2f} ns dead time",
               xlabel=f"Time relative to {origin * 1e6:.0f} µs (ns)",
               ylabel="Gate drive (V)", ylim=(-0.25, 5.5))
        ax.grid(axis="y", alpha=0.7)
    axes[0].legend(loc="center right", frameon=False, fontsize=10)
    axes[1].text(0.97, 0.34, "Timing threshold: 1.5 V", transform=axes[1].transAxes,
                 ha="right", fontsize=10, color="#526078")
    fig.suptitle("Break-before-make at both switching transitions", fontsize=17, weight="bold")
    save(fig, source / "gate-transition.svg", "Nominal LTspice gate-drive traces at both PWM edges")


if __name__ == "__main__":
    radar_figure()
    probe_figure()
    buck_figure()
