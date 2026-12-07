# Findings v31: DeFT and DeFT-B with tables for the traffic under test

Round 31 (7 December 2026) settles the one finding of the outside reviews that needed runs: DeFT ran with its tables for uniform
traffic in every scenario, so the paper might show that late binding "beats the wrong table". The round makes DeFT's table for the
traffic of every scenario with DeFT's own generator and runs `DeFT_P` and `DeFT_B` with it wherever it selects another VL than the table
for uniform traffic: `DeFT_P_T` in 10 cells (hotspot on three sizes, without faults and with the north VL of every chiplet faulty;
tornado on 2x2; randperm on three sizes) and `DeFT_B_T` in 17 cells without faults (chipperm, chiptrans, tornado, neighbour and randperm
on three sizes, hotspot on 3x3 and 4x4). The gates pass (regression 84 / 84, reuse check 120 / 120, the table check in 33 of 33 cells,
drain tests 27 / 27). The 2,430 runs of Part B are done: no run is missing and no run has a dead-end event. The time rule dropped
nothing: the chain ended 2.62 h after the start of the timing runs, of a budget of 8 h. Nothing was retuned, no row was changed, no
source file of the simulator was touched, no simulator option was added and no file of an earlier round was modified. The round takes
no side: the new values are reported whichever way they moved. Design, Family 31 and what was stated in advance: `PREREGISTRATION.md`,
committed before any run of Part B. Choices that the prompt left open: `DECISIONS.md`. Every table: `report/summary.md`; what was stated
in advance next to the results: `report/more.md`; the latency at every load of the ladder, a table made after the first results:
`report/extra.md`. Tables for the paper: `paper_data/`.

How to read the numbers. Effects are in per cent. Three values a / b / c are 2x2 / 3x3 / 4x4. [x, y] is a 95 % interval over the ten
seeds. THR = the largest accepted throughput over the nine loads of the ladder; LAT and P99 = mean and 99th-percentile latency at 1.0 x
Lsat, the Lsat of `DeFT_P` with the tables for uniform traffic, which is not measured again for a new row. THR positive and LAT negative
mean that the first row is the better one. A `_T` row is `DeFT_P` or `DeFT_B` with the table that DeFT's generator makes for the traffic
of the scenario under test. "With its own tables" = the `_T` row where it was run, and the existing row where the two tables select the
same VL for every packet of the scenario. "The paper's value" = the value against the row with the tables for uniform traffic, which the
report computes again from the runs of rounds 25 and 29 (all five values that `PROMPT.md` quotes come out). Only Family 31 is tested
(Holm over 12 two-sided tests); everything else is descriptive and unadjusted.

## The answer in short

* **The referee's point is real. The paper's comparison with `DeFT_P` survives it with smaller numbers; the comparison with the best
  reference does not survive it on every size, because `DeFT_B` with a table for the traffic becomes a much stronger reference.**
* **Family 31: 12 of 12 tests supported, none against.** With DeFT's own table for the traffic under test the main row stays ahead of
  `DeFT_P` under hotspot and over the six scenarios of round 25, on every size, in THR and in LAT.
* **Hotspot.** The table for hotspot traffic gives `DeFT_P` 14.7 / 8.2 / 4.6 % more throughput (27.9 / 18.2 / 13.1 % with the north VL of
  every chiplet faulty). The main row against DeFT with that table: THR +5.8 / +12.3 / +18.9 % (paper: +21.3 / +21.5 / +24.4), LAT -5.4 /
  -21.4 / -30.1 % (-60.0 / -54.7 / -52.5), P99 -14.6 / -57.2 / -72.8 % (-79.5 / -86.2 / -89.1). With the north mask: THR +2.1 / +9.6 / +11.5 %
  (+30.6 / +29.6 / +26.2).
* **The six scenarios against `DeFT_P` with its own tables:** THR +4.9 / +12.6 / +11.2 % (paper: +7.3 / +14.1 / +12.0), LAT -22.7 / -28.0 /
  -29.5 % (-33.0 / -34.3 / -33.9), P99 -38.9 / -53.9 / -55.7 % (-51.8 / -61.8 / -62.0). The whole change is hotspot; in the other five
  scenarios the table of `DeFT_P` for the traffic is its table for uniform traffic.
* **Against the main row, 1: tornado.** On 2x2 the table for tornado traffic gives `DeFT_P` 26.9 % more throughput, and `DeFT_P_T` is
  then ahead of the main row (THR -10.3 [-10.6, -10.0] %, LAT +33.3 % for the main row). `DeFT_B` with its table for tornado traffic
  gains 88.9 / 47.9 / 15.7 % and is ahead of the main row on every size: THR -16.7 / -11.6 / -5.7 %, LAT +60.7 / +14.4 / +12.5 % for the main
  row. Against the best of five the main row had THR +1.3 / +6.1 / +1.9 % there.
* **Against the main row, 2: chipperm on 3x3.** `DeFT_B_T` has 68.6 / 51.2 / 109.5 % more throughput than `DeFT_B` under chipperm and
  14.3 / 36.4 / 52.4 % more under chiptrans, passes `MTR` and `RC` in all six cells and is the best reference there. Under chipperm on
  3x3 it is ahead of the main row: THR -17.1 [-17.4, -16.9] % for the main row, which had its largest lead over the best of five in
  that cell (+25.4 %). In the other five cells the main row keeps a lead of 0.6 to 4.2 % in THR.
* **Against the best reference** (the five of the paper and the two `_T` rows) the main row has THR -0.7 / -1.1 / +3.9 % over the six
  scenarios (paper, best of five: 0.0 / +6.7 / +6.0 %) and -7.9 / +0.1 / +3.6 % over tornado, neighbour and randperm (-1.7 / +6.8 / +7.5 %).
  Its latency at the Lsat load stays lower over the six scenarios (-8.2 / -4.2 / -11.0 %; it was -11.1 / -9.7 / -13.2) and is higher on
  2x2 over the three further scenarios (+10.4 / -12.6 / -14.3 %; it was -11.7 / -29.9 / -20.0).
* **Against the better of the two DeFT rows, each with its own table** (a table made after results had been seen): THR +3.2 / +1.1 /
  +6.2 % over the six scenarios and -5.2 / +1.7 / +3.6 % over the three further ones.
* **Where the main row holds against `DeFT_B_T`:** under chiptrans on every size (+1.5 / +1.6 / +2.1 %), chipperm on 2x2 and 4x4,
  neighbour (+6.5 / +1.7 / +5.3 %), randperm (+4.4 / +18.5 / +11.9 %) and hotspot, where the table for the traffic changes nothing for
  `DeFT_B` (+0.3 and -0.1 %).
* **The five scenarios not used for tuning, against `DeFT_P` with its own tables:** THR +0.1 / +8.9 / +9.5 % (paper: +4.9 / +9.0 / +9.6):
  nothing is left of the gain on 2x2.
* **The latency figures depend on the load at which they are read.** LAT and P99 are read at the Lsat of `DeFT_P` with the table for
  uniform traffic, which by the rule of the round is not measured again. A `_T` row whose knee lies above that load is read below its
  knee. Under hotspot the main row has -2.6 / -8.4 / -9.3 % against `DeFT_P_T` at 0.8 x Lsat, -5.4 / -21.4 / -30.1 % at 1.0 x Lsat and
  -43.9 / -68.5 / -70.4 % at 1.2 x Lsat (`report/extra.md`, made after the first results).
* **What was stated in advance.** The three statements of the prompt on `DeFT_P_T` hold (a rise below 35 / 15 / 8 %; the hotspot lead
  shrinks on every size, most on 2x2; the six-scenario gain falls by 2.4 / 1.5 / 0.8 points, where one to three were expected). The rise
  of `DeFT_B_T` under the chiplet patterns is larger than in rounds 2 to 8, and the open question is answered: it passes `MTR` and `RC`.
  Of my own 72 ranges and statements 37 are met and 35 are not. Where I was wrong about what a matched table gives DeFT, I had it
  too low in 14 cells and too high in 2, and I had the main row ahead under tornado and under chipperm on 3x3.
* **Not covered:** the comparisons under random VL faults (rounds 26 to 30) are still against DeFT variants with the tables for
  uniform traffic, and `DeFT_B_T` was not run with a fault mask.

## The eight questions

### 1. Regression, reuse check, drain tests: all pass? How many runs compared, identical in every statistic?

**All pass. 120 runs were compared in A1, and all 120 are identical in every column of their per-run file.**

* **Regression** (`regression.md`): `bin/noxim` is the file of the 1bc919f build, the last commit of round 29 (the same md5); it is the
  binary that ran rounds 29 and 30. 84 of 84 configurations are byte-identical to that build with the options absent and with every
  option given at its default, and to the e7569b1 build. No source file of the simulator differs from 1bc919f, and nothing was built.
* **Reuse check** (`reuse_check.md`): 96 runs of `eval_runs.csv` of round 25 (the main row, `DeFT_P`, `DeFT_B` and `MTR` on hotspot and
  chipperm, three sizes, at 1.0 and 2.4 x Lsat, seeds 121 and 122), 12 more of that file with the north VL of every chiplet faulty (the
  main row and `DeFT_P` on hotspot at 1.0 x Lsat) and 12 of `heldout_runs.csv` of round 29 (the main row and `DeFT_P` on tornado and
  randperm at 1.0 x Lsat, seed 181) were made again with the tables of round 23 as they are on disk. Each was compared with its row of the
  per-run file as text, in every column: accepted throughput, mean latency, P99, injected and received packets, dead-end events, the VL
  counters and the counters of the selection. 120 of 120 are identical. So the files in `luts/v23/` are the tables that the old runs
  used, and a new run can be paired with the old runs of its seed.
* The prompt counts 72 runs. Its first group, written out, is 4 rows x 2 scenarios x 3 sizes x 2 loads x 2 seeds = 96 runs, not 48; all
  96 were run, so the 72 that were meant are among the 120 (`DECISIONS.md`).
* **Drain tests** (`drain_v31.csv`): `DeFT_P_T` with each of its 10 tables and `DeFT_B_T` with each of its 17, all pairs, as round 26:
  27 of 27 pass, every packet is delivered, no dead-end event.
* **In the runs of the round:** dead-end events 0 in each of the 2,430 runs. The check of every part passed before its per-run file was
  written (no run missing, no run twice, no two seeds with the same output).

### 2. `lut_diff.md`: does `DeFT_P` agree with my table? For `DeFT_B`: under which scenarios and sizes do the tables for the traffic differ, and how uneven are the tables for uniform traffic there?

**Yes: `DeFT_P` agrees with the table of the prompt in 33 of 33 cells. The tables of `DeFT_B` differ under chipperm, chiptrans, tornado,
neighbour and randperm on every size and under hotspot on 3x3 and 4x4, and not under uniform, localized and movinghot. Where they
differ, the table for uniform traffic puts up to 75.0 / 68.8 / 93.8 % of the traffic into a chiplet on one VL (2x2 / 3x3 / 4x4); an even
split is 25.0 %.**

`DeFT_P`: routers with demand whose VL changes, exit / entry (`exits` / `entries_by_destination`); in brackets the number of the prompt.
Every scenario that is not in the table has 0 / 0 on every size, as the prompt says (uniform, localized, chipperm, chiptrans, movinghot,
neighbour, and uniform with the north VL of every chiplet faulty).

| scenario | 2x2 | 3x3 | 4x4 |
|---|---|---|---|
| hotspot | 0 / 12 (0 / 12) | 0 / 9 (0 / 9) | 0 / 9 (0 / 9) |
| hotspot, north VLs faulty | 6 / 18 (6 / 18) | 6 / 18 (6 / 18) | 6 / 18 (6 / 18) |
| tornado | 12 / 8 (12 / 8) | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| randperm | 4 / 3 (4 / 3) | 3 / 3 (3 / 3) | 1 / 2 (1 / 2) |

* The VL of the hot router carries 49.0 -> 36.2 % (2x2), 65.7 -> 57.1 % (3x3) and 76.5 -> 70.6 % (4x4) of the inter-chiplet demand into
  its chiplet, the numbers of the prompt. With the north mask it is 57.5 -> 37.5, 71.4 -> 57.1 and 80.4 -> 70.6 %.
* So `DeFT_P_T` is another row than `DeFT_P` in 10 cells (hotspot and hotspot with the north mask on three sizes, tornado on 2x2,
  randperm on three sizes) and the same row in the other 23: there the table for the traffic selects the same VL in every key that a
  run of the scenario looks up, and the row was not run.

`DeFT_B`: keys with demand of `entries` (source router, destination chiplet) whose entry VL changes, of the keys with demand, and the
largest share of the demand into a chiplet on one VL with the table for uniform traffic -> with the table for the traffic, in per cent.

