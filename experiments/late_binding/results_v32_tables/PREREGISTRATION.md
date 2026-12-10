# Pre-registration v32: tables for the traffic where round 31 left them out, and LaBFAR without a table

Written and committed, with the files of the gates, before any run of a part (the timing runs included: they are runs of the parts).
The prompt of the round is `PROMPT.md`; choices that it left open are in `DECISIONS.md`. **The round takes no side: the new values go
into the paper whichever way they move.** Nothing is retuned, no existing row is changed, no simulator option is added and no source
file of the simulator is touched; no file of an earlier round is modified.

Two questions.

1. **What is DeFT's table worth to the main row?** The main row takes its exit VL from DeFT's table for uniform traffic. `LaBFAR_N`
   takes the nearest functional VL instead and needs no table, no offline optimization and no assumption about the traffic. Without
   faults the two are the same row (gate A5). How much does `LaBFAR_N` lose under faults?
2. **Do the comparisons of the paper hold when every row has the table for the traffic?** Round 31 gave DeFT and DeFT-B such tables
   without faults and with the north VLs faulty. Four comparisons still use tables for uniform traffic: the 192 fault patterns under
   hotspot traffic, the references with 7-flit interposer buffers, the loads of 3 and 4 x Lsat, and the main row itself.

## Gates (done; results)

* **A0** (`regression.md`): `git diff --name-only 1bc919f -- src bin/Makefile` is empty at `78eb4cd`; `bin/noxim` has the md5 of
  round 31 (`cceaf1100ea42de89b88709ad4657253`).
* **What the main row reads, how `near` chooses** (`DECISIONS.md`, with file and line): the main row reads `exits` at injection on
  every size and `entries_by_destination` in the bias term of the selection on 2x2 only (`lut_bias` 2); nothing else of a table decides
  a route. `-deft_lb exit near` takes the functional VL of the router's own chiplet with the smallest Manhattan distance to the router;
  ties go to the lowest VL id. No option gives `LaBFAR_N` its default VL on 2x2, so it reads a table file written from that rule
  (`luts_v32/near_<size>_<mask>.yaml`, 198 files: the 192 patterns, the north masks, the fault-free masks). A second implementation
  checked 714,912 keys of these files against the rule: **0 differ** (`near_diff.md`, `near_tables_v32.json`).
* **`near_diff.md`**: the nearest functional VL differs from the exit VL of the table for uniform traffic in 0 routers without faults,
  in 4 of 64 / 9 of 144 / 16 of 256 with the north VLs faulty, and on the patterns in 1.2 / 2.3 / 4.2 routers at 1/16 of the VLs
  faulty, 2.2 / 3.8 / 8.6 at 1/8, 3.7 / 7.9 / 13.6 at 1/4 and 4.0 / 8.2 / 14.2 at 1/2 (mean over the 16 masks; 2x2 / 3x3 / 4x4).
* **A5** (`a5_nolut.md`, `a5.json`): `LaBFAR_N` without faults under uniform, hotspot and chipperm at 1.0 and 2.4 x Lsat, seeds 121
  and 122, against the stored main row: **36 / 36 runs identical in every column**. So `LaBFAR_N` is not run without faults; the
  stored runs of the main row are its runs. The control of the table file (`LaBFAR_N` on 3x3 and 4x4 with the rule-built file and with
  the table of round 23): 16 / 16 pairs identical. An addition (`a5b_beyond.md`): the same nine cells at 3.0 and 4.0 x Lsat against
  `results_v30_grid/beyond_runs.csv`: 36 / 36 identical.
* **A1, reuse check** (`reuse_check.md`): 12 stored runs of each of the six per-run files that a new row stands next to, made again
  with this binary: **72 / 72 identical in every column**.
