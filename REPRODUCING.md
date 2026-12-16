[← Portfolio](README.md)

# Reproduce the results

The Python studies run on **Python 3.13** using the standard library. LTspice is required for fresh circuit simulations. The reference circuit runs use **LTspice 24.1.8 for Windows**.

## Check the repository

From the repository root, run

```sh
python tools/verify.py
```

The check runs the experiment script in a temporary directory, compares its output with the reference CSVs, tests known analytical and noiseless cases, checks the recorded circuit-input hashes, checks that relative Markdown file links resolve, and validates the SVG image files. A failure returns a nonzero exit code.

The GitHub Actions workflow runs the same command on Python 3.13 after pushes and pull requests. [Workflow](.github/workflows/verify.yml)

## Rerun the circuit simulations

With LTspice installed, supply the path to its executable. On Windows PowerShell, for example,

```powershell
python tools/verify.py --ltspice "C:\Program Files\ADI\LTspice\LTspice.exe"
```

Replace the example path with your installed location. The verifier runs copies of both circuit decks in a temporary directory, parses the measurement logs, and compares them with the recorded results. The source decks and waveform figures are available on the [buck-converter](projects/buck-converter/README.md) and [probe-loading](projects/analog-front-end/README.md) pages.

## Regenerate the figures

Figure generation uses Matplotlib. Install the optional plotting dependency, then run

```sh
python -m pip install -r tools/requirements-figures.txt
python tools/plot_results.py
```

The script rebuilds the scientific plots from the reference CSVs and the analytical probe model. The buck waveform CSV is a windowed extract of the LTspice transient result. [Plotting script](tools/plot_results.py)

## Result provenance

The two circuit projects include input hashes and simulation measurements. The agent-network and PILOT-01 pages report results from a private design repository (available on request); their evidence labels state whether a value was calculated, simulated or CAD-checked. Nothing in this repository has been measured on a physical board.

Codex assisted with portfolio writing, the circuit study scripts, and verification. Individual project pages state the origin and scope of their results.