| scenario | 2x2: keys that differ | largest share | 3x3: keys that differ | largest share | 4x4: keys that differ | largest share |
|---|---|---|---|---|---|---|
| chipperm | 44 of 64 | 75.0 -> 25.0 | 65 of 128 | 43.8 -> 25.0 | 189 of 256 | 81.2 -> 25.0 |
| chiptrans | 24 of 32 | 75.0 -> 25.0 | 73 of 96 | 62.5 -> 25.0 | 150 of 192 | 93.8 -> 25.0 |
| tornado | 32 of 48 | 75.0 -> 25.0 | 48 of 144 | 68.8 -> 25.0 | 92 of 256 | 62.5 -> 25.0 |
| neighbour | 44 of 128 | 37.5 -> 25.0 | 107 of 384 | 42.5 -> 25.0 | 257 of 768 | 50.5 -> 25.0 |
| randperm | 11 of 49 | 60.0 -> 30.8 | 59 of 130 | 46.2 -> 30.8 | 103 of 241 | 53.3 -> 30.8 |
| hotspot | 0 of 192 | 25.1 -> 25.1 | 390 of 1,152 | 25.2 -> 25.2 | 1,440 of 3,840 | 25.1 -> 25.1 |
| uniform, localized, movinghot | 0 of 192 | 25.0 -> 25.0 | 0 of 1,152 | 25.0 -> 25.0 | 0 of 3,840 | 25.0 -> 25.0 |

* **On 2x2 the counts are those of the prompt** (chipperm 44 of 64, chiptrans 24 of 32; tornado, neighbour and randperm differ; uniform,
  localized, hotspot and movinghot do not).
* **How uneven the tables for uniform traffic are for `DeFT_B`.** Under the two chiplet patterns one VL takes 75.0 % of the traffic into
  a chiplet on 2x2, 43.8 and 62.5 % on 3x3 and 81.2 and 93.8 % on 4x4. Under tornado it is 75.0 / 68.8 / 62.5 %, under neighbour 37.5 /
  42.5 / 50.5 % and under randperm 60.0 / 46.2 / 53.3 %. The entry VL of `DeFT_B` depends on the source router, and the table for
  uniform traffic balances the entry VLs of a chiplet over the routers of all other chiplets. A pattern in which only some of those
  routers send into the chiplet can find most of them on one VL. The table for the traffic brings every one of these cells to the
  most even split there is (25.0 %; 30.8 % under randperm, where the demand into a chiplet does not divide by four).
* **Under hotspot on 3x3 and 4x4 the tables of `DeFT_B` differ without being more even**: 390 of 1,152 and 1,440 of 3,840 keys with
  demand select another VL, and the largest share is 25.2 and 25.1 % with both tables. The problem has many assignments of almost the
  same cost. The row is another row there by the rule of the round and was run (question 6). On 2x2 the two tables agree in every key
  with demand.
* `DeFT_P`, in contrast, is even with the table for uniform traffic (25.0 % on every VL, in both directions) under uniform, localized,
  chipperm, chiptrans, movinghot and neighbour on every size. It is uneven where the prompt found a difference: into a chiplet under
  hotspot (49.0 / 65.7 / 76.5 %), in both directions under tornado on 2x2 (33.3 %) and under randperm (out of a chiplet 40.0 / 30.8 /
  36.4 %, into it 33.3 / 30.8 / 36.4 %).
* With the north VL of every chiplet faulty the tables of `DeFT_B` differ under hotspot on every size (10 of 192, 301 of 1,152, 982 of
  3,840 keys). B2 is without faults, so that row was not run.
* **How the tables were made** (`lut_diff.md`, "Solver and time"): the generator call of round 23 plus `--demand-table`, 33 tables. The
  `entries` problems of 3x3 and 4x4 (128 and 240 points) went to the mixed-integer programme, `scipy.optimize.milp` of scipy 1.18.1 with
  the HiGHS solver, every problem solved to optimality; a table took 1 to 109 s. The tables are not in the repository;
  `tables_v31.json` has the selected VL of every key and the md5 of every file.

### 3. Family 31: how many of 12 supported, which against?

**12 of 12 supported, none against, none not significant.**

| test | size | metric | effect [95 % CI] (p Holm) | verdict | against `DeFT_P`, tables for uniform traffic |
|---|---|---|---|---|---|
| (a) hotspot | 2x2 | THR | +5.8 [+4.7, +6.9] (p holm 3.1e-06) | **supported** | +21.3 [+20.3, +22.3] |
| (a) hotspot | 2x2 | LAT | -5.4 [-6.8, -4.1] (p holm 2.5e-05) | **supported** | -60.0 [-68.5, -49.2] |
| (a) hotspot | 3x3 | THR | +12.3 [+11.0, +13.7] (p holm 3.3e-08) | **supported** | +21.5 [+19.7, +23.4] |
| (a) hotspot | 3x3 | LAT | -21.4 [-28.2, -14.0] (p holm 0.00039) | **supported** | -54.7 [-64.2, -42.6] |
| (a) hotspot | 4x4 | THR | +18.9 [+15.4, +22.5] (p holm 1.8e-06) | **supported** | +24.4 [+21.1, +27.8] |
| (a) hotspot | 4x4 | LAT | -30.1 [-40.2, -18.2] (p holm 0.00058) | **supported** | -52.5 [-61.5, -41.4] |
| (b) six scenarios | 2x2 | THR | +4.9 [+4.7, +5.1] (p holm 3.1e-11) | **supported** | +7.3 [+7.0, +7.7] |
| (b) six scenarios | 2x2 | LAT | -22.7 [-25.7, -19.6] (p holm 8.3e-07) | **supported** | -33.0 [-37.4, -28.4] |
| (b) six scenarios | 3x3 | THR | +12.6 [+12.1, +13.1] (p holm 9.7e-12) | **supported** | +14.1 [+13.5, +14.7] |
| (b) six scenarios | 3x3 | LAT | -28.0 [-29.7, -26.3] (p holm 1.7e-09) | **supported** | -34.3 [-37.0, -31.6] |
| (b) six scenarios | 4x4 | THR | +11.2 [+10.7, +11.7] (p holm 1.2e-11) | **supported** | +12.0 [+11.6, +12.4] |
| (b) six scenarios | 4x4 | LAT | -29.5 [-32.4, -26.4] (p holm 1.1e-07) | **supported** | -33.9 [-37.1, -30.4] |

* **(a) Under hotspot against DeFT with the table for hotspot traffic** the main row keeps a lead on every size: THR +5.8 / +12.3 /
  +18.9 % and LAT -5.4 / -21.4 / -30.1 %. Against `DeFT_P` with the table for uniform traffic, which is what the paper reports, it is
  +21.3 / +21.5 / +24.4 % and -60.0 / -54.7 / -52.5 %.
* **(b) Over the six scenarios against DeFT with its own tables:** THR +4.9 / +12.6 / +11.2 % and LAT -22.7 / -28.0 / -29.5 %; the paper
  has +7.3 / +14.1 / +12.0 % and -33.0 / -34.3 / -33.9 %. The whole difference comes from hotspot, the one scenario of the six in which
  the table of `DeFT_P` changes.
* The weakest tests are the two on 2x2 under hotspot: THR +5.8 [+4.7, +6.9] and LAT -5.4 [-6.8, -4.1]. Both intervals are clear of
  zero (adjusted p 3.1e-06 and 2.5e-05). I had put the chance that THR on 2x2 is not supported at one in four; it is supported.
* A script that shares no code with the report computes the family again from the per-run files: 12 of 12 tests agree in effect,
  interval, adjusted p and verdict (`report/family_check.md`).

### 4. Hotspot: `DeFT_P_T` against `DeFT_P` and the main row against `DeFT_P_T`, THR, LAT and the 99th percentile per size, fault-free and with the north mask, next to the paper's values against `DeFT_P`

**The table for hotspot traffic gives DeFT 14.7 / 8.2 / 4.6 % more throughput without faults and 27.9 / 18.2 / 13.1 % with the north VL of
every chiplet faulty, and it lowers DeFT's latency at the Lsat load by 57.7 / 42.4 / 32.1 %. The main row stays ahead of `DeFT_P_T` on every size
and in every metric, by much less than the paper says against `DeFT_P`: THR +5.8 / +12.3 / +18.9 % (paper +21.3 / +21.5 / +24.4), LAT
-5.4 / -21.4 / -30.1 % (-60.0 / -54.7 / -52.5), P99 -14.6 / -57.2 / -72.8 % (-79.5 / -86.2 / -89.1). With the north mask the lead is THR
+2.1 / +9.6 / +11.5 % (+30.6 / +29.6 / +26.2), LAT -4.0 / -6.5 / -9.7 % (-25.6 / -57.4 / -64.2) and P99 -6.7 / -14.4 / -32.2 % (-56.0 /
-88.6 / -93.0).**

| mask | size | metric | `DeFT_P_T` against `DeFT_P` | the main row against `DeFT_P_T` | the main row against `DeFT_P` (paper) | the main row against `DeFT_B` |
|---|---|---|---|---|---|---|
| fault-free | 2x2 | THR | +14.7 [+13.1, +16.2] | +5.8 [+4.7, +6.9] | +21.3 [+20.3, +22.3] | +2.9 [+1.8, +4.0] |
| fault-free | 2x2 | LAT | -57.7 [-66.3, -46.8] | -5.4 [-6.8, -4.1] | -60.0 [-68.5, -49.2] | -13.9 [-15.5, -12.2] |
| fault-free | 2x2 | P99 | -76.0 [-80.8, -70.0] | -14.6 [-21.6, -7.0] | -79.5 [-84.2, -73.3] | -20.0 [-23.9, -16.0] |
| fault-free | 3x3 | THR | +8.2 [+7.2, +9.2] | +12.3 [+11.0, +13.7] | +21.5 [+19.7, +23.4] | +2.5 [+1.4, +3.6] |
| fault-free | 3x3 | LAT | -42.4 [-52.2, -30.4] | -21.4 [-28.2, -14.0] | -54.7 [-64.2, -42.6] | -5.2 [-5.6, -4.8] |
| fault-free | 3x3 | P99 | -67.8 [-77.0, -54.8] | -57.2 [-68.5, -41.9] | -86.2 [-91.2, -78.4] | -3.7 [-7.1, -0.3] |
| fault-free | 4x4 | THR | +4.6 [+3.9, +5.4] | +18.9 [+15.4, +22.5] | +24.4 [+21.1, +27.8] | +2.4 [+0.8, +4.1] |
| fault-free | 4x4 | LAT | -32.1 [-39.7, -23.4] | -30.1 [-40.2, -18.2] | -52.5 [-61.5, -41.4] | -4.8 [-5.0, -4.5] |
| fault-free | 4x4 | P99 | -59.8 [-68.7, -48.3] | -72.8 [-81.9, -59.2] | -89.1 [-92.5, -84.0] | -2.1 [-4.5, +0.4] |
| north VLs faulty | 2x2 | THR | +27.9 [+26.2, +29.6] | +2.1 [+1.4, +2.8] | +30.6 [+29.1, +32.2] | +3.3 [+2.7, +3.9] |
| north VLs faulty | 2x2 | LAT | -22.6 [-29.8, -14.5] | -4.0 [-4.9, -3.0] | -25.6 [-32.1, -18.5] | -8.0 [-8.9, -7.0] |
| north VLs faulty | 2x2 | P99 | -52.9 [-62.4, -40.9] | -6.7 [-10.1, -3.1] | -56.0 [-64.4, -45.7] | -18.3 [-22.4, -14.0] |
| north VLs faulty | 3x3 | THR | +18.2 [+15.3, +21.3] | +9.6 [+8.1, +11.2] | +29.6 [+26.7, +32.6] | +3.2 [+2.3, +4.2] |
| north VLs faulty | 3x3 | LAT | -54.4 [-64.1, -42.2] | -6.5 [-7.3, -5.6] | -57.4 [-66.5, -45.7] | -5.2 [-5.8, -4.5] |
| north VLs faulty | 3x3 | P99 | -86.7 [-91.2, -79.8] | -14.4 [-19.2, -9.4] | -88.6 [-92.5, -82.7] | -9.4 [-13.1, -5.5] |
| north VLs faulty | 4x4 | THR | +13.1 [+10.8, +15.5] | +11.5 [+9.5, +13.6] | +26.2 [+23.3, +29.1] | +1.9 [+0.4, +3.4] |
| north VLs faulty | 4x4 | LAT | -60.3 [-65.3, -54.6] | -9.7 [-12.4, -6.8] | -64.2 [-69.3, -58.1] | -4.1 [-4.6, -3.7] |
| north VLs faulty | 4x4 | P99 | -89.7 [-91.0, -88.1] | -32.2 [-41.9, -20.8] | -93.0 [-94.2, -91.5] | -7.6 [-10.8, -4.2] |

