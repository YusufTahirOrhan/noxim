#!/bin/bash
# v30: start the chain of the parts when the timing runs have ended, if nobody does it by hand.
#   detach.sh v30w bash after_t_v30.sh
# Waits for the exit code of chain_v30.sh timing (~/lbraw/logs/v30t.exit). Code 0 and no session lb_v30: `detach.sh v30 bash chain_v30.sh run`.
# Any other code: nothing is started.
main() {
    cd "$(dirname "$0")" || exit 9
    local E=$HOME/lbraw/logs/v30t.exit
    until [ -s "$E" ]; do sleep 20; done
    echo "=== $(date '+%F %T') the timing chain ended with code $(cat "$E")"
    [ "$(cat "$E")" = "0" ] || exit 1
    if tmux has-session -t =lb_v30 2>/dev/null || [ -f "$HOME/lbraw/logs/v30.log" ]; then echo "=== the chain of the parts exists already"; exit 0; fi
    bash detach.sh v30 bash chain_v30.sh run
    echo "=== $(date '+%F %T') chain run started"
}
main "$@"
