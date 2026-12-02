# Prompt v30: one load grid. The fault runs and the 7-flit references on the nine loads, the 7-flit references under faults, and two loads beyond the ladder

Repository: the Noxim fork, branch `feat/parametric-topology` (last commit 1bc919f, round v29). Work
in `experiments/late_binding/results_v30_grid/`. Save this prompt there as `PROMPT.md` and commit it
with step A0.

If this is a fresh session, read `experiments/late_binding/README.md` (rounds 25 to 29),
`results_v26_faults/PREREGISTRATION.md` and `FINDINGS.md`, `results_v29_review/FINDINGS.md`
(answers 6 and 7), and the code that made the runs which this round extends: `experiments_v25.py`
(`points`: the rule of the nine-load ladder), `experiments_v26.py` and `experiments_v26_eval.py`
(masks, LUTs, the ladder of a cell, `b_eval`), `report_v26.py`, `experiments_v28_eval.py` (`EB_best`
and `LB_noVLrep` under faults), `experiments_v29_rows.py` (`X_i7`) and `experiments_v29_eval.py`
(`c2`, `c3`).

## Where we are

Draft v10 of the paper was reviewed from outside. All 31 findings were checked against the code and
the per-run files, and draft v11 has the corrections; no result changed. One finding is about the
data and cannot be settled without runs.

- **Four loads instead of nine.** The paper defines the saturation throughput (THR) as the largest
  accepted throughput over the nine loads of a ladder (0.2 to 2.4 x Lsat). Round 25 and most of
  round 29 have these nine loads. The runs under random faults (round 26, and the rows that rounds
  27 to 29 ran on its masks) and the references with 7-flit interposer buffers (C2 of round 29)
  have four of them: 0.5, 1.0, 1.4 and 2.0 x Lsat.
- **What four loads do, measured on the runs that have nine.** The accepted throughput is largest
  at the ninth load in 70 of 138 cases (row, size, scenario), and over the four loads the THR of a
  row is 1.4 % lower in the median. The comparisons move less: the main row against the best
  reference by at most 0.8 points without faults; with the north VL of every chiplet faulty by at
  most 0.4 points under uniform traffic, but by +0.3, +0.4 and +1.4 points (2x2, 3x3, 4x4) under
  hotspot traffic, in favour of the main row. The hotspot gains of round 26 (2 to 4 %) may be about
  one point too high.
- **Equal area under faults.** The only references with more buffers that ran with faults are
  `DeFT_P_d6` and `DeFT_B_d6` (C3 of round 29), which have more area (1.32) than the main row
  (1.22 to 1.25). The references with the main row's area (`X_i7`, 1.24) never ran with faults.
- **The highest load of the ladder matters in single cells** (found in the same check, from
  `results_v25_confirm/eval_runs.csv`). THR effect of the main row against DeFT_P with the highest
  load at 1.4 / 1.6 / 2.0 / 2.4 x Lsat:
  - the six scenarios together: 2x2 +7.2 / +7.3 / +7.2 / +7.3 %; 3x3 +14.1 / +13.9 / +13.8 /
    +14.1 %; 4x4 +11.8 / +13.3 / +12.7 / +12.0 %;
  - hotspot alone: 3x3 +28.4 / +25.1 / +21.7 / +21.5 %; 4x4 +28.1 / +34.5 / +30.0 / +24.4 %.
  Between 2.0 and 2.4 x Lsat the accepted throughput of every row still rises by 9 to 16 % under
  chiptrans (every size) and by 4 to 9 % under movinghot (3x3, 4x4); under hotspot on 4x4 that of
  DeFT_P, MTR and RC rises by 5 to 7 % and that of the main row by 0.0 %. What the comparison is
  beyond 2.4 x Lsat is not known.

This round puts every throughput figure of the paper on the nine loads, runs the references of equal
area under faults, and looks two loads beyond the ladder. It takes no side: the nine-load values
replace the four-load values in the paper whichever way they move. Nothing is retuned, no row is
changed, and **the simulator is not changed**.

## Standing rules

- Commit and push after every step; commit only in the noxim repo.
- Never stop to ask; take the conservative option (the one that does not favour our methods) and
  record it in `DECISIONS.md`.
- Stop only on a drain-test FAIL, a failed regression check, a dead-end event, or a mismatch in the
  reuse check (A1).