* **What is left of the lead under hotspot.** In THR the lead over DeFT shrinks by 15.5 / 9.2 / 5.5 points without faults: about a
  quarter of it is left on 2x2, more than half on 3x3 and three quarters on 4x4. With the north mask it shrinks by 28.5 / 20.0 / 14.7
  points. In LAT at the Lsat load a tenth is left on 2x2, two fifths on 3x3 and more than half on 4x4 without faults, and less than a fifth on every
  size with the north mask.
* **With the north mask the table for the traffic gives DeFT more**, because the table for uniform traffic is more uneven there: the VL
  of the hot router carries 57.5 / 71.4 / 80.4 % of the traffic into its chiplet with it and 37.5 / 57.1 / 70.6 % with the table for the
  traffic (`lut_diff.md`; without faults 49.0 / 65.7 / 76.5 and 36.2 / 57.1 / 70.6 %).
* **The two scenarios with the north mask together** (`report/extra.md`, X5; a table made after the results had been seen). Over
  uniform and hotspot traffic with the north VL of every chiplet faulty the main row has THR +7.0 / +14.2 / +16.2 % against `DeFT_P`
  with its own tables (against `DeFT_P`: +21.1 / +24.2 / +23.6 %), LAT -19.1 / -19.0 / -28.5 % (-28.8 / -45.3 / -55.0) and P99 -32.9 /
  -41.2 / -59.7 % (-53.9 / -78.6 / -87.0). Under hotspot with that mask `DeFT_P_T` is the better DeFT row on 2x2 (THR +1.1 [+0.3, +2.0] %
  against `DeFT_B`) and `DeFT_B` on 3x3 and 4x4; against the better of the two the main row has THR +2.1 / +3.2 / +1.9 % (+3.3 / +3.2 /
  +1.9 before) and LAT -4.0 / -5.2 / -4.1 % (-8.0 / -5.2 / -4.1). `DeFT_B_T` was not run with a fault mask.
* **`DeFT_P_T` stays below `DeFT_B` in throughput** under hotspot without faults: THR -2.7 [-3.9, -1.5] / -8.8 [-9.7, -7.8] / -13.8 [-15.3, -12.4] %
  (`report/more.md`, M3). `DeFT_B` was the best of the five references in THR under hotspot on every size. Of the seven it still is on
  2x2 and 4x4; on 3x3 it is `DeFT_B_T`, which is `DeFT_B` with a table that changes its throughput by +0.3 [-0.2, +0.8] % (question 6).
  So the THR of the main row against the best reference under hotspot barely moves: +2.9 / +2.2 / +2.4 % (with five: +2.9 / +2.5 /
  +2.4). On 2x2 `DeFT_P_T` has the lower latency of the two at the Lsat load (-8.9 [-10.9, -6.9] % against `DeFT_B`) and becomes the
  best reference in LAT and P99 there.
* **The latency lead depends on the load at which it is read** (`report/extra.md`, a table made after these results had been seen;
  descriptive). LAT and P99 are read at 1.0 x Lsat, and Lsat is the knee of `DeFT_P` with the table for uniform traffic. At that load
  `DeFT_P` is in its knee (a mean latency of 143.4 / 135.6 / 146.8 cycles, after 50.4 / 64.6 / 74.0 at 0.8 x Lsat) and `DeFT_P_T` is
  below its own or just entering it (57.0 / 75.0 / 98.1 cycles, after 46.1 / 59.3 / 71.2). One load further, at 1.2 x Lsat, `DeFT_P_T` is
  past its knee on every size (221.9 / 249.9 / 245.5 cycles) and the main row is not on 3x3 and 4x4 (121.3 / 73.3 / 72.0). So the LAT
  effect of the main row against `DeFT_P_T` is -2.6 / -8.4 / -9.3 % at 0.8 x Lsat, -5.4 / -21.4 / -30.1 % at 1.0 x Lsat, the load of the
  round, and -43.9 / -68.5 / -70.4 % at 1.2 x Lsat. The loads were not moved for the new row (the rule of the round), and the number of
  the round is the one at 1.0 x Lsat. The table shows what kind of number it is: a latency read at one load next to a knee measures
  where the two knees are, and it changes several-fold from one load of the ladder to the next. That holds for the paper's value
  against `DeFT_P` too: -10.8 / -15.8 / -12.6 % at 0.8 x Lsat, -60.0 / -54.7 / -52.5 % at 1.0 x Lsat, -80.8 / -77.5 / -73.0 % at 1.2 x Lsat.
  Below the knees, from 0.2 to 0.8 x Lsat, the main row has 3 to 9 % less latency than `DeFT_P_T` on every size; from 1.6 x Lsat on
  every row is saturated and the sign of the comparison is not stable.

| scenario | size | row | 0.2 | 0.5 | 0.8 | 1.0 | 1.2 | 1.4 | 1.6 | 2.0 | 2.4 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hotspot | 2x2 | DeFT_P | 37.7 | 41.6 | 50.4 | 143.4 | 621.5 | 1051.9 | 1457.7 | 2226.9 | 2761.6 |
| hotspot | 2x2 | DeFT_P_T | 38.1 | 41.3 | 46.1 | 57.0 | 221.9 | 615.6 | 1043.3 | 1829.9 | 2357.5 |
| hotspot | 2x2 | DeFT_B | 39.6 | 43.3 | 49.2 | 62.7 | 223.7 | 608.0 | 1032.2 | 1780.8 | 2323.3 |
| hotspot | 2x2 | main row | 36.7 | 40.1 | 44.9 | 53.9 | 121.3 | 502.2 | 998.5 | 1729.2 | 2373.4 |
| hotspot | 3x3 | DeFT_P | 50.8 | 53.6 | 64.6 | 135.6 | 329.8 | 413.4 | 473.7 | 849.6 | 1363.1 |
| hotspot | 3x3 | DeFT_P_T | 50.7 | 53.1 | 59.3 | 75.0 | 249.9 | 383.6 | 416.7 | 661.3 | 1229.3 |
| hotspot | 3x3 | DeFT_B | 51.2 | 53.2 | 57.5 | 61.7 | 85.0 | 290.0 | 496.9 | 952.4 | 1456.6 |
| hotspot | 3x3 | main row | 47.9 | 50.0 | 54.3 | 58.5 | 73.3 | 182.3 | 456.9 | 1018.4 | 1556.1 |
| hotspot | 4x4 | DeFT_P | 63.1 | 65.5 | 74.0 | 146.8 | 271.7 | 300.7 | 324.2 | 422.9 | 478.1 |
| hotspot | 4x4 | DeFT_P_T | 63.1 | 65.2 | 71.2 | 98.1 | 245.5 | 282.9 | 295.1 | 404.9 | 480.3 |
| hotspot | 4x4 | DeFT_B | 63.3 | 64.9 | 67.9 | 70.3 | 75.8 | 100.9 | 350.3 | 650.9 | 891.8 |
| hotspot | 4x4 | main row | 60.0 | 61.6 | 64.6 | 66.9 | 72.0 | 86.1 | 274.5 | 652.7 | 883.1 |

| scenario | size | comparison | 0.2 | 0.5 | 0.8 | 1.0 | 1.2 | 1.4 | 1.6 | 2.0 | 2.4 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hotspot | 2x2 | the main row against `DeFT_P_T` | -3.8 [-4.1, -3.5] | -3.0 [-3.3, -2.7] | -2.6 [-3.1, -2.2] | -5.4 [-6.8, -4.1] | -43.9 [-53.7, -32.0] | -18.0 [-22.9, -12.9] | -4.2 [-13.1, +5.7] | -5.6 [-10.2, -0.7] | +1.1 [-4.5, +7.0] |
| hotspot | 2x2 | the main row against `DeFT_P` | -2.8 [-3.0, -2.6] | -3.6 [-4.0, -3.1] | -10.8 [-13.5, -8.1] | -60.0 [-68.5, -49.2] | -80.8 [-84.2, -76.7] | -52.7 [-56.9, -48.0] | -31.8 [-36.2, -27.0] | -22.6 [-27.4, -17.4] | -14.1 [-16.6, -11.5] |
| hotspot | 3x3 | the main row against `DeFT_P_T` | -5.5 [-5.7, -5.3] | -5.8 [-6.2, -5.3] | -8.4 [-9.4, -7.3] | -21.4 [-28.2, -14.0] | -68.5 [-75.5, -59.5] | -53.7 [-62.6, -42.6] | +10.1 [-4.7, +27.2] | +57.8 [+34.8, +84.7] | +26.4 [+19.8, +33.4] |
| hotspot | 3x3 | the main row against `DeFT_P` | -5.6 [-5.8, -5.4] | -6.7 [-7.2, -6.1] | -15.8 [-18.8, -12.7] | -54.7 [-64.2, -42.6] | -77.5 [-79.6, -75.2] | -56.9 [-65.1, -46.8] | -3.6 [-14.4, +8.6] | +21.9 [+4.3, +42.5] | +14.2 [+3.3, +26.3] |
| hotspot | 4x4 | the main row against `DeFT_P_T` | -4.9 [-5.1, -4.7] | -5.5 [-5.7, -5.2] | -9.3 [-10.6, -8.0] | -30.1 [-40.2, -18.2] | -70.4 [-73.3, -67.2] | -69.1 [-73.0, -64.5] | -9.3 [-26.1, +11.3] | +61.5 [+46.4, +78.1] | +82.3 [+44.9, +129.3] |
| hotspot | 4x4 | the main row against `DeFT_P` | -5.0 [-5.2, -4.7] | -6.0 [-6.2, -5.7] | -12.6 [-14.4, -10.8] | -52.5 [-61.5, -41.4] | -73.0 [-76.9, -68.6] | -70.9 [-74.6, -66.6] | -17.6 [-31.9, -0.5] | +55.5 [+41.0, +71.6] | +82.7 [+46.9, +127.3] |

* **Where the rise ends** (`report/more.md`, M4). With the table for uniform traffic the busiest VL into a chiplet carries 0.407 /
  0.405 / 0.399 flits per cycle when `DeFT_P` is saturated. The table for the traffic takes the other routers off the VL of the hot
  router: at 0.2 x Lsat that VL carries 0.061 instead of 0.082 flits per cycle on 2x2, 0.067 instead of 0.076 on 3x3 and 0.063 instead
  of 0.067 on 4x4, which are the shares of `lut_diff.md` (49.0 -> 36.2, 65.7 -> 57.1, 76.5 -> 70.6 %), so the runs did read the new
  tables. But every packet for the hot router still enters by that one VL and crosses the one link behind it. `DeFT_P_T` saturates with
  the VL at 0.355 / 0.383 / 0.387 flits per cycle. With the loads per unit of rate of `PREREGISTRATION.md` (4.8 / 12.8 / 24.0 packets on
  the VL, 5.2 / 13.2 / 24.4 on the link from the boundary router to the hot router) this puts that link at about 0.38 / 0.39 / 0.39
  flits per cycle, close to the level at which the VL of `DeFT_P` stopped. That agrees with the reason `PROMPT.md` gives for expecting less than
  35 / 15 / 8 % ("the link from the boundary router to the hot router carries the same traffic with both tables"). It is an inference:
  the per-run files have no counter for that link. `DeFT_B` and the main row bring the traffic of a hot router in over several VLs;
  their busiest VL carries 0.345 / 0.276 / 0.251 and 0.331 / 0.262 / 0.228 flits per cycle at 2.4 x Lsat.
* **0.40 flits per cycle is not what a VL can carry.** Under chipperm on 2x2 the busiest VL of `DeFT_B` carries 0.471 flits per cycle
  and under tornado on 3x3 0.491 (M4; a link carries at most 0.5). So under hotspot the VL of the hot router does not stop `DeFT_P`
  at the capacity of a VL, and the 35 / 15 / 8 % of `PROMPT.md`, which assume that this VL alone is the limit, were an upper bound that
  the runs stay well below (14.7 / 8.2 / 4.6 %). What exactly holds that VL at 0.40 was not looked into.