* **A2, tables** (`lut_diff.md`, `tables_v32.json`): one table for hotspot traffic per fault pattern, by the generator call of round
  31 with the demand at the Lsat load of the pattern. **The control holds: on mask 1 of every size and share (12 patterns) the table
  generated in the same way from the uniform traffic table selects the same VL as the table of round 23 in every key with demand
  (0 of 12 patterns differ).** The 33 tables of round 31 that this round reads have the md5 of `tables_v31.json`. Under hotspot
  `entries_by_destination` differs on all 192 patterns (in 8 to 19 keys of 64 on 2x2, 3 to 23 of 144 on 3x3, 6 to 23 of 256 on 4x4),
  `exits` on 39 / 37 / 32 of 64 patterns (in at most 6 keys) and `entries` on 40 / 64 / 64 (on 3x3 and 4x4 in 23 to 409 of 1,152 and
  131 to 1,431 of 3,840 keys).
  **One table is not the generator's proven optimum.** For 4x4 with 1/4 of the VLs faulty, mask `0x0330100471A81014`, the generator
  stopped with "MILP failed: Time limit reached" at its own limit of 3,600 s in the `entries` selection of destination chiplet 0. By
  the rule written down while that call was still running (`DECISIONS.md`), the table of this pattern carries the best assignment that
  the same code found at the same limit: 0.023 % above the solver's bound (`tables_limit_v32.json`). The other 15 destination chiplets
  of that table, and its `exits` and `entries_by_destination`, are the generator's optimum. Only `DeFT_B_T` reads the selection
  concerned; the table is in the repository (`lut_limit_4x4_hotspot_0x0330100471A81014.yaml.gz`), because a solver that stops at a
  time limit does not give the same assignment twice.
* **A3, drain** (`drain_v32.csv`): each of the six new rows in 24 cells, 8 per size (hotspot, chipperm and randperm without faults,
  hotspot with the north VLs faulty, hotspot on mask 1 of each of the four shares), once with the traffic of the cell at 1.0 x Lsat
  and once with the all-pairs burst, each followed by a drain: **288 of 288 tests pass; no dead-end event; every injected packet
  delivered (4,578,990 of 4,578,990).**
* **A4**: the timing runs follow this file, because they are runs of the parts; `runtime_estimate.md` is committed before the parts
  start. `PROMPT.md` sets no budget of hours, so there is no time rule and nothing is dropped by one.

## Rows

| row | definition | runs |
|---|---|---|
| `LaBFAR` (`CI_heurLA_X_LF`, **the main row**), `DeFT_P`, `DeFT_B`, `DeFT_Dis`, `DeFT_Ran`, `MTR`, `RC`, `XY_SP`, the four `_i7` rows | as rounds 25 to 30, with the tables for uniform traffic (round 23) | stored; not rerun |
| `DeFT_P_T`, `DeFT_B_T` | `DeFT_P`, `DeFT_B` with the table that the generator makes for the traffic of the cell (round 31) | stored for the cells of round 31; new: D, B1, B2 |
| `LaBFAR_T` | the main row with the table for the traffic of the cell in place of the table for uniform traffic | new: E, D, B1 |
| `LaBFAR_N` | the main row with `-deft_lb exit near` and the rule-built table file | new: N; without faults the stored runs of the main row (A5) |
| `DeFT_P_T_i7`, `DeFT_B_T_i7` | `DeFT_P_i7`, `DeFT_B_i7` (7-flit interposer buffers) with the table for the traffic of the cell | new: C |

A run of a new row is the run of its base row built by the code of the round that made the base row, with the file after
`-deft_vl_lut` replaced (and `exit lut` replaced by `exit near` for `LaBFAR_N`): `experiments_v32.job_new`. Every run as in round 25:
`-pipe_all 2`, `-traffic_rng 1`, 10,000 cycles with 2,000 of warm-up.

**A `_T` row is run in a cell only if a selection that its base row reads differs from the table for uniform traffic in at least one
key with demand** (`DeFT_P`: `exits` or `entries_by_destination`; `DeFT_B`: `exits` or `entries`; the main row: `exits`, and on 2x2
`entries_by_destination`). In every other cell the simulator looks up the same VL for every packet, so the `_T` row **is** the stored
row there and is not run. Under uniform traffic the table for the traffic is the table of round 23 (the control of A2), so under
uniform traffic every `_T` row is the stored row. "A row with its own table" below means the `_T` row where it is run and the stored
row elsewhere.