- No simulator option is added and no source file of the simulator is touched. If you think a
  change is needed, stop and say why.
- No file of an earlier round is modified. The new runs go to new per-run files with the columns of
  the files they extend; the report reads the old and the new file together.
- Start the WSL keepalive before the first detached job. Long jobs detached in tmux, logged,
  resumable. Raw outputs deleted after aggregation.
- `PREREGISTRATION.md` together with `load_points_v30.json` before any run of Parts B to F, with
  your own expectations for B, C, D and E; `DECISIONS.md`, `FINDINGS.md`, per-run CSVs, `report/`.
- Unless stated: `-pipe_all 2`; every VN-based method with `-deft_up_keep 1 -deft_rr_fallback 1
  -deft_vn_rr 1`; `-traffic_rng 1`; the LUTs of v23, one LUT per mask (those of round 26); MTR and
  RC with `-vc_per_hop 1`.
- Seeds: no new seed. 151 and 152 (round 26) for every run on a fault mask of round 26; 121 to 130
  (round 25) for the scenarios of round 25; 181 to 190 (round 29) for tornado, neighbour and
  randperm. Every new run is paired with existing runs of the same seed.

## Rows

| Row | Definition |
|---|---|
| `DeFT_P`, `DeFT_B`, `DeFT_Dis`, `DeFT_Ran`, `CI_heurLA_X_LF` (**main**), `CI_heurLA_O_LF` | as round 26 (the main row: `results_v24_xy/tuning_choice.json`, `lut_bias` 2 on 2x2, 0 on 3x3 and 4x4) |
| `MTR`, `RC`, `XY_SP` | as round 25 |
| `DeFT_P_i7`, `DeFT_B_i7`, `MTR_i7`, `RC_i7` | as C2 of round 29: the row with `-buffer_ipos 7` |
| `DeFT_Dis_i7`, `DeFT_Ran_i7` | new rows of this round: `DeFT_Dis` and `DeFT_Ran` of round 26 with `-buffer_ipos 7` |
| `EB_best`, `LB_noVLrep` | as round 28 (its Parts D and E) |

---

## Part A: gates

- **A0.** Regression with the current build (84 / 84) before anything else. Commit `PROMPT.md`.
- **A1. Reuse check.** Every new run is compared with runs of earlier rounds at other loads, so the
  build must reproduce the old runs exactly. Rerun and compare every statistic of the CSV row:
  - round 26 (`fault_rate_runs.csv`): the six rows on mask 1 of every (size, rate), uniform and
    hotspot, at 1.0 and 2.0 x Lsat, seed 151: 288 runs;
  - round 25 (`eval_runs.csv`): the main row, DeFT_P and MTR on hotspot and chiptrans, three sizes,
    at 2.4 x Lsat, seeds 121 and 122: 36 runs;
  - round 29: `DeFT_P_i7` and `RC_i7` on uniform and hotspot, three sizes, at 1.0 x Lsat, seeds 121
    and 122 (`ipos7_runs.csv`): 24 runs; the main row and DeFT_P on tornado, three sizes, at
    2.4 x Lsat, seed 181 (`heldout_runs.csv`): 6 runs;
  - round 28: `EB_best` (`fault_runs.csv`) and `LB_noVLrep` (`novlrep_runs.csv`) on the first mask
    of every (size, rate) they have, uniform, at 1.0 x Lsat, seed 151.
  All must be identical. If one differs, **stop**: say which rows differ and by how much, and do
  not rerun old rows on your own. This round changes no code, so a difference means that the build
  or the machine changed, and then the new loads cannot be put next to the old ones.
- **A2. Loads** → `load_points_v30.json` and `load_points_v30.md`.
  - For each of the 384 cells (mask, traffic) of `load_points_v26.json`: the nine-load ladder by
    the rule of round 25 from the stored `lsat` and `grid` (for the multiples 0.2, 0.5, 0.8, 1.0,
    1.2, 1.4, 1.6, 2.0, 2.4: `round(max(grid, round(m * lsat / grid) * grid), 4)`, raised by one
    grid step if it is not above the load before it). The loads 2, 4, 6 and 8 of this ladder must
    be the four stored loads of the cell. I computed this for the 384 cells: it holds in all of
    them, every cell gets exactly five new loads, 1,920 new (cell, load) pairs. Stop if you get
    something else.
  - For the 24 cells of `load_points_v25.json` that `eval_runs.csv` uses (18 without faults, 6 with
    the north VL of every chiplet faulty) and the 9 cells of `load_points_v29.json`: two loads
    beyond the ladder, 3.0 and 4.0 x Lsat, rounded to the grid of the cell by the same expression.
  - The traffic tables of the new loads, made by the function that made the old ones.
