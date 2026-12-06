# Findings v30: one load grid

Round 30 (2 to 6 December 2026) puts the throughput figures that the paper gives under random VL faults, and those of the references with
7-flit interposer buffers, on the nine loads of the ladder; runs the DeFT variants with the main row's area under faults; and looks two
loads beyond the ladder. The gates pass (regression 84 / 84, reuse check 372 / 372, drain tests 48 / 48). The 56,976 runs of Parts B, C, D,
E1, E2, F1, F2 and F3 are done: no run is missing and no run has a dead-end event. **E3 was not run** (6,912 runs: `DeFT_Dis_i7` and
`DeFT_Ran_i7` at the rates 1/16 and 2/16): the time rule dropped it after the timing runs and never took it back. Nothing was retuned, no
row was changed, no source file of the simulator was touched and no file of an earlier round was modified. Design, the two families and
what was stated in advance: `PREREGISTRATION.md`, committed before any run of Parts B to F. Choices that the prompt left open:
`DECISIONS.md`. Every table: `report/summary.md`. Tables for the paper: `paper_data/`.

How to read the numbers. Effects are in per cent. Three values a / b / c are 2x2 / 3x3 / 4x4. Four values of one size are the rates 1/16,
2/16, 4/16 and 8/16 of faulty VLs. [x, y] is a 95 % interval, over the 16 masks of a size and rate under faults and over the ten seeds
without faults. THR = the largest accepted throughput over the nine loads of the ladder; LAT and P99 = mean and 99th-percentile latency at
1.0 x Lsat of DeFT_P. "Four loads" = THR over 0.5, 1.0, 1.4 and 2.0 x Lsat, as rounds 26 to 29 reported it under faults. In a family, "n.s."
means an adjusted p of 0.05 or more. Only the two families are tested; everything else is descriptive and unadjusted.

## The answer in short

* **The nine loads change no verdict and almost no number under faults.** Family 26': 22 of 24 supported, none against, and the two tests
  that are not significant are those of round 26 (2x2 at 8/16). The THR effect against the best DeFT variant is +3.0 / +3.0 / +2.5 / +0.5 %
  on 2x2, +5.6 / +4.7 / +3.3 / +1.4 % on 3x3 and +8.7 / +6.7 / +5.2 / +2.2 % on 4x4. No value moves by more than 0.3 points against round 26
  (+3.3 / +3.0 / +2.6 / +0.6, +5.5 / +4.6 / +3.2 / +1.4, +8.9 / +6.8 / +4.9 / +2.0).
* **The hotspot gains of round 26 were not a point too high.** Under hotspot traffic the gain against the best variant moves by between
  -0.85 and +0.52 points and is lower with nine loads in 5 of the 12 (size, rate); the mean change is +0.03 points. What the nine loads do
  lower is the gain against DeFT_P alone where DeFT_P's throughput still rises at the top of the ladder: by 3.0 points under hotspot
  traffic on 4x4 at 1/16 (+23.2 against +26.2 %).
* **With nine loads the main row is behind the best variant in fewer masks, not more:** in THR in 10 of 192 masks and 34 of 384 cells
  (four loads: 15 and 41); 7 of the 10 masks are on 2x2 at 8/16.
* **Without faults, against references with the main row's area (Part C), the nine loads move THR by at most half a point:** -3.5 / +3.2 /
  +1.3 % against the best of the four (four loads: -3.4 / +3.4 / +1.8) and +0.3 (n.s.) / +5.6 / +3.2 % against the better DeFT variant
  (+0.1 / +5.5 / +3.6).
* **Under faults at equal area (Part E, the new result of this round) the lead holds up to a quarter of the VLs faulty and is gone at
  half.** Family 30: 16 of 24 supported, none against, 8 not significant. Against the better of `DeFT_P_i7` and `DeFT_B_i7` the main row
  has THR +1.3 / +2.9 / +5.2 % at 1/16 and +1.0 (n.s.) / +1.7 / +3.1 % at 4/16, and 7 to 12 % less latency from 1/16 to 4/16 on every
  size. At 8/16 it has no lead on any size: THR -0.6 / -0.1 / +0.3 % and LAT +3.2 / +5.7 / +3.6 %, all six not significant. A DeFT variant
  with the same router area is level with the main row there. It is not shown to be ahead.
* **`DeFT_Dis_i7` and `DeFT_Ran_i7` change little where they ran (E2):** at 4/16 and 8/16 they take 0.0 to 0.3 points of the THR effect
  and add 0.0 to 1.0 points to the LAT effect.
* **Beyond the ladder (Part D) the means over the six scenarios hold, single scenarios do not.** With the highest load at 4.0 x Lsat the
  effect over the six scenarios is +7.1 / +13.6 / +11.3 % against DeFT_P (+7.3 / +14.1 / +12.0 with nine loads) and -0.9 / +6.0 / +6.0 %
  against the best reference (+0.0 / +6.7 / +6.0). But in the eight (scenario, size) in which the accepted throughput of every row keeps
  rising beyond 2.4 x Lsat (chiptrans and randperm on every size, tornado on 2x2, chipperm on 3x3) the main row rises least of the six
  rows in seven. Over tornado, neighbour and randperm the effect against the best reference goes from -1.7 / +6.8 / +7.5 % to -7.5 /
  +4.5 / +4.9 %. The hotspot gain against DeFT_P on 4x4 keeps falling: +24.4, +20.9, +18.5 %.
* **The three clauses of Part F hold with nine loads** (the second row of round 26, `EB_best`, `LB_noVLrep`).

## The eleven questions

### 1. Regression, reuse check and drain tests: all pass? How many runs were compared in A1, and are they identical in every statistic?

**All pass. 372 runs were compared in A1, and all 372 are identical in every column of their per-run file.**

* **Regression** (`regression.md`): 84 of 84 configurations are byte-identical to the build of the last commit of round 29 (1bc919f), with
  the options absent and with every option given at its default, and to the e7569b1 build. `bin/noxim` is the binary that ran round 29;
  no source file of the simulator differs from 1bc919f and nothing was built again.
* **Reuse check** (`reuse_check.md`): 288 runs of `fault_rate_runs.csv` (round 26), 36 of `eval_runs.csv` (round 25), 24 of
  `ipos7_runs.csv` and 6 of `heldout_runs.csv` (round 29), 6 of `fault_runs.csv` (`EB_best`) and 12 of `novlrep_runs.csv` (`LB_noVLrep`,
  round 28) were made again with the row definitions of their round. Each was compared with its row of the per-run file as text, in
  every column: accepted throughput, mean latency, P99, injected and received packets, dead-end events, the VL counters and the counters
  of the selection. 372 of 372 are identical.
* **Drain tests** (`drain_v30.csv`): `DeFT_Dis_i7`, `DeFT_Ran_i7`, `DeFT_P_i7` and `DeFT_B_i7` on mask 1 of every (size, rate) of round
  26, all pairs: 48 of 48 pass, no dead-end event.
* **In the runs of the round:** dead-end events 0 in each of the 56,976 runs. The check of every part passed before its per-run file was
  written (no run missing, no run twice).

### 2. The loads: 384 cells with nine loads each after Part B? No (row, cell, seed) with a load missing or twice?

**Yes. All 384 cells have nine distinct loads, and no (row, cell, seed) has a load missing or twice.**

* The five rows of Part B on the nine loads are 34,560 runs: 15,360 of round 26 and 19,200 of this round. In the two files together:
  34,560 of 34,560 found, 0 missing, 0 in both files or twice in one; 3,840 of 3,840 (row, cell, seed) have all nine loads
  (`report/summary_B.md`, head).
* The loads were not measured again (A2, `load_points_v30.md`): in all 384 cells the loads 2, 4, 6 and 8 of the ladder computed from the
  stored Lsat and grid are the four loads that round 26 ran; every cell gets five new loads, 1,920 new (cell, load) pairs, as the prompt
  computed; no load had to be raised by a grid step.
* The four-load values in this report are computed here from `fault_rate_runs.csv`. The primary family of round 26 computed this way equals
  `results_v26_faults/report/primary.csv` in 24 of 24 tests (effect, interval and verdict).
* The sixth row of round 26, `CI_heurLA_O_LF`, has the nine loads as well (F1), and so have `EB_best` on its 192 cells (F2) and
  `LB_noVLrep` on the 384 cells (F3).

### 3. Family 26': how many of 24 supported, which against? Which tests changed their verdict against round 26?

**22 of 24 supported, none against, 2 not significant. No test changed its verdict against round 26.**

| size | rate | THR: effect [95 % CI] | p (Holm) | verdict | four loads (round 26): effect, verdict | LAT at 1.0 x Lsat: effect [95 % CI] | p (Holm) | verdict | round 26: verdict |
|---|---|---|---|---|---|---|---|---|---|
| 2x2 | 1/16 | +3.0 [+2.4, +3.7] | 9.3e-07 | **supported** | +3.3 [+2.5, +4.1], supported | -18.9 [-21.7, -15.9] | 4.4e-08 | **supported** | supported |
| 2x2 | 2/16 | +3.0 [+2.1, +3.8] | 2.1e-05 | **supported** | +3.0 [+2.1, +4.0], supported | -17.3 [-19.9, -14.7] | 3.2e-08 | **supported** | supported |
| 2x2 | 4/16 | +2.5 [+1.6, +3.4] | 0.00016 | **supported** | +2.6 [+1.8, +3.5], supported | -16.9 [-20.1, -13.5] | 9.2e-07 | **supported** | supported |
| 2x2 | 8/16 | +0.5 [-0.4, +1.5] | 0.238 | **n.s.** | +0.6 [-0.5, +1.7], n.s. | -6.0 [-10.9, -0.8] | 0.056 | **n.s.** | n.s. |
| 3x3 | 1/16 | +5.6 [+5.1, +6.1] | 2.8e-12 | **supported** | +5.5 [+5.1, +6.0], supported | -18.4 [-20.5, -16.3] | 8.3e-10 | **supported** | supported |
| 3x3 | 2/16 | +4.7 [+3.4, +5.9] | 1e-05 | **supported** | +4.6 [+3.2, +5.9], supported | -16.6 [-20.4, -12.7] | 7.4e-06 | **supported** | supported |
| 3x3 | 4/16 | +3.3 [+2.2, +4.4] | 5.1e-05 | **supported** | +3.2 [+2.1, +4.4], supported | -16.0 [-20.0, -11.9] | 1.4e-05 | **supported** | supported |
| 3x3 | 8/16 | +1.4 [+0.7, +2.1] | 0.003 | **supported** | +1.4 [+0.6, +2.1], supported | -7.1 [-10.4, -3.6] | 0.003 | **supported** | supported |
| 4x4 | 1/16 | +8.7 [+7.3, +10.1] | 1.1e-08 | **supported** | +8.9 [+7.5, +10.3], supported | -19.6 [-22.9, -16.1] | 3.1e-07 | **supported** | supported |
| 4x4 | 2/16 | +6.7 [+4.8, +8.6] | 1.3e-05 | **supported** | +6.8 [+4.8, +8.9], supported | -19.6 [-23.8, -15.3] | 4.1e-06 | **supported** | supported |
| 4x4 | 4/16 | +5.2 [+3.9, +6.6] | 7.4e-06 | **supported** | +4.9 [+3.5, +6.4], supported | -18.0 [-22.2, -13.6] | 1e-05 | **supported** | supported |
| 4x4 | 8/16 | +2.2 [+1.4, +3.0] | 0.00017 | **supported** | +2.0 [+1.0, +2.9], supported | -13.2 [-16.9, -9.4] | 3.6e-05 | **supported** | supported |