## Loads and seeds

No ladder is measured and no seed is new. A new row has the loads, seeds and fault masks of the stored row that it stands next to.
Lsat stays that of `DeFT_P` with the table for uniform traffic. The 192 fault patterns of round 26 (`masks_v26.json`: 16 patterns per
size and share of faulty VLs, shares 1/16, 1/8, 1/4, 1/2), uniform and hotspot traffic: the nine loads of
`results_v30_grid/load_points_v30.json` (0.2 to 2.4 x Lsat), seeds 151 and 152. The scenarios of rounds 25 and 29 (nine traffic models
without faults; uniform and hotspot with the north VL of every chiplet faulty): their nine loads, seeds 121 to 130 (181 to 190 for
tornado, neighbour and randperm). Part D: 3.0 and 4.0 x Lsat of the cell, as `beyond_runs.csv` of round 30.

## Parts, in this order

| part | row | cells | runs | per-run file |
|---|---|---|---|---|
| N (n1) | `LaBFAR_N` | uniform and hotspot with the north VLs faulty, three sizes; nine loads, ten seeds | 540 | `tm_nolut_runs.csv` |
| N (n2) | `LaBFAR_N` | the 192 patterns, uniform and hotspot; nine loads, two seeds | 6,912 | `tm_nolut_runs.csv` |
| E | `LaBFAR_T` | the 8 cells of round 31 in which a selection that the main row reads differs: hotspot on 2x2; tornado on 2x2; randperm on three sizes; hotspot with the north VLs faulty on three sizes | 720 | `tm_main_runs.csv` |
| C | `DeFT_P_T_i7` | hotspot on three sizes | 270 | `tm_ipos7_runs.csv` |
| C | `DeFT_B_T_i7` | chipperm and chiptrans on three sizes; hotspot on 3x3 and 4x4 | 720 | `tm_ipos7_runs.csv` |
| D | `DeFT_P_T` (7 cells), `DeFT_B_T` (17), `LaBFAR_T` (5) | the cells without faults in which the row was run (round 31; Part E), at 3.0 and 4.0 x Lsat, ten seeds | 580 | `tm_beyond_runs.csv` |
| B1 | `DeFT_P_T` | the patterns under hotspot in which its table differs: all 192 (64 / 64 / 64); nine loads, two seeds | 3,456 | `tm_fault_runs.csv` |
| B1 | `LaBFAR_T` | the patterns under hotspot in which its table differs: 133 (64 / 37 / 32) | 2,394 | `tm_fault_runs.csv` |
| B2 (b2a) | `DeFT_B_T` | hotspot with the north VLs faulty, three sizes; nine loads, ten seeds | 270 | `tm_main_runs.csv` |
| B2 (b2b) | `DeFT_B_T` | the patterns under hotspot in which its table differs: 180 (52 / 64 / 64) | 3,240 | `tm_fault_runs.csv` |

Together 19,102 runs, and the 72 runs of A5 in `tm_nolut_runs.csv`. On the 59 patterns in which `LaBFAR_T` is not run and the 12 in
which `DeFT_B_T` is not run, the row is the stored row (`lut_diff.md`, per pattern). The chain (`chain_v32.sh`) makes the timing
runs, then the parts in this order; after each part it checks the raw outputs, adds the rows to the per-run file and commits it. All
parts are run. If the run has to be cut (`PROMPT.md`: "if time is short"), b2b is the part that is left out; the report then says so
and takes the best DeFT variant, on a pattern whose `DeFT_B_T` table differs, over the five rows that exist there.

A dead-end event in a run, or a run without a readable output after one repetition, stops the chain; the round is then reported as it
stands. A part is reported when none of its runs is missing.

## Metrics, units and effects

* **THR** of a row in a cell and seed = its largest accepted throughput over the nine loads of the cell. **LAT**, **P99** = mean and
  99th-percentile latency at 1.0 x Lsat (the fourth load).
