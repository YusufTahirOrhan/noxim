# Pre-registration v30: one load grid

Written and committed, with `load_points_v30.json`, before any run of Parts B to F (the timing runs included). The prompt of the round is
`PROMPT.md`; choices that it left open are in `DECISIONS.md`. This round takes no side: the nine-load values replace the four-load values
in the paper whichever way they move. Nothing is retuned, no row is changed, no simulator option is added and no source file of the
simulator is touched; no file of an earlier round is modified.

## Gates (done; results)

* **A0, regression** (`regression.md`): `bin/noxim` is the binary that ran round 29 and has the md5 of the build of 1bc919f, the last
  commit of round 29; the 84 configurations are byte-identical to that build with the options absent and with every option given at
  its default, and to the e7569b1 build. No source file of the simulator differs from 1bc919f.
* **A1, reuse check** (`reuse_check.md`): 372 runs of rounds 25, 26, 28 and 29 made again with this binary and the row definitions of
  their round: 288 of `fault_rate_runs.csv` (the six rows on mask 1 of every (size, rate), uniform and hotspot traffic, 1.0 and
  2.0 x Lsat, seed 151), 36 of `eval_runs.csv`, 24 of `ipos7_runs.csv`, 6 of `heldout_runs.csv`, 6 of `fault_runs.csv` (`EB_best`) and
  12 of `novlrep_runs.csv` (`LB_noVLrep`). **372 / 372 are identical in every column of their per-run file.**
* **A2, loads** (`load_points_v30.md`): for the 384 fault cells the loads 2, 4, 6 and 8 of the nine-load ladder are the four stored
  loads (0 failures); every cell gets five new loads, 1,920 new (cell, load) pairs; no load had to be raised by a grid step. The stored
  ladders of the 33 cells of rounds 25 and 29 are the ladders of the rule; each gets the loads at 3.0 and 4.0 x Lsat. 336 traffic
  tables of the new loads were written by `experiments_v5.gen_tables`; none is missing.
* **A3, drain tests** (`drain_v30.csv`): `DeFT_Dis_i7`, `DeFT_Ran_i7`, `DeFT_P_i7` and `DeFT_B_i7` on mask 1 of every (size, rate) of
  round 26, all pairs, as `b_drain` of round 26: **48 / 48 pass**, no dead-end event.

## Rows (no row is changed)

| row | built by | used in |
|---|---|---|
| `DeFT_P`, `DeFT_B`, `DeFT_Dis`, `DeFT_Ran`, `CI_heurLA_X_LF` (**main**), `CI_heurLA_O_LF` | `experiments_v25.row_args` (round 26 used the same function) | B, D, F1 |
| `MTR`, `RC`, `XY_SP` | `experiments_v25.row_args` | D |
| `DeFT_P_i7`, `DeFT_B_i7`, `MTR_i7`, `RC_i7` | `experiments_v29_rows.row_args`: the row with `-buffer_ipos 7` | C, E1 |
| `DeFT_Dis_i7`, `DeFT_Ran_i7` (new) | `experiments_v25.row_args` of `DeFT_Dis`, `DeFT_Ran` with `-buffer_ipos 7` | E2, E3 |
| `EB_best`, `LB_noVLrep` | `experiments_v28_eval.row_args` | F2, F3 |

Every run: `-pipe_all 2`; every VN-based method with `-deft_up_keep 1 -deft_rr_fallback 1 -deft_vn_rr 1`; `-traffic_rng 1`; the LUTs of
`luts/v23`, one per mask (those of round 26); MTR and RC with `-vc_per_hop 1`; 10,000 cycles with 2,000 of warm-up, as every run that is
extended. Seeds: no new seed. 151 and 152 on a fault mask of round 26; 121 to 130 on the scenarios of round 25; 181 to 190 on tornado,
neighbour and randperm. Every new run is paired with existing runs of the same seed.

## Loads (`load_points_v30.json`, `load_points_v30.md`)

