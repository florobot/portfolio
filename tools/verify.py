"""Verify the portfolio with the Python standard library; optionally run LTspice."""

import argparse
import csv
import hashlib
import importlib.util
import json
import math
import random
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def load_study(folder: str, name: str):
    spec = importlib.util.spec_from_file_location(
        name, ROOT / "projects" / folder / f"{name}.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def file_hash(path: Path) -> str:
    # Text inputs are normalized so Windows and Linux checkouts agree.
    data = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def verify_experiments() -> None:
    studies = (
        ("radar-ranging", "radar.py", "radar-results.csv"),
        ("analog-front-end", "probe_loading.py", "probe-loading-results.csv"),
    )
    with tempfile.TemporaryDirectory(prefix="portfolio-") as temp:
        for folder, script, reference in studies:
            output = Path(temp) / reference
            source = ROOT / "projects" / folder
            subprocess.run(
                [sys.executable, str(source / script), str(output)],
                check=True, timeout=60,
            )
            require(
                output.read_text(encoding="utf-8") == (source / reference).read_text(encoding="utf-8"),
                f"{folder}: generated results differ from the reference CSV",
            )
            print(f"PASS {folder}: reference CSV reproduced")

    radar = load_study("radar-ranging", "radar")
    for delay in range(radar.CENTER, radar.RECORD_LENGTH - radar.CENTER):
        echo = radar.simulate_echo(random.Random(0), 1.0, delay, 0.0)
        require(radar.estimate_delays(echo) == (delay, delay),
                f"Noiseless ranging failed at sample {delay}")
    require(math.isclose(radar.BIN_M, 0.3747405725), "Range conversion changed")
    probe = load_study("analog-front-end", "probe_loading")
    pole = 1 / (2 * math.pi * probe.R_SOURCE * probe.C_SHUNT)
    require(probe.transfer(0, math.inf, 0) == 1, "Unloaded DC gain is not unity")
    require(math.isclose(abs(probe.transfer(pole, math.inf, 0)), 1 / math.sqrt(2)),
            "Unloaded RC pole is not -3 dB")
    for frequency in (0, 10, 1_000, 100_000):
        ratio = probe.transfer(frequency, 1e6, 100e-12) / probe.transfer(frequency, math.inf, 0)
        require(abs(ratio - 10 / 11) < 1e-12, "1x probe pole-cancellation check failed")
    print("PASS analytical RC cases and all 176 noiseless echo positions")


def crossing(rows: list[dict[str, str]], column: str, rising: bool) -> float:
    times = []
    for left, right in zip(rows, rows[1:]):
        t0, t1 = float(left["time_s"]), float(right["time_s"])
        require(t1 >= t0, "Waveform time is not monotonic")
        v0, v1 = float(left[column]), float(right[column])
        if (v0 < 1.5 <= v1) if rising else (v0 > 1.5 >= v1):
            times.append(t0 + (1.5 - v0) * (t1 - t0) / (v1 - v0))
    require(len(times) == 1, f"Expected one 1.5 V crossing in {column}")
    return times[0]


def verify_circuit_records() -> None:
    for folder in ("buck-converter", "analog-front-end"):
        source = ROOT / "projects" / folder
        record = json.loads((source / "simulation-results.json").read_text(encoding="utf-8"))
        for name, expected in record["input_sha256"].items():
            require(file_hash(source / name) == expected,
                    f"{folder}/{name}: circuit input differs from the recorded run")
        if folder == "buck-converter":
            require(file_hash(source / "gate-transitions.csv") == record["trace_sha256"],
                    "Gate trace differs from the recorded extract")
            rows = read_csv(source / "gate-transitions.csv")
            for edge in ("rising", "falling"):
                window = [row for row in rows if row["pwm_edge"] == edge]
                if edge == "rising":
                    off = crossing(window, "pmos_vsg_v", False)
                    on = crossing(window, "nmos_vgs_v", True)
                else:
                    off = crossing(window, "nmos_vgs_v", False)
                    on = crossing(window, "pmos_vsg_v", True)
                require(math.isclose(on - off, record["measurements"][f"{edge}_deadtime_s"], abs_tol=2e-11),
                        f"{edge}: plotted gate crossings disagree with the measured dead time")
            require(record["measurements"]["maximum_gate_min_v"] < 1.5,
                    "The reference gate-overlap check exceeds the timing threshold")
        else:
            for row in read_csv(source / "probe-loading-results.csv"):
                key = f'{row["case"]}_1khz_v_per_v'
                require(abs(float(row["gain_at_1khz_v_per_v"]) - record["measurements"][key]) < 1e-6,
                        f'LTspice disagrees with analytical gain: {row["case"]}')
    print("PASS circuit input hashes, gate-trace crossings, and independent AC comparison")


def verify_links() -> None:
    documents = [ROOT / "README.md", ROOT / "REPRODUCING.md"]
    documents += list((ROOT / "projects").rglob("*.md"))
    count = 0
    for document in documents:
        content = document.read_text(encoding="utf-8")
        require(len(re.findall(r"^" + chr(96) * 3, content, re.MULTILINE)) % 2 == 0,
                f"Unclosed code fence in {document.relative_to(ROOT)}")
        for destination in re.findall(r"!?\[[^\]]*\]\(([^)\s]+)\)", content):
            parsed = urlsplit(destination)
            if parsed.scheme or not parsed.path:
                continue
            target = (document.parent / unquote(parsed.path)).resolve()
            require(target.is_relative_to(ROOT), f"Local link escapes repository: {destination}")
            require(target.exists(), f"Broken link in {document.relative_to(ROOT)}: {destination}")
            count += 1
    graphics = list((ROOT / "projects").rglob("*.svg"))
    for graphic in graphics:
        tree = ET.parse(graphic)
        require(tree.getroot().tag == "{http://www.w3.org/2000/svg}svg",
                f"Invalid SVG root: {graphic.relative_to(ROOT)}")
        require(not tree.findall(".//{http://www.w3.org/2000/svg}foreignObject"),
                f"SVG image contains unsupported embedded HTML: {graphic.relative_to(ROOT)}")
    print(f"PASS {count} local links in {len(documents)} Markdown pages and {len(graphics)} SVG images")


def measure_ltspice(executable: Path) -> None:
    require(executable.is_file(), f"LTspice executable not found: {executable}")
    for folder, deck in (
        ("buck-converter", "buck-deadtime.cir"),
        ("analog-front-end", "probe-loading.cir"),
    ):
        source = ROOT / "projects" / folder
        record = json.loads((source / "simulation-results.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(prefix="portfolio-spice-") as temp:
            scratch = Path(temp)
            for name in record["input_sha256"]:
                (scratch / name).write_bytes((source / name).read_bytes())
            startupinfo = None
            if sys.platform == "win32":
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
            subprocess.run(
                [str(executable.resolve()), "-b", str(scratch / deck)],
                cwd=scratch, startupinfo=startupinfo, check=True, timeout=120,
            )
            log = (scratch / Path(deck).with_suffix(".log")).read_text(encoding="utf-8", errors="replace")
            require("failed" not in log.lower(), f"{folder}: LTspice reports a failed measurement")
            for label, key in record["log_measurements"].items():
                match = re.search(rf"^{re.escape(label)}\s*[:=]\s*(.+)$", log, re.MULTILINE | re.IGNORECASE)
                require(match is not None, f"Missing LTspice measurement: {label}")
                value_text = match[1].split("=", 1)[-1].strip()
                value_match = re.match(r"\(?([-+\d.eE]+)", value_text)
                require(value_match is not None, f"Cannot parse LTspice measurement: {label}")
                measured = float(value_match[1])
                if "db" in value_text.lower():
                    measured = 10 ** (measured / 20)
                require(math.isclose(measured, record["measurements"][key], rel_tol=0.002, abs_tol=1e-12),
                        f"{folder}: fresh measurement differs: {label} = {measured}")
            print(f"PASS {folder}: fresh LTspice measurements")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ltspice", type=Path, help="Optional path to the LTspice executable")
    args = parser.parse_args()
    try:
        verify_experiments()
        verify_circuit_records()
        verify_links()
        if args.ltspice:
            measure_ltspice(args.ltspice)
        else:
            print("INFO Fresh circuit simulations are optional: supply --ltspice PATH")
    except (ValueError, OSError, ET.ParseError, subprocess.SubprocessError) as error:
        print(f"FAIL {error}", file=sys.stderr)
        return 1
    print("Portfolio verification passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