* **Under the 192 fault patterns** (as rounds 26 and 30): the unit is the pattern. V_m = the mean, over the traffic models of the
  comparison and the two seeds, of ln(row / reference), paired by traffic model and seed. The effect of a group of patterns is
  100 x (exp(mean of V_m) - 1) % with the 95 % t interval and the two-sided one-sample t test over the patterns. The best of a set of
  references is chosen per pattern, traffic model and metric: the reference with the best mean over the two seeds.
* **In the scenarios of rounds 25 and 29** (as rounds 29 and 31): the unit is the seed. R_s = the mean over the scenarios of the group
  of ln(row / reference), paired by seed; the effect is 100 x (exp(mean of R_s) - 1) % with the 95 % t interval and the two-sided
  one-sample t test over the ten seeds. The best of a set of references is chosen per size, scenario and metric by the mean over the
  seeds.
* Choosing the best reference after the results favours the references. Where a `_T` row is the stored row, the stored row is named.

## The design rule

The thresholds are those of `PROMPT.md`: 1.0 % and 2.0 %. Nobody changed them before the run; they are not changed afterwards.

1. **The test of `LaBFAR_N`.** Per size, on the 64 patterns of the size (the four shares together), uniform and hotspot together:
   the effect of `LaBFAR_N` against `LaBFAR` in THR and in LAT, computed as above (V_m over two traffic models and two seeds, mean over
   the 64 patterns). **`LaBFAR_N` passes if on every size its THR is not lower by more than 1.0 % and its LAT at Lsat is not higher by
   more than 2.0 %**: six point estimates, compared unrounded; a value exactly at a limit passes. The intervals are given.
2. **If it passes, the design is `LaBFAR_N` in every comparison.** Without faults its runs are the stored runs of the main row (A5).
   `LaBFAR` and `LaBFAR_T` are reported next to it.
3. **If it fails, the design is the main row with its own table**: `LaBFAR_T` in the cells in which it is run, the stored main row in
   the others (there it is the same row). `LaBFAR_N` is reported as an ablation.

"The design" below is the row by this rule.

## Family 32 (the only family; Holm at 0.05 over its 27 two-sided tests)

1. **Faults, 24 tests.** For each size and each share of faulty VLs (16 patterns): the design against the best DeFT variant of six
   (`DeFT_P`, `DeFT_B`, `DeFT_Dis`, `DeFT_Ran`, `DeFT_P_T`, `DeFT_B_T`, the last two with their own tables; chosen per pattern,
   traffic model and metric), uniform and hotspot together, in THR and in LAT. Under uniform traffic the references are the stored
   rows.
2. **Equal router area, 3 tests.** For each size: the design against the best of the six references with 7-flit interposer buffers
   (`DeFT_P_i7`, `DeFT_B_i7`, `MTR_i7`, `RC_i7`, `DeFT_P_T_i7`, `DeFT_B_T_i7`, the last two with their own tables; chosen per traffic
   model) in THR over the six traffic models of round 25 without faults (uniform, localized, hotspot, chipperm, chiptrans, movinghot),
   ten seeds.

A test is *supported* if its adjusted p is below 0.05 and the effect is on the side of the design (THR higher, LAT lower), *against*
if it is below 0.05 on the other side, *not significant* otherwise. The test of the design rule and the family are computed a second
time by `check_v32_family.py`, which shares no code with `report_v32.py` or with the report scripts of earlier rounds. Both scripts are
committed with this file; they were tried on two stand-ins in which the new rows are stored rows under another name, one that fails
the rule and one that passes it (`DECISIONS.md`).

## Descriptive (unadjusted, in the report)

* `LaBFAR_N` against `LaBFAR` per share and size, per traffic model, with the north VLs faulty, with P99; `LaBFAR_N`, `LaBFAR` and
  `LaBFAR_T` against the best DeFT variant of six and of four.
