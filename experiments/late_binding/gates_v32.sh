#!/bin/bash
# v32 (results_v32_tables/PROMPT.md, Part A), unattended:
#   detach.sh v32g bash gates_v32.sh
# The gates in this order: a0 (the simulator is that of round 31), near_tables (the rule-built table files of LaBFAR_N and near_diff.md),
# a5 (LaBFAR_N without faults against the stored main row), a1 (stored runs made again), a2 (the tables for hotspot traffic of the 192
# fault patterns and the control), a3 (drain tests). A failed gate stops the chain with its own exit code (11 to 16). A difference between
# LaBFAR_N and the main row in a5 is a result, not a failure (a5.json). Resumable: finished runs and existing tables are skipped.
cd "$(dirname "$0")" || exit 9
export PYTHONPATH=$HOME/lbpkgs
say() { echo "=== $(date '+%F %T') $*"; }
code=10
for s in a0 near_tables a5 a1 a2 a3; do
    code=$((code + 1))
    say "start: $s"
    python3 experiments_v32.py "$s" 12
    rc=$?
    say "exit $rc: $s"
    [ $rc -eq 0 ] || exit $code
done
say "gates complete"
