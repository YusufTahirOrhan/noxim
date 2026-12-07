#!/bin/bash
# v31 (results_v31_review/PREREGISTRATION.md), unattended:
#   detach.sh v31t bash chain_v31.sh timing     the timing runs and the 8 h rule (runtime_estimate.md, drops.json, time_rule.md)
#   detach.sh v31 bash chain_v31.sh run         the parts in the order of work, which is the order of priority: b1a, b1b (B1: DeFT_P_T),
#                                               b2a (B2: DeFT_B_T under chipperm and chiptrans), b2e (the other scenarios of round 25
#                                               where the table of DeFT_B differs), b2b, b2c, b2d (tornado, neighbour, randperm)
#   detach.sh v31 bash chain_v31.sh all         timing, then run
# The chain refuses to start before PREREGISTRATION.md is committed. A failed check of a raw folder, a missing run or a dead-end event
# stops the chain. What the 8 h rule dropped (drops.json) is skipped by the stages themselves; at the end of every part
# `experiments_v31.py rule` takes back what fits by then (time_rule.md). The order is walked twice, so that a part that is taken back
# after its place in the order is run. The run stages take their number of processes from ~/lbraw/v31/width.txt at every batch of runs.
# Resumable: finished parts and finished runs are skipped.
# At the end of the timing runs and of every part the chain commits the per-run CSV and the files of the time rule (no push: WSL holds no
# credentials). The commit message ends with the text of V31_COMMIT_TRAILER if that variable is set (the attribution line of whoever
# starts the chain).
main() {
    cd "$(dirname "$0")" || exit 9
    export PYTHONPATH=$HOME/lbpkgs
    local V=results_v31_review p code pass
    say() { echo "=== $(date '+%F %T') $*"; }
    step() {
        say "start: $*"
        "$@"
        local rc=$?
        say "exit $rc: $*"
        return $rc
    }
    commit() {      # commit SUBJECT PATH...: the paths that exist, if they differ from the last commit
        local subj=$1 an ae msg f have=()
        shift
        for f in "$@"; do [ -e "$f" ] && have+=("$f"); done
        [ ${#have[@]} -gt 0 ] || return 0
        git add -- "${have[@]}" 2>/dev/null
        if git diff --cached --quiet -- "${have[@]}"; then say "nothing to commit: $subj"; return 0; fi
        an=$(git log -1 --format=%an)
        ae=$(git log -1 --format=%ae)
        msg=$subj
        if [ -n "${V31_COMMIT_TRAILER:-}" ]; then msg="$msg"$'\n\n'"$V31_COMMIT_TRAILER"; fi
        if git -c user.name="$an" -c user.email="$ae" commit -q -m "$msg" -- "${have[@]}"
        then say "committed: $(git log --oneline -1)"; else say "the commit failed: the files are in the working tree"; fi
        return 0
    }
    timing() {
        if [ -f $V/drops.json ]; then say "drops.json exists: the timing runs were made"; return 0; fi
        step python3 experiments_v31.py t_timing 12 || exit 91
        commit "v31: timing runs of Part B and the first entry of the time rule" $V/runtime_estimate.md $V/time_rule.md $V/drops.json
    }
    run() {
        [ -f $V/drops.json ] || { say "no drops.json (the timing runs)"; exit 90; }
        for pass in 1 2; do
            code=100
            for p in b1a b1b b2a b2e b2b b2c b2d; do
                code=$((code + 1))
                if python3 -c "import json,sys; sys.exit(0 if '$p' in json.load(open('$V/drops.json'))['dropped'] else 1)"; then
                    say "$p is dropped at this moment"; continue
                fi
                step python3 experiments_v31.py "${p}_eval" 12 || exit $code
                step python3 experiments_v31.py "${p}_check" || exit $code
                step python3 experiments_v31.py "${p}_csv" || exit $code
                if ! grep -q ": the end of $p\$" $V/time_rule.md 2>/dev/null; then
                    step python3 experiments_v31.py rule "the end of $p"
                    commit "v31: per-run file after part $p, and the time rule at its end" $V/tm_eval_runs.csv $V/tm_heldout_runs.csv $V/time_rule.md $V/drops.json
                fi
            done
        done
    }
    [ -f $V/PREREGISTRATION.md ] || { say "no PREREGISTRATION.md"; exit 90; }
    [ -n "$(git log --oneline -1 -- $V/PREREGISTRATION.md)" ] || { say "PREREGISTRATION.md is not committed"; exit 90; }
    [ -f $V/tables_v31.json ] || { say "no tables_v31.json (stage a2_tables)"; exit 90; }
    [ -f $V/drain_v31.csv ] || { say "no drain_v31.csv (stage a3_drain)"; exit 90; }
    case "$1" in
    timing) timing ;;
    run) run ;;
    all) timing; run ;;
    *) echo "usage: chain_v31.sh timing|run|all"; exit 9 ;;
    esac
    say "chain $1 complete"
}
main "$@"