| size | row | 0.2 | 0.5 | 0.8 | 1.0 | 1.2 | 1.4 | 1.6 | 2.0 | 2.4 |
|---|---|---|---|---|---|---|---|---|---|---|
| 2x2 | DeFT_P | 0.0115 | 0.0314 | 0.0475 | 0.0592 | 0.0605 | 0.0620 | 0.0615 | 0.0617 | 0.0620 |
| 2x2 | DeFT_P_T | 0.0115 | 0.0314 | 0.0475 | 0.0597 | 0.0689 | 0.0712 | 0.0713 | 0.0706 | 0.0712 |
| 2x2 | DeFT_B | 0.0115 | 0.0314 | 0.0475 | 0.0597 | 0.0693 | 0.0730 | 0.0723 | 0.0736 | 0.0734 |
| 2x2 | main row | 0.0115 | 0.0314 | 0.0475 | 0.0596 | 0.0712 | 0.0755 | 0.0750 | 0.0751 | 0.0756 |
| 3x3 | DeFT_P | 0.0048 | 0.0120 | 0.0201 | 0.0243 | 0.0251 | 0.0263 | 0.0278 | 0.0285 | 0.0286 |
| 3x3 | DeFT_P_T | 0.0048 | 0.0120 | 0.0201 | 0.0248 | 0.0272 | 0.0281 | 0.0298 | 0.0306 | 0.0311 |
| 3x3 | DeFT_B | 0.0048 | 0.0120 | 0.0201 | 0.0248 | 0.0296 | 0.0326 | 0.0336 | 0.0337 | 0.0335 |
| 3x3 | main row | 0.0048 | 0.0120 | 0.0201 | 0.0248 | 0.0296 | 0.0338 | 0.0347 | 0.0344 | 0.0343 |
| 4x4 | DeFT_P | 0.0024 | 0.0063 | 0.0104 | 0.0125 | 0.0132 | 0.0138 | 0.0145 | 0.0151 | 0.0159 |
| 4x4 | DeFT_P_T | 0.0024 | 0.0063 | 0.0104 | 0.0128 | 0.0139 | 0.0145 | 0.0152 | 0.0157 | 0.0166 |
| 4x4 | DeFT_B | 0.0024 | 0.0063 | 0.0104 | 0.0128 | 0.0152 | 0.0176 | 0.0188 | 0.0187 | 0.0192 |
| 4x4 | main row | 0.0024 | 0.0063 | 0.0104 | 0.0128 | 0.0152 | 0.0177 | 0.0195 | 0.0195 | 0.0195 |

### 5. The six scenarios with DeFT's own tables: the THR and LAT effect per size, next to +7.3 / +14.1 / +12.0 % and -33.0 / -34.3 / -33.9 %. The same for the five scenarios not used for tuning (paper: +4.9 / +9.0 / +9.6 % against `DeFT_P`), with `DeFT_P_T` under tornado on 2x2 and under randperm

**Over the six scenarios the main row has THR +4.9 / +12.6 / +11.2 % and LAT -22.7 / -28.0 / -29.5 % against DeFT with its own tables
(paper: +7.3 / +14.1 / +12.0 % and -33.0 / -34.3 / -33.9 %); all six tests are supported. Over the five scenarios not used for tuning the
THR gain is +0.1 / +8.9 / +9.5 % (paper: +4.9 / +9.0 / +9.6 %): on 2x2 it is gone, on 3x3 and 4x4 it stands.**

| scenarios | metric | against `DeFT_P` (2x2 / 3x3 / 4x4) | against `DeFT_P` with its own tables | difference in points |
|---|---|---|---|---|
| the six of round 25 | THR | +7.3 [+7.0, +7.7] / +14.1 [+13.5, +14.7] / +12.0 [+11.6, +12.4] | +4.9 [+4.7, +5.1] / +12.6 [+12.1, +13.1] / +11.2 [+10.7, +11.7] | -2.4 / -1.5 / -0.8 |
| the six of round 25 | LAT | -33.0 [-37.4, -28.4] / -34.3 [-37.0, -31.6] / -33.9 [-37.1, -30.4] | -22.7 [-25.7, -19.6] / -28.0 [-29.7, -26.3] / -29.5 [-32.4, -26.4] | +10.3 / +6.3 / +4.4 |
| the six of round 25 | P99 | -51.8 [-57.1, -45.8] / -61.8 [-65.8, -57.4] / -62.0 [-66.0, -57.5] | -38.9 [-44.0, -33.3] / -53.9 [-57.2, -50.4] / -55.7 [-60.4, -50.5] | +12.9 / +7.9 / +6.2 |
| the five not used for tuning (mean of the five per-scenario effects, no test) | THR | +4.9 / +9.0 / +9.6 | +0.1 / +8.9 / +9.5 | -4.8 / -0.1 / -0.0 |
| the five not used for tuning (mean of the five per-scenario effects, no test) | LAT | -29.0 / -33.6 / -26.3 | -15.7 / -32.4 / -26.3 | +13.3 / +1.2 / +0.0 |
| the five not used for tuning (mean of the five per-scenario effects, no test) | P99 | -46.6 / -60.8 / -48.7 | -30.7 / -59.9 / -49.2 | +15.9 / +0.9 / -0.5 |

* **The six scenarios.** THR falls by 2.4 / 1.5 / 0.8 points, the LAT gain by 10.3 / 6.3 / 4.4 points and the P99 gain by 12.9 / 7.9 / 6.2
  points (-51.8 / -61.8 / -62.0 % becomes -38.9 / -53.9 / -55.7 %). All of it is hotspot: under uniform, localized, chipperm, chiptrans and
  movinghot the table of `DeFT_P` for the traffic is its table for uniform traffic, so the other five scenarios enter with the runs of
  round 25. Even so the mean over six moves by a third of the paper's THR figure on 2x2.
* **The five scenarios not used for tuning** (the mean of the five per-scenario effects, each scenario on its own seeds, no test, as
  in round 29). `DeFT_P_T` stands in for `DeFT_P` in four of the fifteen (scenario, size): tornado on 2x2 and randperm on three sizes.
  THR +4.9 / +9.0 / +9.6 % becomes +0.1 / +8.9 / +9.5 %, LAT -29.0 / -33.6 / -26.3 % becomes -15.7 / -32.4 / -26.3 % and P99 -46.6 / -60.8 /
  -48.7 % becomes -30.7 / -59.9 / -49.2 %.
* **The loss on 2x2 is tornado.** There the main row goes from 13.8 % ahead of `DeFT_P` to 10.3 % behind `DeFT_P_T` in THR, and from
  32.5 % less latency to 33.3 % more (question 7). Randperm moves little: THR -4.3 / +17.6 / +15.0 % becomes -3.9 / +16.8 / +14.8 %.
* **On 3x3 and 4x4 nothing of substance changes outside hotspot**: `DeFT_P` has another table only under randperm there, and that
  table gives it +0.6 and +0.2 % in THR.

| scenario | metric | against `DeFT_P` | against `DeFT_P` with its own tables | `DeFT_P_T` run on |
|---|---|---|---|---|
| hotspot | THR | +21.3 [+20.3, +22.3] / +21.5 [+19.7, +23.4] / +24.4 [+21.1, +27.8] | +5.8 [+4.7, +6.9] / +12.3 [+11.0, +13.7] / +18.9 [+15.4, +22.5] | 2x2, 3x3, 4x4 |
| hotspot | LAT | -60.0 [-68.5, -49.2] / -54.7 [-64.2, -42.6] / -52.5 [-61.5, -41.4] | -5.4 [-6.8, -4.1] / -21.4 [-28.2, -14.0] / -30.1 [-40.2, -18.2] | 2x2, 3x3, 4x4 |
| hotspot | P99 | -79.5 [-84.2, -73.3] / -86.2 [-91.2, -78.4] / -89.1 [-92.5, -84.0] | -14.6 [-21.6, -7.0] / -57.2 [-68.5, -41.9] / -72.8 [-81.9, -59.2] | 2x2, 3x3, 4x4 |
| tornado | THR | +13.8 [+13.2, +14.5] / +9.9 [+9.6, +10.1] / +3.2 [+3.0, +3.4] | -10.3 [-10.6, -10.0] / +9.9 [+9.6, +10.1] / +3.2 [+3.0, +3.4] | 2x2 |
| tornado | LAT | -32.5 [-37.7, -26.9] / -43.5 [-47.5, -39.3] / -12.2 [-15.1, -9.1] | +33.3 [+27.0, +39.9] / -43.5 [-47.5, -39.3] / -12.2 [-15.1, -9.1] | 2x2 |
| tornado | P99 | -42.4 [-49.7, -34.0] / -75.3 [-79.9, -69.8] / -13.7 [-22.6, -3.7] | +74.6 [+46.9, +107.7] / -75.3 [-79.9, -69.8] / -13.7 [-22.6, -3.7] | 2x2 |
| randperm | THR | -4.3 [-5.1, -3.6] / +17.6 [+17.0, +18.1] / +15.0 [+14.4, +15.6] | -3.9 [-4.6, -3.0] / +16.8 [+16.3, +17.3] / +14.8 [+13.9, +15.7] | 2x2, 3x3, 4x4 |
| randperm | LAT | -40.6 [-45.4, -35.3] / -42.7 [-47.2, -37.8] / -44.2 [-48.9, -39.1] | -28.9 [-35.7, -21.4] / -37.5 [-42.0, -32.5] / -44.1 [-48.9, -38.7] | 2x2, 3x3, 4x4 |
| randperm | P99 | -70.4 [-78.2, -59.7] / -76.3 [-80.4, -71.3] / -78.5 [-83.1, -72.7] | -64.0 [-73.3, -51.5] / -73.4 [-78.6, -66.9] / -79.6 [-83.8, -74.4] | 2x2, 3x3, 4x4 |

### 6. `DeFT_B_T`: the rise over `DeFT_B` per scenario and size. Does a `_T` row become the best reference anywhere? The main row against the best of seven references, per scenario and over the six, next to the paper's values against the best of five (0.0 / +6.7 / +6.0 % in THR)

**The rise over `DeFT_B` in THR is +68.6 / +51.2 / +109.5 % under chipperm, +14.3 / +36.4 / +52.4 % under chiptrans, +88.9 / +47.9 / +15.7 %
under tornado, +26.9 / +11.9 / +30.0 % under neighbour and +4.3 / +6.9 / +16.2 % under randperm; under hotspot, where the two tables are
equally even, it is +0.3 % on 3x3 and -0.1 % on 4x4. A `_T` row becomes the best of the references in THR in 13 of the 27 (scenario,
size) without faults, and it is always `DeFT_B_T`: under chipperm, chiptrans and tornado on every size, under neighbour on 3x3 and 4x4,
under randperm on 4x4 and under hotspot on 3x3. `DeFT_B_T` is ahead of the main row under tornado on every size (the main row has THR
-16.7 / -11.6 / -5.7 % and LAT +60.7 / +14.4 / +12.5 % against it) and under chipperm on 3x3 (THR -17.1 %). Over the six scenarios the
main row against the best of seven has THR -0.7 / -1.1 / +3.9 % (paper, against the best of five: 0.0 / +6.7 / +6.0 %); over tornado,
neighbour and randperm it has -7.9 / +0.1 / +3.6 % (against the best of five: -1.7 / +6.8 / +7.5 %).**