- **A3. Drain tests** of the two new rows and of `DeFT_P_i7`, `DeFT_B_i7` on the first mask of
  every (size, rate) of round 26 (all pairs, as `b_drain` of round 26): 48 tests.
- **A4.** `PREREGISTRATION.md` (the design below, the two families, what I state in advance and
  what you expect), committed with `load_points_v30.json` before any run of Parts B to F.

---

## Part B: the rows of round 26 on the nine loads

- Rows `DeFT_P`, `DeFT_B`, `DeFT_Dis`, `DeFT_Ran`, `CI_heurLA_X_LF`; the 384 cells; the five new
  loads of each cell; seeds 151, 152: **19,200 runs** → `fault_grid_runs.csv` (columns of
  `fault_rate_runs.csv`).
- Metrics on the union of round 26 and this file: THR = the largest accepted throughput over the
  nine loads; LAT and P99 at 1.0 x Lsat and LAT at 0.5 x Lsat are those of round 26 (the same
  runs). Dead-end events must be 0 in every run.
- Everything else as B4 of round 26: the best reference per (mask, traffic, metric) is the
  reference row with the best mean over the two seeds; the unit is the mask (mean over the two
  traffic patterns and the two seeds of the log ratio); the effect per (size, rate) is the mean
  over the 16 masks, with a two-sided one-sample t-test over the masks.
- **Family 26' (Holm over 24):** the primary family of round 26 with THR over the nine loads: for
  each size and rate, the main row has higher THR and lower LAT at 1.0 x Lsat than the best
  reference.
- **Secondary (descriptive),** every item next to its four-load value of round 26 and the
  difference: each traffic pattern separately; against DeFT_P and against each reference row; P99;
  the number of masks, and of (mask, traffic) cells, in which the main row is behind the best
  reference in THR or in LAT; the effect by the number of chiplets with one functional VL; the
  share of the cells in which each DeFT variant is the best; the number of (row, cell) pairs whose
  largest accepted throughput is at the ninth load.
- **Stated in advance.** Mine: under uniform traffic the gain against the best variant changes by
  less than 0.5 points at every size and rate; under hotspot traffic it is lower than with four
  loads, by up to 1.5 points; 20 to 22 of the 24 tests are supported (22 with four loads).

---

## Part C: the references with 7-flit interposer buffers, without faults, on the nine loads

- `DeFT_P_i7`, `DeFT_B_i7`, `MTR_i7`, `RC_i7`; the six fault-free scenarios of round 25; three
  sizes; the loads 1, 3, 5, 7 and 9 of the ladders of `load_points_v25.json` (0.2, 0.8, 1.2, 1.6,
  2.4 x Lsat); seeds 121 to 130: **3,600 runs** → `ipos7_grid_runs.csv` (columns of
  `ipos7_runs.csv`).
- Report as C2 of round 29, with THR over the nine loads on both sides (the main row: round 25):
  the main row against the best of the four `X_i7` and against the best of `DeFT_P_i7` and
  `DeFT_B_i7`; all six scenarios, the four tuning scenarios, the other two, and each scenario; THR,
  LAT, P99, with intervals; next to each the four-load value of round 29 and the difference.
  Descriptive, no family.
- **Stated in advance.** Mine: against the best of the four, the THR effects (-3.4 / +3.4 / +1.8 %
  with four loads) change by less than 1 point on every size; the lead on 4x4 stays above zero but
  may not be significant.

---

## Part D: two loads beyond the ladder (descriptive)

