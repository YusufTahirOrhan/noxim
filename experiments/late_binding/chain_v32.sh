#!/bin/bash
# v32 (results_v32_tables/PREREGISTRATION.md), unattended:
#   detach.sh v32 bash chain_v32.sh all         the timing runs (A4), then the parts in the order of work
#   detach.sh v32 bash chain_v32.sh timing      the timing runs only (runtime_estimate.md, runtime_estimate.json)
#   detach.sh v32 bash chain_v32.sh run         the parts in the order of work (`experiments_v32.py order`): n1, n2 (Part N: LaBFAR_N; n0
#                                               before them if gate A5 found a difference), e (LaBFAR_T), c (the _T rows with 7-flit
#                                               interposer buffers), d (3.0 and 4.0 x Lsat), b1 (DeFT_P_T and LaBFAR_T on the fault
#                                               patterns), b2a and b2b (DeFT_B_T with the north masks and on the fault patterns)
# The chain refuses to start before PREREGISTRATION.md is committed and before the gates have left their files. A failed check of a raw
# folder, a missing run or a dead-end event stops the chain. A file ~/lbraw/v32/stop_before_<part> ends the chain before that part (the way
# to leave out the last part if the run has to be cut). The run stages take their number of processes from ~/lbraw/v32/width.txt at every
# batch of runs. Resumable: finished parts and finished runs are skipped.
# At the end of the timing runs and of every part the chain commits the per-run CSVs (no push: WSL holds no credentials). The commit
# message ends with the text of V32_COMMIT_TRAILER if that variable is set (the attribution line of whoever starts the chain).
main() {
    cd "$(dirname "$0")" || exit 9
    export PYTHONPATH=$HOME/lbpkgs
    local V=results_v32_tables p code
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
        if [ -n "${V32_COMMIT_TRAILER:-}" ]; then msg="$msg"$'\n\n'"$V32_COMMIT_TRAILER"; fi
        if git -c user.name="$an" -c user.email="$ae" commit -q -m "$msg" -- "${have[@]}"
        then say "committed: $(git log --oneline -1)"; else say "the commit failed: the files are in the working tree"; fi
        return 0
    }
    timing() {
        if [ -f $V/runtime_estimate.json ]; then say "runtime_estimate.json exists: the timing runs were made"; return 0; fi
        step python3 experiments_v32.py timing 12 || exit 91
        commit "v32: timing runs and the run-time estimate (A4)" $V/runtime_estimate.md $V/runtime_estimate.json
    }
    run() {
        [ -f $V/runtime_estimate.json ] || { say "no runtime_estimate.json (the timing runs)"; exit 90; }
        code=100
        for p in $(python3 experiments_v32.py order); do
            code=$((code + 1))
            if [ -e "$HOME/lbraw/v32/stop_before_$p" ]; then say "stop_before_$p exists: the chain ends before part $p"; exit 80; fi
            step python3 experiments_v32.py "${p}_eval" 12 || step python3 experiments_v32.py "${p}_eval" 12 || exit $code
            step python3 experiments_v32.py "${p}_check" || exit $code
            step python3 experiments_v32.py "${p}_csv" || exit $code
            commit "v32: per-run file after part $p" $V/tm_nolut_runs.csv $V/tm_main_runs.csv $V/tm_ipos7_runs.csv $V/tm_beyond_runs.csv $V/tm_fault_runs.csv
        done
    }
    [ -f $V/PREREGISTRATION.md ] || { say "no PREREGISTRATION.md"; exit 90; }
    [ -n "$(git log --oneline -1 -- $V/PREREGISTRATION.md)" ] || { say "PREREGISTRATION.md is not committed"; exit 90; }
    for p in regression.md near_tables_v32.json a5.json reuse_check.md tables_v32.json drain_v32.csv; do
        [ -f $V/$p ] || { say "no $p (the gates: gates_v32.sh)"; exit 90; }
    done
    case "$1" in
    timing) timing ;;
    run) run ;;
    all) timing; run ;;
    *) echo "usage: chain_v32.sh timing|run|all"; exit 9 ;;
    esac
    say "chain $1 complete"
}
main "$@"
