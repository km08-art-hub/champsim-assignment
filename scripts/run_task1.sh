#!/usr/bin/env bash
# run_task1.sh
#
# Builds and runs all 6 branch predictors needed for Task 1
# (bimodal, gshare, perceptron, hashed_perceptron -- built into ChampSim --
#  plus bullseye_modified and bullseye_adaptive from Task 1c) across both
# single-core and 4-core configurations, and saves every result into a
# predictable directory structure so the parser script (parse_task1.py) can
# pick them up automatically.
#
# USAGE:
#   1. Copy bullseye_modified.bpred and bullseye_adaptive.bpred into your
#      ChampSim `branch/` directory first.
#   2. Put this script in your ChampSim-master root (next to
#      build_champsim.sh / run_champsim.sh / run_4core.sh).
#   3. Edit SINGLE_CORE_TRACES and MULTICORE_MIX below (or generate the
#      multicore mix with random_trace_selector.py and paste it in).
#   4. chmod +x run_task1.sh && ./run_task1.sh
#
# OUTPUT:
#   results_task1/<predictor>/single/<trace>.txt
#   results_task1/<predictor>/multi/mix0.txt

set -uo pipefail  # NOTE: not -e -- a single failed build/run shouldn't kill the whole sweep

PREDICTORS=(bimodal gshare perceptron hashed_perceptron bullseye_modified bullseye_adaptive)

# Pick >=4 traces per the assignment's "minimum 4 traces per configuration."
SINGLE_CORE_TRACES=(
    "401.bzip2-277B.champsimtrace.xz"
    "403.gcc-16B.champsimtrace.xz"
    "456.hmmer-327B.champsimtrace.xz"
    "605.mcf_s-1644B.champsimtrace.xz"
)

# One 4-trace mix for the 4-core runs. Replace this with the output of
# random_trace_selector.py if you want the randomized bonus mix instead.
MULTICORE_MIX=(
    "401.bzip2-277B.champsimtrace.xz"
    "403.gcc-16B.champsimtrace.xz"
    "456.hmmer-327B.champsimtrace.xz"
    "605.mcf_s-1644B.champsimtrace.xz"
)

TRACE_DIR="dpc3_traces"
N_WARM=1
N_SIM=10
RESULTS_DIR="results_task1"

mkdir -p "$RESULTS_DIR"

for pred in "${PREDICTORS[@]}"; do
    echo "=================================================="
    echo "Building $pred (1-core)"
    echo "=================================================="
    ./build_champsim.sh "$pred" no no no no lru 1
    bin_1core="${pred}-no-no-no-no-lru-1core"

    echo "=================================================="
    echo "Building $pred (4-core)"
    echo "=================================================="
    ./build_champsim.sh "$pred" no no no no lru 4
    bin_4core="${pred}-no-no-no-no-lru-4core"

    mkdir -p "$RESULTS_DIR/$pred/single" "$RESULTS_DIR/$pred/multi"

    # ---- Single-core runs ----
    for trace in "${SINGLE_CORE_TRACES[@]}"; do
        echo "Running $pred / single-core / $trace"
        ./run_champsim.sh "$bin_1core" "$N_WARM" "$N_SIM" "$TRACE_DIR/$trace" \
            > "$RESULTS_DIR/$pred/single/${trace%.champsimtrace.xz}.txt" 2>&1
    done

    # ---- 4-core run ----
    mix_traces="${MULTICORE_MIX[*]/#/$TRACE_DIR/}"
    echo "Running $pred / 4-core / mix0"
    ./run_4core.sh "$bin_4core" "$N_WARM" "$N_SIM" 0 $mix_traces \
        > "$RESULTS_DIR/$pred/multi/mix0.txt" 2>&1

done

echo "=================================================="
echo "All builds/runs complete. Results in $RESULTS_DIR/"
echo "Next: python3 parse_task1.py $RESULTS_DIR"
echo "=================================================="
