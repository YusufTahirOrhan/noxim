#!/bin/bash
# v30 (results_v30_grid/PREREGISTRATION.md), unattended:
#   detach.sh v30t bash chain_v30.sh timing     the timing runs and the 80 h rule (runtime_estimate.md, drops.json)
#   detach.sh v30 bash chain_v30.sh run         the parts in the order of work: B, C, D, E1 (1/16 and 4/16, then 2/16 and 8/16), E2,
#                                               F1, F2, F3, E3
# A failed check of a raw folder, a missing run or a dead-end event stops the chain. What the 80 h rule dropped (drops.json) is skipped by
# the stages themselves; at the end of every part `experiments_v30.py rule` takes back what fits by then (time_rule.md). The order is
# walked twice, so that a part that is taken back after its place in the order is run. The run stages take their number of processes from
# ~/lbraw/v30/width.txt at every batch of runs. Resumable: finished parts and finished runs are skipped.
main() {
    cd "$(dirname "$0")" || exit 9
    export PYTHONPATH=$HOME/lbpkgs
    local V=results_v30_grid p code
    step() {
        echo "=== $(date '+%F %T') start: $*"
        "$@"
        local rc=$?
        echo "=== $(date '+%F %T') exit $rc: $*"
        return $rc
    }
    [ -f $V/PREREGISTRATION.md ] || { echo "no PREREGISTRATION.md"; exit 90; }
    [ -f $V/load_points_v30.json ] || { echo "no load_points_v30.json"; exit 90; }
    case "$1" in
    timing)
        [ -f $V/drops.json ] && { echo "drops.json exists: the timing runs were made"; exit 0; }
        step python3 experiments_v30.py t_timing 12 || exit 91
        ;;
    run)
        [ -f $V/drops.json ] || { echo "no drops.json (the timing runs)"; exit 90; }
        for pass in 1 2; do
            code=100
            for p in b c d e1a e1b e2 f1 f2 f3 e3; do
                code=$((code + 1))
                if python3 -c "import json,sys; sys.exit(0 if '$p' in json.load(open('$V/drops.json'))['dropped'] else 1)"; then
                    echo "=== $(date '+%F %T') $p is dropped at this moment"; continue
                fi
                step python3 experiments_v30.py "${p}_eval" 12 || exit $code
                step python3 experiments_v30.py "${p}_check" || exit $code
                step python3 experiments_v30.py "${p}_csv" || exit $code
                if ! grep -q ": the end of $p\$" $V/time_rule.md 2>/dev/null; then step python3 experiments_v30.py rule "the end of $p"; fi
            done
        done
        ;;
    *)
        echo "usage: chain_v30.sh timing|run"; exit 9
        ;;
    esac
    echo "=== $(date '+%F %T') chain $1 complete"
}
main "$@"