No ladder is measured. A fault cell (mask, traffic) of round 26 gets the nine-load ladder of the rule of round 25 from its stored Lsat and
grid; its loads 2, 4, 6 and 8 are the four loads that round 26 ran (checked for the 384 cells), and the loads 1, 3, 5, 7 and 9 (0.2, 0.8,
1.2, 1.6 and 2.4 x Lsat) are new. Lsat and the loads of a cell are those of DeFT_P with 4-flit buffers, for every row. The 24 cells of
round 25 and the 9 cells of round 29 get two loads beyond their ladder, 3.0 and 4.0 x Lsat.

## Metrics, units and tests

* **THR** of a row in a cell and seed = its largest accepted throughput over the nine loads of the ladder (Part D: over the loads up to a
  stated highest load). **LAT**, **P99** = mean and 99th-percentile latency at 1.0 x Lsat (the fourth load); **LAT05** = mean latency at
  0.5 x Lsat (the second load). Under faults LAT, P99 and LAT05 of the rows of round 26 are the runs of round 26.
* **Under faults (Parts B, E, F), as B4 of round 26.** The best reference per (mask, traffic, metric) is the reference row with the best
  mean over the two seeds. The unit is the mask: V_m = the mean over the two traffic patterns and the two seeds of ln(row / reference),
  paired by seed. The effect of a (size, rate) is 100 x (exp(mean of V_m over its 16 masks) - 1) %, with the 95 % t interval and the
  two-sided one-sample t test over the masks.
* **Without faults (Parts C, D), as rounds 25 and 29.** Per seed R_s = the mean over the scenarios of a group of ln(row / reference); the
  effect is 100 x (exp(mean of R_s) - 1) % with the 95 % t interval over the ten seeds. The best of a set of references is taken per
  (size, scenario, metric): the reference with the best mean over the seeds.
* **Two families are tested, each adjusted by Holm at 0.05 over its 24 tests** (or over the tests that are made, if the time rule
  drops rates of E1). A test is *supported* if its adjusted p is below 0.05 and the effect is on the side of the main row, *against* if
  it is below 0.05 on the other side, *not significant* otherwise. Everything else is descriptive and unadjusted. Both families are
  computed a second time by a script that shares no code with the report (`check_v30_family.py`).
* A dead-end event in any run stops the round. A part is reported when none of its runs is missing.

## Part B: the rows of round 26 on the nine loads (19,200 runs -> `fault_grid_runs.csv`)

`DeFT_P`, `DeFT_B`, `DeFT_Dis`, `DeFT_Ran` and the main row; the 384 cells; the five new loads of each cell; seeds 151 and 152. The
report reads `results_v26_faults/fault_rate_runs.csv` and the new file together.

**Family 26' (Holm over 24):** for each size (2x2, 3x3, 4x4) and rate (1/16, 2/16, 4/16, 8/16), the main row has (1) higher THR, with
THR over the nine loads, and (2) lower LAT at 1.0 x Lsat than the best of the four DeFT variants. The twelve LAT tests are computed from
the runs of round 26 alone and can differ from round 26 only through the adjustment.

Secondary (descriptive), every item next to its four-load value and the difference: each traffic pattern separately; against DeFT_P and
against each reference row; P99; the number of masks, and of (mask, traffic) cells, in which the main row is behind the best reference
in THR or in LAT; the effect by the number of chiplets with one functional VL; the share of the cells in which each DeFT variant is the
best; the number of (row, cell) pairs whose largest accepted throughput is at the ninth load. The four-load values are computed by the
report of this round from the runs of round 26 and must equal `results_v26_faults/report/primary.csv` and `secondary.csv`.

## Part C: `X_i7` without faults on the nine loads (3,600 runs -> `ipos7_grid_runs.csv`)