| scenario | size | metric | `DeFT_B_T` against `DeFT_B` | against `DeFT_P` (own tables) | against the best of `MTR`, `RC` | the main row against `DeFT_B_T` | the main row against `DeFT_B` |
|---|---|---|---|---|---|---|---|
| hotspot | 3x3 | THR | +0.3 [-0.2, +0.8] | +9.9 [+8.6, +11.2] | +9.4 [+7.7, +11.2] | +2.2 [+1.0, +3.4] | +2.5 [+1.4, +3.6] |
| hotspot | 4x4 | THR | -0.1 [-1.5, +1.2] | +15.9 [+13.6, +18.2] | +14.7 [+12.3, +17.2] | +2.6 [+0.9, +4.3] | +2.4 [+0.8, +4.1] |
| chipperm | 2x2 | THR | +68.6 [+67.8, +69.3] | +5.5 [+5.0, +5.9] | +3.4 [+2.8, +4.0] | +4.2 [+4.0, +4.5] | +75.7 [+75.1, +76.3] |
| chipperm | 3x3 | THR | +51.2 [+50.7, +51.9] | +62.6 [+61.0, +64.2] | +59.4 [+58.5, +60.3] | -17.1 [-17.4, -16.9] | +25.4 [+24.6, +26.1] |
| chipperm | 4x4 | THR | +109.5 [+107.5, +111.5] | +8.0 [+7.5, +8.4] | +9.6 [+9.0, +10.2] | +0.6 [+0.5, +0.8] | +110.8 [+109.0, +112.7] |
| chiptrans | 2x2 | THR | +14.3 [+14.1, +14.5] | +1.8 [+1.3, +2.3] | +1.2 [+0.9, +1.4] | +1.5 [+1.3, +1.6] | +16.0 [+15.8, +16.2] |
| chiptrans | 3x3 | THR | +36.4 [+36.0, +36.8] | +4.3 [+3.9, +4.7] | +3.7 [+3.4, +4.1] | +1.6 [+1.3, +1.9] | +38.5 [+38.2, +38.9] |
| chiptrans | 4x4 | THR | +52.4 [+51.6, +53.2] | +5.0 [+4.6, +5.3] | +4.2 [+4.0, +4.4] | +2.1 [+1.9, +2.2] | +55.5 [+54.8, +56.3] |
| tornado | 2x2 | THR | +88.9 [+87.9, +89.9] | +7.7 [+7.4, +8.0] | +21.6 [+21.2, +22.1] | -16.7 [-16.9, -16.5] | +57.3 [+56.4, +58.2] |
| tornado | 3x3 | THR | +47.9 [+47.5, +48.3] | +24.2 [+23.8, +24.6] | +20.0 [+19.7, +20.3] | -11.6 [-11.8, -11.3] | +30.8 [+30.5, +31.1] |
| tornado | 4x4 | THR | +15.7 [+15.3, +16.0] | +9.5 [+9.3, +9.6] | +8.1 [+8.0, +8.2] | -5.7 [-5.8, -5.6] | +9.0 [+8.6, +9.4] |
| neighbour | 2x2 | THR | +26.9 [+26.2, +27.5] | +4.5 [+4.2, +4.8] | -1.3 [-2.1, -0.6] | +6.5 [+6.0, +7.0] | +35.1 [+34.5, +35.7] |
| neighbour | 3x3 | THR | +11.9 [+11.3, +12.5] | +6.6 [+5.5, +7.6] | +1.2 [+0.1, +2.3] | +1.7 [+1.2, +2.2] | +13.8 [+13.0, +14.6] |
| neighbour | 4x4 | THR | +30.0 [+29.5, +30.6] | +9.7 [+8.6, +10.8] | +3.1 [+2.3, +4.0] | +5.3 [+5.0, +5.7] | +37.0 [+36.2, +37.8] |
| randperm | 2x2 | THR | +4.3 [+3.9, +4.8] | -7.9 [-8.2, -7.5] | -14.5 [-14.9, -14.1] | +4.4 [+3.6, +5.1] | +8.9 [+8.4, +9.4] |
| randperm | 3x3 | THR | +6.9 [+6.6, +7.3] | -1.4 [-1.9, -0.9] | -6.0 [-6.2, -5.7] | +18.5 [+18.1, +18.9] | +26.7 [+26.2, +27.2] |
| randperm | 4x4 | THR | +16.2 [+15.1, +17.2] | +2.5 [+2.0, +3.1] | +0.3 [-0.1, +0.6] | +11.9 [+11.4, +12.5] | +30.1 [+28.9, +31.3] |

* **Why the rise is so large.** With the table for uniform traffic `DeFT_B` sends 75.0 / 43.8 / 81.2 % of the traffic into a chiplet
  over one VL under chipperm, 75.0 / 62.5 / 93.8 % under chiptrans and 75.0 / 68.8 / 62.5 % under tornado (`lut_diff.md`). On 2x2 under
  chipperm its busiest VL into a chiplet is at 0.478 flits per cycle, which is what a VL can carry, at half the Lsat load
  (`report/more.md`, M4), and its accepted throughput stops at 0.0620 flits per node and cycle where `DeFT_P` reaches 0.0993. With the
  table for the traffic every VL carries 25.0 %.
* **Against rounds 2, 6 and 8.** They found +16.9 / +19.5 / +32.4 % for the matched table under chipperm and at most 1 % elsewhere, with
  the tables, the seven loads and the seeds of that time. With the tables of round 23 as the starting point and nine loads the rise is
  two and a half to four times that, and under chiptrans it is not within 1 %.
* **Tornado: `DeFT_B_T` is the best of all rows on every size.** It has THR +21.6 / +20.0 / +8.1 % against the best of `MTR` and `RC` and
  +7.7 / +24.2 / +9.5 % against `DeFT_P` with its own tables (on 2x2 that is `DeFT_P_T`, question 7). The main row against it: THR -16.7
  [-16.9, -16.5] / -11.6 [-11.8, -11.3] / -5.7 [-5.8, -5.6] %, LAT +60.7 / +14.4 / +12.5 %, P99 +135.6 / +15.0 / +13.0 %; against the best of
  five, `RC`, it had THR +1.3 / +6.1 / +1.9 % and LAT -17.9 / -40.9 / -8.6 %. At 2.4 x Lsat `DeFT_B_T` accepts 0.1801 / 0.1092 / 0.0726 flits
  per node and cycle and the main row 0.1499 / 0.0963 / 0.0685. At 0.2 x Lsat the busiest VL into a chiplet carries 0.072 / 0.062 / 0.064
  flits per cycle with `DeFT_B_T` and 0.098 / 0.099 / 0.104 with the main row: the main row does not split the traffic into a chiplet
  as evenly as the matched table. On 2x2 and 3x3 `DeFT_B_T` then takes its busiest VL to 0.499 and 0.498 flits per cycle (a link
  carries at most 0.5), and the busiest VL of the main row stops at 0.425 and 0.440 (M4). At 0.2 x Lsat the main row has the lower
  latency on 3x3 and 4x4 (-3.0 and -2.4 %); from 0.5 x Lsat on `DeFT_B_T` has it on every size (`report/extra.md`, X4). Why the main
  row is behind there was not examined.

| size | row | 0.2 | 0.5 | 0.8 | 1.0 | 1.2 | 1.4 | 1.6 | 2.0 | 2.4 |
|---|---|---|---|---|---|---|---|---|---|---|
| 2x2 | DeFT_P | 0.0202 | 0.0523 | 0.0842 | 0.1043 | 0.1157 | 0.1200 | 0.1235 | 0.1282 | 0.1317 |
| 2x2 | DeFT_P_T | 0.0203 | 0.0523 | 0.0842 | 0.1044 | 0.1245 | 0.1401 | 0.1502 | 0.1598 | 0.1672 |
| 2x2 | DeFT_B | 0.0203 | 0.0522 | 0.0674 | 0.0729 | 0.0778 | 0.0817 | 0.0856 | 0.0907 | 0.0953 |
| 2x2 | DeFT_B_T | 0.0203 | 0.0523 | 0.0842 | 0.1044 | 0.1246 | 0.1443 | 0.1599 | 0.1710 | 0.1801 |
| 2x2 | RC | 0.0203 | 0.0523 | 0.0842 | 0.1045 | 0.1190 | 0.1253 | 0.1310 | 0.1393 | 0.1480 |
| 2x2 | main row | 0.0203 | 0.0523 | 0.0842 | 0.1045 | 0.1219 | 0.1312 | 0.1390 | 0.1459 | 0.1499 |
| 3x3 | DeFT_P | 0.0121 | 0.0323 | 0.0563 | 0.0681 | 0.0767 | 0.0835 | 0.0860 | 0.0877 | 0.0877 |
| 3x3 | DeFT_B | 0.0121 | 0.0323 | 0.0542 | 0.0622 | 0.0680 | 0.0714 | 0.0722 | 0.0738 | 0.0737 |
| 3x3 | DeFT_B_T | 0.0121 | 0.0323 | 0.0563 | 0.0683 | 0.0804 | 0.0960 | 0.1043 | 0.1087 | 0.1092 |
| 3x3 | RC | 0.0121 | 0.0323 | 0.0563 | 0.0681 | 0.0770 | 0.0845 | 0.0877 | 0.0908 | 0.0910 |
| 3x3 | main row | 0.0121 | 0.0323 | 0.0563 | 0.0683 | 0.0803 | 0.0917 | 0.0951 | 0.0965 | 0.0963 |
| 4x4 | DeFT_P | 0.0120 | 0.0281 | 0.0441 | 0.0561 | 0.0632 | 0.0650 | 0.0655 | 0.0663 | 0.0662 |
| 4x4 | DeFT_B | 0.0120 | 0.0281 | 0.0441 | 0.0547 | 0.0595 | 0.0615 | 0.0623 | 0.0627 | 0.0628 |
| 4x4 | DeFT_B_T | 0.0120 | 0.0281 | 0.0441 | 0.0561 | 0.0652 | 0.0691 | 0.0710 | 0.0727 | 0.0726 |
| 4x4 | RC | 0.0120 | 0.0281 | 0.0441 | 0.0561 | 0.0632 | 0.0652 | 0.0662 | 0.0672 | 0.0672 |
| 4x4 | main row | 0.0120 | 0.0281 | 0.0441 | 0.0561 | 0.0644 | 0.0669 | 0.0677 | 0.0685 | 0.0685 |

* **With matched tables `DeFT_B` is the better DeFT row in most of these cells.** `DeFT_B_T` against `DeFT_P` with its own tables: THR
  +5.5 / +62.6 / +8.0 % under chipperm, +1.8 / +4.3 / +5.0 % under chiptrans, +7.7 / +24.2 / +9.5 % under tornado, +4.5 / +6.6 / +9.7 % under
  neighbour and -7.9 / -1.4 / +2.5 % under randperm: ahead in 13 of the 15 cells. I expected the two to be level under the chiplet
  patterns, because both tables put 25.0 % on every VL. A reading of M4: under chipperm on 3x3 the busiest VL of `DeFT_P` stops at
  0.334 flits per cycle, far below what a VL can carry, so what stops `DeFT_P` there is not a VL; `DeFT_B_T` takes its busiest VL to
  0.466. `DeFT_B` chooses the entry VL per source router, so its table can pair the exit VL and the entry VL of a packet, and `DeFT_P`,
  which chooses the entry VL per destination router, cannot. The per-run files have no counter for the interposer links, so this is
  not shown.
* **The chiplet patterns: the main row against `DeFT_B_T`** has THR +4.2 / -17.1 / +0.6 % under chipperm and +1.5 / +1.6 / +2.1 % under
  chiptrans; against the best of five it had +7.8 / +25.4 / +8.7 % and +2.7 / +5.4 / +6.4 %. LAT at the Lsat load: -25.9 / +4.1 / -18.8 % under
  chipperm and -22.1 / -11.2 / -36.7 % under chiptrans. One cell of the six goes against the main row and five keep a lead of 0.6 to
  4.2 % in THR. `DeFT_B_T` passes `MTR` and `RC` in all six (by 3.4 / 59.4 / 9.6 % and 1.2 / 3.7 / 4.2 %).
* **Chipperm on 3x3.** `DeFT_B_T` accepts what is offered up to 1.6 x Lsat (0.0962 flits per node and cycle; the main row 0.0853) and
  reaches 0.1114 at 2.4 x Lsat (the main row 0.0924). Its mean latency is 130.8 cycles at 1.6 x Lsat, where the main row has 551.2
  (`report/extra.md`, X3). Below the Lsat load the main row has the lower latency of the two (-6.8 % at 0.2 x Lsat, -3.2 % at 0.5 x
  Lsat), at the Lsat load it has +4.1 %, and above it the main row is in its knee and `DeFT_B_T` is not (X4).

| size | row | 0.2 | 0.5 | 0.8 | 1.0 | 1.2 | 1.4 | 1.6 | 2.0 | 2.4 |
|---|---|---|---|---|---|---|---|---|---|---|
| 3x3 | DeFT_P | 0.0119 | 0.0320 | 0.0482 | 0.0602 | 0.0650 | 0.0625 | 0.0632 | 0.0658 | 0.0685 |
| 3x3 | DeFT_B | 0.0119 | 0.0321 | 0.0482 | 0.0576 | 0.0612 | 0.0648 | 0.0677 | 0.0707 | 0.0737 |
| 3x3 | DeFT_B_T | 0.0120 | 0.0321 | 0.0482 | 0.0602 | 0.0723 | 0.0843 | 0.0962 | 0.1088 | 0.1114 |
| 3x3 | MTR | 0.0119 | 0.0320 | 0.0482 | 0.0601 | 0.0662 | 0.0642 | 0.0645 | 0.0666 | 0.0699 |
| 3x3 | RC | 0.0119 | 0.0320 | 0.0482 | 0.0601 | 0.0664 | 0.0638 | 0.0646 | 0.0668 | 0.0694 |
| 3x3 | main row | 0.0119 | 0.0320 | 0.0482 | 0.0602 | 0.0723 | 0.0833 | 0.0853 | 0.0898 | 0.0924 |

