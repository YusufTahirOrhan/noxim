# A5: `LaBFAR_N` without faults, and the control of its table file (experiments_v32.py a5)

`LaBFAR_N` is the main row with `-deft_lb exit near` and the rule-built table file (`near_diff.md`). Without faults every router has one nearest VL, and
the table for uniform traffic selects that VL for every router, as an exit and as an entry (`near_diff.md`: 0 routers differ on the fault-free masks). So
the row should make the runs of the main row. Checked on three sizes, uniform, hotspot and chipperm traffic, at 1.0 and 2.4 x Lsat, seeds 121 and 122:
36 runs, each compared with the row `CI_heurLA_X_LF-p2` of `results_v25_confirm/eval_runs.csv` of the same scenario, load and seed in every column of the file except
the row name, as text (accepted throughput, mean latency, P99, injected and received packets, dead-end events, the VL counters and the counters of the
selection).

**36 / 36 runs identical in every column.**

So `LaBFAR_N` is not run without faults: in every fault-free cell the stored runs of the main row are its runs.

## The control of the table file on 3x3 and 4x4

On 3x3 and 4x4 `lut_bias` is 0, the exit VL comes from `near` and the entry is late, so no selection of a table is read for a route (`DECISIONS.md`, (a) and
(c)). The check: `LaBFAR_N` under hotspot on mask 1 of each of the four shares, on 3x3 and 4x4, at 1.0 and 2.4 x Lsat, seed 151, once with the rule-built
file and once with the table of round 23 (`luts/v23`), compared in every column.

**16 / 16 pairs identical in every column.**

Dead-end events in the 68 runs of this stage: 0.
