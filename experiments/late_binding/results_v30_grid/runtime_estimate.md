# Run-time estimate v30, Parts B to F (experiments_v30.py t_timing)

Timing runs (runs of the designs, kept; nothing of their results was looked at), 12 processes, one set after the other, no other job of this round next to a
set; what else ran on the PC at that time is in `DECISIONS.md`. The estimate is taken as measured (`PREREGISTRATION.md`, "Time rule"). A part is estimated with
the seconds per run of the set of its kind and size: Parts B, F1, F2 and F3 with the set of Part B, Part C and Part D with their own, E1, E2 and E3 with the set of E1.

| set | size | timing runs | wall | per run |
|---|---|---|---|---|
| the new loads of the fault cells (Part B): seed 151, masks 1 and 2 of every (size, rate), the loads 0.2, 1.2 and 2.4 x Lsat | 2x2 | 240 (0 missing) | 222 s | 0.93 s |
| X_i7 without faults (Part C): seed 121, the loads 0.2, 1.2 and 2.4 x Lsat | 2x2 | 72 (0 missing) | 90 s | 1.25 s |
| the loads beyond the ladder (Part D): seed 121, the eight scenarios of round 25, 3.0 and 4.0 x Lsat | 2x2 | 92 (0 missing) | 121 s | 1.31 s |
| DeFT_P_i7 and DeFT_B_i7 under faults (E1): seed 151, masks 1 and 2 of every (size, rate), the loads 0.5, 1.2 and 2.4 x Lsat | 2x2 | 96 (0 missing) | 114 s | 1.19 s |
| the new loads of the fault cells (Part B): seed 151, masks 1 and 2 of every (size, rate), the loads 0.2, 1.2 and 2.4 x Lsat | 3x3 | 240 (0 missing) | 823 s | 3.43 s |
| X_i7 without faults (Part C): seed 121, the loads 0.2, 1.2 and 2.4 x Lsat | 3x3 | 72 (0 missing) | 341 s | 4.74 s |
| the loads beyond the ladder (Part D): seed 121, the eight scenarios of round 25, 3.0 and 4.0 x Lsat | 3x3 | 92 (0 missing) | 399 s | 4.33 s |
| DeFT_P_i7 and DeFT_B_i7 under faults (E1): seed 151, masks 1 and 2 of every (size, rate), the loads 0.5, 1.2 and 2.4 x Lsat | 3x3 | 96 (0 missing) | 459 s | 4.78 s |
| the new loads of the fault cells (Part B): seed 151, masks 1 and 2 of every (size, rate), the loads 0.2, 1.2 and 2.4 x Lsat | 4x4 | 240 (0 missing) | 1795 s | 7.48 s |
| X_i7 without faults (Part C): seed 121, the loads 0.2, 1.2 and 2.4 x Lsat | 4x4 | 72 (0 missing) | 714 s | 9.91 s |
| the loads beyond the ladder (Part D): seed 121, the eight scenarios of round 25, 3.0 and 4.0 x Lsat | 4x4 | 92 (0 missing) | 820 s | 8.91 s |
| DeFT_P_i7 and DeFT_B_i7 under faults (E1): seed 151, masks 1 and 2 of every (size, rate), the loads 0.5, 1.2 and 2.4 x Lsat | 4x4 | 96 (0 missing) | 916 s | 9.55 s |

| part (in the order of work) | runs | estimate | kept |
|---|---|---|---|
| Part B | 19200 | 21.0 h | yes |
| Part C | 3600 | 5.3 h | yes |
| Part D | 3840 | 5.2 h | yes |
| E1, the rates 1/16 and 4/16 | 6912 | 9.9 h | yes |
| E1, the rates 2/16 and 8/16 | 6912 | 9.9 h | yes |
| E2 | 6912 | 9.9 h | yes |
| F1 | 3840 | 4.2 h | yes |
| F2 | 1920 | 2.1 h | yes |
| F3 | 3840 | 4.2 h | yes |
| E3 | 6912 | 9.9 h | dropped |

Together **81.8 h** for 63888 runs. Rule (pre-registered): above 80 h drop from the end of the order of work (E3, F3, F2, F1, E2), then the rates 2/16 and 8/16
of E1; Parts B, C and D and the rates 1/16 and 4/16 of E1 are never dropped.

**Dropped: E3.** Estimate of what is run: 71.8 h. What is dropped is taken back in the reverse order if the measured speed allows it (`time_rule.md`).