`DeFT_P_i7`, `DeFT_B_i7`, `MTR_i7`, `RC_i7`; the six fault-free scenarios of round 25; three sizes; the loads 1, 3, 5, 7 and 9 of the
ladders of `load_points_v25.json`; seeds 121 to 130. Reported as C2 of round 29, with THR over the nine loads on both sides: the main row
(round 25) against the best of the four `X_i7` and against the best of `DeFT_P_i7` and `DeFT_B_i7`; all six scenarios, the four tuning
scenarios (uniform, hotspot, chipperm, chiptrans), the other two (localized, movinghot) and each scenario; THR, LAT, P99 with intervals;
next to each the four-load value of round 29 and the difference. Descriptive, no family.

## Part D: two loads beyond the ladder (3,840 runs -> `beyond_runs.csv`; descriptive, no test)

3.0 and 4.0 x Lsat: the six fault-free scenarios of round 25 (`DeFT_P`, `DeFT_B`, `MTR`, `RC`, `XY_SP`, the main row; seeds 121 to 130;
2,160 runs); the two scenarios of round 25 with the north VL of every chiplet faulty (the main row, `DeFT_P`, `DeFT_B`, `DeFT_Dis`,
`DeFT_Ran`; seeds 121 to 130; 600 runs); tornado, neighbour and randperm (the six rows of the first group; seeds 181 to 190; 1,080 runs).
Reported:
* per scenario, size and row: the mean accepted throughput at each of the eleven loads, the share of the offered load that is delivered
  at 2.4, 3.0 and 4.0 x Lsat, and the change of the accepted throughput from 2.4 to 3.0 and from 3.0 to 4.0 x Lsat;
* the THR effects of the main row against DeFT_P, against the best of the five references (fault-free scenarios) and against the best of
  the four DeFT variants (the two fault scenarios), with the highest load at 2.4 (the paper), 3.0 and 4.0 x Lsat: per scenario and size,
  the six scenarios of round 25 together, the three of round 29 together; every cell in which the effect differs by more than 1 point
  from that at 2.4 x Lsat. The best reference is chosen again for each highest load;
* for hotspot traffic on 3x3 and 4x4: the accepted throughput of every row at the eleven loads, and whether the gain against DeFT_P
  keeps falling.

The paper keeps its definition of THR (nine loads) and says how the comparisons change with the two further loads. Where the effect over
the six scenarios together against DeFT_P or against the best reference differs by more than 2 points between the highest loads 2.4 and
4.0 x Lsat, the abstract and the conclusion will take the value that is less favourable to the main row.

## Part E: the DeFT variants with 7-flit interposer buffers under faults (-> `ipos7_fault_runs.csv`)

All nine loads of the cell, seeds 151 and 152, uniform and hotspot traffic, the masks of round 26. **E1:** `DeFT_P_i7`, `DeFT_B_i7` on the
192 masks (13,824 runs; the rates 1/16 and 4/16 first). **E2:** `DeFT_Dis_i7`, `DeFT_Ran_i7` on the 96 masks of the rates 4/16 and 8/16
(6,912 runs). **E3:** the same two rows on the 96 masks of the rates 1/16 and 2/16 (6,912 runs). The main row and the references with
4-flit buffers are the rows of round 26 and Part B.

**Family 30 (Holm over 24):** for each size and rate, the main row (4-flit buffers) has (1) higher THR and (2) lower LAT at 1.0 x Lsat
than the best of `DeFT_P_i7` and `DeFT_B_i7`. Unit, effect and test as Part B. If the time rule drops the rates 2/16 and 8/16 of E1, the
family is the 12 tests of the rates 1/16 and 4/16.

Secondary (descriptive): the same against the best of the four variants with these buffers where E2 or E3 ran, and how much the two
further variants change the effect; each traffic pattern; against each row; P99; LAT at 0.5 x Lsat; every `X_i7` against itself with
4-flit buffers (what the area buys a reference under faults); the number of masks and cells in which the main row is behind; the
comparison next to that against `DeFT_P_d6` and `DeFT_B_d6` (C3 of round 29: four loads, the rates 1/16 and 4/16).