* The two tests that are not significant are those of round 26: 2x2 at 8/16, THR +0.5 [-0.4, +1.5] (adjusted p 0.238) and LAT -6.0
  [-10.9, -0.8] (0.056).
* The twelve LAT tests are the runs of round 26; their effects and intervals are the same, and so are their verdicts after the
  adjustment together with the new THR tests.
* The largest change of a THR effect is +0.29 points (4x4 at 4/16: +5.2 against +4.9 %).
* A script that shares no code with the report computes the family again from the per-run files: 24 of 24 tests agree in effect,
  interval, adjusted p and verdict (`report/families_check.md`).

### 4. Part B: the THR effect per size and rate against the best variant and against DeFT_P, for both traffic patterns together and for each, next to the four-load value. What is the largest change, and is the gain under hotspot traffic lower with nine loads?

**Against the best variant the largest change is 0.3 points over both patterns (4x4 at 4/16, +0.29), 0.8 points under uniform traffic (4x4 at
2/16, -0.82) and 0.9 points under hotspot traffic (2x2 at 1/16, -0.85). The gain under hotspot traffic is not lower with nine loads: it is
lower in 5 of the 12 (size, rate) and higher in 7, and the mean change is +0.03 points. Against DeFT_P the largest change is -1.6 points over
both patterns and -3.0 points under hotspot traffic, both on 4x4 at 1/16.**

Each cell: the effect with nine loads [95 % CI] | with four loads | the difference in points (`report/summary_B.md`, B.2).

| size | rate | against | both patterns: nine | four | difference | uniform: nine | four | difference | hotspot: nine | four | difference |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2x2 | 1/16 | best reference | +3.0 [+2.4, +3.7] | +3.3 [+2.5, +4.1] | -0.2 | +3.9 [+3.0, +4.8] | +3.5 [+2.6, +4.5] | +0.4 | +2.2 [+1.5, +2.8] | +3.0 [+2.2, +3.9] | -0.9 |
| 2x2 | 1/16 | DeFT_P | +14.5 [+13.4, +15.5] | +14.9 [+13.7, +16.1] | -0.4 | +5.8 [+4.7, +6.9] | +5.9 [+4.5, +7.2] | -0.1 | +23.9 [+22.5, +25.3] | +24.7 [+23.2, +26.2] | -0.8 |
| 2x2 | 2/16 | best reference | +3.0 [+2.1, +3.8] | +3.0 [+2.1, +4.0] | -0.1 | +3.3 [+2.2, +4.4] | +3.4 [+2.1, +4.6] | -0.1 | +2.6 [+1.6, +3.7] | +2.7 [+1.6, +3.8] | -0.1 |
| 2x2 | 2/16 | DeFT_P | +14.5 [+13.3, +15.7] | +15.7 [+14.2, +17.2] | -1.2 | +6.5 [+5.3, +7.6] | +7.4 [+6.0, +8.9] | -1.0 | +23.1 [+21.7, +24.7] | +24.6 [+22.6, +26.6] | -1.4 |
| 2x2 | 4/16 | best reference | +2.5 [+1.6, +3.4] | +2.6 [+1.8, +3.5] | -0.2 | +2.1 [+0.7, +3.4] | +2.1 [+0.7, +3.5] | -0.1 | +2.9 [+1.8, +4.0] | +3.1 [+2.2, +4.1] | -0.3 |
| 2x2 | 4/16 | DeFT_P | +12.7 [+11.3, +14.2] | +13.0 [+11.7, +14.4] | -0.3 | +4.0 [+2.1, +5.9] | +4.1 [+2.1, +6.1] | -0.1 | +22.2 [+20.6, +23.9] | +22.8 [+21.1, +24.5] | -0.6 |
| 2x2 | 8/16 | best reference | +0.5 [-0.4, +1.5] | +0.6 [-0.5, +1.7] | -0.0 | +0.6 [-0.5, +1.7] | +0.7 [-0.5, +2.0] | -0.2 | +0.5 [-0.4, +1.4] | +0.5 [-0.5, +1.4] | +0.1 |
| 2x2 | 8/16 | DeFT_P | +3.8 [+1.1, +6.6] | +3.6 [+0.8, +6.4] | +0.2 | +1.7 [+0.3, +3.0] | +1.7 [+0.3, +3.1] | -0.0 | +6.0 [+1.7, +10.4] | +5.5 [+1.3, +9.9] | +0.4 |
| 3x3 | 1/16 | best reference | +5.6 [+5.1, +6.1] | +5.5 [+5.1, +6.0] | +0.0 | +8.8 [+7.8, +9.8] | +8.6 [+7.7, +9.5] | +0.2 | +2.5 [+1.8, +3.1] | +2.6 [+1.8, +3.3] | -0.1 |
| 3x3 | 1/16 | DeFT_P | +16.8 [+15.7, +17.9] | +16.9 [+15.7, +18.1] | -0.1 | +12.8 [+11.1, +14.7] | +13.2 [+11.3, +15.2] | -0.4 | +20.8 [+20.1, +21.6] | +20.6 [+19.6, +21.7] | +0.2 |
| 3x3 | 2/16 | best reference | +4.7 [+3.4, +5.9] | +4.6 [+3.2, +5.9] | +0.1 | +6.6 [+4.2, +9.1] | +6.5 [+3.9, +9.2] | +0.1 | +2.8 [+1.9, +3.6] | +2.6 [+1.8, +3.5] | +0.2 |
| 3x3 | 2/16 | DeFT_P | +15.3 [+12.9, +17.8] | +15.2 [+13.0, +17.5] | +0.1 | +9.4 [+5.9, +13.0] | +9.8 [+6.3, +13.5] | -0.5 | +21.6 [+20.1, +23.1] | +20.8 [+19.8, +21.9] | +0.8 |
| 3x3 | 4/16 | best reference | +3.3 [+2.2, +4.4] | +3.2 [+2.1, +4.4] | +0.1 | +4.0 [+2.3, +5.8] | +4.0 [+2.0, +5.9] | +0.1 | +2.6 [+1.7, +3.4] | +2.5 [+1.7, +3.4] | +0.1 |
| 3x3 | 4/16 | DeFT_P | +12.4 [+9.4, +15.6] | +12.3 [+8.9, +15.7] | +0.2 | +6.2 [+3.7, +8.7] | +6.4 [+3.7, +9.2] | -0.2 | +19.0 [+14.1, +24.1] | +18.5 [+13.3, +23.8] | +0.6 |
| 3x3 | 8/16 | best reference | +1.4 [+0.7, +2.1] | +1.4 [+0.6, +2.1] | +0.0 | +0.5 [+0.1, +1.0] | +0.6 [+0.2, +1.0] | -0.1 | +2.2 [+0.9, +3.6] | +2.2 [+0.8, +3.5] | +0.1 |
| 3x3 | 8/16 | DeFT_P | +6.9 [+3.6, +10.2] | +7.0 [+3.9, +10.2] | -0.1 | +2.1 [+1.5, +2.8] | +2.0 [+1.3, +2.7] | +0.1 | +11.8 [+5.4, +18.6] | +12.2 [+5.9, +18.8] | -0.4 |
| 4x4 | 1/16 | best reference | +8.7 [+7.3, +10.1] | +8.9 [+7.5, +10.3] | -0.2 | +14.1 [+11.3, +16.9] | +14.4 [+11.6, +17.4] | -0.3 | +3.5 [+3.1, +4.0] | +3.6 [+3.1, +4.0] | -0.1 |
| 4x4 | 1/16 | DeFT_P | +19.4 [+17.7, +21.1] | +21.0 [+19.0, +23.0] | -1.6 | +15.8 [+13.2, +18.5] | +16.0 [+13.2, +18.9] | -0.2 | +23.2 [+22.0, +24.4] | +26.2 [+24.5, +27.9] | -3.0 |
| 4x4 | 2/16 | best reference | +6.7 [+4.8, +8.6] | +6.8 [+4.8, +8.9] | -0.1 | +10.9 [+7.0, +15.0] | +11.8 [+7.6, +16.1] | -0.8 | +2.6 [+2.2, +3.0] | +2.1 [+1.5, +2.8] | +0.5 |
| 4x4 | 2/16 | DeFT_P | +17.0 [+14.4, +19.6] | +18.1 [+15.0, +21.2] | -1.1 | +13.0 [+9.2, +16.9] | +14.2 [+10.1, +18.4] | -1.2 | +21.1 [+18.7, +23.6] | +22.1 [+18.8, +25.5] | -1.0 |
| 4x4 | 4/16 | best reference | +5.2 [+3.9, +6.6] | +4.9 [+3.5, +6.4] | +0.3 | +6.9 [+4.2, +9.8] | +6.8 [+4.0, +9.7] | +0.1 | +3.5 [+2.8, +4.3] | +3.1 [+2.2, +3.9] | +0.5 |
| 4x4 | 4/16 | DeFT_P | +13.3 [+11.1, +15.6] | +13.2 [+10.8, +15.6] | +0.1 | +7.7 [+4.9, +10.6] | +7.9 [+5.0, +10.9] | -0.2 | +19.3 [+15.7, +23.0] | +18.8 [+14.9, +22.8] | +0.5 |
| 4x4 | 8/16 | best reference | +2.2 [+1.4, +3.0] | +2.0 [+1.0, +2.9] | +0.3 | +2.9 [+1.9, +3.9] | +2.7 [+1.5, +3.9] | +0.2 | +1.5 [+0.4, +2.6] | +1.2 [+0.1, +2.4] | +0.3 |
| 4x4 | 8/16 | DeFT_P | +6.0 [+3.6, +8.4] | +5.9 [+3.4, +8.4] | +0.1 | +4.7 [+3.5, +5.9] | +4.7 [+3.4, +6.0] | +0.0 | +7.3 [+2.7, +12.0] | +7.1 [+2.3, +12.1] | +0.2 |