- Loads 3.0 and 4.0 x Lsat (A2), seeds as the runs they extend:
  - the six fault-free scenarios of round 25: `DeFT_P`, `DeFT_B`, `MTR`, `RC`, `XY_SP`, the main
    row; three sizes; seeds 121 to 130: 2,160 runs;
  - the two scenarios of round 25 with the north VL of every chiplet faulty: the main row,
    `DeFT_P`, `DeFT_B`, `DeFT_Dis`, `DeFT_Ran`; seeds 121 to 130: 600 runs;
  - tornado, neighbour, randperm: `DeFT_P`, `DeFT_B`, `MTR`, `RC`, `XY_SP`, the main row; seeds
    181 to 190: 1,080 runs.
  **3,840 runs** → `beyond_runs.csv` (columns of `eval_runs.csv`).
- Report:
  - per scenario, size and row: the mean accepted throughput at each of the eleven loads, the share
    of the offered load that is delivered at 2.4, 3.0 and 4.0 x Lsat, and the change of the
    accepted throughput from 2.4 to 3.0 and from 3.0 to 4.0 x Lsat;
  - the THR effects of the main row against DeFT_P, against the best of the five references and
    against the best DeFT variant (the fault scenarios), with the highest load at 2.4 (the paper),
    3.0 and 4.0 x Lsat: per scenario and size, the six scenarios together, the three later ones
    together; every cell in which the effect differs by more than 1 point from that at 2.4 x Lsat;
  - for hotspot on 3x3 and 4x4: the accepted throughput of every row at the eleven loads as a
    table, and whether the gain against DeFT_P keeps falling.
- **Stated in advance.** Mine: at 3.0 and 4.0 x Lsat the accepted throughput of every row keeps
  rising under chiptrans and movinghot and changes by less than 2 % under uniform and localized
  traffic. The effects over the six scenarios together change by less than 1 point on every size.
  Under hotspot traffic on 4x4 the gain against DeFT_P falls further, to between 15 and 22 %.
- No test. The paper keeps its definition (nine loads) and says how the comparisons change with
  the two further loads. Where the effect over the six scenarios together against DeFT_P or
  against the best reference differs by more than 2 points between the highest loads 2.4 and
  4.0 x Lsat, the abstract and the conclusion will take the value that is less favourable to the
  main row.

---

## Part E: the DeFT variants with 7-flit interposer buffers under faults (pre-registered)

- All nine loads of the cell (A2), seeds 151, 152, uniform and hotspot, the masks of round 26:
  - **E1.** `DeFT_P_i7`, `DeFT_B_i7` on the 192 masks: 384 cells x 2 rows x 9 loads x 2 seeds =
    **13,824 runs**; the rates 1/16 and 4/16 first;
  - **E2.** `DeFT_Dis_i7`, `DeFT_Ran_i7` on the 96 masks of the rates 4/16 and 8/16: **6,912 runs**
    (with 4-flit buffers these two are the best variant in 33 of the 384 cells in THR and in 21 in
    LAT, 30 and 21 of them at these two rates);
  - **E3.** `DeFT_Dis_i7`, `DeFT_Ran_i7` on the 96 masks of the rates 1/16 and 2/16: **6,912 runs**.
  → `ipos7_fault_runs.csv` (columns of `depth_fault_runs.csv`).
- The main row and the references at depth 4 are the rows of round 26 and Part B (nine loads).
  Lsat and the loads of a cell are those of DeFT_P at depth 4, so that every row is measured at
  the same loads.
- **Family 30 (Holm over 24):** for each size and rate, the main row (4-flit buffers) has higher
  THR and lower LAT at 1.0 x Lsat than the best of `DeFT_P_i7` and `DeFT_B_i7`. Unit, effect and
  test as Part B. If the time rule drops rates, the family is over the tests that are made.
- **Secondary:** the same against the best of the four variants with these buffers where E2 or E3
  ran, and how much the two further variants change the effect; each traffic pattern; against each
  row; P99; LAT at 0.5 x Lsat; every `X_i7` against itself at depth 4 (what the area buys a
  reference under faults); the number of masks and cells in which the main row is behind; the
  comparison next to that against `DeFT_P_d6` and `DeFT_B_d6` (C3 of round 29, four loads, rates
  1/16 and 4/16).
- **Stated in advance.** Mine: in THR the main row is within 2 % of the best of the two at 1/16 on
  2x2 and 3x3 and ahead on 4x4; it is behind at 8/16 on every size, by 1 to 4 %. Its LAT at
  1.0 x Lsat is lower at 1/16 and 2/16 on every size, about level at 4/16 and higher at 8/16. If
  so, the paper will say that with half of the VLs faulty a DeFT variant with the same router area
  is ahead.