## Part F: three more rows on the nine loads (descriptive)

The five new loads of each cell, seeds 151 and 152. **F1:** `CI_heurLA_O_LF` on the 384 cells (3,840 runs -> `fault_grid_runs.csv`),
against the main row and against the best reference, as round 26. **F2:** `EB_best` on the 192 cells of the rates 1/16 and 4/16 (1,920
runs -> `early_fault_grid_runs.csv`): the share of the main row's gain over DeFT_P that it reaches (THR, LAT), as round 28 (the ratio of
the mean log ratios over the 16 masks). **F3:** `LB_noVLrep` on the 384 cells (3,840 runs -> `novlrep_grid_runs.csv`), against the main
row, as round 28, with the margin that round 28 stated (the 95 % interval over the masks within +-1 % in THR at every size and rate).

## Time rule

The timing runs are runs of the designs and are kept; nothing of their results is looked at before this file is committed (it is
committed before they start). Sets, one after the other, with 12 processes, per size: Part B (seed 151, masks 1 and 2 of every (size,
rate), the loads 0.2, 1.2 and 2.4 x Lsat: 240 runs); Part C (seed 121, the loads 0.2, 1.2 and 2.4 x Lsat: 72 runs); Part D (seed 121, the
eight scenarios of round 25, both loads: 92 runs); E1 (seed 151, masks 1 and 2 of every (size, rate), the loads 0.5, 1.2 and 2.4 x Lsat:
96 runs). A part is estimated with the seconds per run of the set of its kind and size (F1, F2, F3 with the set of Part B; E2, E3 with
the set of E1).

* The order of work is the order of priority: **B, C, D, E1 (the rates 1/16 and 4/16, then 2/16 and 8/16), E2, F1, F2, F3, E3**.
* Budget: **80 h** from the start of the timing runs. Above it, parts are dropped from the end of this order (E3, F3, F2, F1, E2), then
  the rates 2/16 and 8/16 of E1. Parts B, C and D and the rates 1/16 and 4/16 of E1 are never dropped.
* What was dropped is taken back in the reverse order (the rule of `restore_v29.py`): if, at the end of a part, the time since the start
  of the timing runs plus the estimate of what is still to run plus the item, at the speed measured until then, is at most 80 h
  (`time_rule.md`).

## Stated in advance

### By the author of the prompt

* **B:** under uniform traffic the gain against the best variant changes by less than 0.5 points at every size and rate; under hotspot
  traffic it is lower than with four loads, by up to 1.5 points; 20 to 22 of the 24 tests are supported (22 with four loads).
* **C:** against the best of the four, the THR effects (-3.4 / +3.4 / +1.8 % with four loads) change by less than 1 point on every size;
  the lead on 4x4 stays above zero but may not be significant.
* **D:** at 3.0 and 4.0 x Lsat the accepted throughput of every row keeps rising under chiptrans and movinghot and changes by less than
  2 % under uniform and localized traffic. The effects over the six scenarios together change by less than 1 point on every size. Under
  hotspot traffic on 4x4 the gain against DeFT_P falls further, to between 15 and 22 %.
* **E:** in THR the main row is within 2 % of the best of the two at 1/16 on 2x2 and 3x3 and ahead on 4x4; it is behind at 8/16 on every
  size, by 1 to 4 %. Its LAT at 1.0 x Lsat is lower at 1/16 and 2/16 on every size, about level at 4/16 and higher at 8/16. If so, the
  paper will say that with half of the VLs faulty a DeFT variant with the same router area is ahead.

### Mine (written before any run of Parts B to F; I have not looked at a run of these parts)