* **Against the best variant, both patterns:** the change is between -0.24 and +0.29 points (mean -0.01); lower with nine loads in 6 of
  the 12 (size, rate).
* **Uniform traffic:** between -0.82 and +0.38 points (mean -0.04). One change is above half a point: 4x4 at 2/16, +10.9 against +11.8 %.
* **Hotspot traffic:** between -0.85 and +0.52 points (mean +0.03). The gains are +2.2 / +2.6 / +2.9 / +0.5 % on 2x2, +2.5 / +2.8 / +2.6 /
  +2.2 % on 3x3 and +3.5 / +2.6 / +3.5 / +1.5 % on 4x4. With four loads they were +3.0 / +2.7 / +3.1 / +0.5, +2.6 / +2.6 / +2.5 / +2.2 and
  +3.6 / +2.1 / +3.1 / +1.2. On 3x3 and 4x4 the eight values change by between -0.1 and +0.5 points. The +1.4 points in favour of the
  main row that four loads gave on 4x4 with the north VL of every chiplet faulty (the prompt, "Where we are") does not show on random
  masks.
* **Against DeFT_P** the change over both patterns is -0.4 / -1.2 / -0.3 / +0.2 points on 2x2, -0.1 / +0.1 / +0.2 / -0.1 on 3x3 and -1.6 /
  -1.1 / +0.1 / +0.1 on 4x4. Under hotspot traffic it is lower in 6 of the 12, most on 4x4 at 1/16 (+23.2 against +26.2 %).
* **Why the comparison with the best variant moves so little** (B.9, B.7, B.8). The THR of a row over nine loads is 0.2 to 6.1 % above its
  THR over four loads, in most groups 1 to 2 %. The main row and DeFT_B, which is the best variant in 74 % of the cells, rise by about the
  same amount. DeFT_P and DeFT_Dis rise more where their accepted throughput still climbs at 2.4 x Lsat: +6.0 and +6.1 % under hotspot
  traffic on 4x4 at 1/16, against +3.4 % for the main row and +3.5 % for DeFT_B.
* **THR is still a lower bound in some cells** (B.8). The largest accepted throughput is at the ninth load in 324 of the 1,920 (row,
  cell) pairs: DeFT_P 98, DeFT_B 59, DeFT_Dis 97, DeFT_Ran 20, the main row 50, of 384 each.
* Every effect in LAT, P99 and LAT at 0.5 x Lsat equals its value of round 26 (B.4): these are the same runs.

### 5. In how many masks and cells is the main row behind the best variant, with nine loads?

**In THR in 10 of the 192 masks and 34 of the 384 (mask, traffic) cells; with four loads in 15 and 41. In LAT in 6 masks and 16 cells, as
in round 26.** A mask counts if its value (the mean over the two traffic patterns and the two seeds) is on the wrong side of zero, a cell
if its mean over the two seeds is.

| size | rate | THR behind the best reference, nine loads: masks / cells | four loads: masks / cells | THR behind DeFT_P, nine: masks / cells | four: masks / cells | LAT behind the best reference: masks / cells |
|---|---|---|---|---|---|---|
| 2x2 | 1/16 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 2x2 | 2/16 | 1 / 3 | 1 / 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| 2x2 | 4/16 | 0 / 3 | 1 / 3 | 0 / 1 | 0 / 3 | 0 / 0 |
| 2x2 | 8/16 | 7 / 16 | 7 / 15 | 2 / 6 | 2 / 4 | 4 / 10 |
| 3x3 | 1/16 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 3x3 | 2/16 | 0 / 1 | 0 / 2 | 0 / 1 | 0 / 0 | 0 / 0 |
| 3x3 | 4/16 | 0 / 0 | 1 / 2 | 0 / 0 | 0 / 1 | 0 / 2 |
| 3x3 | 8/16 | 1 / 6 | 3 / 6 | 0 / 3 | 0 / 1 | 2 / 3 |
| 4x4 | 1/16 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 4x4 | 2/16 | 0 / 1 | 0 / 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| 4x4 | 4/16 | 0 / 0 | 0 / 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| 4x4 | 8/16 | 1 / 4 | 2 / 5 | 0 / 2 | 0 / 2 | 0 / 1 |
| all | all (192 masks, 384 cells) | 10 / 34 | 15 / 41 | 2 / 13 | 2 / 11 | 6 / 16 |

* 7 of the 10 masks and 16 of the 34 cells are on 2x2 at 8/16, where the THR test is not significant. Outside the rate 8/16 the main row
  is behind in THR in one mask (2x2 at 2/16) and eight cells.
* Against DeFT_P alone it is behind in THR in 2 masks and 13 cells (four loads: 2 and 11), all but two cells at 8/16.
* By the structure of the mask (B.6): with no chiplet left with one functional VL the THR effect is +2.9 / +5.1 / +8.4 %; in the groups
  with one or more such chiplets it is between -0.5 and +4.7 % (four loads: -0.5 to +4.0).

### 6. Part C: the main row against the best of the four `X_i7` and against the best of the two DeFT variants, with nine loads on both sides, next to the four-load values

**Against the best of the four: THR -3.5 / +3.2 / +1.3 % (four loads: -3.4 / +3.4 / +1.8). Against the better of `DeFT_P_i7` and
`DeFT_B_i7`: +0.3 (not different from zero) / +5.6 / +3.2 % (+0.1 / +5.5 / +3.6). The largest change over the six scenarios is half a point,
on 4x4. LAT and P99 are the runs of round 29 and do not change.**

Against the best of the four `X_i7` (`report/summary_C.md`, C.1):

| scenarios | THR, nine loads [95 % CI] | THR, four loads (round 29) | difference (points) | LAT at 1.0 x Lsat | P99 |
|---|---|---|---|---|---|
| all six | -3.5 [-3.7, -3.2] / +3.2 [+2.7, +3.8] / +1.3 [+0.9, +1.6] | -3.4 [-3.7, -3.1] / +3.4 [+3.0, +3.9] / +1.8 [+1.4, +2.1] | -0.1 / -0.2 / -0.5 | -0.5 [-2.7, +1.8] / -1.6 [-2.5, -0.7] / -2.4 [-3.9, -0.9] | -4.4 [-10.3, +1.8] / -8.6 [-10.6, -6.5] / -12.5 [-15.8, -9.0] |
| the four tuning scenarios | -0.3 [-0.6, -0.0] / +7.8 [+7.2, +8.4] / +3.4 [+3.0, +3.7] | -0.1 [-0.4, +0.2] / +8.2 [+7.6, +8.8] / +3.8 [+3.4, +4.3] | -0.2 / -0.4 / -0.5 | -7.2 [-9.0, -5.4] / -8.4 [-9.3, -7.4] / -12.1 [-13.7, -10.4] | -14.7 [-18.8, -10.2] / -22.5 [-24.4, -20.6] / -25.9 [-29.2, -22.4] |
| localized and movinghot | -9.5 [-9.9, -9.1] / -5.3 [-6.0, -4.6] / -2.8 [-3.4, -2.2] | -9.6 [-10.4, -8.8] / -5.5 [-6.2, -4.9] / -2.3 [-2.9, -1.7] | +0.1 / +0.2 / -0.5 | +14.6 [+10.0, +19.5] / +13.5 [+11.0, +16.0] / +20.2 [+18.0, +22.6] | +19.8 [+4.7, +37.0] / +27.3 [+20.0, +35.0] / +22.1 [+16.9, +27.6] |

Against the better of `DeFT_P_i7` and `DeFT_B_i7` (C.2):

| scenarios | THR, nine loads [95 % CI] | THR, four loads (round 29) | difference (points) | LAT at 1.0 x Lsat | P99 |
|---|---|---|---|---|---|
| all six | +0.3 [-0.1, +0.6] / +5.6 [+5.2, +6.1] / +3.2 [+3.0, +3.5] | +0.1 [-0.1, +0.4] / +5.5 [+5.0, +5.9] / +3.6 [+3.3, +4.0] | +0.1 / +0.2 / -0.4 | -11.2 [-13.5, -8.8] / -10.0 [-10.9, -9.1] / -9.0 [-10.1, -7.9] | -21.8 [-25.9, -17.4] / -23.6 [-26.5, -20.6] / -20.3 [-22.8, -17.7] |
| the four tuning scenarios | +1.7 [+1.3, +2.1] / +8.9 [+8.6, +9.3] / +4.5 [+4.1, +4.8] | +1.9 [+1.6, +2.1] / +9.2 [+8.6, +9.8] / +4.9 [+4.4, +5.4] | -0.2 / -0.3 / -0.5 | -13.2 [-15.2, -11.2] / -12.7 [-13.8, -11.6] / -15.3 [-16.8, -13.8] | -25.5 [-28.9, -21.9] / -30.6 [-33.9, -27.3] / -29.7 [-32.7, -26.5] |
| localized and movinghot | -2.6 [-3.4, -1.8] / -0.7 [-1.5, +0.1] / +0.8 [+0.2, +1.3] | -3.2 [-3.8, -2.7] / -1.7 [-2.1, -1.3] / +1.1 [+0.5, +1.8] | +0.7 / +1.0 / -0.4 | -7.0 [-10.9, -2.9] / -4.2 [-7.2, -1.1] / +5.0 [+3.5, +6.6] | -13.7 [-22.7, -3.7] / -7.4 [-14.7, +0.6] / +2.4 [-1.2, +6.1] |