* **Neighbour.** `DeFT_B_T` has THR -1.3 [-2.1, -0.6] / +1.2 [+0.1, +2.3] / +3.1 [+2.3, +4.0] % against the best of `MTR` and `RC`, so it
  becomes the best reference on 3x3 and 4x4. The main row stays ahead of it: THR +6.5 / +1.7 / +5.3 % and LAT -22.2 / -14.5 / -17.1 %.
  Against the best reference the main row goes from THR +5.1 / +2.9 / +8.6 % (five) to +5.1 / +1.7 / +5.3 % (seven); in LAT the best
  reference stays `RC` (-8.2 / -10.3 / -13.4 %).
* **Randperm.** The rise is small on 2x2 and 3x3, and `DeFT_B_T` stays below `RC` there (THR -14.5 and -6.0 % against the best of `MTR`
  and `RC`); on 4x4 it is level with `RC` (+0.3 [-0.1, +0.6] %) and best by the mean. The main row against `DeFT_B_T`: THR +4.4 / +18.5 /
  +11.9 %, LAT -25.6 / -46.3 / -43.5 %. Against the best reference the main row has THR -10.8 / +11.4 / +11.9 % (five: -10.8 / +11.4 / +12.2).
* **Hotspot on 3x3 and 4x4: the table changes nothing.** `DeFT_B_T` against `DeFT_B`: THR +0.3 [-0.2, +0.8] and -0.1 [-1.5, +1.2] %, LAT
  +0.5 and -0.0 %. The two tables differ in about a third of the keys with demand and are equally even (25.2 and 25.1 % on the busiest
  VL with both, `lut_diff.md`). So another table of the same balance does not move the result; what moves it elsewhere is the balance.
  The main row against `DeFT_B_T`: THR +2.2 [+1.0, +3.4] and +2.6 [+0.9, +4.3] % (against `DeFT_B`: +2.5 and +2.4).
* **Does a `_T` row become the best reference? Yes, in 34 of the 81 (scenario, size, metric) without faults.** In THR in 13:
  `DeFT_B_T` under chipperm, chiptrans and tornado on every size, under neighbour on 3x3 and 4x4, under randperm on 4x4 and under
  hotspot on 3x3. In LAT in 10 and in P99 in 11, among them `DeFT_P_T` under hotspot on 2x2. `DeFT_P_T` is the best reference in THR
  nowhere: under tornado on 2x2, where it passes the five references and the main row, `DeFT_B_T` is 7.7 % above it. `summary.md`,
  section 5, has the list.

| scenario | metric | against the best of five | against the best of seven | the best of five (2x2, 3x3, 4x4) | the best of seven |
|---|---|---|---|---|---|
| uniform | THR | -1.4 [-2.1, -0.7] / +10.0 [+9.4, +10.7] / +13.2 [+12.3, +14.2] | -1.4 [-2.1, -0.7] / +10.0 [+9.4, +10.7] / +13.2 [+12.3, +14.2] | RC, RC, MTR | RC, RC, MTR |
| localized | THR | -7.6 [-8.3, -7.0] / +0.7 [-0.1, +1.5] / +5.5 [+4.7, +6.4] | -7.6 [-8.3, -7.0] / +0.7 [-0.1, +1.5] / +5.5 [+4.7, +6.4] | RC, RC, RC | RC, RC, RC |
| hotspot | THR | +2.9 [+1.8, +4.0] / +2.5 [+1.4, +3.6] / +2.4 [+0.8, +4.1] | +2.9 [+1.8, +4.0] / +2.2 [+1.0, +3.4] / +2.4 [+0.8, +4.1] | DeFT_B, DeFT_B, DeFT_B | DeFT_B, DeFT_B_T, DeFT_B |
| chipperm | THR | +7.8 [+7.2, +8.3] / +25.4 [+24.6, +26.1] / +8.7 [+8.2, +9.1] | +4.2 [+4.0, +4.5] / -17.1 [-17.4, -16.9] / +0.6 [+0.5, +0.8] | MTR, DeFT_B, DeFT_P | DeFT_B_T, DeFT_B_T, DeFT_B_T |
| chiptrans | THR | +2.7 [+2.4, +2.9] / +5.4 [+5.0, +5.8] / +6.4 [+6.2, +6.6] | +1.5 [+1.3, +1.6] / +1.6 [+1.3, +1.9] / +2.1 [+1.9, +2.2] | MTR, MTR, RC | DeFT_B_T, DeFT_B_T, DeFT_B_T |
| movinghot | THR | -3.5 [-4.6, -2.4] / -1.8 [-2.8, -0.7] / +0.2 [-1.2, +1.7] | -3.5 [-4.6, -2.4] / -1.8 [-2.8, -0.7] / +0.2 [-1.2, +1.7] | MTR, MTR, MTR | MTR, MTR, MTR |
| tornado | THR | +1.3 [+0.9, +1.7] / +6.1 [+6.0, +6.3] / +1.9 [+1.8, +2.1] | -16.7 [-16.9, -16.5] / -11.6 [-11.8, -11.3] / -5.7 [-5.8, -5.6] | RC, RC, RC | DeFT_B_T, DeFT_B_T, DeFT_B_T |
| neighbour | THR | +5.1 [+4.3, +5.8] / +2.9 [+2.1, +3.8] / +8.6 [+7.7, +9.6] | +5.1 [+4.3, +5.8] / +1.7 [+1.2, +2.2] / +5.3 [+5.0, +5.7] | RC, MTR, RC | RC, DeFT_B_T, DeFT_B_T |
| randperm | THR | -10.8 [-11.4, -10.1] / +11.4 [+11.1, +11.8] / +12.2 [+11.7, +12.8] | -10.8 [-11.4, -10.1] / +11.4 [+11.1, +11.8] / +11.9 [+11.4, +12.5] | RC, RC, RC | RC, RC, DeFT_B_T |
| **the six of round 25** | THR | +0.0 [-0.3, +0.3] / +6.7 [+6.3, +7.0] / +6.0 [+5.7, +6.3] | -0.7 [-1.0, -0.5] / -1.1 [-1.3, -0.8] / +3.9 [+3.6, +4.2] | | |
| **tornado, neighbour, randperm** | THR | -1.7 [-2.0, -1.4] / +6.8 [+6.5, +7.0] / +7.5 [+7.1, +7.9] | -7.9 [-8.2, -7.6] / +0.1 [-0.1, +0.3] / +3.6 [+3.3, +3.9] | | |

* **Over the six scenarios** the main row against the best reference goes from THR 0.0 / +6.7 / +6.0 % (five references) to -0.7 [-1.0,
  -0.5] / -1.1 [-1.3, -0.8] / +3.9 [+3.6, +4.2] % (seven), from LAT -11.1 / -9.7 / -13.2 % to -8.2 / -4.2 / -11.0 % and from P99 -24.4 / -27.3 /
  -29.6 % to -15.9 / -12.0 / -24.3 %. In THR the intervals on 2x2 and 3x3 lie below zero: against the best reference, counted over the six
  scenarios, the main row is behind on two of the three sizes, by about 1 %, and its lead on 4x4 is about two thirds of what the
  paper states. It still has the lower latency at the Lsat load on every size.
* **Where the change comes from.** On 3x3 the 7.8 points are chipperm (+25.4 to -17.1 %), chiptrans (+5.4 to +1.6 %) and, for very
  little, hotspot (+2.5 to +2.2 %). On 2x2 the 0.7 points are chipperm (+7.8 to +4.2 %) and chiptrans (+2.7 to +1.5 %). On 4x4 the 2.1
  points are chipperm (+8.7 to +0.6 %) and chiptrans (+6.4 to +2.1 %). Under uniform, localized and movinghot no `_T` row exists.
* **The three further scenarios together** (tornado, neighbour, randperm): against the best reference the main row goes from THR -1.7 /
  +6.8 / +7.5 % (five) to -7.9 [-8.2, -7.6] / +0.1 [-0.1, +0.3] / +3.6 [+3.3, +3.9] % (seven), from LAT -11.7 / -29.9 / -20.0 % to +10.4 / -12.6 /
  -14.3 % and from P99 -21.3 / -63.1 / -45.8 % to +13.2 / -39.4 / -40.8 %. Most of it is tornado. Over the five scenarios not used for
  tuning (the mean of the five per-scenario effects) THR against the best reference goes from -3.3 / +3.8 / +5.6 % to -7.0 / -0.2 / +3.3 %
  and LAT from -5.7 / -18.2 / -11.1 % to +7.9 / -6.6 / -7.3 %.
* **Against the better of the two DeFT rows, each with its own table** (`report/extra.md`, X6; a table made after results had been
  seen). Over the six scenarios the main row has THR +3.2 [+3.0, +3.3] / +1.1 [+0.7, +1.5] / +6.2 [+6.0, +6.5] % and LAT -19.2 / -18.6 /
  -21.8 %; against the better of `DeFT_P` and `DeFT_B` with the tables for uniform traffic it has +4.4 / +9.2 / +8.4 % and -23.9 / -25.1 /
  -25.7 %. Over tornado, neighbour and randperm: THR -5.2 [-5.4, -5.0] / +1.7 [+1.5, +1.8] / +3.6 [+3.3, +3.9] % and LAT -2.4 / -15.1 / -19.2 %
  (with the tables for uniform traffic: +6.6 / +11.9 / +11.1 % and -33.8 / -37.6 / -31.6 %). Family 31 is against `DeFT_P` alone; with
  `DeFT_B` on DeFT's side the lead over the six scenarios stays above zero on every size and is small on 3x3.

### 7. Tornado on 2x2 and randperm: the same two comparisons

**Under tornado on 2x2 the table for the traffic gives `DeFT_P` 26.9 % more throughput, and `DeFT_P_T` is then ahead of the main row: the
main row has THR -10.3 [-10.6, -10.0] %, LAT +33.3 [+27.0, +39.9] % and P99 +74.6 [+46.9, +107.7] % against it (against `DeFT_P`: +13.8,
-32.5 and -42.4 %). Under randperm the table changes DeFT's throughput by less than 1 % on every size (-0.5 / +0.6 / +0.2 %); the main
row against `DeFT_P_T` has THR -3.9 / +16.8 / +14.8 % (against `DeFT_P`: -4.3 / +17.6 / +15.0) and LAT -28.9 / -37.5 / -44.1 % (-40.6 /
-42.7 / -44.2).**

| scenario | size | metric | `DeFT_P_T` against `DeFT_P` | the main row against `DeFT_P_T` | the main row against `DeFT_P` (paper) |
|---|---|---|---|---|---|
| tornado | 2x2 | THR | +26.9 [+26.2, +27.6] | -10.3 [-10.6, -10.0] | +13.8 [+13.2, +14.5] |
| tornado | 2x2 | LAT | -49.4 [-54.6, -43.6] | +33.3 [+27.0, +39.9] | -32.5 [-37.7, -26.9] |
| tornado | 2x2 | P99 | -67.0 [-74.2, -57.9] | +74.6 [+46.9, +107.7] | -42.4 [-49.7, -34.0] |
| randperm | 2x2 | THR | -0.5 [-1.1, +0.0] | -3.9 [-4.6, -3.0] | -4.3 [-5.1, -3.6] |
| randperm | 2x2 | LAT | -16.4 [-20.1, -12.6] | -28.9 [-35.7, -21.4] | -40.6 [-45.4, -35.3] |
| randperm | 2x2 | P99 | -17.7 [-26.0, -8.4] | -64.0 [-73.3, -51.5] | -70.4 [-78.2, -59.7] |
| randperm | 3x3 | THR | +0.6 [+0.1, +1.2] | +16.8 [+16.3, +17.3] | +17.6 [+17.0, +18.1] |
| randperm | 3x3 | LAT | -8.4 [-15.9, -0.2] | -37.5 [-42.0, -32.5] | -42.7 [-47.2, -37.8] |
| randperm | 3x3 | P99 | -10.8 [-33.5, +19.6] | -73.4 [-78.6, -66.9] | -76.3 [-80.4, -71.3] |
| randperm | 4x4 | THR | +0.2 [-0.4, +0.7] | +14.8 [+13.9, +15.7] | +15.0 [+14.4, +15.6] |
| randperm | 4x4 | LAT | -0.3 [-3.3, +2.9] | -44.1 [-48.9, -38.7] | -44.2 [-48.9, -39.1] |
| randperm | 4x4 | P99 | +5.4 [-1.8, +13.2] | -79.6 [-83.8, -74.4] | -78.5 [-83.1, -72.7] |