* **B.** The THR of every row rises by 1 to 2 % with nine loads, and the comparison moves by less than that. Under uniform traffic the
  gain against the best variant moves by at most 0.5 points at every size and rate, in either direction. Under hotspot traffic it is
  lower than with four loads on 3x3 and 4x4, by 0.5 to 1.5 points, most at the rates 1/16 and 2/16 on 4x4, and within 0.5 points on 2x2.
  Over both patterns the effects of round 26 (2x2: +3.3 / +3.1 / +2.6 / +0.6 %; 3x3: +5.5 / +4.6 / +3.2 / +1.4 %; 4x4: +8.9 / +6.8 / +4.9 /
  +2.0 %) fall by 0.2 to 0.8 points on 3x3 and 4x4. Family 26': 21 or 22 of 24 supported, none against; the two tests on 2x2 at 8/16 stay
  not significant, and the THR test on 3x3 at 8/16 (+1.4 % [+0.6, +2.1] with four loads) is the one that may become not significant.
  The main row is behind the best variant in THR in a few more masks than with four loads (not fewer).
* **C.** Against the best of the four `X_i7` the THR effects move by less than 0.8 points: 2x2 between -4.0 and -3.0 %, 3x3 between +2.8
  and +4.0 %, 4x4 between +1.0 and +2.4 % and still significant (unadjusted). Against the best of the two DeFT variants (+0.1 (n.s.) /
  +5.5 / +3.6 % with four loads) the same size of change, and 2x2 stays not different from zero. LAT and P99 do not change (the same
  runs).
* **D.** Beyond 2.4 x Lsat the accepted throughput still rises under chiptrans (by 5 to 15 % up to 4.0 x Lsat) and under movinghot on
  3x3 and 4x4, and under hotspot traffic for DeFT_P, DeFT_B, MTR and RC on 4x4; it is flat (within 2 %) under uniform, localized and
  chipperm traffic and under the three scenarios of round 29, and no row loses more than 3 % of its accepted throughput past its peak.
  With the highest load at 4.0 x Lsat the effect of the main row against DeFT_P over the six scenarios is within 1 point of the
  nine-load value on 2x2 and 3x3 and 1 to 2.5 points lower on 4x4 (+12.0 % with nine loads). Under hotspot traffic on 4x4 the gain
  against DeFT_P falls to between 16 and 21 %; on 3x3 it stays within 2 points of +21.5 %. Against the best of the five references the
  effect over the six scenarios (0.0 / +6.7 / +6.0 %) is lower by up to 1.5 points on 3x3 and 4x4 with the highest load at 4.0 x Lsat.
  With the north VL faulty, the hotspot effect against the best variant falls on 4x4.
* **E.** `DeFT_P_i7` and `DeFT_B_i7` gain 3 to 6 % of THR and 10 to 20 % of LAT at 1.0 x Lsat against themselves with 4-flit buffers
  under faults, less than the variants with 6-flit buffers gained in C3 of round 29. The main row against the best of the two: THR at
  1/16 between -1.5 and +1 % on 2x2, +1 to +3 % on 3x3, +5 to +8 % on 4x4; at 4/16 -2.5 to -0.5 % / -0.5 to +1.5 % / +1.5 to +4 %; at 8/16
  behind on 2x2 and 3x3 by 1 to 3 % and level on 4x4 (-1 to +1 %). LAT at 1.0 x Lsat lower on every size at 1/16 and 2/16 (by 8 to 13 %),
  lower by 3 to 9 % at 4/16, and level at 8/16 (the interval includes 0 on at least two sizes). Family 30: 13 to 17 of 24 supported, 3 to
  6 against (the THR tests on 2x2 at 2/16, 4/16 and 8/16 and on 3x3 at 8/16 are the candidates), the rest not significant. `DeFT_Dis_i7`
  and `DeFT_Ran_i7` change the effect by less than 0.5 points at the rates 1/16 and 2/16 and take up to 1 point more from the main row
  at 8/16.
* **F.** `CI_heurLA_O_LF` stays within 1 % of the main row in THR at every size and rate; the share of the main row's THR gain that
  `EB_best` reaches moves by less than 10 points; `LB_noVLrep` stays within the margin of round 28 (every interval within +-1 % in THR).