* **What round 29 found holds, with these numbers.** At the main row's area the best reference is ahead in throughput on 2x2; on 3x3
  and 4x4 the main row keeps a lead of 3.2 and 1.3 %, and the interval on 4x4 still excludes zero ([+0.9, +1.6]). Under `localized` and
  `movinghot` traffic it is behind the best of the four on every size (-9.5 / -5.3 / -2.8 %).
* **Two intervals change side.** On 2x2 over the four tuning scenarios the effect against the best of the four is -0.3 [-0.6, -0.0] with
  nine loads; with four it was -0.1 [-0.4, +0.2]. Against the DeFT pair under `localized` and `movinghot` on 3x3 it is -0.7 [-1.5, +0.1];
  with four loads it was -1.7 [-2.1, -1.3].
* **Single scenarios** (C.1, C.2, each scenario): the largest change is on 3x3, -1.8 points under `chipperm` (+25.9 against +27.7 %) and
  +1.3 points under `localized` against the DeFT pair (+0.5 against -0.8 %).
* **Against `MTR_i7` and `RC_i7` alone the change is larger on 4x4** (C.3, not asked for): over the six scenarios +3.6 [+3.1, +4.0] with
  nine loads against +5.2 [+4.9, +5.5] % with four, -1.6 points. It comes from hotspot traffic (+14.8 against +20.9 %) and `chipperm` (+4.6
  against +6.9 %), where the ninth load adds more to these two rows than to the main row. The best of the four is not touched by it,
  because under hotspot traffic on 4x4 the best of the four is a DeFT variant.
* The THR of each of the five rows is 3.3 to 4.1 % higher over nine loads than over four (C.5), about the same for the main row (+3.5 %)
  and for the references, which is why the comparison moves so little. `RC_i7` is the best of the four in 8 of the 18 cells of size and
  scenario, `MTR_i7` in 5, `DeFT_B_i7` in 4, `DeFT_P_i7` in 1, with nine and with four loads.

### 7. Part D: under which scenarios does the accepted throughput still rise beyond 2.4 x Lsat, and by how much? Which effects change by more than 1 point with the highest load at 3.0 or 4.0 x Lsat? Does the gain under hotspot traffic on 4x4 keep falling?

**It still rises for every row under chiptrans on every size (by 13.0 to 40.2 % from 2.4 to 4.0 x Lsat), under randperm on every size
(3.2 to 18.5 %), under chipperm on 3x3 (11.1 to 20.3 %) and under tornado on 2x2 (3.9 to 19.6 %). Under uniform, localized and neighbour
traffic no row changes by more than 2.4 %. Over the six scenarios together no effect changes by more than 1 point. Over tornado,
neighbour and randperm together the effect against the best reference falls by 5.8 / 2.3 / 2.6 points, and 17 of the 66 single cells
change by more than 1 point, 15 of them against the main row. The gain under hotspot traffic on 4x4 keeps falling: +24.4, +20.9 and +18.5 % with the highest load at 2.4, 3.0 and
4.0 x Lsat.**

The change of the accepted throughput from 2.4 to 4.0 x Lsat over the rows (lowest to highest), and what the two loads add to the largest
accepted throughput (`report/summary_D.md`, D.3; per row and per step in D.2, per load in `paper_data/beyond_ladder.csv`):

| scenario | 2x2: change 2.4 -> 4.0 | THR gain | 3x3: change | THR gain | 4x4: change | THR gain |
|---|---|---|---|---|---|---|
| uniform | -0.5 to +0.6 % | +0.0 to +0.0 % | -1.5 to +0.7 % | +0.0 to +0.1 % | -0.7 to +1.2 % | +0.0 to +0.4 % |
| localized | -0.5 to +0.4 % | +0.0 to +0.2 % | +0.3 to +1.9 % | +0.0 to +0.2 % | -0.8 to +0.4 % | +0.0 to +0.0 % |
| hotspot | -0.3 to +0.6 % | +0.0 to +0.5 % | -2.4 to +0.3 % | +0.0 to +1.1 % | -3.2 to +9.0 % | +0.0 to +9.0 % |
| chipperm | -0.3 to +1.4 % | +0.0 to +1.5 % | +11.1 to +20.3 % | +11.1 to +20.3 % | -0.4 to +0.6 % | +0.0 to +0.6 % |
| chiptrans | +13.0 to +18.2 % | +13.0 to +18.2 % | +30.1 to +40.2 % | +30.1 to +40.2 % | +28.1 to +35.9 % | +28.1 to +35.9 % |
| movinghot | -11.2 to +9.5 % | +0.0 to +9.5 % | -2.8 to +10.3 % | +0.5 to +10.3 % | -2.2 to +9.1 % | +0.0 to +9.1 % |
| uniform+f | +0.2 to +1.4 % | +0.0 to +0.0 % | -0.2 to +0.8 % | +0.0 to +0.4 % | -0.5 to +0.4 % | +0.0 to +0.0 % |
| hotspot+f | -0.4 to +1.6 % | +0.0 to +0.1 % | -3.0 to -1.3 % | +0.0 to +0.0 % | -7.3 to +3.8 % | +0.0 to +3.8 % |
| tornado | +3.9 to +19.6 % | +3.9 to +19.6 % | -0.2 to +6.9 % | +0.0 to +6.9 % | -0.1 to +7.0 % | +0.0 to +7.0 % |
| neighbour | -0.6 to +0.2 % | +0.0 to +0.0 % | -0.6 to +2.4 % | +0.0 to +0.3 % | -1.1 to +0.6 % | +0.0 to +0.0 % |
| randperm | +12.6 to +17.5 % | +12.6 to +17.5 % | +4.9 to +18.5 % | +4.9 to +18.5 % | +3.2 to +9.8 % | +3.2 to +9.8 % |

* **Where it rises.** In 8 of the 33 (scenario, size) every row gains more than 2 % from 2.4 to 4.0 x Lsat: chiptrans and randperm on the
  three sizes, chipperm on 3x3 and tornado on 2x2. In seven of these eight the main row rises least of the six rows (not under chiptrans
  on 4x4, where it rises by 28.4 % like MTR and RC). In 15 of the 33 every row stays within 2 %. In the others some rows rise and some
  fall. Under movinghot XY_SP gains 9.5 / 10.3 / 9.1 %, the main row changes by -5.5 / +7.3 / +2.5 %, and the four other rows have their
  largest accepted throughput at 3.0 x Lsat or before. Under hotspot traffic on 4x4 MTR and RC gain 9.0 and 7.9 %, DeFT_P 4.3 %, the
  main row 0.5 %, and DeFT_B and XY_SP lose 1.4 and 3.2 %.
* **How far beyond saturation these loads are.** A row delivers 22 to 80 % of the offered load at 2.4 x Lsat and 13 to 62 % at 4.0 x Lsat.
  Over the eleven loads the largest mean accepted throughput is at 4.0 x Lsat for 74 of the 192 (scenario, size, row) and at 3.0 x Lsat
  for 20; for the main row in 14 of its 33.
* **Past the peak.** 20 of the 192 are more than 3 % below their largest accepted throughput at 4.0 x Lsat, most of all DeFT_B under
  movinghot on 2x2 (-12.1 %) and DeFT_Ran under hotspot traffic with the north VL faulty (-7.7 to -10.9 %); the main row in one case
  (movinghot on 2x2, -5.5 %).

The THR effect of the main row with the highest load at 2.4 (the paper), 3.0 and 4.0 x Lsat (D.1; the single scenarios follow there):

| scenarios | against | highest load 2.4 x Lsat | 3.0 x Lsat | 4.0 x Lsat | differs by more than 1 point |
|---|---|---|---|---|---|
| the six scenarios of round 25 together | DeFT_P | +7.3 [+7.0, +7.7] / +14.1 [+13.5, +14.7] / +12.0 [+11.6, +12.4] | +7.1 [+6.8, +7.5] / +14.1 [+13.7, +14.4] / +11.7 [+11.3, +12.0] | +7.1 [+6.8, +7.3] / +13.6 [+13.0, +14.2] / +11.3 [+10.8, +11.8] | - |
| the six scenarios of round 25 together | the best of the five references | +0.0 [-0.3, +0.3] / +6.7 [+6.3, +7.0] / +6.0 [+5.7, +6.3] | -0.6 [-0.9, -0.2] / +6.4 [+6.0, +6.7] / +6.0 [+5.5, +6.6] | -0.9 [-1.2, -0.5] / +6.0 [+5.6, +6.5] / +6.0 [+5.5, +6.5] | - |
| tornado, neighbour, randperm together | DeFT_P | +6.6 [+6.2, +7.0] / +11.9 [+11.5, +12.2] / +11.1 [+10.5, +11.7] | +5.3 [+5.0, +5.6] / +11.6 [+11.2, +11.9] / +10.7 [+10.3, +11.2] | +5.3 [+5.0, +5.5] / +11.2 [+10.8, +11.5] / +10.2 [+9.8, +10.7] | 2x2 (-1.3, -1.3) |
| tornado, neighbour, randperm together | the best of the five references | -1.7 [-2.0, -1.4] / +6.8 [+6.5, +7.0] / +7.5 [+7.1, +7.9] | -5.0 [-5.4, -4.7] / +5.7 [+5.3, +6.2] / +7.0 [+6.6, +7.4] | -7.5 [-7.7, -7.3] / +4.5 [+4.1, +4.8] / +4.9 [+4.6, +5.3] | 2x2 (-3.3, -5.8); 3x3 (-1.0, -2.3); 4x4 (-0.5, -2.6) |
| uniform+f and hotspot+f together | DeFT_P | +21.1 [+20.2, +21.9] / +24.2 [+22.8, +25.6] / +23.6 [+22.2, +25.0] | +21.3 [+20.7, +21.8] / +23.2 [+22.3, +24.2] / +22.3 [+21.2, +23.5] | +21.0 [+20.5, +21.4] / +23.3 [+22.2, +24.3] / +22.2 [+21.1, +23.3] | 4x4 (-1.3, -1.4) |
| uniform+f and hotspot+f together | the best of the four DeFT variants | +6.1 [+5.5, +6.6] / +6.8 [+6.2, +7.3] / +8.5 [+7.6, +9.4] | +6.2 [+5.6, +6.8] / +6.5 [+5.9, +7.1] / +8.5 [+7.5, +9.4] | +6.2 [+5.7, +6.7] / +6.5 [+5.9, +7.1] / +8.9 [+8.0, +9.8] | - |

