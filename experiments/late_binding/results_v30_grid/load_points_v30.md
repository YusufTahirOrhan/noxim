# Load points of v30 (experiments_v30.py a2_loads)

No ladder is measured in this round: every load is computed from an Lsat and a grid that an earlier round stored.

## The nine loads of the fault cells of round 26

For each of the 384 cells (mask, traffic) of `results_v26_faults/load_points_v26.json`: the nine-load ladder by the rule of round 25 from the stored `lsat` and
`grid` (for the multiples 0.2, 0.5, 0.8, 1.0, 1.2, 1.4, 1.6, 2.0, 2.4: `round(max(grid, round(m * lsat / grid) * grid), 4)`, raised by one grid step if it is
not above the load before it). Check: the loads 2, 4, 6 and 8 of this ladder are the four stored loads of the cell.

**Cells: 384; cells in which the check fails: 0; new (cell, load) pairs: 1920 (5 per cell).**

Cells in which a load was raised by a grid step because it was not above the load before it: 0.

| size | rate | cells | Lsat (mean, range) | cells on the 0.0001 grid | the lowest new load (0.2 x Lsat): range | the highest new load (2.4 x Lsat): range |
|---|---|---|---|---|---|---|
| 2x2 | 1/16 | 32 | 0.0092 (0.0065-0.0120) | 0 | 0.0015-0.0025 | 0.0155-0.0290 |
| 2x2 | 2/16 | 32 | 0.0085 (0.0060-0.0110) | 0 | 0.0010-0.0020 | 0.0145-0.0265 |
| 2x2 | 4/16 | 32 | 0.0075 (0.0055-0.0105) | 0 | 0.0010-0.0020 | 0.0130-0.0250 |
| 2x2 | 8/16 | 32 | 0.0049 (0.0041-0.0075) | 12 | 0.0008-0.0015 | 0.0098-0.0180 |
| 3x3 | 1/16 | 32 | 0.0059 (0.0031-0.0090) | 16 | 0.0006-0.0020 | 0.0074-0.0215 |
| 3x3 | 2/16 | 32 | 0.0051 (0.0028-0.0085) | 18 | 0.0006-0.0015 | 0.0067-0.0205 |
| 3x3 | 4/16 | 32 | 0.0044 (0.0027-0.0070) | 21 | 0.0005-0.0015 | 0.0065-0.0170 |
| 3x3 | 8/16 | 32 | 0.0032 (0.0023-0.0041) | 32 | 0.0005-0.0008 | 0.0055-0.0098 |
| 4x4 | 1/16 | 32 | 0.0042 (0.0016-0.0075) | 17 | 0.0003-0.0015 | 0.0038-0.0180 |
| 4x4 | 2/16 | 32 | 0.0039 (0.0016-0.0070) | 19 | 0.0003-0.0015 | 0.0038-0.0170 |
| 4x4 | 4/16 | 32 | 0.0032 (0.0014-0.0060) | 26 | 0.0003-0.0010 | 0.0034-0.0145 |
| 4x4 | 8/16 | 32 | 0.0025 (0.0012-0.0036) | 32 | 0.0002-0.0007 | 0.0029-0.0086 |

The ladder of every cell is in `load_points_v30.json` (`fault`: `eval` = the nine loads, `new` = the five that this round runs).

## Two loads beyond the ladder (Part D)

For the 24 cells of `results_v25_confirm/load_points_v25.json` that `eval_runs.csv` uses and the 9 cells of `results_v29_review/load_points_v29.json`: 3.0 and
4.0 x Lsat, rounded to the grid of the cell by the same expression. Check: the stored ladder of each cell is the ladder of the rule.