* `LaBFAR_T` against `LaBFAR` per cell of Part E; the design against `DeFT_P_T`, `DeFT_B_T` and the best reference in these cells.
* The six traffic models of round 25 and the three further ones: the design, `LaBFAR`, `LaBFAR_T` and `LaBFAR_N` against `DeFT_P` with
  its own tables and against the best of seven (`DeFT_P`, `DeFT_B`, `MTR`, `RC`, `XY_SP`, `DeFT_P_T`, `DeFT_B_T`), THR and LAT; per
  traffic model.
* Equal router area per traffic model, against the best of six and of the four of round 30; what the table gives each `_i7` row.
* THR over ten and eleven loads (3.0 and 4.0 x Lsat) for the comparisons of the nine traffic models.
* Under the fault patterns with hotspot traffic: `DeFT_P_T` against `DeFT_P`, `DeFT_B_T` against `DeFT_B`, `LaBFAR_T` against `LaBFAR`
  per share and size; the design against `DeFT_P_T` and against the best variant of six and of four.
* In how many of the 24 fault comparisons the design is ahead; in how many of the 384 pairs of pattern and traffic model it is behind
  the best variant, and the largest deficit.
* The values that `PROMPT.md` quotes from rounds 30 and 31 (+4.9 / +12.6 / +11.2 %, -0.7 / -1.1 / +3.9 %, -3.5 / +3.2 / +1.3 %) and
  the family of round 30 under the fault patterns are computed again from the stored runs; the report says so if one does not come
  out.

## What I expect

Written before any run of a part. What I looked at: the stored runs of rounds 25 to 31, the tables and `near_diff.md`.

* **`LaBFAR_N` against `LaBFAR`.** The two rows differ in the exit VL of 2 to 6 % of the routers (`near_diff.md`); where they differ,
  the table has moved a router to a farther VL to even out the loads of the VLs. Inside DeFT that is worth a lot under uniform traffic
  and little under hotspot: in the stored runs `DeFT_Dis` (nearest VL at both ends) has THR -7.0 / -5.3 / -3.3 % against `DeFT_P` on
  the patterns under uniform traffic and -1.8 / -1.1 / -0.5 % under hotspot, LAT +96 / +59 / +29 % and +18 / +6 / +3 %. The main row
  fixes only the exit VL and binds the entry VL late, so I expect less than half of that: THR between -0.3 and -2.5 % under uniform
  traffic and within 1 % under hotspot, the larger losses on 2x2, where the bias term changes too. Pooled as in the rule I expect 4x4
  inside both limits and 2x2 and 3x3 close to the 1.0 % limit, and I do not know on which side. LAT at the Lsat load: +1 to +5 %, so
  the latency limit may be the one that decides.
* **`LaBFAR_T` against `LaBFAR`** (Part E): a gain under tornado on 2x2, where the table for the traffic gave `DeFT_P` 26.9 % (round
  31) and 12 of the exit keys differ; within 1 % in the other seven cells, where at most 6 exit keys differ (under hotspot on 2x2
  none, only the default VL of the bias term).
* **Equal router area.** `DeFT_B_T` gained 51 to 110 % under chipperm and 14 to 52 % under chiptrans in round 31 and passed `MTR` and
  `RC` there. I expect `DeFT_B_T_i7` to become the best of the six references under these two traffic models on every size, and the
  three tests of the family to come out against the design or not significant: 2x2 below the -3.5 % of round 30, 3x3 negative
  (it was +3.2 %), 4x4 near zero (it was +1.3 %).
* **Fault patterns under hotspot.** `DeFT_P_T` gains 10 to 30 % over `DeFT_P`, as it did with the north VLs faulty (27.9 / 18.2 /
  13.1 %); `DeFT_B_T` changes by less than 2 % (round 31: nothing under hotspot without faults); `LaBFAR_T` within 1 %. The best
  variant of four is already within 2 to 3 % of the main row under hotspot; with `DeFT_P_T` among the six I expect the lead of the
  design in the 24 tests to shrink by up to 2 points, most on 2x2, and the tests at 1/2 on 2x2 to be not significant or against.
* **Loads up to 4 x Lsat**: the comparisons move by less than 1.5 points against the nine-load values.

`FINDINGS.md` will set these next to the measured values and say which were met.