* **The six scenarios together:** against DeFT_P -0.2 / -0.5 / -0.7 points between the highest loads 2.4 and 4.0 x Lsat, against the best
  of the five references -0.9 / -0.7 / +0.0. No change is above 1 point, so the rule of the pre-registration for the abstract (a change
  above 2 points) does not apply and the nine-load values stay. On 2x2 the effect against the best reference goes from +0.0 [-0.3, +0.3] to
  -0.9 [-1.2, -0.5].
* **Tornado, neighbour and randperm together:** against the best reference -1.7 / +6.8 / +7.5 % at 2.4, -5.0 / +5.7 / +7.0 % at 3.0 and
  -7.5 / +4.5 / +4.9 % at 4.0 x Lsat; against DeFT_P +6.6 / +11.9 / +11.1 % at 2.4 and +5.3 / +11.2 / +10.2 % at 4.0. The fall comes from
  tornado on 2x2 (+1.3 to -12.0 % against the best reference), from randperm on every size (-10.8 / +11.4 / +12.2 to -14.5 / +4.4 /
  +7.5 %) and from tornado on 4x4 (+1.9 to -1.3 %); neighbour does not move. Under tornado on 2x2 and under randperm the accepted
  throughput of every row still rises and that of the main row rises least: under tornado on 2x2 by 3.9 % from 2.4 to 4.0 x Lsat against
  19.6 % for RC. Under tornado on 4x4 only XY_SP still rises (by 7.0 %), and at 4.0 x Lsat it accepts more than the main row.
* **The two scenarios with the north VL faulty together:** against the best of the four DeFT variants +6.1 / +6.8 / +8.5 % at 2.4 and +6.2 /
  +6.5 / +8.9 % at 4.0; against DeFT_P the effect on 4x4 falls by 1.4 points (+23.6 to +22.2 %).
* **Single scenarios** (D.1): 17 of the 66 cells (scenario, size, reference) change by more than 1 point: randperm in all six, tornado in
  three, chipperm on 3x3 in two, hotspot with the north VL faulty against DeFT_P on 3x3 and 4x4, hotspot against DeFT_P on 4x4, chiptrans
  against the best reference on 2x2 (+2.7 to -1.6 %), and movinghot against DeFT_P on 3x3 and 4x4. Only the two under movinghot are in
  favour of the main row (+2.7 and +1.5 points).
* **Hotspot traffic** (D.4). On 4x4 the gain against DeFT_P is +24.4 [+21.1, +27.8], +20.9 [+18.1, +23.7] and +18.5 [+16.5, +20.5] %: it
  keeps falling, because DeFT_P's accepted throughput still climbs (0.0159, 0.0161, 0.0166 flits per node and cycle at 2.4, 3.0 and
  4.0 x Lsat) and the main row's does not (0.0195, 0.0192, 0.0196). On 3x3 it is +21.5, +21.1 and +20.6 %. Against the best of the five
  references it does not move on either size: +2.5 / +2.9 / +2.5 % on 3x3 and +2.4 / +2.6 / +2.8 % on 4x4.

### 8. Family 30: how many of 24 supported, which against? At which sizes and rates is a DeFT variant with the main row's area level with the main row or ahead of it, in THR and in LAT?

**16 of 24 supported, none against, 8 not significant. A DeFT variant with the main row's area is level with the main row at 8/16 on
every size, in THR and in LAT, and in THR also on 2x2 at 2/16 and 4/16, where the main row's lead of about 1 % is not significant in the
family. It is not ahead in any test.**

The main row with 4-flit buffers against the better of `DeFT_P_i7` and `DeFT_B_i7` (`report/summary_E.md`, E.1):

| size | rate | THR: effect [95 % CI] | p (Holm) | verdict | LAT at 1.0 x Lsat: effect [95 % CI] | p (Holm) | verdict |
|---|---|---|---|---|---|---|---|
| 2x2 | 1/16 | +1.3 [+0.6, +2.0] | 0.013 | **supported** | -12.1 [-13.7, -10.4] | 7.3e-09 | **supported** |
| 2x2 | 2/16 | +1.2 [+0.3, +2.1] | 0.079 | **n.s.** | -10.8 [-12.8, -8.6] | 6.1e-07 | **supported** |
| 2x2 | 4/16 | +1.0 [+0.2, +1.8] | 0.123 | **n.s.** | -10.1 [-12.1, -8.1] | 6.1e-07 | **supported** |
| 2x2 | 8/16 | -0.6 [-1.2, -0.1] | 0.123 | **n.s.** | +3.2 [-1.7, +8.4] | 0.561 | **n.s.** |
| 3x3 | 1/16 | +2.9 [+2.4, +3.5] | 8.4e-08 | **supported** | -9.6 [-10.9, -8.3] | 6.2e-09 | **supported** |
| 3x3 | 2/16 | +2.5 [+1.8, +3.2] | 2.3e-05 | **supported** | -8.7 [-10.6, -6.8] | 2.3e-06 | **supported** |
| 3x3 | 4/16 | +1.7 [+0.9, +2.5] | 0.005 | **supported** | -7.0 [-10.1, -3.9] | 0.004 | **supported** |
| 3x3 | 8/16 | -0.1 [-0.8, +0.6] | 0.776 | **n.s.** | +5.7 [+0.4, +11.2] | 0.176 | **n.s.** |
| 4x4 | 1/16 | +5.2 [+4.2, +6.2] | 1.4e-07 | **supported** | -9.0 [-10.5, -7.5] | 1e-07 | **supported** |
| 4x4 | 2/16 | +4.1 [+2.7, +5.6] | 0.0002 | **supported** | -8.1 [-10.2, -6.0] | 1.7e-05 | **supported** |
| 4x4 | 4/16 | +3.1 [+2.0, +4.1] | 0.0002 | **supported** | -8.0 [-12.1, -3.8] | 0.013 | **supported** |
| 4x4 | 8/16 | +0.3 [-0.4, +1.1] | 0.748 | **n.s.** | +3.6 [-1.3, +8.7] | 0.561 | **n.s.** |

* **Where the lead holds.** THR: at 1/16 on every size (+1.3 / +2.9 / +5.2 %) and at 2/16 and 4/16 on 3x3 and 4x4 (+2.5 / +4.1 and +1.7 /
  +3.1 %). LAT: at 1/16, 2/16 and 4/16 on every size, by 7.0 to 12.1 %.
* **Where the variant is level.** At 8/16: THR -0.6 [-1.2, -0.1] / -0.1 [-0.8, +0.6] / +0.3 [-0.4, +1.1] %, LAT +3.2 [-1.7, +8.4] / +5.7
  [+0.4, +11.2] / +3.6 [-1.3, +8.7] %. On 2x2 at 2/16 and 4/16: THR +1.2 [+0.3, +2.1] and +1.0 [+0.2, +1.8] %, adjusted p 0.079 and
  0.123.
* **Where the variant is ahead outside the family.** Unadjusted, three intervals at 8/16 exclude zero against the main row: THR on 2x2
  (-0.6 %), LAT on 3x3 (+5.7 %) and, with the two further variants (question 9), LAT on 4x4 (+4.6 [+0.1, +9.3] %). In P99 at 8/16 the main
  row is behind on 3x3 and 4x4: +8.1 [-1.1, +18.1] / +18.0 [+4.8, +33.0] / +13.3 [+1.0, +27.1] % (E.4). At 0.5 x Lsat its latency is lower
  at every size and rate, by 1.5 to 3.9 % (E.4).
* **The two traffic patterns differ at 8/16** (E.4). Under uniform traffic alone the main row is behind in THR on 2x2 and 3x3 and in LAT
  on 3x3 and 4x4: THR -0.9 [-1.3, -0.4] / -1.1 [-1.6, -0.6] / +0.4 [-0.6, +1.4] % and LAT +5.0 [-2.7, +13.4] / +10.4 [+3.8, +17.4] / +8.6
  [+0.9, +16.8] %. Under hotspot traffic every interval includes zero: THR -0.4 / +0.9 / +0.2 %, LAT +1.5 / +1.1 / -1.1 %. So "level" at
  half of the VLs faulty is a mean of a small loss under uniform traffic and a draw under hotspot traffic.
* **In masks and cells** (E.6): the main row is behind in THR in 37 of the 192 masks and 97 of the 384 cells, in LAT in 38 and 70. At
  8/16 it is behind in THR in 12 / 8 / 6 of the 16 masks and in LAT in 12 / 11 / 10. `DeFT_B_i7` is the better of the two in 22 to 31 of
  the 32 cells of a size and rate in THR and in 18 to 24 in LAT.
* **What the area takes from the lead** (E.2). Against the best of the four variants with 4-flit buffers the main row had THR +3.0 /
  +5.6 / +8.7 % at 1/16 and +0.5 / +1.4 / +2.2 % at 8/16, and LAT -18.9 / -18.4 / -19.6 % and -6.0 / -7.1 / -13.2 %. At equal area about half
  of the lead in throughput and in latency is left up to 4/16 (40 to 64 % of it by size and rate), and none at 8/16.
