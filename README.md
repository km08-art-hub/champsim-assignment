# Computer Architecture Assignment (Labs 9, 10, 11) — ChampSim

## Repository structure

```
.
├── branch/
│   ├── bullseye_modified.bpred      # Task 1c: fixed-threshold H2P override
│   └── bullseye_adaptive.bpred      # Task 1c: adaptive-threshold H2P override
├── replacement/
│   ├── mru.llc_repl                 # Task 2c
│   ├── random.llc_repl              # Task 2c
│   └── hcit.llc_repl                # Task 2e (bonus)
├── scripts/
│   ├── run_task1.sh                 # builds/runs all 6 predictors, single+4core
│   ├── parse_task1.py               # parses results -> CSV + graphs
│   ├── run_task2.sh                 # (Task 2 sweep script)
│   ├── parse_task2.py               # (Task 2 parser/grapher)
│   └── random_trace_selector.py     # multi-core bonus: random trace mix generator
├── results_task1/                   # raw ChampSim stdout, one file per run
├── results_task2/
├── report/
│   └── report.pdf                   # full writeup: tables, graphs, analysis
└── README.md
```

## What was changed, and where

### Task 1c — Branch predictors (`branch/`)
- **`bullseye_modified.bpred`**: new file. Base predictor is a hashed
  perceptron (mirrors `hashed_perceptron.bpred`'s history length/table
  size for a fair comparison). Adds a per-PC miss counter; once a PC's
  miss count exceeds a fixed threshold (`MISS_THRESHOLD = 8`), the PC is
  promoted into an H2P table and a dedicated per-PC mini-perceptron
  overrides the base prediction for that PC from then on.
- **`bullseye_adaptive.bpred`**: new file. Same H2P mechanism, but
  `current_threshold` is adjusted every `WINDOW_SIZE` (512) H2P-covered
  predictions based on the recent miss rate of H2P-overridden branches —
  raised if H2P entries are still inaccurate, lowered if very accurate.

### Task 2c — Replacement policies (`replacement/`)
- **`mru.llc_repl`**: new file. Reuses ChampSim's existing per-set LRU
  stack; victim selection picks the *most* recently used way instead of
  least.
- **`random.llc_repl`**: new file. Uniform-random victim selection among
  valid ways (seeded for reproducibility).

### Task 2e (bonus) — HCIT replacement (`replacement/hcit.llc_repl`)
- New file. SRRIP-based baseline; tracks miss ratio per 4KB memory
  region in a bounded hash table (HCIT); regions crossing a miss-ratio
  threshold are flagged "hard-to-cache" and their lines get long-RRPV
  (protected) insertion instead of standard SRRIP insertion; regions
  un-flag via hysteresis once their miss ratio drops.

### Multi-core bonus (`scripts/random_trace_selector.py`)
- New file. Randomly samples 4 traces from the provided trace list
  (seeded via `--seed` for reproducibility); prints the exact
  `run_4core.sh` command to run. Output log: `[link/path to your log file]`.

## How to reproduce these results

```bash
chmod +x build_champsim.sh run_champsim.sh run_4core.sh
cp branch/*.bpred <ChampSim>/branch/
cp replacement/*.llc_repl <ChampSim>/replacement/
cp scripts/*.sh scripts/*.py <ChampSim>/
./run_task1.sh
python3 parse_task1.py results_task1/
./run_task2.sh
python3 parse_task2.py results_task2/
```

## Results summary

See `report/report.pdf` for full tables, graphs, and analysis. Headline
findings: `[fill in once you have real numbers — e.g. which predictor had
the lowest MPKI, how bullseye_adaptive compared to bullseye_modified,
which LLC replacement policy performed best and why]`.

## Notes on integrity

All code in this repository was written by us for this assignment. Any
external references (e.g. the Bullseye paper) are cited in the report.