* **Tornado on 2x2: here the VL is the limit, and the table lifts it.** With the table for uniform traffic one VL carries 33.3 % of a
  chiplet's inter-chiplet demand, in each direction; with the table for tornado traffic every VL carries 25.0 % (`lut_diff.md`). The
  busiest VL into a chiplet carries 0.091 flits per cycle at 0.2 x Lsat with `DeFT_P` and 0.071 with `DeFT_P_T`. With `DeFT_P` it is at
  0.471 flits per cycle at 1.2 x Lsat and stays between 0.475 and 0.479 from there, which is what a VL can carry; with `DeFT_P_T` it
  reaches 0.471 two loads later, at 1.6 x Lsat (`report/more.md`, M4). At 2.4 x Lsat `DeFT_P_T` accepts 0.1672 flits per node and
  cycle, the main row 0.1499, `RC` 0.1480, `DeFT_P` 0.1317 and `DeFT_B` 0.0953 (M5).
* **`DeFT_P_T` is ahead of the main row at every load from 0.5 x Lsat on.** Mean latency at 1.0 x Lsat: `DeFT_P_T` 52.9 cycles, the
  main row 70.6, `DeFT_P` 105.7; the main row has +1.6 % at 0.5 x Lsat, +12.6 % at 0.8 x Lsat and +33.3 % at 1.0 x Lsat against `DeFT_P_T`
  (`report/extra.md`, X1 and X2).
* **`DeFT_P_T` passes the five references of the paper under tornado on 2x2** (the best of them was `RC`, against which the main row
  has THR +1.3 [+0.9, +1.7] %). It is not the best of the seven: `DeFT_B_T` has 7.7 % more throughput than `DeFT_P_T` there (0.1801
  flits per node and cycle at 2.4 x Lsat) and is ahead of the main row under tornado on every size (question 6).
* **THR is a lower bound for every row here.** Under tornado and randperm the accepted throughput of `DeFT_P_T`, of `DeFT_P` and of
  the main row is still rising at the last load in 20 of 20 (scenario, seed) cells on 2x2 (`summary.md`, section 6). The comparison is
  one at 2.4 x Lsat. Round 30 (Part D) found that under tornado on 2x2 the main row rises least beyond that load, so a longer ladder
  would not help it.
* **Randperm.** Few routers change their VL (4 exit and 3 entry routers of 49 on 2x2, 3 and 3 of 130 on 3x3, 1 and 2 of 241 on 4x4), and
  the largest share of a chiplet's demand on one VL goes from 40.0 to 30.8 % on 2x2 and from 36.4 to 30.8 % on 4x4 and stays at 30.8 %
  on 3x3. THR does not move (-0.5 [-1.1, +0.0] / +0.6 [+0.1, +1.2] / +0.2 [-0.4, +0.7] %). The latency of DeFT at the Lsat load falls by
  16.4 / 8.4 / 0.3 %, and with it the LAT lead of the main row on 2x2 and 3x3. On 2x2 the main row was behind `DeFT_P` in THR under
  randperm and stays behind.
* **What I expected** (`PREREGISTRATION.md`): under tornado on 2x2 a rise of 6 to 14 % and the main row 0 to 7.5 % ahead. Both are
  wrong, and the second in sign. Under randperm on 2x2 a rise of 3 to 9 %; there is none.

### 8. In one paragraph: which sentences of the paper's abstract and conclusion change after this round, and which hold with a new number

**The sentences on the gain over `DeFT_P` hold with smaller numbers; the sentences on the best reference and on the scenarios not
used for tuning change in substance; the sentences on random faults are not covered. (1) Every sentence that gives a gain over DeFT
without faults has to say which table DeFT has: DeFT's own generator makes another table for the traffic of the scenario in 10 of the
33 cells for `DeFT_P` and in 17 of the 27 cells without faults for `DeFT_B`, and the paper's values are against the tables for
uniform traffic. Against `DeFT_P` with its own tables the main row stays ahead on every size: under hotspot with THR +5.8 / +12.3 /
+18.9 % (it was +21.3 / +21.5 / +24.4) and LAT -5.4 / -21.4 / -30.1 % (-60.0 / -54.7 / -52.5), over the six scenarios with THR +4.9 / +12.6 /
+11.2 % (+7.3 / +14.1 / +12.0), LAT -22.7 / -28.0 / -29.5 % (-33.0 / -34.3 / -33.9) and P99 -38.9 / -53.9 / -55.7 % (-51.8 / -61.8 / -62.0); all 12
tests of Family 31 are supported. With the north VL of every chiplet faulty the gain over its two scenarios becomes THR +7.0 / +14.2 /
+16.2 % (+21.1 / +24.2 / +23.6). (2) The sentence on the best reference does not hold as it stands once DeFT-B has its own table.
`DeFT_B_T` is the best of the references in THR in 13 of the 27 (scenario, size); it is ahead of the main row under tornado on every
size (THR -16.7 / -11.6 / -5.7 % for the main row) and under chipperm on 3x3 (-17.1 %, where the paper has its largest lead, +25.4 %).
Over the six scenarios the main row against the best reference has THR -0.7 / -1.1 / +3.9 % instead of 0.0 / +6.7 / +6.0 %: behind by
about 1 % on 2x2 and 3x3, ahead on 4x4. Its latency at the Lsat load stays lower on every size (-8.2 / -4.2 / -11.0 %; it was -11.1 /
-9.7 / -13.2). (3) The sentences on scenarios outside the tuning set are cut back most. Over the five scenarios not used for tuning the
gain over `DeFT_P` is +0.1 / +8.9 / +9.5 % (+4.9 / +9.0 / +9.6) and stands on 3x3 and 4x4 only; over tornado, neighbour and randperm the
main row against the best reference has THR -7.9 / +0.1 / +3.6 % (-1.7 / +6.8 / +7.5) and on 2x2 the higher latency (+10.4 %). A sentence
that late binding is ahead of DeFT in every scenario does not hold: under tornado a DeFT row with a table for tornado traffic is
ahead on every size. (4) A latency gain over DeFT that is read at the Lsat load is read next to DeFT's knee and should be stated with
that load (under hotspot it is -2.6 / -8.4 / -9.3 % at 0.8 x Lsat and -43.9 / -68.5 / -70.4 % at 1.2 x Lsat). (5) Not covered: every
sentence on random VL faults (rounds 26 to 30) is still a comparison with DeFT variants that have the tables for uniform traffic. The
one mask of this round says that this matters under hotspot traffic (`DeFT_P` gains 27.9 / 18.2 / 13.1 % from the table for the traffic
there), so those sentences need the words "with DeFT's tables for uniform traffic" until the fault runs are made with matched
tables. What holds as it is: every comparison under uniform, localized and movinghot traffic, where both DeFT rows have the same
table either way, and the comparisons with `MTR`, `RC` and `XY_SP`, which have no table.**

What the paragraph is written against: draft v13 is not in this repository, so its sentences cannot be quoted. As in rounds 29 and 30,
the paragraph judges the claims that `PROMPT.md` attributes to the paper and the headline numbers of rounds 25 to 30. Whoever holds the
draft maps the claims to its sentences. The `_T` rows are given the traffic matrix of the scenario under test and the main row is not;
a sentence that reports them should say so, in whichever direction it is read.

| claim | number before this round | after this round | verdict |
|---|---|---|---|
| DeFT ran with its tables for uniform traffic in every scenario (the referee: the paper may show that late binding "beats the wrong table") | not examined | `DeFT_P`: the table for the traffic selects another VL in 10 of 33 cells (hotspot, hotspot with the north mask, tornado on 2x2, randperm) and the same VL in 23. `DeFT_B`: another VL in 17 of 27 cells without faults | **the paper has to state it**, with the numbers below where the tables differ |
| Hotspot, the main row against DeFT (`DeFT_P`), without faults | THR +21.3 / +21.5 / +24.4 %, LAT -60.0 / -54.7 / -52.5 %, P99 -79.5 / -86.2 / -89.1 % | against `DeFT_P_T`: THR +5.8 / +12.3 / +18.9 %, LAT -5.4 / -21.4 / -30.1 %, P99 -14.6 / -57.2 / -72.8 %; 6 of 6 tests supported | holds with a new number; on 2x2 about a quarter of the THR lead and a tenth of the LAT lead are left |
| Hotspot with the north VL of every chiplet faulty | THR +30.6 / +29.6 / +26.2 %, LAT -25.6 / -57.4 / -64.2 % | THR +2.1 / +9.6 / +11.5 %, LAT -4.0 / -6.5 / -9.7 % | holds with a new number |
| The two scenarios with the north mask together | THR +21.1 / +24.2 / +23.6 %, LAT -28.8 / -45.3 / -55.0 % | THR +7.0 / +14.2 / +16.2 %, LAT -19.1 / -19.0 / -28.5 % | holds with a new number |
| The six scenarios, the main row against DeFT | THR +7.3 / +14.1 / +12.0 %, LAT -33.0 / -34.3 / -33.9 %, P99 -51.8 / -61.8 / -62.0 % | against `DeFT_P` with its own tables: THR +4.9 / +12.6 / +11.2 %, LAT -22.7 / -28.0 / -29.5 %, P99 -38.9 / -53.9 / -55.7 %; 6 of 6 tests supported | holds with a new number |
| The six scenarios, the main row against the better of the two DeFT rows (`report/extra.md`, X6; not a number of the paper) | with the tables for uniform traffic: THR +4.4 / +9.2 / +8.4 %, LAT -23.9 / -25.1 / -25.7 % | each with its own table: THR +3.2 / +1.1 / +6.2 %, LAT -19.2 / -18.6 / -21.8 % | holds on every size (every interval above zero); on 3x3 little of the THR lead is left |
| The six scenarios, the main row against the best reference | best of five: THR 0.0 / +6.7 / +6.0 %, LAT -11.1 / -9.7 / -13.2 %, P99 -24.4 / -27.3 / -29.6 % | best of seven: THR -0.7 [-1.0, -0.5] / -1.1 [-1.3, -0.8] / +3.9 [+3.6, +4.2] %, LAT -8.2 / -4.2 / -11.0 %, P99 -15.9 / -12.0 / -24.3 % | **changes**: in THR behind on 2x2 and 3x3, ahead on 4x4 by two thirds of the paper's figure; LAT and P99 hold with new numbers |
| Chipperm on 3x3, the largest lead over the best reference | THR +25.4 % (against `DeFT_B`) | THR -17.1 [-17.4, -16.9] % against `DeFT_B_T`; LAT +4.1 % | **reversed** |
| The chiplet patterns, the other five cells | THR +7.8 / +8.7 % (chipperm on 2x2 and 4x4) and +2.7 / +5.4 / +6.4 % (chiptrans) | +4.2 / +0.6 % and +1.5 / +1.6 / +2.1 % against `DeFT_B_T` | holds with a new number |
| Tornado, the main row against the best reference | best of five (`RC`): THR +1.3 / +6.1 / +1.9 %, LAT -17.9 / -40.9 / -8.6 %; against `DeFT_P`: THR +13.8 / +9.9 / +3.2 % | against `DeFT_B_T`: THR -16.7 / -11.6 / -5.7 %, LAT +60.7 / +14.4 / +12.5 %; on 2x2 also behind `DeFT_P_T` (THR -10.3 %, LAT +33.3 %) | **reversed on every size; a new sentence** |
| The three further scenarios (tornado, neighbour, randperm), the main row against the best reference | best of five: THR -1.7 / +6.8 / +7.5 %, LAT -11.7 / -29.9 / -20.0 % | best of seven: THR -7.9 [-8.2, -7.6] / +0.1 [-0.1, +0.3] / +3.6 [+3.3, +3.9] %, LAT +10.4 / -12.6 / -14.3 % | **changes**: behind on 2x2 in THR and LAT, level on 3x3 in THR, ahead on 4x4 |
| The five scenarios not used for tuning, against DeFT | THR +4.9 / +9.0 / +9.6 %, LAT -29.0 / -33.6 / -26.3 % | against `DeFT_P` with its own tables: THR +0.1 / +8.9 / +9.5 %, LAT -15.7 / -32.4 / -26.3 % | **holds on 3x3 and 4x4; no gain on 2x2** |
| Neighbour and randperm | against the best of five: THR +5.1 / +2.9 / +8.6 % and -10.8 / +11.4 / +12.2 % | against the best of seven: +5.1 / +1.7 / +5.3 % and -10.8 / +11.4 / +11.9 % | holds with a new number |
| The latency gain over DeFT, read at the Lsat load | hotspot: -60.0 / -54.7 / -52.5 % | the same comparison at 0.8, 1.0 and 1.2 x Lsat: -10.8 / -15.8 / -12.6, -60.0 / -54.7 / -52.5 and -80.8 / -77.5 / -73.0 % against `DeFT_P`; -2.6 / -8.4 / -9.3, -5.4 / -21.4 / -30.1 and -43.9 / -68.5 / -70.4 % against `DeFT_P_T` | **needs a qualifier**: the figure is read at one load next to DeFT's knee |
| The comparisons under random VL faults (rounds 26 to 30) | against DeFT variants with tables for uniform traffic | not run in this round | **not covered; needs a qualifier**. With the one mask of this round the table for the traffic gives `DeFT_P` 27.9 / 18.2 / 13.1 % under hotspot |
| Uniform, localized and movinghot traffic; the comparisons with `MTR`, `RC`, `XY_SP` | as rounds 25 and 29 | unchanged: both DeFT rows have the same table either way | holds |