* **What the buffers buy a variant under faults** (E.5). `DeFT_P_i7` against DeFT_P: THR +1.6 to +3.9 %, LAT -15.6 to -24.4 %, P99 -25.7
  to -46.1 %. `DeFT_B_i7` against DeFT_B: THR +1.3 to +3.0 %, LAT -6.3 to -17.6 %, P99 -13.1 to -31.6 %.
* **Next to the variants with 6-flit buffers** (C3 of round 29: four loads, the rates 1/16 and 4/16; these have 1.32 times DeFT's router
  area, the main row 1.22 to 1.25, `X_i7` 1.24). Against the better of `DeFT_P_d6` and `DeFT_B_d6` the main row had THR -2.0 / +0.7 /
  +5.3 % at 1/16 and -2.3 / -0.3 / +1.6 % at 4/16. Against the better of the two with 7-flit interposer buffers, over the same four
  loads, it has +1.5 / +2.9 / +5.5 % and +0.7 / +1.7 / +3.1 %. So the loss on 2x2 that round 29 reported under faults belongs to the larger
  area, not to equal area.
* The second computation of the family agrees in 24 of 24 tests (`report/families_check.md`).

### 9. E2, E3: how much do `DeFT_Dis_i7` and `DeFT_Ran_i7` change the comparison?

**E2 (the rates 4/16 and 8/16): by 0.00 to 0.27 points of THR and 0.00 to 0.98 points of LAT, always against the main row. No comparison
changes side. E3 (the rates 1/16 and 2/16) was not run.**

| size | rate | THR: best of four | best of two | difference (points) | LAT: best of four | best of two | difference | cells in which `DeFT_Dis_i7` or `DeFT_Ran_i7` is the best: THR / LAT (of 32) |
|---|---|---|---|---|---|---|---|---|
| 2x2 | 4/16 | +1.0 [+0.2, +1.8] | +1.0 [+0.2, +1.8] | +0.00 | -10.1 [-12.1, -8.1] | -10.1 [-12.1, -8.1] | +0.00 | 0 / 0 |
| 2x2 | 8/16 | -0.9 [-1.5, -0.3] | -0.6 [-1.2, -0.1] | -0.27 | +3.7 [-1.5, +9.2] | +3.2 [-1.7, +8.4] | +0.44 | 10 / 6 |
| 3x3 | 4/16 | +1.7 [+0.9, +2.5] | +1.7 [+0.9, +2.5] | -0.00 | -6.6 [-10.0, -3.1] | -7.0 [-10.1, -3.9] | +0.42 | 1 / 5 |
| 3x3 | 8/16 | -0.2 [-0.9, +0.5] | -0.1 [-0.8, +0.6] | -0.10 | +6.3 [+1.0, +11.9] | +5.7 [+0.4, +11.2] | +0.67 | 4 / 6 |
| 4x4 | 4/16 | +3.0 [+1.9, +4.0] | +3.1 [+2.0, +4.1] | -0.11 | -7.2 [-10.4, -3.8] | -8.0 [-12.1, -3.8] | +0.86 | 3 / 2 |
| 4x4 | 8/16 | +0.2 [-0.6, +1.0] | +0.3 [-0.4, +1.1] | -0.15 | +4.6 [+0.1, +9.3] | +3.6 [-1.3, +8.7] | +0.98 | 7 / 7 |

* With the two further variants the comparison at 8/16 is THR -0.9 [-1.5, -0.3] / -0.2 [-0.9, +0.5] / +0.2 [-0.6, +1.0] % and LAT +3.7
  [-1.5, +9.2] / +6.3 [+1.0, +11.9] / +4.6 [+0.1, +9.3] %. These are not tests of the family; the LAT interval on 4x4 now excludes zero.
* One of the two is the best of the four in 0 to 10 of the 32 cells of a size and rate in THR and in 0 to 7 in LAT, most often at 8/16.
* **E3.** The time rule dropped E3 after the timing runs (estimate 81.8 h against 80 h) and kept it dropped at the end of every part: at
  the end of the last part 72.7 h had passed and E3 would have taken about 10 h more (`time_rule.md`). What is known without it: with
  4-flit buffers and nine loads `DeFT_Dis` or `DeFT_Ran` is the best variant at the rates 1/16 and 2/16 in 2 of the 192 cells in THR and
  in none in LAT (B.7), and with 7-flit interposer buffers the two move the effect at 4/16 by at most 0.11 points of THR and 0.86 points
  of LAT. The comparison at 1/16 and 2/16 against the best of the four variants with these buffers is not measured.

### 10. Part F, where it ran: do the three clauses of the paper hold with nine loads?

**All three parts ran, and the three clauses hold.**

**F1, `CI_heurLA_O_LF`** (round 26, question 7: "the second row has 1.6 to 2.7 % less throughput in 11 of the 12 cells"). With nine loads
it has 1.5 to 2.6 % less throughput than the main row in the same 11 cells; on 2x2 at 8/16 the interval includes zero, as before. The
largest change is +0.8 points (4x4 at 1/16, -1.8 against -2.6 %).

| size | rate | THR against the main row: nine | four | difference | LAT against the main row | THR against the best reference: nine | four | difference | LAT against the best reference |
|---|---|---|---|---|---|---|---|---|---|
| 2x2 | 1/16 | -2.6 [-3.0, -2.1] | -2.6 [-3.1, -2.1] | +0.0 | +2.7 [+1.8, +3.5] | +0.4 [-0.3, +1.1] | +0.6 [-0.2, +1.4] | -0.2 | -16.7 [-19.4, -13.9] |
| 2x2 | 2/16 | -2.0 [-2.7, -1.3] | -2.4 [-3.2, -1.5] | +0.4 | +3.3 [+0.1, +6.7] | +0.9 [+0.2, +1.7] | +0.6 [-0.2, +1.4] | +0.3 | -14.6 [-17.4, -11.7] |
| 2x2 | 4/16 | -2.6 [-3.5, -1.8] | -2.7 [-3.5, -1.9] | +0.1 | +7.0 [+2.7, +11.4] | -0.2 [-1.5, +1.0] | -0.1 [-1.3, +1.1] | -0.1 | -11.1 [-14.0, -8.1] |
| 2x2 | 8/16 | -0.3 [-0.8, +0.2] | -0.3 [-0.8, +0.3] | -0.0 | +0.4 [-3.9, +4.9] | +0.3 [-0.4, +1.0] | +0.3 [-0.5, +1.2] | -0.1 | -5.6 [-11.3, +0.4] |
| 3x3 | 1/16 | -2.3 [-2.9, -1.7] | -2.3 [-2.9, -1.7] | -0.0 | -0.0 [-0.8, +0.8] | +3.1 [+2.5, +3.7] | +3.1 [+2.6, +3.7] | +0.0 | -18.4 [-20.8, -16.0] |
| 3x3 | 2/16 | -1.8 [-2.4, -1.2] | -2.1 [-2.9, -1.3] | +0.2 | +0.8 [+0.1, +1.6] | +2.8 [+1.5, +4.0] | +2.4 [+1.0, +3.8] | +0.4 | -15.9 [-19.9, -11.8] |
| 3x3 | 4/16 | -2.4 [-3.1, -1.7] | -2.6 [-3.2, -1.9] | +0.2 | +2.8 [+0.6, +5.1] | +0.8 [-0.2, +1.8] | +0.6 [-0.4, +1.6] | +0.2 | -13.7 [-18.9, -8.1] |
| 3x3 | 8/16 | -1.7 [-2.4, -1.1] | -1.6 [-2.4, -0.7] | -0.2 | +3.9 [-5.1, +13.6] | -0.4 [-1.3, +0.6] | -0.2 [-1.2, +0.7] | -0.1 | -3.5 [-10.6, +4.2] |
| 4x4 | 1/16 | -1.8 [-2.4, -1.2] | -2.6 [-3.4, -1.8] | +0.8 | +0.3 [-0.8, +1.5] | +6.7 [+5.0, +8.5] | +6.1 [+4.2, +8.0] | +0.7 | -19.3 [-23.2, -15.2] |
| 4x4 | 2/16 | -1.5 [-2.2, -0.9] | -1.9 [-2.6, -1.2] | +0.3 | +0.7 [-0.4, +1.7] | +5.1 [+3.0, +7.2] | +4.8 [+2.7, +7.0] | +0.2 | -19.1 [-23.2, -14.8] |
| 4x4 | 4/16 | -1.9 [-2.8, -1.0] | -1.8 [-2.6, -1.0] | -0.1 | +3.6 [+0.3, +6.9] | +3.2 [+1.6, +4.8] | +3.1 [+1.4, +4.7] | +0.2 | -15.1 [-19.8, -10.1] |
| 4x4 | 8/16 | -1.8 [-3.0, -0.5] | -1.7 [-3.2, -0.3] | -0.0 | +4.3 [-1.6, +10.6] | +0.4 [-1.3, +2.1] | +0.2 [-1.5, +1.9] | +0.2 | -9.5 [-15.0, -3.5] |

* Against the best reference the second row is ahead in THR with an interval above zero on 3x3 at 1/16 and 2/16 and on 4x4 at 1/16,
  2/16 and 4/16, as with four loads, and now also on 2x2 at 2/16 (+0.9 [+0.2, +1.7]; four loads +0.6 [-0.2, +1.4]). LAT is the runs of
  round 26.

**F2, `EB_best`** (round 28, question 10: the share of the main row's gain over DeFT_P that the strongest early binder reaches under
faults). The share of the THR gain is 110 / 89 / 82 % at 1/16 and 102 / 86 / 81 % at 4/16; with four loads it was 113 / 92 / 80 and 102 /
87 / 80. The share of the LAT gain is 105 / 93 / 91 and 104 / 92 / 87 %, the runs of round 28. Both traffic patterns together:

| size | rate | traffic | share of the THR gain: nine loads | four loads | share of the LAT gain | the main row against `EB_best`, THR: nine | four | difference | LAT |
|---|---|---|---|---|---|---|---|---|---|
| 2x2 | 1/16 | both | 110 % | 113 % | 105 % | -1.3 [-1.6, -1.0] | -1.7 [-2.1, -1.3] | +0.4 | +3.1 [+2.7, +3.5] |
| 2x2 | 4/16 | both | 102 % | 102 % | 104 % | -0.2 [-0.6, +0.2] | -0.3 [-0.7, +0.2] | +0.1 | +2.2 [+1.0, +3.4] |
| 3x3 | 1/16 | both | 89 % | 92 % | 93 % | +1.7 [+1.3, +2.1] | +1.3 [+0.8, +1.8] | +0.4 | -5.2 [-7.4, -3.0] |
| 3x3 | 4/16 | both | 86 % | 87 % | 92 % | +1.6 [+1.2, +2.1] | +1.5 [+0.9, +2.0] | +0.2 | -4.4 [-5.5, -3.3] |
| 4x4 | 1/16 | both | 82 % | 80 % | 91 % | +3.2 [+2.8, +3.7] | +3.9 [+3.4, +4.4] | -0.7 | -5.6 [-7.0, -4.2] |
| 4x4 | 4/16 | both | 81 % | 80 % | 87 % | +2.5 [+1.8, +3.2] | +2.5 [+1.8, +3.1] | -0.0 | -7.6 [-10.2, -4.9] |

* On 3x3 and 4x4 the main row stays ahead of `EB_best` in THR at both rates (+1.7 / +3.2 % and +1.6 / +2.5 %); on 2x2 `EB_best` is ahead
  at 1/16 (-1.3 %) and level at 4/16, as in round 28.
* Per traffic pattern the share moves more under uniform traffic on 2x2 (145 against 158 % at 1/16, 107 against 117 % at 4/16). The
  largest change of an effect is on 4x4 at 1/16 under hotspot traffic: the main row against `EB_best` +0.5 [+0.1, +0.9] against +1.9
  [+1.3, +2.4] %.

**F3, `LB_noVLrep`** (round 28, question 11: the reports across the VLs are unnecessary under faults if every 95 % interval is within
+-1 % in THR and +-3 % in LAT). With nine loads every THR interval is within +-1 % at the 12 (size, rate): the effects are between -0.2
and +0.3 % and the widest interval is [-0.1, +0.7]. Every LAT interval is within +-3 % (the runs of round 28). Table: `report/summary_F.md`,
F.3.

### 11. In one paragraph: which sentences of the paper's abstract and conclusion change after this round, and which hold with a new number

**No sentence is reversed by the nine loads; every throughput figure under random faults and at equal area gets a new number, and one
sentence has to be written new. (1) The lead over the best DeFT variant under random VL faults holds with THR +3.0 / +5.6 / +8.7 % at
1/16 of the VLs faulty and +0.5 (n.s.) / +1.4 / +2.2 % at 8/16 (it was +3.3 / +5.5 / +8.9 and +0.6 / +1.4 / +2.0), latency unchanged and 22
of 24 tests supported as before; the reservation that the hotspot gains may be a point too high can be dropped (+2.2 to +3.5 % at 1/16 to
4/16, it was +2.1 to +3.6). (2) Against references with the main row's area without faults the numbers become THR -3.5 / +3.2 / +1.3 %
(-3.4 / +3.4 / +1.8), and against DeFT with that area +0.3 (n.s.) / +5.6 / +3.2 % (+0.1 / +5.5 / +3.6); the sentences hold. (3) New: under
faults a DeFT variant with the main row's area is behind it up to a quarter of the VLs faulty (THR +1.3 / +2.9 / +5.2 % at 1/16 and +1.0
(n.s.) / +1.7 / +3.1 % at 4/16, latency 7 to 12 % lower) and level with it at half (THR -0.6 / -0.1 / +0.3 %, LAT +3.2 / +5.7 / +3.6 %, none
significant). So a sentence that has the main row ahead of DeFT at every fault rate holds only with 4-flit buffers on both sides, and at
equal area it must stop at a quarter of the VLs; the sentence that the prompt prepared, that with half of the VLs faulty a DeFT variant of
the same area is ahead, is not supported either, the two are level. The comparison of round 29 with 6-flit variants, which had the main
row behind on 2x2, was a comparison with more area and should give way to this one. (4) The figures without faults stay as they are,
because they had nine loads already and no mean over the six scenarios moves by more than 0.9 points when the ladder is extended to
4.0 x Lsat; two sentences need a qualifier: the hotspot gain against DeFT_P on 4x4 (+24.4 %) depends on the top of the ladder (+18.5 % at
4.0 x Lsat) while the gain against the best reference does not (+2.4 to +2.8 %), and on the three held-out scenarios the comparison with
the best reference gets worse for the main row beyond the ladder (-1.7 / +6.8 / +7.5 % becomes -7.5 / +4.5 / +4.9 %). (5) The three clauses
on the second row, on the strongest early binder under faults (now 81 to 110 % of the throughput gain) and on the reports across the VLs
hold. (6) The sentence that defines THR over nine loads is now true of every row that the paper cites under faults.**

What the paragraph is written against: the draft is not in this repository, so its sentences cannot be quoted. As in round 29, the
paragraph judges the claims that the prompt attributes to the paper ("Where we are") and the headline numbers of rounds 25 to 29.
Whoever holds the draft maps the claims to its sentences.

| claim | number before this round | after this round | verdict |
|---|---|---|---|
| The main row is ahead of the best DeFT variant under random VL faults (round 26, four loads) | THR +3.3 / +5.5 / +8.9 % at 1/16, +3.0 / +4.6 / +6.8 % at 2/16, +2.6 / +3.2 / +4.9 % at 4/16, +0.6 (n.s.) / +1.4 / +2.0 % at 8/16; 22 of 24 tests | nine loads: +3.0 / +5.6 / +8.7, +3.0 / +4.7 / +6.7, +2.5 / +3.3 / +5.2 and +0.5 (n.s.) / +1.4 / +2.2 %; 22 of 24; LAT and P99 unchanged (LAT -18.9 / -18.4 / -19.6 % at 1/16, -6.0 (n.s.) / -7.1 / -13.2 % at 8/16) | holds with a new number |
| The gain under hotspot traffic and faults is 2 to 4 % and "may be about one point too high" (the prompt, "Where we are") | +2.1 to +3.6 % at 1/16 to 4/16 | +2.2 to +3.5 % | holds; the reservation can be dropped |
| At the main row's area, without faults (round 29, four loads) | against the best of the four `X_i7`: THR -3.4 / +3.4 / +1.8 %; against the better DeFT variant: +0.1 (n.s.) / +5.5 / +3.6 % | -3.5 / +3.2 / +1.3 % and +0.3 (n.s.) / +5.6 / +3.2 %; LAT -0.5 (n.s.) / -1.6 / -2.4 % and -11.2 / -10.0 / -9.0 % as before | holds with a new number |
| Under faults against DeFT variants with more buffers (round 29: 6-flit buffers, more area than the main row, four loads) | 1/16: THR -2.0 / +0.7 / +5.3 %, LAT -7.9 / -8.7 / -9.0 %; 4/16: THR -2.3 / -0.3 (n.s.) / +1.6 % | variants with the main row's area, nine loads (family 30): THR +1.3 / +2.9 / +5.2 % at 1/16, +1.2 (n.s.) / +2.5 / +4.1 % at 2/16, +1.0 (n.s.) / +1.7 / +3.1 % at 4/16, -0.6 / -0.1 / +0.3 % (n.s.) at 8/16; LAT -12.1 / -9.6 / -9.0 %, -10.8 / -8.7 / -8.1 %, -10.1 / -7.0 / -8.0 %, +3.2 / +5.7 / +3.6 % (n.s.) | **new sentence**: ahead at equal area up to 4/16, level at 8/16. "Ahead at every fault rate" **does not hold at equal area** |
| Without faults against DeFT_P and against the best reference (round 25, nine loads) | THR +7.3 / +14.1 / +12.0 % and +0.0 / +6.7 / +6.0 % | unchanged; with the highest load at 4.0 x Lsat +7.1 / +13.6 / +11.3 % and -0.9 / +6.0 / +6.0 % | holds; the change is below the 2 points of the rule, the abstract keeps the nine-load values |
| The three held-out scenarios (round 29, nine loads) | against the best reference THR -1.7 / +6.8 / +7.5 %; against DeFT_P +6.6 / +11.9 / +11.1 % | unchanged; with the highest load at 4.0 x Lsat -7.5 / +4.5 / +4.9 % and +5.3 / +11.2 / +10.2 % | holds as defined; **needs a qualifier**: beyond the ladder the comparison with the best reference gets worse on every size |
| The hotspot gain against DeFT_P on 4x4 (round 25) | +24.4 % | +20.9 and +18.5 % with the highest load at 3.0 and 4.0 x Lsat; against the best reference +2.4, +2.6, +2.8 % | **needs a qualifier**: the figure depends on the top of the ladder |
| The second row under faults (round 26) | 1.6 to 2.7 % less throughput than the main row in 11 of 12 cells | 1.5 to 2.6 % in the same 11 | holds |
| The strongest early binder under faults (round 28) | 80 to 113 % of the main row's throughput gain over DeFT_P, 87 to 105 % of the latency gain | 81 to 110 %; latency unchanged | holds with a new number |
| The reports across the VLs are unnecessary under faults (round 28) | every interval within +-1 % in THR and +-3 % in LAT | the same with nine loads | holds |
| THR is the largest accepted throughput over the nine loads | true of rounds 25 and 29 without faults, not of the runs under faults and of `X_i7` (four loads) | true of every row of rounds 26 and 28 that the paper cites under faults and of `X_i7` with and without faults | holds now. The 6-flit variants under faults (C3 of round 29) keep four loads |

## Compared with what was stated in advance

