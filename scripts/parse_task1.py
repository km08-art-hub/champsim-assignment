#!/usr/bin/env python3
"""
parse_task1.py

Parses ChampSim's stdout result files (produced by run_task1.sh) for all
6 branch predictors, single-core and 4-core, and produces:
  - task1_results.csv   (raw table: predictor, config, trace, MPKI, accuracy, IPC, latency)
  - task1_mpki.png, task1_accuracy.png, task1_latency.png, task1_exectime.png
    (grouped bar charts, one per metric, for Task 1b)

USAGE:
    python3 parse_task1.py results_task1/

IMPORTANT: ChampSim's exact stdout wording can differ slightly between
versions/forks. The regex patterns below match the common phrasing
("Branch Prediction Accuracy:", "MPKI:", "CPU 0 cumulative IPC:"). Before
trusting the output, open ONE result file (e.g.
results_task1/bimodal/single/401.bzip2-277B.txt) and confirm these patterns
actually match your simulator's real output -- if the wording differs,
adjust the regex strings marked below rather than the rest of the script.
"""

import argparse
import csv
import re
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---- Adjust these regexes if your ChampSim output wording differs ----
RE_ACCURACY = re.compile(r"[Bb]ranch [Pp]rediction [Aa]ccuracy[:\s]+([\d.]+)")
RE_MPKI     = re.compile(r"MPKI[:\s]+([\d.]+)")
RE_IPC      = re.compile(r"[Cc]umulative IPC[:\s]+([\d.]+)")
RE_EXECTIME = re.compile(r"[Ee]xecution\s*[Tt]ime[:\s]+([\d.]+)")
# Prediction latency isn't a native ChampSim stat -- see
# latency_instrumentation_snippet.txt. If you added that instrumentation,
# your predictor will print a line like "Avg predict_branch latency (ns): 12.4"
RE_LATENCY  = re.compile(r"predict_branch latency.*?[:\s]+([\d.]+)")


def parse_file(path: Path):
    text = path.read_text(errors="ignore")
    metrics = {}
    for name, pattern in [
        ("accuracy", RE_ACCURACY),
        ("mpki", RE_MPKI),
        ("ipc", RE_IPC),
        ("exectime", RE_EXECTIME),
        ("latency", RE_LATENCY),
    ]:
        m = pattern.search(text)
        metrics[name] = float(m.group(1)) if m else None
    return metrics


def collect_results(results_dir: Path):
    rows = []
    for pred_dir in sorted(results_dir.iterdir()):
        if not pred_dir.is_dir():
            continue
        predictor = pred_dir.name

        single_dir = pred_dir / "single"
        if single_dir.exists():
            for trace_file in sorted(single_dir.glob("*.txt")):
                m = parse_file(trace_file)
                rows.append({"predictor": predictor, "config": "single-core",
                             "trace": trace_file.stem, **m})

        multi_dir = pred_dir / "multi"
        if multi_dir.exists():
            for mix_file in sorted(multi_dir.glob("*.txt")):
                m = parse_file(mix_file)
                rows.append({"predictor": predictor, "config": "4-core",
                             "trace": mix_file.stem, **m})
    return rows


def write_csv(rows, out_path: Path):
    fieldnames = ["predictor", "config", "trace", "mpki", "accuracy", "ipc", "exectime", "latency"]
    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)
    print(f"Wrote {out_path}")


def plot_metric(rows, metric, ylabel, out_path: Path, config_filter):
    filtered = [r for r in rows if r["config"] == config_filter and r.get(metric) is not None]
    if not filtered:
        print(f"[skip] no data for metric={metric}, config={config_filter} "
              f"-- check that the regex for '{metric}' matches your ChampSim output.")
        return

    # Average across traces per predictor for a clean grouped bar chart.
    by_pred = {}
    for r in filtered:
        by_pred.setdefault(r["predictor"], []).append(r[metric])
    predictors = sorted(by_pred.keys())
    averages = [sum(by_pred[p]) / len(by_pred[p]) for p in predictors]

    plt.figure(figsize=(8, 5))
    plt.bar(predictors, averages)
    plt.ylabel(ylabel)
    plt.title(f"{ylabel} by predictor ({config_filter}, avg across traces)")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()
    print(f"Wrote {out_path}")


def main():
    parser = argparse.ArgumentParser(description="Parse and graph Task 1 branch predictor results.")
    parser.add_argument("results_dir", type=str, help="Path to results_task1/ directory")
    args = parser.parse_args()

    results_dir = Path(args.results_dir)
    if not results_dir.exists():
        print(f"Error: {results_dir} does not exist", file=sys.stderr)
        sys.exit(1)

    rows = collect_results(results_dir)
    if not rows:
        print("No result files found -- did run_task1.sh finish successfully?", file=sys.stderr)
        sys.exit(1)

    write_csv(rows, Path("task1_results.csv"))

    for config in ["single-core", "4-core"]:
        suffix = "single" if config == "single-core" else "multi"
        plot_metric(rows, "mpki", "MPKI", Path(f"task1_mpki_{suffix}.png"), config)
        plot_metric(rows, "accuracy", "Prediction Accuracy (%)", Path(f"task1_accuracy_{suffix}.png"), config)
        plot_metric(rows, "exectime", "Execution Time", Path(f"task1_exectime_{suffix}.png"), config)
        plot_metric(rows, "latency", "Avg Prediction Latency", Path(f"task1_latency_{suffix}.png"), config)


if __name__ == "__main__":
    main()