## Compared with what was stated in advance

`report/more.md` (M1, M2) sets every statement of `PROMPT.md` and every range of `PREREGISTRATION.md` next to the measured value; the
script was committed before any result of Part B was looked at. A measured value is compared with its range after rounding to one
decimal.

| part | stated in advance | result |
|---|---|---|
| B1, the author of the prompt | under hotspot the throughput of DeFT can rise by up to 35 / 15 / 8 % if the VL of the hot router alone limits it; a smaller rise is expected, because the link behind that VL carries the same traffic with both tables | **yes**: +14.7 / +8.2 / +4.6 % |
| | the lead of the main row over DeFT under hotspot shrinks on every size, most on 2x2 | **yes**: THR by 15.5 / 9.2 / 5.5 points |
| | the six-scenario gain over DeFT (+7.3 / +14.1 / +12.0 %) falls by one to three points | **yes on 2x2 and 3x3** (2.4 and 1.5 points); on 4x4 it falls by 0.8 |
| B2, the author of the prompt | a large rise of `DeFT_B_T` under the two chiplet patterns (rounds 2 to 8: +16.9 / +19.5 / +32.4 % under chipperm, within 1 % elsewhere) | **yes, and larger**: +68.6 / +51.2 / +109.5 % under chipperm, +14.3 / +36.4 / +52.4 % under chiptrans |
| | not known whether it then passes `MTR` and `RC` there | **it does in all six cells**: +3.4 / +59.4 / +9.6 % and +1.2 / +3.7 / +4.2 % against the best of the two |
| B1, mine | `DeFT_P_T` against `DeFT_P` under hotspot: THR +10 to +20 / +5 to +13 / +3 to +8 % | **yes** on every size |
| | the bound if the link behind the VL of the hot router is the next limit: about +25 / +11.5 / +6.6 % | **within** on every size |
| | the same with the north mask: +15 to +30 / +8 to +18 / +4 to +11 % | **2x2 yes** (+27.9 %); **3x3 and 4x4 above** (+18.2 and +13.1 %) |
| | tornado on 2x2: +6 to +14 % | **no, twice the upper end**: +26.9 % |
| | randperm: +3 to +9 / -1.5 to +1.5 / 0 to +3 % | **2x2 no** (-0.5 %); 3x3 and 4x4 **yes** |
| | the main row against `DeFT_P_T` under hotspot: THR +1 to +10 / +7.5 to +15.5 / +15 to +21 %, LAT -25 to -5 / -35 to -10 / -45 to -20 % | **yes**, all six |
| | the same with the north mask, THR: +0.5 to +13.5 / +10 to +20 / +14 to +21 % | **2x2 yes** (+2.1 %); **3x3 and 4x4 below** (+9.6 and +11.5 %) |
| | tornado on 2x2: the main row 0 to 7.5 % ahead of `DeFT_P_T` | **no, and wrong in sign**: -10.3 % |
| | randperm: -12 to -7 / +16 to +19.5 / +11.5 to +15 % | **2x2 no** (-3.9 %: the table does not help DeFT there); 3x3 and 4x4 **yes** |
| | `DeFT_P_T` below `DeFT_B` under hotspot on 3x3 and 4x4 and near it on 2x2 | **yes**: THR -2.7 / -8.8 / -13.8 % |
| | under hotspot the LAT lead of the main row shrinks more than the THR lead | **yes**: LAT -60.0 -> -5.4 / -54.7 -> -21.4 / -52.5 -> -30.1 %, THR +21.3 -> +5.8 / +21.5 -> +12.3 / +24.4 -> +18.9 % |
| Family 31, mine | 12 of 12 supported, or 11 with THR under hotspot on 2x2 not significant (a chance of one in four) | **12 of 12** |
| | (b), six scenarios: THR +4.1 to +5.6 / +11.8 to +13.1 / +10.5 to +11.5 %, LAT -25.5 to -22.5 / -30 to -26.5 / -32.5 to -28 % | **yes**, all six |
| | the five scenarios not used for tuning: THR +0.5 to +3.1 / +8.7 to +9.3 / +8.9 to +9.6 % | **2x2 no** (+0.1 %, because of tornado); 3x3 and 4x4 **yes** |
| B2, mine | `DeFT_B_T` against `DeFT_B`, chipperm: +50 to +65 / +3 to +20 / +80 to +100 % | **no on every size, above**: +68.6 / +51.2 / +109.5 % |
| | chiptrans: +9 to +16 / +25 to +36 / +38 to +52 % | **2x2 yes** (+14.3 %); 3x3 and 4x4 **just above** (+36.4 and +52.4 %) |
| | hotspot on 3x3 and 4x4: -2 to +2 % | **yes**: +0.3 and -0.1 % |
| | tornado: +32 to +58 / +14 to +23 / +3 to +9 % | **no on every size, above**: +88.9 / +47.9 / +15.7 % |
| | neighbour: +15 to +26 / +2 to +9 / +13 to +23 % | **no on every size, above**: +26.9 / +11.9 / +30.0 % |
| | randperm: +10 to +24 / +5 to +11 / +9 to +17 % | **2x2 no, below** (+4.3 %); 3x3 and 4x4 **yes** (+6.9 and +16.2 %) |
| | `DeFT_B_T` near `DeFT_P` under the chiplet patterns | **no**: +5.5 / +62.6 / +8.0 % under chipperm, +1.8 / +4.3 / +5.0 % under chiptrans |
| | against the best of `MTR` and `RC`: within 3 % under chipperm on 2x2 and 4x4 and under chiptrans, the side not known; above both under chipperm on 3x3, by 3 to 20 % | **one of six** (chiptrans on 2x2, +1.2 %); it is above both in all six, under chipperm on 3x3 by 59.4 % |
| | below `RC` under tornado, neighbour and randperm | **yes in 3 of 9** (neighbour on 2x2, randperm on 2x2 and 3x3). **No under tornado**, where it is 21.6 / 20.0 / 8.1 % above `RC`; above `RC` under neighbour on 3x3 and 4x4 (+2.1 and +3.1 %); level with it under randperm on 4x4 (+0.3 %) |
| The best of seven, mine | `DeFT_B_T` becomes the best reference in THR under chipperm on 3x3 | **yes**, and in twelve other (scenario, size) |
| | the lead of the main row there falls from +25.4 % to between +8 and +20 % | **no**: the main row is behind, -17.1 % |
| | under hotspot `DeFT_B` (or `DeFT_B_T` on 3x3 and 4x4) stays the best reference | **yes**: `DeFT_B`, `DeFT_B_T`, `DeFT_B` |
| | `DeFT_P_T` becomes the best reference in THR nowhere | **yes as written**: under tornado on 2x2 it passes the five references and the main row, and `DeFT_B_T` is above it |
| | the six scenarios against the best of seven: THR -0.7 to 0.0 / +4.0 to +6.2 / +5.2 to +6.0 % | **2x2 yes** (-0.7 %); **3x3 and 4x4 no** (-1.1 and +3.9 %) |

Of my 72 ranges and yes-or-no statements, 37 are met and 35 are not (`report/more.md` lists them). In sum: the author's three
statements on `DeFT_P_T` hold, and so do mine on hotspot without faults, on Family 31 and on the six scenarios against `DeFT_P`.
Where I was wrong about what a table for the traffic gives DeFT, I was wrong mostly in one direction: too low in 14 cells and too
high in 2 (randperm on 2x2, for both DeFT rows). `DeFT_P` under tornado on 2x2 gains twice what I expected and passes the main row;
`DeFT_B` gains more than I expected under chipperm, tornado and neighbour on every size and passes the main row under tornado on every
size and under chipperm on 3x3. I expected `DeFT_B_T` to stay below `RC` under tornado; it is the best row there. And over the six
scenarios the best of seven is ahead of the main row on 3x3, where I had the main row 4 to 6 % ahead. I had said nothing on the three
further scenarios against the best of seven, where the change is largest (-1.7 / +6.8 / +7.5 % becomes -7.9 / +0.1 / +3.6 %).

## Limits

* **Lsat and the load of LAT and P99 are those of `DeFT_P` with the tables for uniform traffic**, for every row, by the rule of the
  round. No ladder was measured for a `_T` row. Where the knee of a `_T` row lies above that load, LAT compares a row below its knee
  with a row in its knee, and the effect changes several-fold from one load of the ladder to the next (`report/extra.md`). The LAT and
  P99 of this round are therefore the paper's metric applied to the new rows, not a statement about latency over a range of loads.
* **THR is a lower bound where the accepted throughput still rises at the last load** (2.4 x Lsat; `summary.md`, section 6). That is
  so for `DeFT_P_T`, `DeFT_P` and the main row in every seed under tornado on 2x2 and under randperm (the main row on 4x4: 8 of 10
  seeds), for `DeFT_P_T` under hotspot in 1 / 7 / 9 of 10 seeds (`DeFT_P`: 2 / 4 / 10; the main row: 3 / 2 / 4), and for `DeFT_B_T` in
  about half to two thirds of its cells. Round 30 ran two loads beyond the ladder for the existing rows; this round did not for the
  `_T` rows, so it does not say how the comparisons with a `_T` row move beyond 2.4 x Lsat.
* **Why the main row is behind under tornado and under chipperm on 3x3 was not examined.** `report/more.md`, M4, shows one
  difference: the main row does not split the traffic into a chiplet as evenly as the matched table does. At 0.2 x Lsat its busiest
  VL carries 0.098 / 0.099 / 0.104 flits per cycle under tornado and 0.113 under chipperm on 3x3; the busiest VL of `DeFT_B_T` carries
  0.072 / 0.062 / 0.064 and 0.062. The round has no run that separates the causes (the choice of the VL at run time, the load reports,
  the selection inside the chiplet), and no setting of the main row was changed.
* **"Its own table" is the table of DeFT's generator, not the best table there is.** The generator balances the demand over the VLs
  with the cost of round 23 (the same rho, `--entry-model both`) and with the demand of the scenario as weights. It does not see the
  links behind a VL. Under hotspot on 3x3 and 4x4 the table of `DeFT_B` for the traffic differs from its table for uniform traffic in
  about a third of the keys without being more even, which shows that the generator has many tables of almost the same cost; the round
  ran one of them.
* **The `_T` rows know the traffic.** Their table is made from the traffic matrix of the scenario under test, averaged over time. The
  main row has one setting for every scenario and is given no traffic matrix. The round answers what DeFT can do when the table matches
  the traffic; it does not say how a table made for one traffic does under another, apart from the table for uniform traffic.
* **Under movinghot the table for the traffic is the table for uniform traffic**, because the generator averages the demand over the
  phases. A table per phase was not made: DeFT has one table per run.
* **`DeFT_B_T` was not run with a fault mask.** With the north VL of every chiplet faulty its table differs under hotspot on every
  size (10 of 192, 301 of 1,152 and 982 of 3,840 keys). The random fault masks of rounds 26 to 30 are not in this round at all: every
  comparison under random faults in the paper is still against DeFT variants with tables for uniform traffic. What this round shows
  with the one mask it has (question 4) is that under hotspot traffic `DeFT_P` has 13 to 28 % more throughput with a table for that
  traffic.
* **A `_T` row exists only where its table differs.** In the other cells it is the existing row by construction (the simulator reads
  nothing of a table but the selected VL of the key of a packet, and those are the same), not by a run. The reuse check ran existing
  rows again with the tables of round 23 and found them identical.
* **Only Family 31 is tested.** Every other interval is unadjusted and descriptive. The five scenarios not used for tuning are a mean of
  five per-scenario effects on two sets of seeds, without a test, as in round 29.
* **Two report scripts were written after the pre-registration.** `report_v31_more.py` before any result was looked at;
  `report_v31_extra.py` after the first results, which its header and `DECISIONS.md` say. The second gives latency at loads other than
  the pre-registered one; none of its numbers replaces a number of the round.
* **Question 8 is written without the draft.** Draft v13 is not in the repository; the paragraph judges the claims as `PROMPT.md` and
  the findings of rounds 25 to 30 state them.
* **One simulator, one traffic generator, 10,000 cycles per run, ten seeds per cell**, as in every round since 25.