| part | stated in advance | result |
|---|---|---|
| B, the author of the prompt | under uniform traffic the gain against the best variant changes by less than 0.5 points at every size and rate | **yes in 11 of 12**; 4x4 at 2/16 changes by -0.82 points |
| | under hotspot traffic it is lower than with four loads, by up to 1.5 points | **no**: lower in 5 of 12, by at most 0.85 points; higher in 7; mean +0.03 |
| | 20 to 22 of the 24 tests are supported | **yes**, 22 |
| B, mine | the THR of every row rises by 1 to 2 % with nine loads, and the comparison moves by less | **partly**: 0.2 to 6.1 % by row and group, in most groups 1 to 2 %; the comparison with the best variant moves by at most 0.3 points |
| | uniform: at most 0.5 points at every size and rate, in either direction | **yes in 11 of 12** |
| | hotspot: lower on 3x3 and 4x4 by 0.5 to 1.5 points, most at 1/16 and 2/16 on 4x4; within 0.5 points on 2x2 | **no**: on 3x3 and 4x4 the change is between -0.1 and +0.5 points; on 2x2 it is within 0.5 points at three rates and -0.85 at 1/16 |
| | over both patterns the effects fall by 0.2 to 0.8 points on 3x3 and 4x4 | **no**: they change by -0.2 to +0.3 points |
| | 21 or 22 of 24 supported, none against; 2x2 at 8/16 stays not significant; THR on 3x3 at 8/16 may become not significant | **yes**: 22, none against; 3x3 at 8/16 stays supported (+1.4 [+0.7, +2.1]) |
| | behind the best variant in THR in a few more masks than with four loads | **no**: in fewer, 10 against 15 |
| C, the author of the prompt | against the best of the four the THR effects change by less than 1 point on every size; the lead on 4x4 stays above zero but may not be significant | **yes**: -0.1 / -0.2 / -0.5 points; on 4x4 +1.3 [+0.9, +1.6], the interval excludes zero |
| C, mine | changes below 0.8 points; 2x2 between -4.0 and -3.0, 3x3 between +2.8 and +4.0, 4x4 between +1.0 and +2.4 % and still significant | **yes**: -3.5 / +3.2 / +1.3 % |
| | against the two DeFT variants the same size of change; 2x2 stays not different from zero | **yes**: +0.1 / +0.2 / -0.4 points; 2x2 +0.3 [-0.1, +0.6] |
| D, the author of the prompt | every row keeps rising under chiptrans and movinghot | **chiptrans yes; movinghot no**: XY_SP rises throughout and the main row on 3x3 and 4x4; the four other rows peak at 3.0 x Lsat or before |
| | changes by less than 2 % under uniform and localized traffic | **yes** (-1.5 to +1.2 % and -0.8 to +1.9 % from 2.4 to 4.0 x Lsat) |
| | the effects over the six scenarios together change by less than 1 point on every size | **yes**: at most 0.9 points (2x2 against the best reference) |
| | under hotspot traffic on 4x4 the gain against DeFT_P falls further, to between 15 and 22 % | **yes**: +18.5 % |
| D, mine | chiptrans rises by 5 to 15 % up to 4.0 x Lsat | **no, by more**: 13 to 18 % on 2x2, 28 to 40 % on 3x3 and 4x4 |
| | movinghot rises on 3x3 and 4x4; under hotspot on 4x4 DeFT_P, DeFT_B, MTR and RC rise | **partly**: under movinghot most rows peak at 3.0 x Lsat; under hotspot on 4x4 DeFT_P, MTR and RC rise and DeFT_B does not |
| | flat (within 2 %) under uniform, localized and chipperm traffic and under the three scenarios of round 29 | **yes** for uniform, localized, chipperm on 2x2 and 4x4 and neighbour on 2x2 and 4x4 (on 3x3 one row rises by 2.4 %). **No** for chipperm on 3x3 (+11 to +20 %), randperm on every size, tornado on 2x2 (every row rises) and tornado on 3x3 and 4x4 (XY_SP rises by 7 %) |
| | no row loses more than 3 % of its accepted throughput past its peak | **no**: 20 of 192 do, up to 12.1 % |
| | against DeFT_P over the six scenarios within 1 point on 2x2 and 3x3 and 1 to 2.5 points lower on 4x4 | **yes on 2x2 and 3x3; on 4x4 less** than I expected: -0.7 points |
| | hotspot on 4x4 falls to between 16 and 21 %; on 3x3 within 2 points of +21.5 % | **yes**: +18.5 and +20.6 % |
| | against the best of the five references lower by up to 1.5 points on 3x3 and 4x4 | **yes**: -0.7 and +0.0 points. I had said nothing on 2x2 (-0.9) and nothing on the three scenarios of round 29, where the change is largest |
| | with the north VL faulty the hotspot effect against the best variant falls on 4x4 | **no**: it rises, +1.9 to +2.7 % |
| E, the author of the prompt | THR within 2 % of the best of the two at 1/16 on 2x2 and 3x3, ahead on 4x4 | **2x2 yes** (+1.3 %), **3x3 more** (+2.9 %), **4x4 yes** (+5.2 %) |
| | behind at 8/16 on every size, by 1 to 4 % | **no**: -0.6 / -0.1 / +0.3 %, none significant |
| | LAT lower at 1/16 and 2/16 on every size, about level at 4/16, higher at 8/16 | **lower at 1/16 and 2/16: yes. At 4/16 it is still lower**, by 7 to 10 %. **At 8/16 it is 3 to 6 % higher, not significant** in the family |
| | if so, the paper will say that with half of the VLs faulty a DeFT variant with the same router area is ahead | **not so**: level in THR and in LAT in the family; unadjusted, the variant is ahead in THR on 2x2 and in LAT on 3x3 |
| E, mine | the two variants gain 3 to 6 % of THR and 10 to 20 % of LAT against themselves with 4-flit buffers | **less THR** (+1.3 to +3.9 %); LAT -6.3 to -24.4 % |
| | THR at 1/16: -1.5 to +1 % / +1 to +3 % / +5 to +8 % | 2x2 **above** (+1.3 %); 3x3 and 4x4 **yes** (+2.9, +5.2 %) |
| | THR at 4/16: -2.5 to -0.5 % / -0.5 to +1.5 % / +1.5 to +4 % | 2x2 and 3x3 **above** (+1.0, +1.7 %); 4x4 **yes** (+3.1 %) |
| | THR at 8/16: behind on 2x2 and 3x3 by 1 to 3 %, level on 4x4 | 2x2 and 3x3 **no**: -0.6 and -0.1 %; 4x4 **yes** (+0.3 %) |
| | LAT lower by 8 to 13 % at 1/16 and 2/16, by 3 to 9 % at 4/16, level at 8/16 | **yes** at 1/16 and 2/16 (8.1 to 12.1 %); at 4/16 7.0 to 10.1 %, on 2x2 more than I expected; at 8/16 the interval includes zero on two sizes |
| | family 30: 13 to 17 supported, 3 to 6 against | **16 supported: yes. None against: no.** I expected the main row to lose in throughput on 2x2; it does not |
| | `DeFT_Dis_i7` and `DeFT_Ran_i7`: below 0.5 points at 1/16 and 2/16; up to 1 point more from the main row at 8/16 | 1/16 and 2/16 **not run**; at 8/16 **yes** (0.10 to 0.27 points of THR, 0.44 to 0.98 of LAT) |
| F, mine | `CI_heurLA_O_LF` stays within 1 % of the main row in THR at every size and rate | **no as written**: it is 1.5 to 2.6 % behind in 11 of 12 cells, and it was with four loads. The sentence should have said that the effect moves by less than 1 point; that holds (at most +0.8) |
| | the share of the main row's THR gain that `EB_best` reaches moves by less than 10 points | **yes** over both patterns (at most 3 points); under uniform traffic on 2x2 it moves by 13 and 10 points |
| | `LB_noVLrep` stays within +-1 % in THR | **yes** |

In sum: the author's and my expectation that the hotspot gains under faults would come down with nine loads was wrong, and so was the
expectation that a DeFT variant of equal area would be ahead at half of the VLs faulty. I was also wrong on how far the accepted
throughput climbs beyond the ladder in the permutation-like scenarios.

## Limits

* **E3 was not run.** The comparison against the best of the four variants with 7-flit interposer buffers exists at the rates 4/16 and
  8/16 only. Family 30 is complete (it is against the two variants of E1).
* **Under faults:** two traffic patterns, two seeds per cell, 16 masks per size and rate; the unit is the mask. No load beyond 2.4 x Lsat
  was run under random faults, and the largest accepted throughput is at the ninth load in 17 % of the (row, cell) pairs of Part B, so
  THR is still a lower bound there, more often for DeFT_P and DeFT_Dis than for the main row.
* **Part D is descriptive** and has two loads. Its loads are multiples of DeFT_P's Lsat, at which a row delivers as little as 13 % of what
  is offered. Why the main row's accepted throughput rises least beyond 2.4 x Lsat in seven of the eight (scenario, size) in which every
  row still rises was not examined.
* **The paper's definition of THR depends on the top of the ladder** in the scenarios in which the accepted throughput has no plateau by
  2.4 x Lsat (8 of the 33 scenario and size pairs of Part D). The nine-load value is what the paper defines; it is not a saturation
  throughput there.
* **Equal area** is the router area of round 29 (before layout, one synthesis flow, hierarchy kept): 1.24 for `X_i7` against 1.22 to 1.25
  for the main row. The two new rows `DeFT_Dis_i7` and `DeFT_Ran_i7` were not synthesised; they have the buffers of `DeFT_P_i7`.
* **Rows that keep four loads under faults:** the 6-flit variants of round 29 (C3) and the rows of rounds 27 and 28 other than `EB_best`
  and `LB_noVLrep`.
* **Nothing was retuned**, and the best reference is chosen per (mask, traffic, metric) after the fact, as in round 26; this favours the
  references.
* **Answer 11** is written without the paper draft, against the claims that the prompt attributes to it.
* **Conduct of the round.** The watcher that should have started the chain after the timing runs matched its own session name; the
  chain was started by hand 53 s later (`DECISIONS.md`). The session was interrupted twice while the chain ran, so the per-run files of
  Parts B, C, D and of the first half of E1 were committed on 4 December and those of the other parts on 6 December, not at the end of
  each part. The chain itself ran without a stop; its log and `time_rule.md` have the time of every part. The runs took 72.7 h of the
  80 h.
