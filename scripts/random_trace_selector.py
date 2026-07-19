#!/usr/bin/env python3
"""
random_trace_selector.py

Randomly selects 4 traces from the provided trace list for a 4-core
ChampSim run, as required by the multi-core bonus section:
  "apply a random trace generator among traces and select 4 traces.
   I want the random number trace generator output and program to be
   submitted along with the code."

Usage:
    python3 random_trace_selector.py                # random seed
    python3 random_trace_selector.py --seed 42       # reproducible pick
    python3 random_trace_selector.py --num-mixes 5    # generate 5 separate
                                                       # 4-trace mixes
    python3 random_trace_selector.py --seed 42 --log trace_mix_log.txt

Output: prints the chosen traces AND the exact run_4core.sh command line,
and (if --log is given) appends the same info to a log file you can submit
alongside your code, per the assignment's requirement to submit "the random
number trace generator output and program."
"""

import argparse
import random
import sys
from datetime import datetime

TRACE_LIST = [
    "401.bzip2-277B.champsimtrace.xz",
    "403.gcc-16B.champsimtrace.xz",
    "434.zeusmp-10B.champsimtrace.xz",
    "437.leslie3d-273B.champsimtrace.xz",
    "450.soplex-92B.champsimtrace.xz",
    "456.hmmer-327B.champsimtrace.xz",
    "462.libquantum-1343B.champsimtrace.xz",
    "482.sphinx3-1522B.champsimtrace.xz",
    "605.mcf_s-1644B.champsimtrace.xz",
    "605.mcf_s-665B.champsimtrace.xz",
    "619.lbm_s-3766B.champsimtrace.xz",
    "620.omnetpp_s-874B.champsimtrace.xz",
    "621.wrf_s-8100B.champsimtrace.xz",
    "623.xalancbmk_s-700B.champsimtrace.xz",
    "628.pop2_s-17B.champsimtrace.xz",
]


def pick_mix(rng: random.Random, num_traces: int = 4):
    return rng.sample(TRACE_LIST, num_traces)


def format_run_command(mix, binary="bimodal-no-no-no-no-lru-4core",
                        n_warm=1, n_sim=10, n_mix=0):
    traces_str = " ".join(mix)
    return (f"./run_4core.sh {binary} {n_warm} {n_sim} {n_mix} {traces_str}")


def main():
    parser = argparse.ArgumentParser(description="Randomly select traces for ChampSim multi-core runs.")
    parser.add_argument("--seed", type=int, default=None,
                         help="Random seed for reproducibility. Omit for a fresh random seed each run.")
    parser.add_argument("--num-mixes", type=int, default=1,
                         help="How many separate 4-trace mixes to generate.")
    parser.add_argument("--num-traces", type=int, default=4,
                         help="Traces per mix (assignment asks for 4-core -> 4 traces).")
    parser.add_argument("--binary", type=str, default="bimodal-no-no-no-no-lru-4core",
                         help="Compiled ChampSim binary name to plug into the run_4core.sh command.")
    parser.add_argument("--log", type=str, default=None,
                         help="Optional file to append the output to, for submission.")
    args = parser.parse_args()

    seed = args.seed if args.seed is not None else random.SystemRandom().randint(0, 2**32 - 1)
    rng = random.Random(seed)

    lines = []
    lines.append(f"# Random trace selector run: {datetime.now().isoformat()}")
    lines.append(f"# Seed used: {seed}")
    lines.append(f"# Trace pool size: {len(TRACE_LIST)}")
    lines.append("")

    for mix_idx in range(args.num_mixes):
        mix = pick_mix(rng, args.num_traces)
        lines.append(f"Mix {mix_idx}: {mix}")
        lines.append(format_run_command(mix, binary=args.binary, n_mix=mix_idx))
        lines.append("")

    output = "\n".join(lines)
    print(output)

    if args.log:
        with open(args.log, "a") as f:
            f.write(output + "\n")
        print(f"(appended output to {args.log})", file=sys.stderr)


if __name__ == "__main__":
    main()
