# Run-time estimate v31, Part B (experiments_v31.py t_timing)

Timing runs (runs of the designs, kept; nothing of their results was looked at), 12 processes, one set after the other, no other job of this round next to a
set. One set per part and size: the runs of the part on that size at the loads 0.2, 1.2 and 2.4 x Lsat with the first seeds (from 121, or from 181 for
tornado, neighbour and randperm), as many seeds as make the set at least as large as the number of processes. A part is estimated with the seconds per run
of its own sets.

| part (in the order of work) | size | timing runs | wall | per run |
|---|---|---|---|---|
| B1, `DeFT_P_T` under hotspot (fault-free and north VLs faulty) | 2x2 | 12 (0 missing) | 10 s | 0.85 s |
| B1, `DeFT_P_T` under hotspot (fault-free and north VLs faulty) | 3x3 | 12 (0 missing) | 43 s | 3.62 s |
| B1, `DeFT_P_T` under hotspot (fault-free and north VLs faulty) | 4x4 | 12 (0 missing) | 91 s | 7.58 s |
| B1, `DeFT_P_T` under tornado and randperm | 2x2 | 12 (0 missing) | 11 s | 0.95 s |
| B1, `DeFT_P_T` under tornado and randperm | 3x3 | 12 (0 missing) | 41 s | 3.39 s |
| B1, `DeFT_P_T` under tornado and randperm | 4x4 | 12 (0 missing) | 90 s | 7.52 s |
| B2, `DeFT_B_T` under chipperm and chiptrans | 2x2 | 12 (0 missing) | 12 s | 1.00 s |
| B2, `DeFT_B_T` under chipperm and chiptrans | 3x3 | 12 (0 missing) | 40 s | 3.32 s |
| B2, `DeFT_B_T` under chipperm and chiptrans | 4x4 | 12 (0 missing) | 89 s | 7.43 s |
| B2, `DeFT_B_T` under the other scenarios of round 25 where its table differs | 3x3 | 12 (0 missing) | 46 s | 3.81 s |
| B2, `DeFT_B_T` under the other scenarios of round 25 where its table differs | 4x4 | 12 (0 missing) | 93 s | 7.74 s |
| B2, `DeFT_B_T` under tornado | 2x2 | 12 (0 missing) | 11 s | 0.90 s |
| B2, `DeFT_B_T` under tornado | 3x3 | 12 (0 missing) | 38 s | 3.21 s |
| B2, `DeFT_B_T` under tornado | 4x4 | 12 (0 missing) | 83 s | 6.96 s |
| B2, `DeFT_B_T` under neighbour | 2x2 | 12 (0 missing) | 12 s | 1.00 s |
| B2, `DeFT_B_T` under neighbour | 3x3 | 12 (0 missing) | 40 s | 3.31 s |
| B2, `DeFT_B_T` under neighbour | 4x4 | 12 (0 missing) | 88 s | 7.31 s |
| B2, `DeFT_B_T` under randperm | 2x2 | 12 (0 missing) | 11 s | 0.89 s |
| B2, `DeFT_B_T` under randperm | 3x3 | 12 (0 missing) | 41 s | 3.40 s |
| B2, `DeFT_B_T` under randperm | 4x4 | 12 (0 missing) | 90 s | 7.46 s |

| part (in the order of work) | runs | estimate |
|---|---|---|
| B1, `DeFT_P_T` under hotspot (fault-free and north VLs faulty) | 540 | 0.60 h |
| B1, `DeFT_P_T` under tornado and randperm | 360 | 0.32 h |
| B2, `DeFT_B_T` under chipperm and chiptrans | 540 | 0.59 h |
| B2, `DeFT_B_T` under the other scenarios of round 25 where its table differs | 180 | 0.29 h |
| B2, `DeFT_B_T` under tornado | 270 | 0.28 h |
| B2, `DeFT_B_T` under neighbour | 270 | 0.29 h |
| B2, `DeFT_B_T` under randperm | 270 | 0.29 h |

Together **2.66 h** for 2430 runs (the timing runs are among them). Rule (`PREREGISTRATION.md`, "Time rule"): the budget is 8 h from the start of the timing
runs; above it, parts are dropped from the end of the order of work; B1 and the two chiplet patterns of B2 are never dropped. The decisions are in `time_rule.md`.