---

## Part F: three more rows of earlier rounds on the nine loads (descriptive)

Rows that the paper cites under faults in one clause each. The five new loads of each cell, seeds
151, 152:

- **F1.** `CI_heurLA_O_LF` on the 384 cells: **3,840 runs** → `fault_grid_runs.csv`. Report it
  against the main row and against the best reference, as round 26.
- **F2.** `EB_best` on the 192 cells of `results_v28_anchor/fault_runs.csv`: **1,920 runs** →
  `early_fault_grid_runs.csv`. Report the share of the main row's gain over DeFT_P that it
  reaches (THR, LAT), as round 28.
- **F3.** `LB_noVLrep` on the 384 cells: **3,840 runs** → `novlrep_grid_runs.csv`. Report it
  against the main row, as round 28.

---

## Time rule

- Estimate after the gates, with timing runs that are runs of the design (as round 26 and round
  29); nothing of their results is looked at before the pre-registration is committed. By the
  seconds per run of round 29 I expect about 26 h for B, 5 h for C, 6 h for D, 19 h for E1, 9.5 h
  each for E2 and E3, 5 h for F1, 3 h for F2 and 5 h for F3: about 88 h for 63,888 runs.
- The order of work is the order of priority: **B, C, D, E1, E2, F1, F2, F3, E3**.
- Budget: **80 h** from the start of the timing runs. Above it, drop from the end of this order;
  within E1, the rates 2/16 and 8/16 go before the rates 1/16 and 4/16. Parts B, C and D and the
  rates 1/16 and 4/16 of E1 are never dropped.
- What was dropped is taken back in the reverse order if the measured speed allows it (the rule of
  `restore_v29.py`).

## Report

`report/summary.md` and `FINDINGS.md` answering:

1. Regression, reuse check and drain tests: all pass? How many runs were compared in A1, and are
   they identical in every statistic?
2. The loads: 384 cells with nine loads each after Part B? No (row, cell, seed) with a load missing
   or twice?
3. Family 26': how many of 24 supported, which against? Which tests changed their verdict against
   round 26?
4. Part B: the THR effect per size and rate against the best variant and against DeFT_P, for both
   traffic patterns together and for each, next to the four-load value. What is the largest
   change, and is the gain under hotspot traffic lower with nine loads?
5. In how many masks and cells is the main row behind the best variant, with nine loads?
6. Part C: the main row against the best of the four `X_i7` and against the best of the two DeFT
   variants, with nine loads on both sides, next to the four-load values.
7. Part D: under which scenarios does the accepted throughput still rise beyond 2.4 x Lsat, and by
   how much? Which effects change by more than 1 point with the highest load at 3.0 or 4.0 x Lsat?
   Does the gain under hotspot traffic on 4x4 keep falling?
8. Family 30: how many of 24 supported, which against? At which sizes and rates is a DeFT variant
   with the main row's area level with the main row or ahead of it, in THR and in LAT?
9. E2, E3: how much do `DeFT_Dis_i7` and `DeFT_Ran_i7` change the comparison?
10. Part F, where it ran: do the three clauses of the paper hold with nine loads?
11. In one paragraph: which sentences of the paper's abstract and conclusion change after this
    round, and which hold with a new number.

Also write `paper_data/`:
- `fault_rate_effects_9.csv` and `fault_rate_per_mask_9.csv`: the two files of round 26 with THR
  over the nine loads, and the four-load value in a further column;
- `equal_area_i7_9.csv` (Part C) and `equal_area_faults_i7.csv` (Part E), per size, rate or
  scenario group, set of references and metric: effect, 95 % interval, p;
- `beyond_ladder.csv` (per scenario, size and row: the mean accepted throughput and latency at the
  eleven loads) and `beyond_effects.csv` (the effects by the highest load);
- `grid_more.csv` (Part F).

## Order

A0 → A1 → A2 → A3 → A4 (pre-registration) → timing runs → B (detached) → C → D → E1 → E2 → F1 →
F2 → F3 → E3 → report. Update the README (round 30) and `ARTIFACT.md` (the loads of the fault runs).
Give a short summary at the end with the eleven answers.
