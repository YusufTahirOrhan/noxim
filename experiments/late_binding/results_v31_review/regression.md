# A0: regression before round 31 (experiments_v31.py regress)

Reference: the 1bc919f build (the last commit of round 29; rounds 30 and 31 change no source file of the simulator), exported with `git archive` and built in a
separate tree by `build_ref.sh`, md5 cceaf1100ea42de89b88709ad4657253.
Binary under test `bin/noxim`: md5 cceaf1100ea42de89b88709ad4657253 (the same file as the reference build). The e7569b1 build (round 28, the reference of the v29 regression): md5 dbeabbc7557f3db9be4105ddda8fe7a6.
Configurations: 84 = the 84-configuration set of v14-v30. Comparison: the whole stats JSON file, byte by byte, against the 1bc919f build.

* e7569b1 build: **84 / 84 byte-identical**.
* `bin/noxim`, options absent: **84 / 84 byte-identical**.
* `bin/noxim`, `-deft_up_keep 0 -deft_rr_fallback 0 -deft_lut_entry src -traffic_rng 0 -pipe_all 0 -vc_per_hop 0 -deft_lb lookahead_route 0 -deft_lb hysteresis 0 -deft_lb lut_bias 0 -deft_lb lookahead_fallback 0 -deft_lb busy_state 0 -deft_lb oracle_scope vl -deft_lb oracle_period 0 -deft_lb entry_commit off -deft_lb up_report 1 -deft_lb entry_stats 0 -deft_lb oracle_bias 0 -deft_lb oracle_pending 0 -deft_lb pending_check 0 -deft_lb tie_stream 0 -buffer_ipos 0 -deft_lb buffer_stats 0` given: **84 / 84 byte-identical**.

No differences.

Simulator sources against 1bc919f when this file was written (`git diff --name-only 1bc919f -- src bin/Makefile`): no difference. This round adds no option and
changes no source file of the simulator.
