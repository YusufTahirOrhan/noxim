# Run-time estimate v32 (experiments_v32.py timing)

Timing runs (runs of the designs, kept; nothing of their results was looked at), 12 processes, one set after the other, no other job of this round next to a
set. One set per part and size: the runs of the part on that size at the loads 0.2, 1.2 and 2.4 x Lsat (Part D: its two loads, 3.0 and 4.0 x Lsat) with the
first seeds of the cell, as many seeds as make the set at least as large as the number of processes; for the parts on the 192 fault patterns: seed 151 on
masks 1 and 2 of every share. A part is estimated with the seconds per run of its own sets.

| part (in the order of work) | size | timing runs | wall | per run |
|---|---|---|---|---|
| N, `LaBFAR_N` with the north VLs faulty | 2x2 | 12 (0 missing) | 11 s | 0.92 s |
| N, `LaBFAR_N` with the north VLs faulty | 3x3 | 12 (0 missing) | 45 s | 3.75 s |
| N, `LaBFAR_N` with the north VLs faulty | 4x4 | 12 (0 missing) | 97 s | 8.09 s |
| N, `LaBFAR_N` on the 192 fault patterns | 2x2 | 48 (0 missing) | 44 s | 0.91 s |
| N, `LaBFAR_N` on the 192 fault patterns | 3x3 | 48 (0 missing) | 171 s | 3.55 s |
| N, `LaBFAR_N` on the 192 fault patterns | 4x4 | 48 (0 missing) | 346 s | 7.21 s |
| E, `LaBFAR_T` | 2x2 | 12 (0 missing) | 11 s | 0.91 s |
| E, `LaBFAR_T` | 3x3 | 12 (0 missing) | 40 s | 3.33 s |
| E, `LaBFAR_T` | 4x4 | 12 (0 missing) | 90 s | 7.53 s |
| C, `DeFT_P_T_i7` and `DeFT_B_T_i7` | 2x2 | 18 (0 missing) | 24 s | 1.31 s |
| C, `DeFT_P_T_i7` and `DeFT_B_T_i7` | 3x3 | 12 (0 missing) | 53 s | 4.39 s |
| C, `DeFT_P_T_i7` and `DeFT_B_T_i7` | 4x4 | 12 (0 missing) | 111 s | 9.23 s |
| D, 3.0 and 4.0 x Lsat | 2x2 | 22 (0 missing) | 30 s | 1.36 s |
| D, 3.0 and 4.0 x Lsat | 3x3 | 18 (0 missing) | 76 s | 4.24 s |
| D, 3.0 and 4.0 x Lsat | 4x4 | 18 (0 missing) | 154 s | 8.56 s |
| B1, `DeFT_P_T` and `LaBFAR_T` on the fault patterns | 2x2 | 48 (0 missing) | 41 s | 0.85 s |
| B1, `DeFT_P_T` and `LaBFAR_T` on the fault patterns | 3x3 | 36 (0 missing) | 120 s | 3.33 s |
| B1, `DeFT_P_T` and `LaBFAR_T` on the fault patterns | 4x4 | 42 (0 missing) | 304 s | 7.24 s |
| B2, `DeFT_B_T` with the north VLs faulty | 2x2 | 12 (0 missing) | 10 s | 0.84 s |
| B2, `DeFT_B_T` with the north VLs faulty | 3x3 | 12 (0 missing) | 42 s | 3.51 s |
| B2, `DeFT_B_T` with the north VLs faulty | 4x4 | 12 (0 missing) | 90 s | 7.50 s |
| B2, `DeFT_B_T` on the fault patterns | 2x2 | 24 (0 missing) | 21 s | 0.89 s |
| B2, `DeFT_B_T` on the fault patterns | 3x3 | 24 (0 missing) | 81 s | 3.39 s |
| B2, `DeFT_B_T` on the fault patterns | 4x4 | 24 (0 missing) | 176 s | 7.32 s |

| part (in the order of work) | runs (2x2 / 3x3 / 4x4) | estimate |
|---|---|---|
| N, `LaBFAR_N` with the north VLs faulty | 540 (180 / 180 / 180) | 0.64 h |
| N, `LaBFAR_N` on the 192 fault patterns | 6912 (2304 / 2304 / 2304) | 7.47 h |
| E, `LaBFAR_T` | 720 (360 / 180 / 180) | 0.63 h |
| C, `DeFT_P_T_i7` and `DeFT_B_T_i7` | 990 (270 / 360 / 360) | 1.46 h |
| D, 3.0 and 4.0 x Lsat | 580 (220 / 180 / 180) | 0.72 h |
| B1, `DeFT_P_T` and `LaBFAR_T` on the fault patterns | 5850 (2304 / 1818 / 1728) | 5.70 h |
| B2, `DeFT_B_T` with the north VLs faulty | 270 (90 / 90 / 90) | 0.30 h |
| B2, `DeFT_B_T` on the fault patterns | 3240 (936 / 1152 / 1152) | 3.66 h |

Together **20.6 h** for 19102 runs (the timing runs are among them). `PROMPT.md` sets no budget in hours; all parts are run, in this order. If the run has to
be cut, the last part (`DeFT_B_T` on the fault patterns) is what is left out, as `PROMPT.md` says, and the report says so.