| size | scenario | from | grid | Lsat | the ninth load (2.4 x Lsat) | 3.0 x Lsat | 4.0 x Lsat | offered at 4.0 x Lsat (flits/node/cycle) |
|---|---|---|---|---|---|---|---|---|
| 2x2 | uniform | round 25 | 0.0005 | 0.013 | 0.031 | 0.039 | 0.052 | 0.416 |
| 2x2 | localized | round 25 | 0.0005 | 0.016 | 0.0385 | 0.048 | 0.064 | 0.512 |
| 2x2 | hotspot | round 25 | 0.0005 | 0.0075 | 0.018 | 0.0225 | 0.03 | 0.240 |
| 2x2 | chipperm | round 25 | 0.0005 | 0.0115 | 0.0275 | 0.0345 | 0.046 | 0.368 |
| 2x2 | chiptrans | round 25 | 0.0005 | 0.0115 | 0.0275 | 0.0345 | 0.046 | 0.368 |
| 2x2 | movinghot | round 25 | 0.0005 | 0.0085 | 0.0205 | 0.0255 | 0.034 | 0.272 |
| 2x2 | uniform+f | round 25 | 0.0005 | 0.01 | 0.024 | 0.03 | 0.04 | 0.320 |
| 2x2 | hotspot+f | round 25 | 0.0005 | 0.006 | 0.0145 | 0.018 | 0.024 | 0.192 |
| 3x3 | uniform | round 25 | 0.0005 | 0.01 | 0.024 | 0.03 | 0.04 | 0.320 |
| 3x3 | localized | round 25 | 0.0005 | 0.0145 | 0.035 | 0.0435 | 0.058 | 0.464 |
| 3x3 | hotspot | round 25 | 0.0001 | 0.0031 | 0.0074 | 0.0093 | 0.0124 | 0.099 |
| 3x3 | chipperm | round 25 | 0.0005 | 0.0075 | 0.018 | 0.0225 | 0.03 | 0.240 |
| 3x3 | chiptrans | round 25 | 0.0005 | 0.0055 | 0.013 | 0.0165 | 0.022 | 0.176 |
| 3x3 | movinghot | round 25 | 0.0001 | 0.0041 | 0.0098 | 0.0123 | 0.0164 | 0.131 |
| 3x3 | uniform+f | round 25 | 0.0005 | 0.007 | 0.017 | 0.021 | 0.028 | 0.224 |
| 3x3 | hotspot+f | round 25 | 0.0001 | 0.0028 | 0.0067 | 0.0084 | 0.0112 | 0.090 |
| 4x4 | uniform | round 25 | 0.0005 | 0.008 | 0.019 | 0.024 | 0.032 | 0.256 |
| 4x4 | localized | round 25 | 0.0005 | 0.0125 | 0.03 | 0.0375 | 0.05 | 0.400 |
| 4x4 | hotspot | round 25 | 0.0001 | 0.0016 | 0.0038 | 0.0048 | 0.0064 | 0.051 |
| 4x4 | chipperm | round 25 | 0.0005 | 0.006 | 0.0145 | 0.018 | 0.024 | 0.192 |
| 4x4 | chiptrans | round 25 | 0.0001 | 0.0043 | 0.0103 | 0.0129 | 0.0172 | 0.138 |
| 4x4 | movinghot | round 25 | 0.0001 | 0.0028 | 0.0067 | 0.0084 | 0.0112 | 0.090 |
| 4x4 | uniform+f | round 25 | 0.0005 | 0.006 | 0.0145 | 0.018 | 0.024 | 0.192 |
| 4x4 | hotspot+f | round 25 | 0.0001 | 0.0016 | 0.0038 | 0.0048 | 0.0064 | 0.051 |
| 2x2 | tornado | round 29 | 0.0005 | 0.013 | 0.031 | 0.039 | 0.052 | 0.416 |
| 2x2 | neighbour | round 29 | 0.0005 | 0.0105 | 0.025 | 0.0315 | 0.042 | 0.336 |
| 2x2 | randperm | round 29 | 0.0005 | 0.0125 | 0.03 | 0.0375 | 0.05 | 0.400 |
| 3x3 | tornado | round 29 | 0.0005 | 0.0085 | 0.0205 | 0.0255 | 0.034 | 0.272 |
| 3x3 | neighbour | round 29 | 0.0005 | 0.0085 | 0.0205 | 0.0255 | 0.034 | 0.272 |
| 3x3 | randperm | round 29 | 0.0005 | 0.009 | 0.0215 | 0.027 | 0.036 | 0.288 |
| 4x4 | tornado | round 29 | 0.0005 | 0.007 | 0.017 | 0.021 | 0.028 | 0.224 |
| 4x4 | neighbour | round 29 | 0.0005 | 0.0095 | 0.023 | 0.0285 | 0.038 | 0.304 |
| 4x4 | randperm | round 29 | 0.0005 | 0.0075 | 0.018 | 0.0225 | 0.03 | 0.240 |

Traffic tables of the new loads (`experiments_v5.gen_tables`, which calls `gen_traffic.py` as in every round; a table depends on the size, the pattern and
the rate, not on the mask): 336 distinct (size, pattern, rate); missing after the generation: 0.
