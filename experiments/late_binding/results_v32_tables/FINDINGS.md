# Findings v32: tables for the traffic where round 31 left them out, and LaBFAR without a table

Round 32 (10 and 11 December 2026) does two things. It takes the tables for uniform traffic out of the four comparisons of the paper
that still used them: the 192 random fault patterns under hotspot traffic, the references with 7-flit interposer buffers (equal router
area), the loads of 3 and 4 x Lsat, and the main row itself, which reads DeFT's table. And it measures what that table is worth to the
main row: `LaBFAR_N` is the main row with `-deft_lb exit near`, which needs no table, no offline optimization and no assumption about
the traffic. The gates pass (A0: no source file differs; A1: reuse check 72 / 72; A2: the control of the generator, 0 of 12 tables
differ; A3: drain tests 288 / 288; A5: without faults `LaBFAR_N` makes the runs of the main row, 36 of 36). The 19,102 runs of the parts
are done: no run is missing and no run has a dead-end event. `PROMPT.md` sets no budget, and nothing was dropped: the chain ran
20.6 h. Nothing was retuned, no row was changed, no source file of the simulator was touched, no simulator option was added and no
file of an earlier round was modified. The round takes no side: the values are reported whichever way they moved. Design, the design
rule, Family 32 and what was stated in advance: `PREREGISTRATION.md`, committed before any run of a part. Choices that the prompt left
open: `DECISIONS.md`. Every table: `report/summary.md`; Family 32 a second time, without the report's code: `report/family_check.md`;
what was stated in advance next to the results: `report/expect.md`; two additions announced before the runs: `report/more.md`; the
latency at every load of the ladder: `report/extra.md`. Tables for the paper: `paper_data/`.

How to read the numbers. Effects are in per cent. Three values a / b / c are 2x2 / 3x3 / 4x4. [x, y] is a 95 % interval: over the
patterns under the 192 fault patterns (16 per share and size; the value of a pattern is the mean over the traffic models and the seeds
151 and 152 of the log ratio), over the ten seeds in the scenarios of rounds 25 and 29. THR = the largest accepted throughput over the
nine loads of the ladder (0.2 to 2.4 x Lsat); LAT and P99 = mean and 99th-percentile latency at 1.0 x Lsat, the Lsat of `DeFT_P` with
the tables for uniform traffic, which is not measured again for a new row. THR positive and LAT negative mean that the first row is the
better one. `LaBFAR` is the main row of the paper with the table for uniform traffic, `LaBFAR_T` the main row with the table that
DeFT's generator makes for the traffic of the cell, `LaBFAR_N` the main row without a table. A `_T` row was run where its table selects
another VL than the table for uniform traffic in a key with demand that the row reads; elsewhere it is the existing row. "With its own
tables" = the `_T` row where it was run and the existing row elsewhere. "The design" is the row that the design rule selects: `LaBFAR_N`
does not pass it, so the design is `LaBFAR_T` (its runs where it was run, the stored runs of `LaBFAR` elsewhere). "The best of six"
under faults is the best of `DeFT_P`, `DeFT_B`, `DeFT_Dis`, `DeFT_Ran`, `DeFT_P_T` and `DeFT_B_T`, chosen per pattern, traffic model and
metric. Every effect is rounded to two decimals and printed with one; the rule, "ahead" and "behind" are decided on the unrounded
values. Only Family 32 is tested (Holm over 27 two-sided tests); everything else is descriptive and unadjusted.

## The answer in short

* **LaBFAR without a table does not pass the design rule: it keeps the throughput and loses latency at the knee.** Under the 192
  fault patterns `LaBFAR_N` has THR -0.4 / -0.3 / -0.1 % against the main row (the limit is -1.0 %) and LAT at the Lsat load +12.6 /
  +4.5 / +2.6 % (the limit is +2.0 %). The throughput limit holds on every size and the latency limit on none. So the design of this
  round is `LaBFAR_T`, the main row with the table for the traffic, and `LaBFAR_N` is an ablation.
* **What the table is worth to the main row.** Nothing without faults: there `near` selects the VL of the table in every router, and
  `LaBFAR_N` makes the runs of the main row, statistic for statistic (gate A5). Under faults the table has moved 1 to 21 routers of
  a pattern to a farther VL to even out the loads; taking that away costs almost nothing in the largest accepted throughput and
  little below the knee (LAT +1.5 / +0.6 / +0.3 % at 0.8 x Lsat), but the knee comes slightly earlier under uniform traffic: LAT
  +24.7 / +9.0 / +5.1 % and P99 +115.5 / +45.4 / +24.0 % at 1.0 x Lsat there, against +1.6 / +0.2 / +0.2 % under hotspot traffic. With
  the north VL of every chiplet faulty: THR -1.0 / -0.8 / -0.7 % and LAT +18.2 / +5.9 / +9.0 % under uniform traffic, THR +0.1 / -0.3 /
  +0.1 % and LAT +0.6 / -0.1 / -0.3 % under hotspot traffic.
* **Without a table the main row is still ahead of the best DeFT variant of six in throughput** (+1.0 / +3.1 / +5.4 % over the
  64 patterns of a size, each DeFT variant with its own table) and in latency on 3x3 and 4x4 (-10.0 and -15.2 %). On 2x2 its
  latency is level with the best variant (-1.1 [-3.1, +1.1] %) and its P99 is 19.9 % higher.
* **The table for the traffic changes the main row little.** In the eight cells of Part E it moves the throughput by more than 1 %
  in two, both on 2x2: tornado (THR -2.3 %, LAT -23.4 %) and randperm (THR +2.9 %, LAT -7.0 %). Under the fault patterns with
  hotspot traffic `LaBFAR_T` has +0.6 / +0.1 / +0.1 % in THR against `LaBFAR`.
* **Family 32: 22 of 27 tests supported, 2 against, 3 not significant.** Under faults the design is ahead of the best DeFT
  variant of six, each with its own table, in 22 of the 24 comparisons after Holm and by the point estimate in 24; the two that
  are not significant are those with half of the VLs faulty on 2x2, as in round 30. THR +2.7 / +5.4 / +8.5 % at 1/16 of the VLs
  faulty and +0.1 / +1.0 / +2.2 % at 1/2; LAT -15.9 / -17.8 / -19.5 % and -3.7 / -6.1 / -12.6 %. The design is behind the best
  variant in 44 of the 384 pairs of pattern and traffic model in THR (by at most 1.7 %) and in 24 in LAT (by at most 9.4 %).
* **Faults under hotspot traffic, where the paper still used tables for uniform traffic.** The table for hotspot traffic gives
  `DeFT_P` 16.9 / 10.9 / 6.3 % more throughput on the fault patterns and takes 41 to 51 % of its latency at the Lsat load; it gives
  `DeFT_B` 0.6 / 0.2 / 0.1 %. The design stays ahead of `DeFT_P_T` (THR +2.0 / +6.7 / +10.8 %, LAT -4.2 / -17.4 / -22.9 %) and of the
  best variant of six (THR +1.0 / +2.0 / +2.6 %, LAT -3.2 / -5.6 / -6.5 %; against the best of four: +2.7 / +2.6 / +3.0 % and -9.3 /
  -7.2 / -7.2 %). In one of the twelve cells of share and size, 2x2 with half of the VLs faulty, it is behind the best variant of
  six under hotspot traffic by the point estimate (THR -0.3 [-0.8, +0.1] %).
* **Against the design: equal router area.** Against the best of the six references with 7-flit interposer buffers, each with its
  own table, the design has THR -3.6 [-3.8, -3.4] / -4.2 [-4.8, -3.7] / -0.2 [-0.5, +0.1] % over the six traffic models (tests 25 to 27:
  against, against, not significant). With the tables for uniform traffic it was -3.5 / +3.2 / +1.3 %: the lead on 3x3 and 4x4 is
  gone, because `DeFT_B_T_i7` is the best reference under the chiplet patterns (the design is 17.6 % behind it under chipperm on
  3x3).
* **The traffic models without faults stay where round 31 left them.** The six: THR +4.9 / +12.6 / +11.2 % against `DeFT_P` with its
  own tables and -0.8 / -1.1 / +3.9 % against the best reference of seven; LAT -22.9 / -28.0 / -29.5 % and -8.4 / -4.2 / -11.0 %. Tornado,
  neighbour and randperm: THR -1.2 / +11.7 / +11.1 % and -7.7 / +0.1 / +3.7 %. The design is behind the best of seven in THR in 9 of
  the 27 cells, the same nine as `LaBFAR`.
* **Loads up to 4 x Lsat.** With eleven loads in place of nine the six traffic models give +4.6 / +12.0 / +10.4 % against `DeFT_P`
  with its own tables and -1.4 / -0.8 / +3.9 % against the best of seven; the three further models give -0.4 / +11.2 / +10.4 % and
  -9.9 / -1.9 / +2.3 % (nine loads: -7.7 / +0.1 / +3.7 %), mostly because of randperm.
* **Not expected.** The rule fails on the latency and on every size, with the throughput far inside its limit; the loss of
  `LaBFAR_N` does not grow with the number of routers that `near` moves; and the table for tornado traffic costs the main row
  throughput on 2x2. The fault patterns under hotspot traffic came out close to what was stated; the gain of `DeFT_P_T` on 4x4
  (+6.3 %) is below the stated 10 to 30 %, and the latency lead of the design on 2x2 shrinks by about 3 points where at most 2
  were stated. Of the 94 ranges and statements of `PREREGISTRATION.md`, 80 are met and 14 are not.
* **What the paper can say after this round** (the draft is not changed here). The fault comparisons hold with DeFT's own tables for
  the traffic: 22 of the 24 are supported, as against the best of four in round 30, with leads that are smaller by up to 1.4
  points in THR and 3.3 points in LAT. The equal-router-area comparison turns against the design on 3x3 and is level on 4x4.
  "LaBFAR needs no table" cannot be claimed by the rule of this round: without the table the throughput holds, and the latency at
  the Lsat load under faults does not.

## The ten questions

### 1. Gates A0 to A5; runs per part; dead ends, drops, failed runs

**All gates pass, and A5 holds: without faults `LaBFAR_N` makes the runs of the main row (36 of 36 identical in every column), so it
was not run there. All parts were run: 19,102 runs in the order of `PROMPT.md`, none missing, none failed, no dead-end event, nothing
dropped.**

* **A0** (`regression.md`): no source file of the simulator differs from 1bc919f (`git diff --name-only 1bc919f -- src bin/Makefile` is
  empty), and `bin/noxim` has the md5 of round 31. Nothing was built.
* **A1** (`reuse_check.md`): 12 stored runs of each of six per-run files of rounds 26 to 31 were made again and compared in every
  column, as text: 72 of 72 identical.
* **A2** (`lut_diff.md`): DeFT's generator made the table for hotspot traffic of each of the 192 fault patterns. The control (the same
  call with the uniform traffic table on mask 1 of every size and share) gives the table of round 23 in every key: 0 of 12 patterns
  differ. `DeFT_P_T` is another row than `DeFT_P` on 192 of the 192 patterns, `DeFT_B_T` on 180 (52 / 64 / 64), `LaBFAR_T` on 133
  (64 / 37 / 32). One table is not the proven optimum: on 4x4 with 4/16 of the VLs faulty, mask `0x0330100471A81014`, the generator
  stopped at its time limit of 3,600 s in one of 16 integer programmes; the table carries the best assignment found, within 0.023 % of
  the bound (`DECISIONS.md`; only `DeFT_B_T` reads that part of a table; answer 9 gives the two tests of that cell without the pattern).
* **A3** (`drain_v32.csv`): each of the six new rows in 8 cells per size, with the traffic of the cell in drain mode and with the
  all-pairs burst: 288 of 288 pass, 4,578,990 of 4,578,990 packets delivered, no dead-end event.
* **A4** (`runtime_estimate.md`): the timing runs gave 20.6 h for the 19,102 runs with 12 processes; the chain took 20.6 h
  (13:11 on 10 December to 09:45 on 11 December, the timing runs of A4 included). `PROMPT.md` sets no budget, and nothing was dropped.
* **A5** (`a5_nolut.md`, `a5b_beyond.md`): `LaBFAR_N` without faults on three sizes under uniform, hotspot and chipperm traffic at 1.0
  and 2.4 x Lsat, seeds 121 and 122, is identical to the stored main row in 36 of 36 runs, in every column; the same at 3.0 and 4.0 x
  Lsat (36 of 36, an addition). The control of its table file on 3x3 and 4x4 (the row with the rule-built file and with the table of
  round 23): 16 of 16 pairs identical. So in every fault-free cell the stored runs of the main row are the runs of `LaBFAR_N`, and
  there is no part N0.
* **Runs per part**, in the order of work:

| part | rows | cells | runs | per-run file |
|---|---|---|---|---|
| N, north VLs faulty | `LaBFAR_N` | uniform and hotspot, three sizes, nine loads, ten seeds | 540 | `tm_nolut_runs.csv` |
| N, the 192 fault patterns | `LaBFAR_N` | uniform and hotspot, nine loads, seeds 151 and 152 | 6,912 | `tm_nolut_runs.csv` |
| E | `LaBFAR_T` | 8 cells, nine loads, ten seeds | 720 | `tm_main_runs.csv` |
| C | `DeFT_P_T_i7`, `DeFT_B_T_i7` | 11 cells, nine loads, ten seeds | 990 | `tm_ipos7_runs.csv` |
| D | `DeFT_P_T` (7 cells), `DeFT_B_T` (17), `LaBFAR_T` (5) | their fault-free cells at 3.0 and 4.0 x Lsat, ten seeds | 580 | `tm_beyond_runs.csv` |
| B1 | `DeFT_P_T` (3,456), `LaBFAR_T` (2,394) | the patterns under hotspot, nine loads, two seeds | 5,850 | `tm_fault_runs.csv` |
| B2, north VLs faulty | `DeFT_B_T` | hotspot, three sizes, nine loads, ten seeds | 270 | `tm_main_runs.csv` |
| B2, the fault patterns | `DeFT_B_T` | 180 patterns under hotspot, nine loads, two seeds | 3,240 | `tm_fault_runs.csv` |
| together | | | 19,102 | |

  `tm_nolut_runs.csv` also has the 72 runs of A5 and its addition.
* **Dead-end events:** 0 in each of the 19,102 runs, in the 104 runs of A5 and in the drain tests. **Failed runs:** none; the check of
  every part passed before its per-run file was written (no run missing, no run twice, no two seeds with the same output).
  **Drops:** none; the patterns of B2, the part that `PROMPT.md` allows to leave out, were run.

### 2. Which selections the main row reads; how `near` chooses and what a router has to know for it; how the default VL of 2x2 was set; in how many source routers per fault mask the nearest functional VL differs from the exit VL of the table

**The main row reads two selections of a table: `exits` at injection, on every size, and `entries_by_destination` in the bias term of
the selection, on 2x2 only. `near` takes the functional VL of the router's own chiplet at the smallest Manhattan distance, ties to the
lowest VL id; a router has to know its own position, the positions of the four VLs of its chiplet and which of them work. No option
sets the default VL of 2x2, so `LaBFAR_N` reads a table file written from that rule and checked key by key. Without faults the nearest
VL is the exit VL of the table in every router; with the north VLs faulty it differs in 4 of 64 / 9 of 144 / 16 of 256 routers, and on
the fault patterns in 1.2 to 4.0 / 2.3 to 8.2 / 4.2 to 14.2 routers (the means of the four shares).**

* **What the main row reads** (`DECISIONS.md`, (a), with file and line). The main row is `-routing DEFT_LB -deft_lb exit lut -deft_lb
  entry late`, with `lut_bias` 2 on 2x2 and 0 on 3x3 and 4x4. (1) `exits`: at injection `chooseMasks` looks the pair up and sets the
  exit mask of the packet to the `source_exit` VL of the table (`src/DeftLateBinding.cpp:484-502`). The entry VL of the table is taken
  only with `entry lut`, which the main row does not have: its entry mask stays the set of all functional VLs of the destination
  chiplet. (2) `entries_by_destination`: the selection adds a bias towards the default VL of the destination router only if `lut_bias`
  is above 0 (lines 2465-2466, 2047-2059, 2018-2041), so on 2x2 only. Nothing else of a table decides a route: `destination_entry` of
  the `entries` items, `ranked_vl_ids` and the costs are parsed and checked at load time and read by no routing code of the main row.
* **So `LaBFAR_T` is another row than `LaBFAR` in a cell if `exits` differ in a key with demand, or on 2x2 if
  `entries_by_destination` differ.** With the tables of round 31 that gives the eight cells that `PROMPT.md` expected for Part E, and
  under the fault patterns with hotspot traffic 133 of the 192 patterns (64 / 37 / 32).
* **How `near` chooses** (`DECISIONS.md`, (b)). `-deft_lb exit near` sets the exit mask to `nearestMember` of the functional VLs of
  the router's own chiplet (`src/DeftLateBinding.cpp:395-409`, 508-509): the VL whose chiplet-side endpoint has the smallest Manhattan
  distance to the router. Ties go to the lowest VL id (the loop replaces the best only if the distance is strictly smaller); the ids
  of a chiplet run north, east, south, west. `near` does not balance: with faults two VLs can be equally near, and all routers with
  that tie go to the same one.
* **What a router has to know:** its own position in the chiplet, the positions of the at most four VLs of its chiplet, and which of
  them are functional. Nothing about the destination, the traffic, the other chiplets or the load; no table and no offline step.
* **The default VL of 2x2** (`DECISIONS.md`, (c)). No option sets it: the bias term has no other source than a table, and the
  simulator refuses `lut_bias` above 0 without a table that has `entries_by_destination` (`src/DeftLateBinding.cpp:1037-1040`). So, as
  `PROMPT.md` allows, `LaBFAR_N` is given a table file that is written from the rule and not by the generator
  (`luts_v32/near_<size>_<mask>.yaml`, 198 files: the 192 patterns, the north masks, the fault-free masks): `entries_by_destination`
  of a destination router is its nearest functional VL. A second implementation that shares no code with the writer checked 714,912
  keys of these files against the rule: 0 differ (`near_diff.md`). On 3x3 and 4x4 the row reads no selection of a table; it gets the
  same kind of file, and the control of gate A5 (the row with this file and with the table of round 23) is identical in 16 of 16
  pairs of runs.
* **Where the nearest functional VL is not the exit VL of the table for uniform traffic** (`near_diff.md`, which also lists every
  mask). Mean (range) over the 16 patterns of a share; "ties" are routers with two functional VLs at the smallest distance:

| size | faulty share | masks | exit VL differs | entry VL differs | routers with a tie |
|---|---|---|---|---|---|
| 2x2 | none (fault-free) | 1 | 0 of 64 | 0 of 64 | 0 |
| 2x2 | north VL of every chiplet | 1 | 4 of 64 | 4 of 64 | 8 |
| 2x2 | 1/16 | 16 | 1.2 (1-2) | 1.2 (1-2) | 2.0 (2-2) |
| 2x2 | 2/16 | 16 | 2.2 (1-3) | 2.2 (1-3) | 3.8 (0-4) |
| 2x2 | 4/16 | 16 | 3.7 (2-5) | 3.7 (2-5) | 4.5 (0-8) |
| 2x2 | 8/16 | 16 | 4.0 (2-6) | 4.0 (2-6) | 4.8 (2-8) |
| 3x3 | none (fault-free) | 1 | 0 of 144 | 0 of 144 | 0 |
| 3x3 | north VL of every chiplet | 1 | 9 of 144 | 9 of 144 | 18 |
| 3x3 | 1/16 | 16 | 2.3 (2-4) | 2.3 (2-4) | 4.0 (4-4) |
| 3x3 | 2/16 | 16 | 3.8 (1-6) | 3.8 (1-6) | 6.0 (0-8) |
| 3x3 | 4/16 | 16 | 7.9 (5-11) | 7.9 (5-11) | 11.5 (8-14) |
| 3x3 | 8/16 | 16 | 8.2 (3-12) | 8.2 (3-12) | 10.5 (0-20) |
| 4x4 | none (fault-free) | 1 | 0 of 256 | 0 of 256 | 0 |
| 4x4 | north VL of every chiplet | 1 | 16 of 256 | 16 of 256 | 32 |
| 4x4 | 1/16 | 16 | 4.2 (1-7) | 4.2 (1-7) | 6.6 (2-8) |
| 4x4 | 2/16 | 16 | 8.6 (5-11) | 8.6 (5-11) | 12.6 (8-16) |
| 4x4 | 4/16 | 16 | 13.6 (6-20) | 13.6 (6-20) | 19.5 (10-28) |
| 4x4 | 8/16 | 16 | 14.2 (9-21) | 14.2 (9-21) | 18.0 (8-30) |

  That is 2 to 6 % of the routers (1.9 to 6.3 / 1.6 to 5.7 / 1.6 to 5.5 % of the routers of the size, from 1/16 to 1/2). In these
  routers the table has moved the router to a farther VL to even out the loads of the VLs; they are the whole difference between
  `LaBFAR_N` and `LaBFAR` on 3x3 and 4x4. On 2x2 the default VL of the bias term differs in the same number of routers.

### 3. `LaBFAR_N` against `LaBFAR` under faults: THR and LAT at Lsat per share and size, with the north VLs faulty, and pooled as in the rule; the verdict; `LaBFAR_N` against the best DeFT variant of six

**`LaBFAR_N` does not pass the design rule. Pooled as in the rule its throughput is inside the limit on every size (THR -0.4 / -0.3 /
-0.1 %; the limit is -1.0 %), and its latency at the Lsat load is outside it on every size (LAT +12.6 / +4.5 / +2.6 %; the limit is
+2.0 %). So the design of this round is `LaBFAR_T` where that row has runs and `LaBFAR` elsewhere, and `LaBFAR_N` is an ablation. The
loss is a loss at the knee under uniform traffic: there the latency is +24.7 / +9.0 / +5.1 % at 1.0 x Lsat and +2.6 / +1.1 / +0.7 % at
0.8 x Lsat; under hotspot traffic it is +1.6 / +0.2 / +0.2 % at 1.0 x Lsat. Without the table the main row is still ahead of the best
DeFT variant of six in throughput on every size (THR +1.0 / +3.1 / +5.4 %) and in latency on 3x3 and 4x4 (LAT -10.0 and
-15.2 %); on 2x2 its latency is level with that of the best variant (-1.1 [-3.1, +1.1] %).**

* **Pooled as in the rule** (`report/summary.md`, section 1; per size the 64 patterns of the four shares, uniform and hotspot
  together, unit = pattern):

| size | patterns | THR [95 % CI] | patterns in which it is lower | LAT at Lsat [95 % CI] | patterns in which it is higher | within both limits |
|---|---|---|---|---|---|---|
| 2x2 | 64 | -0.4 [-0.6, -0.2] | 43 of 64 | +12.6 [+10.2, +15.0] | 61 of 64 | **no** |
| 3x3 | 64 | -0.3 [-0.4, -0.1] | 43 of 64 | +4.5 [+3.1, +5.9] | 56 of 64 | **no** |
| 4x4 | 64 | -0.1 [-0.2, +0.1] | 31 of 64 | +2.6 [+1.9, +3.4] | 55 of 64 | **no** |

  The limits are compared with the unrounded values. The throughput limit holds on every size and the latency limit on none, so the
  latency decides, as `PREREGISTRATION.md` thought possible. On 4x4 the latency is +2.6 % against the limit of 2.0 %, and its
  interval reaches below the limit.
* **Per traffic model, and the 99th percentile** (descriptive):

| size | THR: uniform | hotspot | LAT: uniform | hotspot | P99, both | uniform | hotspot |
|---|---|---|---|---|---|---|---|
| 2x2 | -0.5 [-0.7, -0.2] | -0.3 [-0.7, +0.0] | +24.7 [+19.6, +30.0] | +1.6 [+0.8, +2.4] | +50.6 [+40.4, +61.5] | +115.5 [+88.2, +146.8] | +5.2 [+2.0, +8.4] |
| 3x3 | -0.2 [-0.5, +0.0] | -0.3 [-0.6, -0.1] | +9.0 [+6.2, +11.8] | +0.2 [-0.5, +0.9] | +20.7 [+14.2, +27.6] | +45.4 [+30.8, +61.7] | +0.2 [-1.9, +2.3] |
| 4x4 | -0.1 [-0.3, +0.1] | -0.1 [-0.2, +0.1] | +5.1 [+3.6, +6.7] | +0.2 [-0.2, +0.7] | +11.8 [+7.7, +16.1] | +24.0 [+15.0, +33.8] | +0.8 [-0.6, +2.1] |

  The whole latency loss is under uniform traffic. P99 at the Lsat load rises by 115.5 / 45.4 / 24.0 % under uniform traffic.
* **Per share and size** (`report/summary.md`, section 3.1; 16 patterns each):

| size | share | THR [95 % CI] | patterns lower | LAT at Lsat [95 % CI] | patterns higher | P99 | THR: uniform | hotspot | LAT: uniform | hotspot |
|---|---|---|---|---|---|---|---|---|---|---|
| 2x2 | 1/16 | -0.3 [-0.6, +0.1] | 12 of 16 | +16.7 [+12.8, +20.8] | 16 of 16 | +85.4 [+67.0, +105.7] | -0.4 [-1.0, +0.1] | -0.1 [-0.4, +0.3] | +35.6 [+26.9, +45.0] | +0.4 [-0.1, +0.9] |
| 2x2 | 2/16 | -0.9 [-1.5, -0.2] | 13 of 16 | +16.9 [+11.6, +22.4] | 16 of 16 | +68.0 [+51.8, +85.9] | -0.8 [-1.1, -0.5] | -0.9 [-2.1, +0.3] | +34.7 [+23.5, +47.0] | +1.4 [+0.6, +2.1] |
| 2x2 | 4/16 | -0.2 [-0.7, +0.3] | 9 of 16 | +12.1 [+7.5, +17.0] | 16 of 16 | +44.3 [+26.4, +64.8] | -0.3 [-0.8, +0.2] | -0.1 [-1.0, +0.8] | +23.2 [+14.4, +32.6] | +2.1 [+0.4, +3.8] |
| 2x2 | 8/16 | -0.2 [-0.6, +0.1] | 9 of 16 | +4.9 [+1.0, +8.9] | 13 of 16 | +14.4 [+1.0, +29.5] | -0.3 [-0.6, +0.1] | -0.2 [-0.8, +0.3] | +7.5 [+0.5, +14.9] | +2.4 [-0.2, +5.2] |
| 3x3 | 1/16 | -0.2 [-0.5, +0.0] | 12 of 16 | +7.2 [+4.3, +10.2] | 16 of 16 | +40.6 [+26.9, +55.9] | -0.3 [-0.8, +0.2] | -0.2 [-0.5, +0.2] | +15.1 [+9.1, +21.6] | -0.2 [-0.7, +0.4] |
| 3x3 | 2/16 | -0.3 [-0.6, +0.1] | 11 of 16 | +5.6 [+2.5, +8.8] | 15 of 16 | +30.3 [+14.7, +48.1] | -0.3 [-0.8, +0.1] | -0.2 [-0.8, +0.4] | +11.2 [+4.8, +18.0] | +0.2 [-0.1, +0.6] |
| 3x3 | 4/16 | -0.4 [-0.7, -0.1] | 11 of 16 | +3.2 [+0.4, +6.1] | 13 of 16 | +12.7 [+2.5, +24.0] | -0.3 [-0.9, +0.2] | -0.5 [-0.8, -0.1] | +6.0 [+0.4, +12.0] | +0.5 [-1.4, +2.4] |
| 3x3 | 8/16 | -0.1 [-0.5, +0.2] | 9 of 16 | +2.0 [-0.3, +4.4] | 12 of 16 | +2.8 [-3.7, +9.6] | +0.2 [-0.4, +0.7] | -0.4 [-1.1, +0.3] | +3.8 [+0.9, +6.9] | +0.2 [-2.2, +2.6] |
| 4x4 | 1/16 | -0.0 [-0.4, +0.3] | 6 of 16 | +2.6 [+1.2, +4.0] | 14 of 16 | +14.1 [+6.6, +22.2] | -0.1 [-0.6, +0.4] | +0.0 [-0.3, +0.3] | +5.4 [+2.7, +8.3] | -0.2 [-0.3, -0.0] |
| 4x4 | 2/16 | -0.0 [-0.2, +0.2] | 7 of 16 | +2.7 [+1.0, +4.4] | 14 of 16 | +17.3 [+7.1, +28.5] | +0.1 [-0.4, +0.5] | -0.1 [-0.4, +0.2] | +5.4 [+2.0, +8.8] | +0.1 [-0.1, +0.3] |
| 4x4 | 4/16 | -0.0 [-0.3, +0.3] | 8 of 16 | +2.9 [+1.1, +4.8] | 14 of 16 | +10.9 [+1.6, +21.1] | -0.0 [-0.5, +0.4] | -0.0 [-0.5, +0.5] | +5.1 [+1.0, +9.3] | +0.8 [-0.7, +2.2] |
| 4x4 | 8/16 | -0.2 [-0.6, +0.1] | 10 of 16 | +2.4 [+0.5, +4.3] | 13 of 16 | +5.2 [-1.8, +12.7] | -0.2 [-0.7, +0.3] | -0.2 [-0.7, +0.3] | +4.6 [+1.4, +8.0] | +0.2 [-0.9, +1.3] |

  THR is between -0.9 and 0.0 % in the twelve cells. The latency loss is largest with few faults on 2x2 (+16.7 and +16.9 % at 1/16
  and 1/8) and falls with the share on 2x2 and 3x3; on 4x4 it is 2.4 to 2.9 % at every share.
* **With the north VL of every chiplet faulty** (`report/summary.md`, section 3.2; ten seeds): under uniform traffic THR -1.0 [-1.5,
  -0.6] / -0.8 [-1.3, -0.3] / -0.7 [-1.3, -0.0] %, LAT +18.2 / +5.9 / +9.0 %, P99 +68.8 / +23.7 / +36.3 %; under hotspot traffic THR +0.1 /
  -0.3 / +0.1 % and LAT +0.6 / -0.1 / -0.3 %. Both traffic models together: THR -0.5 / -0.6 / -0.3 %, LAT +9.1 / +2.8 / +4.2 %.
* **The latency at every load of the ladder** (`report/extra.md`, written while the pattern runs were being made, before they were
  looked at; descriptive). Mean latency of `LaBFAR_N` against `LaBFAR` on the 192 patterns:

| size | traffic | value | 0.2 x Lsat | 0.5 x Lsat | 0.8 x Lsat | 1.0 x Lsat | 1.2 x Lsat | 1.4 x Lsat | 1.6 x Lsat | 2.0 x Lsat | 2.4 x Lsat |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2x2 | uniform+hotspot | mean latency | -0.3 [-0.4, -0.2] | -0.1 [-0.2, +0.0] | +1.5 [+1.1, +1.8] | +12.6 [+10.2, +15.0] | +10.9 [+7.3, +14.6] | -0.1 [-1.8, +1.7] | -1.5 [-2.9, -0.2] | -2.2 [-3.3, -1.1] | -2.8 [-3.5, -2.0] |
| 2x2 | uniform | mean latency | -0.3 [-0.5, -0.2] | -0.0 [-0.1, +0.1] | +2.6 [+2.0, +3.2] | +24.7 [+19.6, +30.0] | +17.3 [+11.9, +23.0] | -3.8 [-5.3, -2.4] | -3.5 [-4.9, -2.2] | -2.4 [-3.4, -1.4] | -2.4 [-3.1, -1.7] |
| 2x2 | hotspot | mean latency | -0.2 [-0.4, -0.1] | -0.1 [-0.2, -0.0] | +0.3 [+0.1, +0.5] | +1.6 [+0.8, +2.4] | +4.9 [+1.8, +8.1] | +3.9 [+0.7, +7.1] | +0.5 [-1.4, +2.6] | -1.9 [-3.5, -0.3] | -3.1 [-4.2, -2.1] |
| 3x3 | uniform+hotspot | mean latency | -0.2 [-0.2, -0.1] | -0.0 [-0.1, +0.0] | +0.6 [+0.4, +0.8] | +4.5 [+3.1, +5.9] | +4.0 [+2.2, +5.8] | -1.1 [-2.5, +0.3] | -0.8 [-1.8, +0.2] | -0.7 [-1.6, +0.2] | -1.2 [-2.0, -0.3] |
| 3x3 | uniform | mean latency | -0.1 [-0.2, -0.1] | +0.0 [-0.1, +0.1] | +1.1 [+0.7, +1.6] | +9.0 [+6.2, +11.8] | +7.8 [+4.3, +11.4] | -1.8 [-3.1, -0.4] | -1.7 [-3.1, -0.4] | -1.3 [-2.3, -0.3] | -1.5 [-2.4, -0.6] |
| 3x3 | hotspot | mean latency | -0.2 [-0.3, -0.1] | -0.1 [-0.2, -0.0] | +0.1 [-0.1, +0.2] | +0.2 [-0.5, +0.9] | +0.3 [-0.8, +1.3] | -0.5 [-2.4, +1.5] | +0.1 [-1.6, +1.8] | -0.1 [-1.8, +1.6] | -0.9 [-2.1, +0.4] |
| 4x4 | uniform+hotspot | mean latency | -0.2 [-0.2, -0.1] | -0.1 [-0.1, -0.0] | +0.3 [+0.1, +0.5] | +2.6 [+1.9, +3.4] | +3.0 [+1.7, +4.3] | +0.4 [-0.8, +1.7] | -0.4 [-1.5, +0.7] | +0.4 [-0.8, +1.6] | -1.2 [-2.0, -0.3] |
| 4x4 | uniform | mean latency | -0.1 [-0.2, -0.1] | +0.0 [-0.0, +0.1] | +0.7 [+0.4, +1.0] | +5.1 [+3.6, +6.7] | +6.4 [+4.0, +9.0] | -0.4 [-2.0, +1.3] | -0.7 [-2.0, +0.7] | -1.4 [-2.4, -0.5] | -0.9 [-1.8, +0.1] |
| 4x4 | hotspot | mean latency | -0.2 [-0.2, -0.1] | -0.2 [-0.2, -0.1] | -0.1 [-0.3, +0.0] | +0.2 [-0.2, +0.7] | -0.3 [-1.2, +0.7] | +1.3 [-0.3, +2.9] | -0.1 [-1.6, +1.4] | +2.2 [+0.3, +4.2] | -1.5 [-3.0, +0.0] |

  At 0.2 x Lsat `LaBFAR_N` is a little faster (-0.1 to -0.3 %: its packets take the nearest VL). The loss is at 1.0 and 1.2 x Lsat
  under uniform traffic, and from 1.4 x Lsat on the two rows are within a few per cent again, `LaBFAR_N` mostly the lower one. The
  accepted throughput at 1.2 x Lsat under uniform traffic is 1.4 / 0.6 / 0.4 % lower. So `LaBFAR_N` saturates slightly earlier, and
  the rule reads the latency at the load where that shows most. With the north VLs faulty under uniform traffic the same picture is
  sharper: LAT +3.9 / +1.8 / +2.6 % at 0.8 x Lsat, +18.2 / +5.9 / +9.0 % at 1.0 x Lsat, +77.8 / +51.0 / +51.7 % at 1.2 x Lsat.
* **Where it comes from** (`report/extra.md`, section 2; `report/more.md`, section 2; descriptive). With `near` a packet has 0.02 to
  0.03 fewer hops in the chiplets (of 3.4 to 4.1), the same number on the interposer, and the busiest functional VL carries more
  against the mean of the functional VLs (by 0.02 to 0.09, on 1.5 to 2.8): the rule shortens the way to the VL and loads the VLs less
  evenly. The loss does not grow with the number of routers that the rule moves: the rank correlation between that number and the
  latency effect of a pattern is -0.31 / -0.19 / +0.11 (64 patterns per size), and on 2x2 the patterns with at most three such
  routers lose more (LAT +13.5 %) than those with more (+10.6 %).
* **Against the best DeFT variant of six** (`report/summary.md`, section 3.3; the best of `DeFT_P`, `DeFT_B`, `DeFT_Dis`, `DeFT_Ran`,
  `DeFT_P_T` and `DeFT_B_T`, chosen per pattern, traffic model and metric; the 64 patterns of a size; the last two columns are the
  same comparison for `LaBFAR` and for `LaBFAR_T`; the twelve cells of share and size are in the report):

| size | share | metric | `LaBFAR_N`: both traffic models | uniform | hotspot | patterns behind | `LaBFAR`: both | `LaBFAR_T`: both |
|---|---|---|---|---|---|---|---|---|
| 2x2 | all shares | THR | +1.0 [+0.6, +1.4] | +2.0 [+1.4, +2.6] | +0.0 [-0.5, +0.6] | 20 of 64 | +1.4 [+1.0, +1.8] | +1.7 [+1.3, +2.1] |
| 2x2 | all shares | LAT | -1.1 [-3.1, +1.1] | -0.6 [-4.4, +3.3] | -1.5 [-2.4, -0.5] | 33 of 64 | -12.1 [-14.0, -10.1] | -12.2 [-14.1, -10.2] |
| 2x2 | all shares | P99 | +19.9 [+13.3, +26.9] | +43.9 [+29.4, +60.0] | -0.1 [-3.8, +3.9] | 49 of 64 | -20.4 [-23.8, -16.8] | -20.9 [-24.5, -17.2] |
| 3x3 | all shares | THR | +3.1 [+2.6, +3.7] | +4.7 [+3.7, +5.8] | +1.6 [+1.2, +1.9] | 5 of 64 | +3.4 [+2.8, +4.0] | +3.5 [+2.9, +4.0] |
| 3x3 | all shares | LAT | -10.0 [-11.6, -8.5] | -14.6 [-17.2, -11.9] | -5.3 [-6.1, -4.5] | 3 of 64 | -13.9 [-15.8, -11.9] | -14.0 [-15.9, -12.0] |
| 3x3 | all shares | P99 | -12.3 [-16.5, -7.9] | -15.6 [-23.2, -7.1] | -8.9 [-11.3, -6.5] | 16 of 64 | -27.3 [-31.4, -23.0] | -27.5 [-31.5, -23.3] |
| 4x4 | all shares | THR | +5.4 [+4.5, +6.3] | +8.6 [+6.9, +10.2] | +2.4 [+2.0, +2.8] | 3 of 64 | +5.5 [+4.6, +6.4] | +5.6 [+4.7, +6.5] |
| 4x4 | all shares | LAT | -15.2 [-17.0, -13.3] | -23.2 [-26.3, -20.0] | -6.3 [-7.6, -5.0] | 1 of 64 | -17.4 [-19.2, -15.4] | -17.4 [-19.3, -15.4] |
| 4x4 | all shares | P99 | -26.1 [-29.9, -22.1] | -39.8 [-45.6, -33.4] | -9.2 [-12.8, -5.5] | 3 of 64 | -33.9 [-38.2, -29.3] | -33.9 [-38.2, -29.3] |

  `LaBFAR_N` keeps most of the throughput lead of the design over the best variant (THR +1.0 / +3.1 / +5.4 %; the design has
  +1.7 / +3.5 / +5.6 %) and, on 3x3 and 4x4, most of the latency lead (LAT -10.0 and -15.2 %; the design -14.0 and -17.4 %). On 2x2
  the latency lead is gone: LAT -1.1 [-3.1, +1.1] % (the design: -12.2 %), higher than that of the best variant in 33 of the 64
  patterns, and P99 is 19.9 % higher (under uniform traffic +43.9 %, under hotspot traffic -0.1 %). In THR `LaBFAR_N` is behind the
  best variant in 20 / 5 / 3 of the 64 patterns. Under hotspot traffic alone, where two of the six references have a table for that
  traffic and `LaBFAR_N` has none, THR is +0.0 [-0.5, +0.6] / +1.6 [+1.2, +1.9] / +2.4 [+2.0, +2.8] %: level on 2x2 and ahead on 3x3
  and 4x4. Per share, with both traffic models together, THR of `LaBFAR_N` against the best variant is between -0.1 % (2x2 at 1/2)
  and +8.4 % (4x4 at 1/16), and its interval includes zero in two of the twelve cells (2x2 at 1/4 and 1/2).

### 4. `LaBFAR_T` against `LaBFAR`, THR and LAT at Lsat, per cell of Part E; the design against `DeFT_P_T`, `DeFT_B_T` and the best reference of seven in these cells

**The table for the traffic changes the main row in two of the eight cells, both on 2x2. Under tornado it takes 2.3 % of the
throughput and 23.4 % of the latency at the Lsat load; under randperm it gives 2.9 % more throughput and 7.0 % less latency. Under
hotspot on 2x2 the latency is 1.2 % lower and the interval of THR includes zero; in the other five cells (randperm on 3x3 and 4x4,
hotspot with the north VLs faulty on three sizes) THR moves by at most 0.6 % and LAT by at most 0.4 %. The design in these cells is `LaBFAR_T`. It is
behind the best reference in THR in the two 2x2 cells without hotspot (tornado -18.6 % against `DeFT_B_T`, randperm -8.2 % against
`RC`) and ahead in the other six, among them hotspot with the north VLs faulty on every size (THR +1.5 / +2.8 / +2.3 %, LAT -3.5 /
-5.2 / -4.2 % against the best of the six DeFT variants).**

* **The eight cells** (`report/summary.md`, section 4; ten seeds; the P99 rows are in the report):

| cell | size | metric | `LaBFAR_T` against `LaBFAR` | `LaBFAR_N` against `LaBFAR` | the design against `DeFT_P_T` | against `DeFT_B_T` | against the best reference | the best reference |
|---|---|---|---|---|---|---|---|---|
| hotspot | 2x2 | THR | -0.2 [-0.7, +0.4] | +0.0 [+0.0, +0.0] | +5.6 [+4.1, +7.1] | +2.7 [+1.6, +3.8] | +2.7 [+1.6, +3.8] | DeFT_B |
| hotspot | 2x2 | LAT | -1.2 [-1.8, -0.6] | +0.0 [+0.0, +0.0] | -6.6 [-8.2, -5.0] | -14.9 [-16.6, -13.2] | -6.6 [-8.2, -5.0] | DeFT_P_T |
| tornado | 2x2 | THR | -2.3 [-2.6, -1.9] | +0.0 [+0.0, +0.0] | -12.3 [-12.7, -12.0] | -18.6 [-18.9, -18.3] | -18.6 [-18.9, -18.3] | DeFT_B_T |
| tornado | 2x2 | LAT | -23.4 [-26.6, -20.0] | +0.0 [+0.0, +0.0] | +2.1 [+0.2, +4.1] | +23.1 [+21.8, +24.5] | +23.1 [+21.8, +24.5] | DeFT_B_T |
| randperm | 2x2 | THR | +2.9 [+2.4, +3.4] | +0.0 [+0.0, +0.0] | -1.1 [-1.6, -0.5] | +7.4 [+6.7, +8.1] | -8.2 [-8.7, -7.6] | RC |
| randperm | 2x2 | LAT | -7.0 [-8.3, -5.6] | +0.0 [+0.0, +0.0] | -33.9 [-40.2, -26.9] | -30.8 [-34.5, -26.9] | -15.2 [-17.5, -12.9] | MTR |
| hotspot+f | 2x2 | THR | -0.6 [-1.4, +0.2] | +0.1 [-0.5, +0.7] | +1.5 [+0.7, +2.3] | +3.7 [+2.8, +4.7] | +1.5 [+0.7, +2.3] | DeFT_P_T |
| hotspot+f | 2x2 | LAT | +0.4 [-0.4, +1.3] | +0.6 [-0.3, +1.5] | -3.5 [-4.1, -2.9] | -7.8 [-9.4, -6.2] | -3.5 [-4.1, -2.9] | DeFT_P_T |
| randperm | 3x3 | THR | +0.2 [-0.2, +0.6] | +0.0 [+0.0, +0.0] | +17.0 [+16.5, +17.6] | +18.7 [+18.2, +19.1] | +11.6 [+11.3, +11.9] | RC |
| randperm | 3x3 | LAT | +0.0 [-0.6, +0.6] | +0.0 [+0.0, +0.0] | -37.5 [-42.2, -32.4] | -46.2 [-49.3, -43.0] | -35.0 [-40.2, -29.3] | RC |
| hotspot+f | 3x3 | THR | -0.4 [-0.9, +0.1] | -0.3 [-0.9, +0.2] | +9.2 [+7.4, +11.0] | +3.3 [+2.2, +4.4] | +2.8 [+1.6, +4.0] | DeFT_B |
| hotspot+f | 3x3 | LAT | -0.3 [-0.9, +0.3] | -0.1 [-0.6, +0.3] | -6.8 [-7.4, -6.1] | -5.2 [-5.6, -4.7] | -5.2 [-5.6, -4.7] | DeFT_B_T |
| randperm | 4x4 | THR | +0.3 [-0.2, +0.7] | +0.0 [+0.0, +0.0] | +15.1 [+14.4, +15.8] | +12.2 [+11.8, +12.6] | +12.2 [+11.8, +12.6] | DeFT_B_T |
| randperm | 4x4 | LAT | -0.3 [-0.5, -0.1] | +0.0 [+0.0, +0.0] | -44.2 [-49.1, -38.9] | -43.7 [-47.6, -39.6] | -35.5 [-40.5, -30.1] | MTR |
| hotspot+f | 4x4 | THR | +0.3 [-0.2, +0.9] | +0.1 [-0.4, +0.6] | +11.9 [+9.7, +14.3] | +3.5 [+1.9, +5.1] | +2.3 [+0.5, +4.0] | DeFT_B |
| hotspot+f | 4x4 | LAT | -0.1 [-0.3, +0.2] | -0.3 [-0.5, -0.0] | -9.7 [-12.5, -6.8] | -4.2 [-4.5, -3.8] | -4.2 [-4.5, -3.8] | DeFT_B_T |

* **`LaBFAR_T` against `LaBFAR`.** Tornado on 2x2: THR -2.3 [-2.6, -1.9] %, LAT -23.4 [-26.6, -20.0] %, P99 -47.1 %. The table for
  tornado traffic trades a little of the largest accepted throughput for a later knee. Randperm on 2x2: THR +2.9 [+2.4, +3.4] %, LAT
  -7.0 [-8.3, -5.6] %. Hotspot on 2x2: THR -0.2 [-0.7, +0.4] %, LAT -1.2 [-1.8, -0.6] %, P99 -5.3 %. On 3x3 and 4x4, where the row reads
  only the exit VL of a table, no interval of THR excludes zero, and LAT changes by at most 0.3 %; its interval excludes zero in one
  cell (randperm on 4x4, -0.3 [-0.5, -0.1] %).
* **The design against `DeFT_P_T`.** Ahead in THR in six of the eight cells, by 1.5 to 17.0 %; behind under tornado on 2x2 (-12.3 %)
  and under randperm on 2x2 (-1.1 [-1.6, -0.5] %). LAT is lower in seven cells (by 3.5 to 44.2 %) and 2.1 [+0.2, +4.1] % higher under
  tornado on 2x2.
* **The design against `DeFT_B_T`.** Without faults: THR +2.7 % under hotspot on 2x2, -18.6 % under tornado on 2x2, +7.4 / +18.7 /
  +12.2 % under randperm; LAT -14.9 %, +23.1 % and -30.8 / -46.2 / -43.7 %. With the north VLs faulty under
  hotspot traffic (ten seeds; the runs of `DeFT_B_T` are those of part B2): THR +3.7 [+2.8, +4.7] / +3.3 [+2.2, +4.4] / +3.5 [+1.9,
  +5.1] %, LAT -7.8 / -5.2 / -4.2 %.
* **The design against the best reference** (of seven without faults, of the six DeFT variants with the north VLs faulty). Without
  faults: THR +2.7 % (hotspot on 2x2, `DeFT_B`), -18.6 % (tornado on 2x2, `DeFT_B_T`), -8.2 / +11.6 / +12.2 % (randperm; `RC`, `RC`,
  `DeFT_B_T`); LAT -6.6 %, +23.1 % and -15.2 / -35.0 / -35.5 %. With the north VLs faulty under hotspot traffic: THR +1.5 [+0.7,
  +2.3] / +2.8 [+1.6, +4.0] / +2.3 [+0.5, +4.0] % (`DeFT_P_T`, `DeFT_B`, `DeFT_B`), LAT -3.5 / -5.2 / -4.2 % (`DeFT_P_T`, `DeFT_B_T`,
  `DeFT_B_T`).
* **`LaBFAR_N` in these cells** is the main row without faults (gate A5). With the north VLs faulty under hotspot it is within 0.3 %
  of `LaBFAR` in THR and within 0.6 % in LAT on every size.

### 5. Six traffic models and three further models with the design: THR and LAT against DeFT with its own tables and against the best reference of seven

**The design is `LaBFAR_T`, and it is another row than `LaBFAR` in five of the 27 fault-free cells only, so the values of round 31
hardly move. Over the six traffic models: THR +4.9 / +12.6 / +11.2 % against `DeFT_P` with its own tables (round 31: the same) and
-0.8 / -1.1 / +3.9 % against the best reference of seven (-0.7 / -1.1 / +3.9); LAT -22.9 / -28.0 / -29.5 % and -8.4 / -4.2 / -11.0 %. Over
tornado, neighbour and randperm: THR -1.2 / +11.7 / +11.1 % against `DeFT_P_T` and -7.7 / +0.1 / +3.7 % against the best of seven
(round 31: -1.4 / +11.6 / +11.0 and -7.9 / +0.1 / +3.6). One value changes much: the latency on 2x2 over the three further models against
the best of seven is -1.4 % where it was +10.4 %, because the table for tornado traffic takes 23.4 % off the main row's latency there.
The throughput deficits of round 31 stay: 2x2 against the best of seven in both sets, 3x3 in the six.**

* **The two sets** (`report/summary.md`, section 5; ten seeds; `LaBFAR_N` is the main row without faults, gate A5):

| traffic models | row | THR: against `DeFT_P_T` | against the best of seven | LAT: against `DeFT_P_T` | against the best of seven |
|---|---|---|---|---|---|
| the six of round 25 | `LaBFAR` | +4.9 [+4.7, +5.1] / +12.6 [+12.1, +13.1] / +11.2 [+10.7, +11.7] | -0.7 [-1.0, -0.5] / -1.1 [-1.3, -0.8] / +3.9 [+3.6, +4.2] | -22.7 [-25.7, -19.6] / -28.0 [-29.7, -26.3] / -29.5 [-32.4, -26.4] | -8.2 [-10.1, -6.3] / -4.2 [-4.8, -3.5] / -11.0 [-12.5, -9.4] |
| the six of round 25 | `LaBFAR_T` (the design) | +4.9 [+4.6, +5.2] / +12.6 [+12.1, +13.1] / +11.2 [+10.7, +11.7] | -0.8 [-1.0, -0.5] / -1.1 [-1.3, -0.8] / +3.9 [+3.6, +4.2] | -22.9 [-25.9, -19.8] / -28.0 [-29.7, -26.3] / -29.5 [-32.4, -26.4] | -8.4 [-10.2, -6.5] / -4.2 [-4.8, -3.5] / -11.0 [-12.5, -9.4] |
| the six of round 25 | `LaBFAR_N` | +4.9 [+4.7, +5.1] / +12.6 [+12.1, +13.1] / +11.2 [+10.7, +11.7] | -0.7 [-1.0, -0.5] / -1.1 [-1.3, -0.8] / +3.9 [+3.6, +4.2] | -22.7 [-25.7, -19.6] / -28.0 [-29.7, -26.3] / -29.5 [-32.4, -26.4] | -8.2 [-10.1, -6.3] / -4.2 [-4.8, -3.5] / -11.0 [-12.5, -9.4] |
| tornado, neighbour, randperm | `LaBFAR` | -1.4 [-1.6, -1.1] / +11.6 [+11.4, +11.9] / +11.0 [+10.4, +11.7] | -7.9 [-8.2, -7.6] / +0.1 [-0.1, +0.3] / +3.6 [+3.3, +3.9] | -11.8 [-15.0, -8.6] / -35.7 [-38.3, -33.1] / -31.5 [-34.4, -28.6] | +10.4 [+8.0, +12.9] / -12.6 [-15.2, -9.9] / -14.3 [-16.6, -11.9] |
| tornado, neighbour, randperm | `LaBFAR_T` (the design) | -1.2 [-1.4, -1.0] / +11.7 [+11.4, +12.0] / +11.1 [+10.6, +11.7] | -7.7 [-8.0, -7.5] / +0.1 [-0.1, +0.3] / +3.7 [+3.5, +3.9] | -21.3 [-24.0, -18.4] / -35.7 [-38.3, -33.1] / -31.6 [-34.4, -28.7] | -1.4 [-2.7, -0.1] / -12.6 [-15.2, -9.9] / -14.4 [-16.7, -11.9] |
| tornado, neighbour, randperm | `LaBFAR_N` | -1.4 [-1.6, -1.1] / +11.6 [+11.4, +11.9] / +11.0 [+10.4, +11.7] | -7.9 [-8.2, -7.6] / +0.1 [-0.1, +0.3] / +3.6 [+3.3, +3.9] | -11.8 [-15.0, -8.6] / -35.7 [-38.3, -33.1] / -31.5 [-34.4, -28.6] | +10.4 [+8.0, +12.9] / -12.6 [-15.2, -9.9] / -14.3 [-16.6, -11.9] |

  Among the six traffic models `LaBFAR_T` has runs of its own in one cell of 18 (2x2 hotspot), among the three further models in four of
  nine (2x2 tornado, randperm on three sizes).
* **Per traffic model:**

| traffic model | THR: against `DeFT_P_T` | against `DeFT_B_T` | against the best of seven | LAT: against `DeFT_P_T` | against the best of seven | the best of seven in THR |
|---|---|---|---|---|---|---|
| uniform | +6.0 [+5.4, +6.5] / +15.4 [+14.5, +16.4] / +18.4 [+17.9, +18.9] | +10.2 [+9.3, +11.1] / +12.9 [+12.4, +13.4] / +20.3 [+19.7, +20.9] | -1.4 [-2.1, -0.7] / +10.0 [+9.4, +10.7] / +13.2 [+12.3, +14.2] | -18.0 [-22.3, -13.4] / -40.0 [-44.0, -35.7] / -31.1 [-36.0, -25.7] | +0.8 [-1.9, +3.7] / -16.7 [-20.1, -13.2] / -11.2 [-12.8, -9.5] | RC, RC, MTR |
| localized | +1.5 [+0.8, +2.1] / +8.6 [+7.8, +9.4] / +12.2 [+11.6, +12.8] | +11.5 [+10.8, +12.2] / +14.3 [+13.0, +15.5] / +18.5 [+17.7, +19.2] | -7.6 [-8.3, -7.0] / +0.7 [-0.1, +1.5] / +5.5 [+4.7, +6.4] | -13.4 [-16.1, -10.7] / -35.5 [-40.7, -29.8] / -30.1 [-34.4, -25.7] | +8.4 [+6.8, +10.1] / -4.4 [-6.7, -2.0] / -4.7 [-6.2, -3.2] | RC, RC, RC |
| hotspot | +5.6 [+4.1, +7.1] / +12.3 [+11.0, +13.7] / +18.9 [+15.4, +22.5] | +2.7 [+1.6, +3.8] / +2.2 [+1.0, +3.4] / +2.6 [+0.9, +4.3] | +2.7 [+1.6, +3.8] / +2.2 [+1.0, +3.4] / +2.4 [+0.8, +4.1] | -6.6 [-8.2, -5.0] / -21.4 [-28.2, -14.0] / -30.1 [-40.2, -18.2] | -6.6 [-8.2, -5.0] / -5.2 [-5.6, -4.8] / -4.7 [-5.0, -4.5] | DeFT_B, DeFT_B_T, DeFT_B |
| chipperm | +10.0 [+9.5, +10.4] / +34.8 [+33.4, +36.2] / +8.7 [+8.2, +9.1] | +4.2 [+4.0, +4.5] / -17.1 [-17.4, -16.9] / +0.6 [+0.5, +0.8] | +4.2 [+4.0, +4.5] / -17.1 [-17.4, -16.9] / +0.6 [+0.5, +0.8] | -36.2 [-41.3, -30.7] / -33.4 [-37.3, -29.2] / -21.4 [-24.2, -18.6] | -25.9 [-28.4, -23.3] / +4.1 [+3.7, +4.5] / -14.3 [-15.7, -13.0] | DeFT_B_T, DeFT_B_T, DeFT_B_T |
| chiptrans | +3.3 [+2.9, +3.8] / +6.0 [+5.8, +6.2] / +7.2 [+6.9, +7.4] | +1.5 [+1.3, +1.6] / +1.6 [+1.3, +1.9] / +2.1 [+1.9, +2.2] | +1.5 [+1.3, +1.6] / +1.6 [+1.3, +1.9] / +2.1 [+1.9, +2.2] | -30.6 [-36.2, -24.3] / -16.5 [-20.2, -12.6] / -52.1 [-54.4, -49.6] | -22.1 [-24.2, -20.0] / -11.2 [-12.4, -10.0] / -36.7 [-40.4, -32.8] | DeFT_B_T, DeFT_B_T, DeFT_B_T |
| movinghot | +3.1 [+2.1, +4.2] / +1.3 [-0.2, +2.9] / +2.7 [+1.8, +3.5] | +15.6 [+14.0, +17.3] / +8.4 [+7.0, +9.8] / +13.3 [+11.1, +15.5] | -3.5 [-4.6, -2.4] / -1.8 [-2.8, -0.7] / +0.2 [-1.2, +1.7] | -28.3 [-32.6, -23.6] / -17.8 [-25.4, -9.5] / -2.9 [-6.9, +1.3] | +0.2 [-7.9, +9.0] / +11.1 [+6.3, +16.1] / +14.1 [+7.0, +21.6] | MTR, MTR, MTR |
| tornado | -12.3 [-12.7, -12.0] / +9.9 [+9.6, +10.1] / +3.2 [+3.0, +3.4] | -18.6 [-18.9, -18.3] / -11.6 [-11.8, -11.3] / -5.7 [-5.8, -5.6] | -18.6 [-18.9, -18.3] / -11.6 [-11.8, -11.3] / -5.7 [-5.8, -5.6] | +2.1 [+0.2, +4.1] / -43.5 [-47.5, -39.3] / -12.2 [-15.1, -9.1] | +23.1 [+21.8, +24.5] / +14.4 [+13.5, +15.3] / +12.5 [+11.5, +13.6] | DeFT_B_T, DeFT_B_T, DeFT_B_T |
| neighbour | +11.3 [+10.9, +11.6] / +8.4 [+7.3, +9.4] / +15.6 [+14.1, +17.0] | +6.5 [+6.0, +7.0] / +1.7 [+1.2, +2.2] / +5.3 [+5.0, +5.7] | +5.1 [+4.3, +5.8] / +1.7 [+1.2, +2.2] / +5.3 [+5.0, +5.7] | -27.7 [-31.1, -24.1] / -24.9 [-27.4, -22.2] / -34.7 [-39.4, -29.6] | -8.2 [-10.9, -5.3] / -10.3 [-12.6, -7.9] / -13.4 [-15.2, -11.7] | RC, DeFT_B_T, DeFT_B_T |
| randperm | -1.1 [-1.6, -0.5] / +17.0 [+16.5, +17.6] / +15.1 [+14.4, +15.8] | +7.4 [+6.7, +8.1] / +18.7 [+18.2, +19.1] / +12.2 [+11.8, +12.6] | -8.2 [-8.7, -7.6] / +11.6 [+11.3, +11.9] / +12.2 [+11.8, +12.6] | -33.9 [-40.2, -26.9] / -37.5 [-42.2, -32.4] / -44.2 [-49.1, -38.9] | -15.2 [-17.5, -12.9] / -35.0 [-40.2, -29.3] / -35.5 [-40.5, -30.1] | RC, RC, DeFT_B_T |

* **Where the design is behind the best of seven in THR:** on 2x2 under uniform (-1.4 %), localized (-7.6 %), movinghot (-3.5 %),
  tornado (-18.6 %) and randperm (-8.2 %); on 3x3 under chipperm (-17.1 %), movinghot (-1.8 %) and tornado (-11.6 %); on 4x4 under
  tornado (-5.7 %). That is 9 of 27 cells, the same nine as with `LaBFAR`. In the cells with `RC` or `MTR` as the best reference the
  comparison is against a row with larger routers at this buffer size; answer 6 has the comparison at equal router area.
* **What the table for the traffic changes in this answer:** under tornado on 2x2 the design has 2.3 % less throughput than `LaBFAR`
  and 23.4 % less latency at the Lsat load, so it is 18.6 % behind `DeFT_B_T` in THR (`LaBFAR`: 16.7 %) and 23.1 % above it in LAT
  (`LaBFAR`: 60.7 %). Under randperm on 2x2 it gains 2.9 % and is 8.2 % behind `RC`; against `DeFT_B_T` it is 7.4 % ahead there
  (`LaBFAR`: 4.4 %).

### 6. Equal router area: the design against the best of the six references with 7-flit buffers, six traffic models, per size; the same per traffic model

**With tables for the traffic the references with 7-flit buffers are ahead of the design on 2x2 and 3x3 and level with it on 4x4: THR
-3.6 [-3.8, -3.4] / -4.2 [-4.8, -3.7] / -0.2 [-0.5, +0.1] % over the six traffic models (with the tables for uniform traffic, the best of
four: -3.5 / +3.2 / +1.3 %). The lead that the main row had on 3x3 and 4x4 at equal router area is gone. The change is `DeFT_B_T_i7`
under the chiplet patterns: the table for the traffic gives `DeFT_B_i7` 68.5 / 52.9 / 109.6 % more throughput under chipperm and 14.5 /
37.1 / 54.6 % under chiptrans, and it is the best of the six in all six cells. The design is 17.6 % behind it under chipperm on 3x3 and
1.6 % on 4x4, and its lead under chiptrans falls to 1.0 / 0.2 / 0.2 %. Per traffic model the design is ahead in 9 of the 18 cells and
behind in 9. The latency at the Lsat load is +0.8 / +2.5 / -0.1 % against the best of six (against the best of four: -0.7 / -1.6 /
-2.4 %).**

* **The six traffic models together** (`report/summary.md`, section 6; ten seeds; these are tests 25 to 27 of Family 32, answer 9):

| traffic models | row | THR: against the best of six | against the best of four | LAT: against the best of six | against the best of four |
|---|---|---|---|---|---|
| the six of round 25 | `LaBFAR` | -3.6 [-3.8, -3.4] / -4.2 [-4.8, -3.7] / -0.2 [-0.5, +0.1] | -3.5 [-3.7, -3.2] / +3.2 [+2.7, +3.8] / +1.3 [+0.9, +1.6] | +1.0 [-1.4, +3.5] / +2.5 [+1.6, +3.3] / -0.1 [-0.9, +0.8] | -0.5 [-2.7, +1.8] / -1.6 [-2.5, -0.7] / -2.4 [-3.9, -0.9] |
| the six of round 25 | `LaBFAR_T` (the design) | -3.6 [-3.8, -3.4] / -4.2 [-4.8, -3.7] / -0.2 [-0.5, +0.1] | -3.5 [-3.8, -3.2] / +3.2 [+2.7, +3.8] / +1.3 [+0.9, +1.6] | +0.8 [-1.5, +3.2] / +2.5 [+1.6, +3.3] / -0.1 [-0.9, +0.8] | -0.7 [-2.8, +1.6] / -1.6 [-2.5, -0.7] / -2.4 [-3.9, -0.9] |
| the six of round 25 | `LaBFAR_N` | -3.6 [-3.8, -3.4] / -4.2 [-4.8, -3.7] / -0.2 [-0.5, +0.1] | -3.5 [-3.7, -3.2] / +3.2 [+2.7, +3.8] / +1.3 [+0.9, +1.6] | +1.0 [-1.4, +3.5] / +2.5 [+1.6, +3.3] / -0.1 [-0.9, +0.8] | -0.5 [-2.7, +1.8] / -1.6 [-2.5, -0.7] / -2.4 [-3.9, -0.9] |

* **Per traffic model, the design:**

| traffic model | THR: against the best of six | against the best of four | LAT: against the best of six | the best of six in THR |
|---|---|---|---|---|
| uniform | -6.9 [-7.5, -6.3] / +2.8 [+1.6, +3.9] / +4.5 [+3.8, +5.2] | -6.9 [-7.5, -6.3] / +2.8 [+1.6, +3.9] / +4.5 [+3.8, +5.2] | +5.4 [+3.8, +7.0] / -5.1 [-6.8, -3.4] / -3.9 [-4.6, -3.2] | RC_i7, RC_i7, MTR_i7 |
| localized | -12.7 [-13.3, -12.1] / -5.5 [-6.4, -4.6] / -2.1 [-2.6, -1.6] | -12.7 [-13.3, -12.1] / -5.5 [-6.4, -4.6] / -2.1 [-2.6, -1.6] | +11.5 [+10.6, +12.3] / +6.3 [+4.8, +7.7] / +2.0 [+1.2, +2.9] | RC_i7, RC_i7, RC_i7 |
| hotspot | +1.8 [+1.0, +2.6] / +1.4 [+0.2, +2.7] / +1.5 [+0.4, +2.5] | +1.8 [+1.0, +2.6] / +1.4 [+0.2, +2.7] / +1.6 [+0.6, +2.6] | -3.4 [-4.3, -2.5] / -5.1 [-5.5, -4.7] / -4.7 [-5.0, -4.4] | DeFT_B_i7, DeFT_B_i7, DeFT_B_T_i7 |
| chipperm | +2.2 [+1.9, +2.5] / -17.6 [-18.1, -17.2] / -1.6 [-1.9, -1.4] | +2.9 [+2.4, +3.5] / +25.9 [+25.0, +26.9] / +3.2 [+2.8, +3.6] | -11.7 [-14.7, -8.7] / +4.3 [+3.9, +4.7] / -3.3 [-4.3, -2.3] | DeFT_B_T_i7, DeFT_B_T_i7, DeFT_B_T_i7 |
| chiptrans | +1.0 [+0.8, +1.1] / +0.2 [-0.0, +0.4] / +0.2 [+0.1, +0.3] | +1.1 [+0.9, +1.3] / +3.0 [+2.5, +3.4] / +4.1 [+4.0, +4.3] | -11.1 [-15.1, -7.0] / -4.3 [-6.2, -2.4] / -22.1 [-26.1, -17.9] | DeFT_B_T_i7, DeFT_B_T_i7, DeFT_B_T_i7 |
| movinghot | -6.1 [-7.2, -4.9] / -5.0 [-7.0, -3.1] / -3.4 [-4.5, -2.3] | -6.1 [-7.2, -4.9] / -5.0 [-7.0, -3.1] / -3.4 [-4.5, -2.3] | +17.9 [+8.6, +27.9] / +21.2 [+16.8, +25.8] / +41.7 [+36.2, +47.4] | MTR_i7, RC_i7, RC_i7 |

  Ahead: under hotspot on every size (+1.8 / +1.4 / +1.5 %), under chiptrans on every size (+1.0 / +0.2 / +0.2 %; on 3x3 the interval
  reaches zero), under uniform traffic on 3x3 and 4x4 (+2.8 and +4.5 %) and under chipperm on 2x2 (+2.2 %). Behind: under localized
  (-12.7 / -5.5 / -2.1 %) and movinghot (-6.1 / -5.0 / -3.4 %) on every size, under uniform traffic on 2x2 (-6.9 %) and under chipperm on
  3x3 and 4x4 (-17.6 and -1.6 %). Against the best of four the design was ahead under chipperm and chiptrans on every size (+2.9 /
  +25.9 / +3.2 % and +1.1 / +3.0 / +4.1 %).
* **What the table for the traffic gives a reference with 7-flit buffers:**

| row | traffic model | size | THR against the row with the table for uniform traffic | LAT | P99 | the design against it: THR | LAT |
|---|---|---|---|---|---|---|---|
| `DeFT_P_T_i7` | hotspot | 2x2 | +14.1 [+12.6, +15.5] | -47.4 [-56.1, -36.9] | -69.3 [-75.7, -61.1] | +5.3 [+3.9, +6.7] | -3.4 [-4.3, -2.5] |
| `DeFT_P_T_i7` | hotspot | 3x3 | +8.4 [+7.3, +9.5] | -34.2 [-43.0, -24.0] | -62.0 [-71.9, -48.6] | +10.5 [+8.8, +12.2] | -16.3 [-21.2, -11.2] |
| `DeFT_P_T_i7` | hotspot | 4x4 | +5.2 [+4.3, +6.3] | -22.7 [-29.5, -15.2] | -49.5 [-57.6, -39.9] | +15.3 [+12.1, +18.5] | -23.4 [-29.6, -16.7] |
| `DeFT_B_T_i7` | hotspot | 3x3 | -0.2 [-1.3, +1.0] | +0.5 [+0.0, +0.9] | +5.9 [+3.0, +8.9] | +1.6 [+0.7, +2.6] | -5.6 [-6.1, -5.0] |
| `DeFT_B_T_i7` | hotspot | 4x4 | +0.1 [-0.5, +0.8] | -0.0 [-0.3, +0.2] | +0.1 [-1.7, +1.9] | +1.5 [+0.4, +2.5] | -4.7 [-5.0, -4.4] |
| `DeFT_B_T_i7` | chipperm | 2x2 | +68.5 [+67.8, +69.2] | -91.0 [-91.4, -90.5] | -94.7 [-95.1, -94.2] | +2.2 [+1.9, +2.5] | -20.6 [-22.1, -19.0] |
| `DeFT_B_T_i7` | chipperm | 3x3 | +52.9 [+51.8, +53.9] | -68.3 [-72.2, -63.8] | -93.8 [-94.7, -92.8] | -17.6 [-18.1, -17.2] | +4.3 [+3.9, +4.7] |
| `DeFT_B_T_i7` | chipperm | 4x4 | +109.6 [+108.0, +111.1] | -89.2 [-89.5, -88.8] | -94.4 [-94.7, -94.1] | -1.6 [-1.9, -1.4] | -10.8 [-11.9, -9.7] |
| `DeFT_B_T_i7` | chiptrans | 2x2 | +14.5 [+14.1, +14.8] | -86.6 [-87.3, -85.9] | -94.7 [-95.1, -94.2] | +1.0 [+0.8, +1.1] | -18.7 [-20.5, -16.8] |
| `DeFT_B_T_i7` | chiptrans | 3x3 | +37.1 [+36.6, +37.7] | -86.0 [-86.7, -85.3] | -94.3 [-94.6, -94.0] | +0.2 [-0.0, +0.4] | -7.8 [-8.6, -6.9] |
| `DeFT_B_T_i7` | chiptrans | 4x4 | +54.6 [+53.8, +55.4] | -83.4 [-84.5, -82.2] | -89.6 [-91.1, -87.8] | +0.2 [+0.1, +0.3] | -22.1 [-26.1, -17.9] |

  The rises are close to those of round 31 for the rows with the buffers of the paper (`DeFT_P_T` under hotspot +14.7 / +8.2 / +4.6 %,
  `DeFT_B_T` under chipperm +68.6 / +51.2 / +109.5 % and under chiptrans +14.3 / +36.4 / +52.4 %). Under hotspot `DeFT_P_T_i7` does not
  become the best of the six in THR: `DeFT_B_i7` on 2x2 and 3x3 and `DeFT_B_T_i7` on 4x4 stay above it, and the design keeps +1.8 /
  +1.4 / +1.5 %.
* **Latency.** Over the six traffic models LAT is +0.8 [-1.5, +3.2] / +2.5 [+1.6, +3.3] / -0.1 [-0.9, +0.8] % against the best of six.
  Under movinghot the design has +17.9 / +21.2 / +41.7 %; no `_T` row was run there, so the best of six is one of the four of round 30.

### 7. Loads up to 4 x Lsat: the values of answer 5 with eleven loads in place of nine

**Over the six traffic models the values hold: THR +4.6 / +12.0 / +10.4 % against `DeFT_P` with its own tables with eleven loads (nine:
+4.9 / +12.6 / +11.2) and -1.4 / -0.8 / +3.9 % against the best of seven (-0.8 / -1.1 / +3.9). Over tornado, neighbour and randperm the
comparison with the best of seven gets worse on every size: -9.9 / -1.9 / +2.3 % with eleven loads (-7.7 / +0.1 / +3.7 with nine);
against `DeFT_P_T` it is -0.4 / +11.2 / +10.4 % (-1.2 / +11.7 / +11.1). The move comes mostly from randperm, where the best reference
gains more beyond 2.4 x Lsat than the design does: -8.2 / +11.6 / +12.2 % with nine loads, -12.9 / +5.1 / +7.8 % with eleven.**

* **The two sets** (`report/summary.md`, section 7; ten seeds; the highest load 2.4 x Lsat is the ladder of nine loads, 3.0 x Lsat
  ten loads, 4.0 x Lsat eleven; the best reference is chosen again for each highest load):

| traffic models | row | against | highest load 2.4 x Lsat | 3.0 x Lsat | 4.0 x Lsat |
|---|---|---|---|---|---|
| the six of round 25 | `LaBFAR_T` (the design) | `DeFT_P_T` | +4.9 [+4.6, +5.2] / +12.6 [+12.1, +13.1] / +11.2 [+10.7, +11.7] | +4.6 [+4.3, +4.9] / +12.5 [+12.2, +12.9] / +10.8 [+10.4, +11.3] | +4.6 [+4.3, +4.9] / +12.0 [+11.4, +12.6] / +10.4 [+9.9, +10.9] |
| the six of round 25 | `LaBFAR_T` (the design) | the best of seven | -0.8 [-1.0, -0.5] / -1.1 [-1.3, -0.8] / +3.9 [+3.6, +4.2] | -1.1 [-1.4, -0.9] / -1.0 [-1.4, -0.6] / +3.9 [+3.4, +4.5] | -1.4 [-1.7, -1.1] / -0.8 [-1.4, -0.3] / +3.9 [+3.4, +4.3] |
| tornado, neighbour, randperm | `LaBFAR_T` (the design) | `DeFT_P_T` | -1.2 [-1.4, -1.0] / +11.7 [+11.4, +12.0] / +11.1 [+10.6, +11.7] | -1.1 [-1.4, -0.8] / +11.6 [+11.2, +11.9] / +10.8 [+10.5, +11.1] | -0.4 [-0.6, -0.2] / +11.2 [+10.9, +11.6] / +10.4 [+10.1, +10.8] |
| tornado, neighbour, randperm | `LaBFAR_T` (the design) | the best of seven | -7.7 [-8.0, -7.5] / +0.1 [-0.1, +0.3] / +3.7 [+3.5, +3.9] | -9.0 [-9.3, -8.7] / -0.9 [-1.1, -0.7] / +3.2 [+3.0, +3.5] | -9.9 [-10.2, -9.7] / -1.9 [-2.2, -1.6] / +2.3 [+2.1, +2.6] |

  For this answer `DeFT_P_T` was run at the two loads in 7 cells, `DeFT_B_T` in 17 and `LaBFAR_T` in 5 (Part D, 580 runs); the loads of
  the other rows are those of round 30. No cell of a `_T` row is without its two loads.
* **Per traffic model, the design against the best of seven:**

| traffic model | highest load 2.4 x Lsat | 3.0 x Lsat | 4.0 x Lsat |
|---|---|---|---|
| uniform | -1.4 [-2.1, -0.7] / +10.0 [+9.4, +10.7] / +13.2 [+12.3, +14.2] | -1.6 [-2.3, -0.9] / +9.8 [+9.1, +10.5] / +12.8 [+11.9, +13.7] | -1.8 [-2.4, -1.2] / +9.7 [+8.8, +10.6] / +12.3 [+11.7, +12.9] |
| localized | -7.6 [-8.3, -7.0] / +0.7 [-0.1, +1.5] / +5.5 [+4.7, +6.4] | -7.8 [-8.6, -7.0] / +0.6 [-0.2, +1.5] / +5.5 [+4.7, +6.4] | -7.8 [-8.6, -7.1] / +0.6 [-0.3, +1.5] / +5.3 [+4.7, +6.0] |
| hotspot | +2.7 [+1.6, +3.8] / +2.2 [+1.0, +3.4] / +2.4 [+0.8, +4.1] | +2.8 [+1.8, +3.8] / +2.5 [+1.1, +3.8] / +2.6 [+0.8, +4.4] | +3.0 [+1.9, +4.1] / +2.3 [+0.8, +3.7] / +2.6 [+0.7, +4.5] |
| chipperm | +4.2 [+4.0, +4.5] / -17.1 [-17.4, -16.9] / +0.6 [+0.5, +0.8] | +4.3 [+4.0, +4.5] / -16.6 [-16.8, -16.4] / +0.7 [+0.5, +0.9] | +4.3 [+4.0, +4.5] / -15.9 [-16.1, -15.7] / +0.7 [+0.5, +0.8] |
| chiptrans | +1.5 [+1.3, +1.6] / +1.6 [+1.3, +1.9] / +2.1 [+1.9, +2.2] | -0.3 [-0.7, +0.2] / +1.9 [+1.6, +2.1] / +2.2 [+2.1, +2.4] | -1.6 [-2.1, -1.2] / +1.6 [+1.4, +1.8] / +2.0 [+1.9, +2.1] |
| movinghot | -3.5 [-4.6, -2.4] / -1.8 [-2.8, -0.7] / +0.2 [-1.2, +1.7] | -3.8 [-5.0, -2.5] / -2.2 [-3.1, -1.2] / +0.2 [-1.7, +2.2] | -3.8 [-5.0, -2.5] / -1.6 [-3.1, +0.0] / +0.9 [-1.1, +2.9] |
| tornado | -18.6 [-18.9, -18.3] / -11.6 [-11.8, -11.3] / -5.7 [-5.8, -5.6] | -19.3 [-19.5, -19.0] / -11.9 [-12.1, -11.7] / -5.8 [-5.9, -5.7] | -20.2 [-20.6, -19.8] / -11.9 [-12.1, -11.8] / -5.8 [-5.9, -5.7] |
| neighbour | +5.1 [+4.3, +5.8] / +1.7 [+1.2, +2.2] / +5.3 [+5.0, +5.7] | +5.1 [+4.3, +5.8] / +1.8 [+1.4, +2.2] / +5.4 [+5.2, +5.7] | +5.1 [+4.5, +5.8] / +2.0 [+1.3, +2.7] / +5.5 [+5.2, +5.8] |
| randperm | -8.2 [-8.7, -7.6] / +11.6 [+11.3, +11.9] / +12.2 [+11.8, +12.6] | -11.1 [-11.6, -10.7] / +8.5 [+8.2, +8.9] / +10.8 [+10.4, +11.2] | -12.9 [-13.4, -12.4] / +5.1 [+4.6, +5.6] / +7.8 [+7.1, +8.5] |

* **What changes by more than one point between nine and eleven loads:** randperm on every size (-4.7 / -6.5 / -4.4 points),
  chiptrans on 2x2 (+1.5 to -1.6 %; the sign changes), tornado on 2x2 (-18.6 to -20.2 %) and chipperm on 3x3 (-17.1 to -15.9 %, in favour
  of the design). Every other cell moves by less than one point.
* **Next to round 30** (the same loads, the references with the tables for uniform traffic, the best of five): with eleven loads the
  main row had -0.9 / +6.0 / +6.0 % over the six traffic models and -7.5 / +4.5 / +4.9 % over the three further ones. With the `_T` rows
  among the references that is -1.4 / -0.8 / +3.9 % and -9.9 / -1.9 / +2.3 %.

### 8. Faults, hotspot traffic: `DeFT_P_T` against `DeFT_P`, `DeFT_B_T` against `DeFT_B`, `LaBFAR_T` against `LaBFAR`, per share and size; the design against `DeFT_P_T` and against the best variant of six

**Under the 192 fault patterns with hotspot traffic the table for the traffic gives `DeFT_P` 16.9 / 10.9 / 6.3 % more throughput and
takes 41 to 51 % of its latency at the Lsat load; it gives `DeFT_B` 0.6 / 0.2 / 0.1 % and the main row 0.6 / 0.1 / 0.1 %. The design
stays ahead of `DeFT_P_T` on every size (THR +2.0 / +6.7 / +10.8 %, LAT -4.2 / -17.4 / -22.9 %) and ahead of the best variant of six
(THR +1.0 / +2.0 / +2.6 %, LAT -3.2 / -5.6 / -6.5 %). Against the best of the four variants with tables for uniform traffic it has
+2.7 / +2.6 / +3.0 % and -9.3 / -7.2 / -7.2 %: with the two `_T` rows among the references the throughput lead under hotspot traffic is
smaller by 1.7 points on 2x2 and by 0.6 and 0.4 points on 3x3 and 4x4, and in one of the twelve cells of share and size, 2x2 with half
of the VLs faulty, the design is behind the best variant by the point estimate (THR -0.3 [-0.8, +0.1] %).**

* **What the table for hotspot traffic gives each row** (`report/summary.md`, section 8; 16 patterns per share and size, hotspot
  traffic only, unit = pattern; "run in" = the patterns in which the table for hotspot traffic differs in a key with demand that the
  row reads; in the other patterns the `_T` row is the stored row and its log ratio is 0):

| size | share | `DeFT_P_T` run in | THR against `DeFT_P` | LAT | `DeFT_B_T` run in | THR against `DeFT_B` | LAT | `LaBFAR_T` run in | THR against `LaBFAR` | LAT |
|---|---|---|---|---|---|---|---|---|---|---|
| 2x2 | 1/16 | 16 of 16 | +19.8 [+17.2, +22.4] | -56.8 [-62.0, -51.0] | 9 of 16 | +0.7 [-0.2, +1.5] | -0.0 [-0.9, +0.8] | 16 of 16 | +0.6 [-0.4, +1.5] | -0.7 [-1.3, -0.1] |
| 2x2 | 2/16 | 16 of 16 | +21.4 [+19.0, +23.9] | -59.5 [-64.7, -53.5] | 13 of 16 | +0.8 [-0.2, +1.9] | -0.2 [-0.8, +0.5] | 16 of 16 | +1.0 [-0.2, +2.2] | -0.3 [-1.1, +0.4] |
| 2x2 | 4/16 | 16 of 16 | +21.6 [+19.8, +23.5] | -55.5 [-61.1, -49.2] | 16 of 16 | +0.8 [-0.1, +1.7] | -1.1 [-2.1, +0.0] | 16 of 16 | +1.1 [+0.2, +2.0] | -0.4 [-0.9, +0.1] |
| 2x2 | 8/16 | 16 of 16 | +5.7 [+1.6, +9.9] | -24.1 [-40.2, -3.8] | 14 of 16 | -0.1 [-0.3, +0.2] | -2.5 [-4.5, -0.5] | 16 of 16 | -0.1 [-0.5, +0.2] | +0.7 [-1.2, +2.6] |
| 2x2 | all shares | 64 of 64 | +16.9 [+14.8, +19.2] | -50.7 [-55.4, -45.6] | 52 of 64 | +0.6 [+0.2, +0.9] | -0.9 [-1.6, -0.3] | 64 of 64 | +0.6 [+0.2, +1.1] | -0.2 [-0.7, +0.3] |
| 3x3 | 1/16 | 16 of 16 | +9.9 [+7.9, +11.9] | -53.0 [-57.7, -47.6] | 16 of 16 | +0.1 [-0.3, +0.7] | -0.1 [-0.5, +0.2] | 7 of 16 | +0.1 [-0.3, +0.5] | -0.1 [-0.3, +0.1] |
| 3x3 | 2/16 | 16 of 16 | +10.7 [+8.5, +12.9] | -50.2 [-55.3, -44.5] | 16 of 16 | +0.1 [-0.4, +0.7] | -0.2 [-0.7, +0.3] | 6 of 16 | -0.0 [-0.3, +0.3] | -0.1 [-0.4, +0.2] |
| 3x3 | 4/16 | 16 of 16 | +13.8 [+9.8, +17.9] | -52.1 [-60.9, -41.2] | 16 of 16 | +0.4 [-0.1, +1.0] | -0.1 [-1.1, +1.0] | 15 of 16 | +0.2 [-0.2, +0.6] | -0.1 [-1.6, +1.4] |
| 3x3 | 8/16 | 16 of 16 | +9.4 [+4.1, +15.1] | -38.3 [-52.0, -20.6] | 16 of 16 | +0.2 [-0.3, +0.7] | -0.0 [-1.9, +1.8] | 9 of 16 | +0.2 [-0.2, +0.5] | -0.4 [-1.6, +0.8] |
| 3x3 | all shares | 64 of 64 | +10.9 [+9.2, +12.7] | -48.7 [-52.9, -44.1] | 64 of 64 | +0.2 [-0.0, +0.5] | -0.1 [-0.6, +0.4] | 37 of 64 | +0.1 [-0.1, +0.3] | -0.2 [-0.6, +0.3] |
| 4x4 | 1/16 | 16 of 16 | +5.5 [+3.8, +7.2] | -43.8 [-47.3, -40.1] | 16 of 16 | -0.1 [-0.7, +0.5] | -0.2 [-0.8, +0.4] | 3 of 16 | -0.0 [-0.1, +0.0] | -0.1 [-0.2, +0.0] |
| 4x4 | 2/16 | 16 of 16 | +7.5 [+6.0, +9.1] | -46.6 [-51.0, -41.7] | 16 of 16 | +0.1 [-0.3, +0.5] | +0.4 [-0.7, +1.5] | 11 of 16 | +0.2 [+0.0, +0.5] | -0.1 [-0.3, +0.1] |
| 4x4 | 4/16 | 16 of 16 | +8.7 [+5.8, +11.7] | -46.7 [-53.6, -38.8] | 16 of 16 | +0.3 [-0.1, +0.7] | -0.9 [-2.5, +0.8] | 11 of 16 | +0.3 [+0.0, +0.6] | -0.1 [-0.4, +0.1] |
| 4x4 | 8/16 | 16 of 16 | +3.4 [+1.0, +6.0] | -27.0 [-39.1, -12.3] | 16 of 16 | +0.0 [-0.3, +0.3] | +1.7 [-0.9, +4.3] | 7 of 16 | +0.1 [-0.1, +0.3] | +0.1 [-0.6, +0.9] |
| 4x4 | all shares | 64 of 64 | +6.3 [+5.1, +7.4] | -41.5 [-45.3, -37.5] | 64 of 64 | +0.1 [-0.1, +0.3] | +0.2 [-0.5, +1.0] | 32 of 64 | +0.1 [+0.1, +0.3] | -0.0 [-0.2, +0.2] |

  `DeFT_P` gains at every share and on every size: THR +16.9 [+14.8, +19.2] / +10.9 [+9.2, +12.7] / +6.3 [+5.1, +7.4] % over the 64
  patterns of a size, and its latency at the Lsat load falls by 50.7 / 48.7 / 41.5 %. The gain is smallest with half of the VLs
  faulty (+5.7 / +9.4 / +3.4 %) and about 20 % on 2x2 at the three smaller shares. `DeFT_B`, the DeFT row that selects the entry VL
  by source router, gains little: THR +0.6 [+0.2, +0.9] / +0.2 [-0.0, +0.5] / +0.1 [-0.1, +0.3] % and LAT -0.9 [-1.6, -0.3] / -0.1 [-0.6, +0.4] /
  +0.2 [-0.5, +1.0] %; in the twelve cells its THR moves by -0.1 to +0.8 % and its LAT by -2.5 to +1.7 %. Its table differs in a key
  that it reads in 52 / 64 / 64 of the 64 patterns. The main row gains 0.6 [+0.2, +1.1] % on 2x2, where it reads two selections of
  the table, and 0.1 % on 3x3 and 4x4, where it reads the exit VL only and its table differs in 37 and 32 of the 64 patterns. Its
  latency moves by 0.2 % or less on every size and by at most 0.7 % in a cell.
* **The design under hotspot traffic** (the design is `LaBFAR_T`; the best of four are the variants of round 30, with the tables for
  uniform traffic):

| size | share | THR: against `DeFT_P_T` | against the best variant of six | against the best of four (round 30) | LAT: against `DeFT_P_T` | against the best of six | against the best of four |
|---|---|---|---|---|---|---|---|
| 2x2 | 1/16 | +4.0 [+3.0, +5.0] | +1.5 [+0.9, +2.1] | +2.7 [+1.5, +4.0] | -4.8 [-5.9, -3.6] | -4.8 [-5.9, -3.6] | -12.1 [-13.5, -10.6] |
| 2x2 | 2/16 | +2.4 [+1.6, +3.2] | +1.7 [+1.1, +2.2] | +3.6 [+2.4, +4.9] | -3.9 [-5.1, -2.7] | -3.9 [-5.1, -2.7] | -10.1 [-11.7, -8.5] |
| 2x2 | 4/16 | +1.6 [+0.7, +2.5] | +1.2 [+0.4, +2.0] | +4.0 [+2.6, +5.4] | -3.3 [-4.2, -2.3] | -3.2 [-4.1, -2.3] | -10.1 [-12.1, -7.9] |
| 2x2 | 8/16 | +0.1 [-0.1, +0.4] | -0.3 [-0.8, +0.1] | +0.4 [-0.4, +1.2] | -4.9 [-7.3, -2.5] | -0.8 [-2.9, +1.3] | -4.8 [-8.4, -1.1] |
| 2x2 | all shares | +2.0 [+1.5, +2.5] | +1.0 [+0.7, +1.4] | +2.7 [+2.0, +3.3] | -4.2 [-4.9, -3.5] | -3.2 [-3.9, -2.5] | -9.3 [-10.6, -8.0] |
| 3x3 | 1/16 | +10.1 [+8.5, +11.7] | +2.1 [+1.6, +2.7] | +2.6 [+1.9, +3.2] | -24.0 [-29.7, -17.9] | -6.3 [-7.3, -5.4] | -7.8 [-10.0, -5.5] |
| 3x3 | 2/16 | +9.9 [+8.6, +11.2] | +2.2 [+1.6, +2.9] | +2.8 [+1.9, +3.6] | -24.5 [-30.4, -18.2] | -6.0 [-6.6, -5.5] | -6.5 [-7.3, -5.8] |
| 3x3 | 4/16 | +4.8 [+3.6, +6.1] | +2.2 [+1.5, +2.9] | +2.8 [+1.9, +3.6] | -10.8 [-14.3, -7.2] | -6.2 [-7.7, -4.7] | -8.4 [-10.7, -6.0] |
| 3x3 | 8/16 | +2.3 [+0.6, +4.0] | +1.4 [+0.2, +2.7] | +2.4 [+1.0, +3.8] | -9.2 [-12.9, -5.3] | -3.9 [-7.0, -0.7] | -6.2 [-10.2, -2.1] |
| 3x3 | all shares | +6.7 [+5.7, +7.8] | +2.0 [+1.6, +2.4] | +2.6 [+2.2, +3.1] | -17.4 [-20.4, -14.4] | -5.6 [-6.5, -4.8] | -7.2 [-8.4, -6.0] |
| 4x4 | 1/16 | +16.8 [+14.7, +18.9] | +3.1 [+2.7, +3.5] | +3.5 [+3.0, +4.0] | -25.2 [-33.2, -16.3] | -4.5 [-5.3, -3.8] | -4.9 [-6.1, -3.6] |
| 4x4 | 2/16 | +12.9 [+10.3, +15.6] | +2.5 [+2.1, +3.0] | +2.9 [+2.5, +3.3] | -28.7 [-39.5, -15.9] | -6.5 [-8.2, -4.8] | -6.8 [-8.8, -4.8] |
| 4x4 | 4/16 | +10.1 [+7.8, +12.4] | +3.3 [+2.7, +4.0] | +3.9 [+3.1, +4.6] | -18.6 [-24.7, -12.1] | -9.1 [-12.2, -5.9] | -9.9 [-13.4, -6.1] |
| 4x4 | 8/16 | +3.8 [+1.4, +6.2] | +1.4 [+0.3, +2.5] | +1.6 [+0.5, +2.7] | -18.8 [-28.9, -7.3] | -6.0 [-9.7, -2.1] | -7.1 [-10.9, -3.0] |
| 4x4 | all shares | +10.8 [+9.2, +12.4] | +2.6 [+2.2, +3.0] | +3.0 [+2.6, +3.4] | -22.9 [-27.4, -18.2] | -6.5 [-7.8, -5.2] | -7.2 [-8.6, -5.7] |

  Against `DeFT_P_T` the design is ahead in THR by the point estimate in all twelve cells of share and size (+0.1 to +16.8 %; the
  interval includes zero in one, 2x2 at 1/2: +0.1 [-0.1, +0.4] %), and its latency is lower in all twelve (by 3.3 to 28.7 %). The
  lead grows with the size and falls with the share of faulty VLs. Against the best variant of six the design has THR +1.0 [+0.7,
  +1.4] / +2.0 [+1.6, +2.4] / +2.6 [+2.2, +3.0] % and LAT -3.2 [-3.9, -2.5] / -5.6 [-6.5, -4.8] / -6.5 [-7.8, -5.2] % over the 64
  patterns of a size. It is ahead in THR by the point estimate in eleven of the twelve cells (+1.2 to +3.3 %) and behind in one, 2x2
  at 1/2: -0.3 [-0.8, +0.1] %, behind the best variant in 10 of the 16 patterns (against the best of four the cell has +0.4 [-0.4,
  +1.2] %). Its latency is lower in all twelve cells (by 0.8 to 9.1 %; the interval includes zero in one, again 2x2 at 1/2: -0.8
  [-2.9, +1.3] %). The differences between the columns "best of four" and "best of six" are what the two `_T` rows take of the lead
  under hotspot traffic: 1.7 / 0.6 / 0.4 points in THR and 6.1 / 1.6 / 0.6 points in LAT over the 64 patterns of a size (differences
  of the effects with two decimals in `paper_data/effects_v32.csv`).
* **Uniform and hotspot traffic together** (the comparison that Family 32 tests, answer 9; under uniform traffic every `_T` row is
  the stored row):

| size | share | metric | `LaBFAR`: best of six | best of four | `LaBFAR_T`: best of six | `LaBFAR_N`: best of six | best of four |
|---|---|---|---|---|---|---|---|
| 2x2 | 1/16 | THR | +2.4 [+1.9, +3.0] | +3.0 [+2.4, +3.7] | +2.7 [+2.2, +3.2] | +2.2 [+1.5, +2.8] | +2.8 [+2.0, +3.6] |
| 2x2 | 1/16 | LAT | -15.6 [-18.4, -12.7] | -18.9 [-21.7, -15.9] | -15.9 [-18.6, -13.0] | -1.4 [-4.7, +1.9] | -5.3 [-8.5, -2.1] |
| 2x2 | 2/16 | THR | +2.0 [+1.1, +2.8] | +3.0 [+2.1, +3.8] | +2.5 [+1.9, +3.1] | +1.1 [+0.0, +2.2] | +2.1 [+0.9, +3.3] |
| 2x2 | 2/16 | LAT | -14.5 [-17.3, -11.6] | -17.3 [-19.9, -14.7] | -14.7 [-17.4, -11.8] | -0.1 [-5.3, +5.4] | -3.4 [-8.5, +2.1] |
| 2x2 | 4/16 | THR | +1.1 [+0.3, +1.8] | +2.5 [+1.6, +3.4] | +1.6 [+0.8, +2.5] | +0.9 [-0.1, +1.8] | +2.2 [+1.3, +3.2] |
| 2x2 | 4/16 | LAT | -13.8 [-17.2, -10.2] | -16.9 [-20.1, -13.5] | -13.9 [-17.4, -10.4] | -3.3 [-8.5, +2.2] | -6.8 [-11.8, -1.5] |
| 2x2 | 8/16 | THR | +0.2 [-0.6, +0.9] | +0.6 [-0.4, +1.5] | +0.1 [-0.6, +0.8] | -0.1 [-0.7, +0.6] | +0.3 [-0.5, +1.1] |
| 2x2 | 8/16 | LAT | -4.0 [-8.5, +0.6] | -6.0 [-10.9, -0.8] | -3.7 [-8.3, +1.1] | +0.7 [-2.8, +4.2] | -1.4 [-4.5, +1.9] |
| 3x3 | 1/16 | THR | +5.4 [+4.9, +5.8] | +5.6 [+5.1, +6.1] | +5.4 [+5.0, +5.9] | +5.1 [+4.7, +5.5] | +5.3 [+4.9, +5.7] |
| 3x3 | 1/16 | LAT | -17.8 [-19.9, -15.6] | -18.4 [-20.5, -16.3] | -17.8 [-20.0, -15.7] | -11.9 [-13.8, -9.9] | -12.5 [-14.4, -10.6] |
| 3x3 | 2/16 | THR | +4.4 [+3.2, +5.6] | +4.7 [+3.4, +5.9] | +4.4 [+3.2, +5.6] | +4.1 [+2.9, +5.3] | +4.4 [+3.1, +5.6] |
| 3x3 | 2/16 | LAT | -16.4 [-20.2, -12.4] | -16.6 [-20.4, -12.7] | -16.4 [-20.2, -12.4] | -11.7 [-14.7, -8.6] | -11.9 [-15.0, -8.8] |
| 3x3 | 4/16 | THR | +3.0 [+2.0, +4.0] | +3.3 [+2.2, +4.4] | +3.1 [+2.1, +4.0] | +2.6 [+1.5, +3.6] | +2.9 [+1.8, +4.0] |
| 3x3 | 4/16 | LAT | -15.1 [-19.2, -10.7] | -16.0 [-20.0, -11.9] | -15.1 [-19.2, -10.7] | -12.3 [-15.7, -8.8] | -13.3 [-16.7, -9.8] |
| 3x3 | 8/16 | THR | +0.9 [+0.2, +1.6] | +1.4 [+0.7, +2.1] | +1.0 [+0.3, +1.7] | +0.8 [+0.2, +1.3] | +1.2 [+0.7, +1.8] |
| 3x3 | 8/16 | LAT | -5.9 [-8.9, -2.9] | -7.1 [-10.4, -3.6] | -6.1 [-9.0, -3.1] | -4.0 [-6.3, -1.8] | -5.2 [-7.8, -2.6] |
| 4x4 | 1/16 | THR | +8.5 [+7.0, +9.9] | +8.7 [+7.3, +10.1] | +8.5 [+7.0, +9.9] | +8.4 [+7.0, +9.9] | +8.7 [+7.3, +10.0] |
| 4x4 | 1/16 | LAT | -19.4 [-22.8, -16.0] | -19.6 [-22.9, -16.1] | -19.5 [-22.8, -16.0] | -17.4 [-20.3, -14.2] | -17.5 [-20.5, -14.3] |
| 4x4 | 2/16 | THR | +6.5 [+4.7, +8.4] | +6.7 [+4.8, +8.6] | +6.7 [+4.8, +8.6] | +6.5 [+4.7, +8.3] | +6.7 [+4.9, +8.6] |
| 4x4 | 2/16 | LAT | -19.5 [-23.6, -15.2] | -19.6 [-23.8, -15.3] | -19.5 [-23.6, -15.3] | -17.3 [-20.6, -13.8] | -17.5 [-20.9, -13.9] |
| 4x4 | 4/16 | THR | +5.0 [+3.6, +6.3] | +5.2 [+3.9, +6.6] | +5.1 [+3.8, +6.5] | +4.9 [+3.6, +6.3] | +5.2 [+3.8, +6.6] |
| 4x4 | 4/16 | LAT | -17.7 [-21.7, -13.4] | -18.0 [-22.2, -13.6] | -17.7 [-21.8, -13.4] | -15.3 [-19.0, -11.4] | -15.7 [-19.5, -11.6] |
| 4x4 | 8/16 | THR | +2.1 [+1.3, +3.0] | +2.2 [+1.4, +3.0] | +2.2 [+1.3, +3.0] | +1.9 [+1.0, +2.8] | +2.0 [+1.1, +2.9] |
| 4x4 | 8/16 | LAT | -12.7 [-16.3, -8.9] | -13.2 [-16.9, -9.3] | -12.6 [-16.2, -8.9] | -10.6 [-15.4, -5.6] | -11.1 [-15.9, -6.1] |

  The column "`LaBFAR_T`: best of six" is the 24 tests of Family 32. Under uniform traffic nothing changes against round 30, so
  with both traffic models together the lead of the design is smaller than against the best of four by 0.1 to 1.4 points in THR
  and by 0.1 to 3.3 points in LAT (`report/expect.md`, statement 15); the mean over the four shares is 0.8 / 0.3 / 0.2 points in THR
  and 2.8 / 0.8 / 0.3 points in LAT, largest on 2x2. `LaBFAR_N` against the best of six is answer 3.

### 9. Family 32: the 27 tests with effect, interval, p and Holm; in how many of the 24 fault comparisons the design is ahead; in how many pairs of pattern and traffic model it is behind the best variant, with the largest deficit

**22 of the 27 tests are supported, 2 are against the design and 3 are not significant. Of the 24 fault comparisons 22 are supported
and none is against the design; the two that are not significant are those with half of the VLs faulty on 2x2 (THR +0.1 %, LAT
-3.7 %), which were not significant against the best of four in round 30 either. The design is ahead by the point estimate in 24 of
the 24. With equal router area the two tests on 2x2 and 3x3 are against the design (THR -3.6 and -4.2 %) and the one on 4x4 is not
significant (-0.2 %). In THR the design is behind the best variant of six in 44 of the 384 pairs of pattern and traffic model, by at
most 1.7 %; in LAT in 24, by at most 9.4 %.**

* **The 27 tests** (`report/summary.md`, section 2; two-sided t tests on the log ratios, Holm over the 27; tests 1 to 24: the design
  against the best DeFT variant of six, uniform and hotspot traffic together, 16 patterns per share and size; tests 25 to 27: the
  design against the best of the six references with 7-flit interposer buffers, six traffic models, ten seeds):

| no. | comparison | size | share | metric | n | effect [95 % CI] | p | p (Holm) | verdict | patterns in which the design is behind |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | faults, best of six variants | 2x2 | 1/16 | THR | 16 | +2.7 [+2.2, +3.2] | 1.6e-08 | 3.4e-07 | **supported** | 0 of 16 |
| 2 | faults, best of six variants | 2x2 | 1/16 | LAT | 16 | -15.9 [-18.6, -13.0] | 1.4e-08 | 3.3e-07 | **supported** | 0 of 16 |
| 3 | faults, best of six variants | 2x2 | 2/16 | THR | 16 | +2.5 [+1.9, +3.1] | 1.7e-07 | 3e-06 | **supported** | 0 of 16 |
| 4 | faults, best of six variants | 2x2 | 2/16 | LAT | 16 | -14.7 [-17.4, -11.8] | 3.7e-08 | 7e-07 | **supported** | 0 of 16 |
| 5 | faults, best of six variants | 2x2 | 4/16 | THR | 16 | +1.6 [+0.8, +2.5] | 0.001 | 0.006 | **supported** | 3 of 16 |
| 6 | faults, best of six variants | 2x2 | 4/16 | LAT | 16 | -13.9 [-17.4, -10.4] | 1.1e-06 | 1.3e-05 | **supported** | 0 of 16 |
| 7 | faults, best of six variants | 2x2 | 8/16 | THR | 16 | +0.1 [-0.6, +0.8] | 0.732 | 0.732 | **n.s.** | 9 of 16 |
| 8 | faults, best of six variants | 2x2 | 8/16 | LAT | 16 | -3.7 [-8.3, +1.1] | 0.119 | 0.357 | **n.s.** | 7 of 16 |
| 9 | faults, best of six variants | 3x3 | 1/16 | THR | 16 | +5.4 [+5.0, +5.9] | 5.9e-14 | 1.6e-12 | **supported** | 0 of 16 |
| 10 | faults, best of six variants | 3x3 | 1/16 | LAT | 16 | -17.8 [-20.0, -15.7] | 8e-11 | 2e-09 | **supported** | 0 of 16 |
| 11 | faults, best of six variants | 3x3 | 2/16 | THR | 16 | +4.4 [+3.2, +5.6] | 7.5e-07 | 9.8e-06 | **supported** | 0 of 16 |
| 12 | faults, best of six variants | 3x3 | 2/16 | LAT | 16 | -16.4 [-20.2, -12.4] | 6.5e-07 | 9.7e-06 | **supported** | 0 of 16 |
| 13 | faults, best of six variants | 3x3 | 4/16 | THR | 16 | +3.1 [+2.1, +4.0] | 4.6e-06 | 4.6e-05 | **supported** | 0 of 16 |
| 14 | faults, best of six variants | 3x3 | 4/16 | LAT | 16 | -15.1 [-19.2, -10.7] | 4.6e-06 | 4.6e-05 | **supported** | 1 of 16 |
| 15 | faults, best of six variants | 3x3 | 8/16 | THR | 16 | +1.0 [+0.3, +1.7] | 0.009 | 0.037 | **supported** | 2 of 16 |
| 16 | faults, best of six variants | 3x3 | 8/16 | LAT | 16 | -6.1 [-9.0, -3.1] | 0.00061 | 0.004 | **supported** | 2 of 16 |
| 17 | faults, best of six variants | 4x4 | 1/16 | THR | 16 | +8.5 [+7.0, +9.9] | 1.2e-09 | 2.9e-08 | **supported** | 0 of 16 |
| 18 | faults, best of six variants | 4x4 | 1/16 | LAT | 16 | -19.5 [-22.8, -16.0] | 1.5e-08 | 3.3e-07 | **supported** | 0 of 16 |
| 19 | faults, best of six variants | 4x4 | 2/16 | THR | 16 | +6.7 [+4.8, +8.6] | 1.5e-06 | 1.7e-05 | **supported** | 0 of 16 |
| 20 | faults, best of six variants | 4x4 | 2/16 | LAT | 16 | -19.5 [-23.6, -15.3] | 2.1e-07 | 3.5e-06 | **supported** | 0 of 16 |
| 21 | faults, best of six variants | 4x4 | 4/16 | THR | 16 | +5.1 [+3.8, +6.5] | 6e-07 | 9.6e-06 | **supported** | 0 of 16 |
| 22 | faults, best of six variants | 4x4 | 4/16 | LAT | 16 | -17.7 [-21.8, -13.4] | 6.7e-07 | 9.7e-06 | **supported** | 0 of 16 |
| 23 | faults, best of six variants | 4x4 | 8/16 | THR | 16 | +2.2 [+1.3, +3.0] | 5.2e-05 | 0.00036 | **supported** | 1 of 16 |
| 24 | faults, best of six variants | 4x4 | 8/16 | LAT | 16 | -12.6 [-16.2, -8.9] | 5.7e-06 | 4.6e-05 | **supported** | 0 of 16 |
| 25 | equal router area, best of six | 2x2 | - | THR | 10 | -3.6 [-3.8, -3.4] | 1.6e-11 | 4.2e-10 | **against** | - |
| 26 | equal router area, best of six | 3x3 | - | THR | 10 | -4.2 [-4.8, -3.7] | 2.4e-08 | 4.9e-07 | **against** | - |
| 27 | equal router area, best of six | 4x4 | - | THR | 10 | -0.2 [-0.5, +0.1] | 0.139 | 0.357 | **n.s.** | - |

  The 24 fault tests are those of round 30 with two changes: the row is the design (`LaBFAR_T`), and `DeFT_P_T` and `DeFT_B_T` are
  among the references. Round 30 had 22 of the 24 supported and the same two not significant (`LaBFAR` against the best of four).
  With the two `_T` rows among the references the lead of the design is smaller than against the best of four by 0.1 to 1.4 points
  in THR and by 0.1 to 3.3 points in LAT; the three largest steps are in LAT on 2x2 (3.3, 2.8 and 3.1 points at 1/16, 1/8 and 1/4;
  `report/expect.md`, statement 15). The supported test nearest to the 5 % level is THR on 3x3 at 1/2: +1.0 [+0.3, +1.7] %, Holm-adjusted p 0.037.
  Tests 25 to 27 are the comparison of answer 6.
* **A second computation** (`check_v32_family.py`, which shares no code with the report; `report/family_check.md`): the 6 values of
  the design rule and the 27 tests, computed again from the per-run files, agree in every one. The largest difference of an effect
  or of an interval end is 0.0050 percentage points (the report rounds to 0.01), and the 27 verdicts are the same.
* **Pairs of pattern and traffic model in which the design is behind the best variant of six** (384 pairs per metric; the mean over
  the two seeds of the log ratio):

| metric | pairs behind | uniform | hotspot | 2x2 | 3x3 | 4x4 | largest deficit |
|---|---|---|---|---|---|---|---|
| THR | 44 of 384 | 18 | 26 | 30 | 9 | 5 | -1.7 % (2x2, share 8/16, pattern 1 `0x64CE`, hotspot; best variant `DeFT_B_T`) |
| LAT | 24 of 384 | 10 | 14 | 15 | 6 | 3 | +9.4 % (2x2, share 8/16, pattern 12 `0xD474`, uniform; best variant `DeFT_P`) |

  In THR the design is behind in 44 pairs, 18 under uniform and 26 under hotspot traffic, 30 of them on 2x2; the largest deficit is
  1.7 % (2x2 at 1/2, pattern 1 `0x64CE`, hotspot traffic, where `DeFT_B_T` is the best variant). In LAT it is behind in 24 pairs, 15
  of them on 2x2; the largest deficit is 9.4 % (2x2 at 1/2, pattern 12 `0xD474`, uniform traffic, where `DeFT_P` is the best
  variant). Per test, the last column of the table of the 27 tests counts the patterns in which the design is behind with both
  traffic models together: none in 17 of the 24 tests, and 9 and 7 of 16 in the two tests that are not significant.
* **The pattern whose table is not the proven optimum** (`report/more.md`, section 1; gate A2). The two tests of 4x4 at 1/4 with the
  pattern `0x0330100471A81014` and without it, the Holm adjustment repeated over the 27 tests:

| metric | patterns | the design against the best of six, all 16 patterns [95 % CI] | p (Holm) | verdict | without the pattern, 15 patterns [95 % CI] | p (Holm) | verdict |
|---|---|---|---|---|---|---|---|
| THR | 16 / 15 | +5.1 [+3.8, +6.5] | 9.6e-06 | **supported** | +5.1 [+3.7, +6.6] | 2.6e-05 | **supported** |
| LAT | 16 / 15 | -17.7 [-21.8, -13.4] | 9.7e-06 | **supported** | -17.7 [-22.0, -13.0] | 2.7e-05 | **supported** |

  With the pattern and without it the two effects are the same to one decimal (THR +5.1 %, LAT -17.7 %), both tests are supported,
  and no verdict of the 27 changes. On the pattern itself under hotspot traffic `DeFT_B_T` is the best variant of six in THR and
  `DeFT_B` in LAT, and the design is ahead of both. `DeFT_B_T` against `DeFT_B` under hotspot traffic on 4x4 at 1/4 is THR +0.3
  [-0.1, +0.7] % with the pattern and +0.3 [-0.2, +0.7] % without it.

### 10. Anything that was not expected, and every decision that `PROMPT.md` left open

**Not expected: the latency limit decides the design rule on every size while the throughput is far inside its limit; the loss of
`LaBFAR_N` sits at the knee under uniform traffic and does not grow with the number of routers that the rule moves; and the table for
tornado traffic costs the main row throughput on 2x2, where a gain was expected. The fault patterns under hotspot traffic came out
close to what was stated in advance; under hotspot traffic alone the design is behind the best variant of six in one cell by the
point estimate (2x2 with half of the VLs faulty). The decisions that `PROMPT.md` left open are listed below; each is in
`DECISIONS.md` with the time at which it was taken.**

* **The design rule fails on the latency, not on the throughput.** `PREREGISTRATION.md` expected the pooled THR of 2x2 and 3x3 close
  to the 1.0 % limit and 4x4 inside both limits. THR is -0.4 / -0.3 / -0.1 %, well inside; LAT at the Lsat load is +12.6 / +4.5 / +2.6 %,
  outside on every size, 4x4 included (answer 3).
* **Where `LaBFAR_N` loses.** Almost all of it is under uniform traffic (LAT +24.7 / +9.0 / +5.1 %; under hotspot +1.6 / +0.2 / +0.2 %)
  and at 1.0 and 1.2 x Lsat only. It does not grow with the number of routers whose nearest VL is not the VL of the table: the rank
  correlation with the latency effect of a pattern is -0.31 / -0.19 / +0.11, and with few faults, where the rule moves the fewest
  routers, the loss on 2x2 is largest (+16.7 % at 1/16, +4.9 % at 1/2). Why a pattern with few moved routers loses more was not
  examined.
* **`LaBFAR_T` under tornado on 2x2: THR -2.3 %, where a gain was expected,** with 23.4 % less latency at the Lsat load. Under randperm
  on 2x2 it gains 2.9 % in THR, where a change within 1 % was expected (answer 4).
* **The fault patterns under hotspot traffic came out close to what was stated.** `DeFT_P_T` gains 16.9 / 10.9 / 6.3 % in THR over
  `DeFT_P` (10 to 30 % was stated; 4x4 is below it), `DeFT_B_T` changes by +0.6 / +0.2 / +0.1 % against `DeFT_B` (less than 2 % was
  stated), `LaBFAR_T` by +0.6 / +0.1 / +0.1 % against `LaBFAR` (within 1 % was stated), and the two tests at 1/2 on 2x2 are not
  significant, as stated. The lead of the design shrinks by more than the 2 points stated in three of the 24 comparisons, all in LAT
  on 2x2 (3.3, 2.8 and 3.1 points at 1/16, 1/8 and 1/4): at these shares `DeFT_P_T`, with about half the latency of `DeFT_P` at the
  Lsat load, is the best variant in LAT under hotspot traffic on 2x2 (answer 8).
* **Under hotspot traffic alone the design is behind the best variant of six in one cell by the point estimate:** 2x2 with half of
  the VLs faulty, THR -0.3 [-0.8, +0.1] % (against the best of four the cell has +0.4 [-0.4, +1.2] %). With both traffic models
  together, as Family 32 tests it, the cell has +0.1 [-0.6, +0.8] % and is not significant, as in round 30. The largest deficit of
  the design in a pair of pattern and traffic model is now against `DeFT_B_T` (1.7 % in THR, 2x2 at 1/2, hotspot traffic).
* **One of the 192 tables is not the proven optimum of the generator** (gate A2; answer 9): the generator reached its time limit of
  3,600 s in one integer programme of one pattern. `PROMPT.md` did not foresee it; the table carries the best assignment found, within
  0.023 % of the bound, and is in the repository because the assignment at a time limit is not reproducible.
* **What came out as expected** is in `report/expect.md` and in the section after the answers; the equal-router-area result is
  among it (the three tests against the design or not significant, 2x2 below -3.5 %, 3x3 negative, 4x4 near zero).
* **The chain took 20 h 34 min,** as the timing runs had estimated (20.6 h).

**Decisions that `PROMPT.md` left open** (`DECISIONS.md`; where there was a choice, the option that does not favour the main row):

1. *No source file is changed and no option is added.* Every new row is an existing row with another table file; `LaBFAR_N` has one
   existing option value changed (`-deft_lb exit near`). In the per-run files the rows are `LaBFAR_T-p2` and `LaBFAR_N-p2`, and the
   main row keeps its name of rounds 25 to 31 (`CI_heurLA_X_LF-p2`).
2. *Where `LaBFAR_T` is run:* where `exits` differ in a key with demand, or on 2x2 `entries_by_destination` (answer 2); elsewhere it
   is the stored main row.
3. *The default VL of 2x2 for `LaBFAR_N`:* a table file written from the rule, on every size, checked key by key by a second
   implementation; a control in gate A5 shows that on 3x3 and 4x4 the file changes nothing (answer 2).
4. *Gate A0* as `PROMPT.md` words it (no source file differs, the md5 of the binary); the 84-configuration regression is not repeated
   because the binary is the same file. *Gate A1:* the 12 runs of each file are drawn by a seeded generator, four per size.
5. *The 33 tables of round 31* are used as they are after their md5 has been compared with the record of round 31.
6. *Gate A2:* the generator call of round 31 with the hotspot traffic table at the Lsat load of the pattern; the control on mask 1 of
   every size and share (12 patterns); under uniform traffic a `_T` row is the stored row and nothing is run for it.
7. *When a `_T` row is run under a fault pattern:* `DeFT_P_T` where `exits` or `entries_by_destination` differ in a key with demand,
   `DeFT_B_T` where `exits` or `entries` differ, `LaBFAR_T` as in 2; the `_i7` rows in the 11 cells in which round 31 ran `DeFT_P_T`
   and `DeFT_B_T` among the six traffic models of round 25.
8. *Gate A3:* 8 cells per size, each of the six new rows in each, the traffic of the cell in drain mode and the all-pairs burst; run
   in its own session while the last table was being generated.
9. *Gate A5:* compared with the main row of round 25 in every column except the row name; the control of the table file (16 pairs);
   and, an addition, the same 36 runs at 3.0 and 4.0 x Lsat, because answer 7 reads those loads.
10. *The table that the generator does not finish:* the same generator code with its own time limit, a programme that stops at the
    limit with a feasible assignment counts as solved, every call logged; the two tests that contain the pattern are also given
    without it. The other options (no table for `DeFT_B_T` on that pattern, or the pattern out of the tests) favour the main row or
    change the family.
11. *No budget of hours and no time rule:* `PROMPT.md` sets none, every part was run, and nothing was dropped.
12. *The thresholds of the design rule* are those of `PROMPT.md`, compared with the unrounded point estimate; a value exactly at a
    limit would pass.
13. *The design if the rule fails:* the runs of `LaBFAR_T` where they exist and the stored main row elsewhere.
14. *Reference sets:* with faults the six DeFT variants (`MTR`, `RC` and `XY_SP` have no runs with faults), without faults the five of
    the paper and the two `_T` rows; the best is chosen per pattern or scenario, traffic model and metric by the mean over the seeds,
    after the results and in favour of the references.
15. *The timing runs* are runs of the parts and are kept; they were made after `PREREGISTRATION.md` was committed.
16. *A dead-end event or a missing run stops the chain;* none occurred.
17. *Three additions to the report, each with the time at which it was written and what had been seen by then:* `report/more.md` (the
    pattern with the unfinished table; the loss of `LaBFAR_N` against the number of routers moved), announced before any result of a
    part had been read; `report/expect.md`, with the reading of every statement that has no number, and `report/extra.md` (the latency
    at every load), both written after the runs with the north VLs faulty had been looked at and before any run on a fault pattern
    had been.
18. *The rounding of the three later scripts* was changed after the design rule had been read, to that of `report_v32.py` (an effect
    is rounded to two decimals and printed with one); it changed one printed value and no verdict.
19. *The numbers of this file and of the README section* are copied from the report files (the tables by a script) and were looked
    up again in the report files after the last run; `report/family_check.md` computes the design rule and the family a second time.

## Compared with what was stated in advance

`PREREGISTRATION.md`, section "What I expect", was committed before any run of a part. `report/expect.md` sets each statement next to
the measured value; a value is compared with its range after rounding to one decimal, and the reading of a statement that has no
number was fixed when that script was written, before any run on a fault pattern had been looked at (`DECISIONS.md`). **Of the 94
ranges and yes-or-no statements, 80 are met and 14 are not.**

| no. | part | stated in advance | measured | met | note |
|---|---|---|---|---|---|
| 1 | `LaBFAR_N` against `LaBFAR`, the 192 fault patterns | THR between -0.3 and -2.5 % under uniform traffic (per size, the 64 patterns) | -0.5 / -0.2 / -0.1 % | **1 of 3** |  |
| 2 | `LaBFAR_N` against `LaBFAR`, the 192 fault patterns | THR within 1 % under hotspot traffic | -0.3 / -0.3 / -0.1 % | **3 of 3** |  |
| 3 | `LaBFAR_N` against `LaBFAR`, the 192 fault patterns | the larger losses on 2x2 (reading: the THR effect is lowest on 2x2, under uniform traffic and with both traffic models together) | uniform -0.5 / -0.2 / -0.1 %; both -0.4 / -0.3 / -0.1 % | **yes** |  |
| 4 | `LaBFAR_N` against `LaBFAR`, the 192 fault patterns | pooled as in the rule, 4x4 is inside both limits | THR -0.1 %, LAT +2.6 % | **no** |  |
| 5 | `LaBFAR_N` against `LaBFAR`, the 192 fault patterns | pooled as in the rule, 2x2 and 3x3 are close to the 1.0 % limit, the side not known (reading: THR between -1.5 and -0.5 %) | -0.4 / -0.3 % | **0 of 2** |  |
| 6 | `LaBFAR_N` against `LaBFAR`, the 192 fault patterns | LAT at the Lsat load, pooled as in the rule: +1 to +5 % | +12.6 / +4.5 / +2.6 % | **2 of 3** | the limit that decides, per size: LAT / LAT / LAT |
| 7 | `LaBFAR_T` against `LaBFAR`, Part E | a gain under tornado on 2x2 (reading: THR above zero after rounding) | -2.3 % | **no** |  |
| 8 | `LaBFAR_T` against `LaBFAR`, Part E | within 1 % in the other seven cells (THR) | hotspot 2x2 -0.2; randperm 2x2 +2.9; hotspot+f 2x2 -0.6; randperm 3x3 +0.2; hotspot+f 3x3 -0.4; randperm 4x4 +0.3; hotspot+f 4x4 +0.3 | **6 of 7** |  |
| 9 | Equal router area | `DeFT_B_T_i7` becomes the best of the six references under chipperm and chiptrans on every size (THR) | chipperm 2x2: DeFT_B_T_i7; chipperm 3x3: DeFT_B_T_i7; chipperm 4x4: DeFT_B_T_i7; chiptrans 2x2: DeFT_B_T_i7; chiptrans 3x3: DeFT_B_T_i7; chiptrans 4x4: DeFT_B_T_i7 | **6 of 6** |  |
| 10 | Equal router area | the three tests of the family come out against the design or not significant | against / against / n.s. | **3 of 3** |  |
| 11 | Equal router area | 2x2 below the -3.5 % of round 30; 3x3 negative (it was +3.2 %); 4x4 near zero (it was +1.3 %; reading: within 1.0 of zero) | -3.6 / -4.2 / -0.2 % | **3 of 3** |  |
| 12 | The 192 fault patterns under hotspot traffic | `DeFT_P_T` gains 10 to 30 % over `DeFT_P` (THR, per size) | +16.9 / +10.9 / +6.3 % | **2 of 3** | per share and size: 5 of 12 inside the range (+3.4 to +21.6 %) |
| 13 | The 192 fault patterns under hotspot traffic | `DeFT_B_T` changes by less than 2 % against `DeFT_B` (THR, per size) | +0.6 / +0.2 / +0.1 % | **3 of 3** | per share and size: 12 of 12 inside the range (-0.1 to +0.8 %) |
| 14 | The 192 fault patterns under hotspot traffic | `LaBFAR_T` within 1 % of `LaBFAR` (THR, per size) | +0.6 / +0.1 / +0.1 % | **3 of 3** | per share and size: 11 of 12 inside the range (-0.1 to +1.1 %) |
| 15 | The 192 fault patterns under hotspot traffic | with `DeFT_P_T` and `DeFT_B_T` among the six the lead of the design shrinks by up to 2 points in the 24 comparisons (reading: the effect against the best of four minus the effect against the best of six, same row; between 0 and 2.0 points) | THR +0.6, +1.0, +1.4, +0.4 / +0.2, +0.3, +0.3, +0.5 / +0.2, +0.2, +0.3, +0.1; LAT +3.3, +2.8, +3.1, +1.9 / +0.6, +0.2, +1.0, +1.2 / +0.1, +0.1, +0.3, +0.5 points (per size: the four shares) | **21 of 24** |  |
| 16 | The 192 fault patterns under hotspot traffic | it shrinks most on 2x2 (reading: the mean over the four shares, THR) | +0.8 / +0.3 / +0.2 points | **yes** |  |
| 17 | The 192 fault patterns under hotspot traffic | it shrinks most on 2x2 (reading: the mean over the four shares, LAT) | +2.8 / +0.8 / +0.3 points | **yes** |  |
| 18 | The 192 fault patterns under hotspot traffic | the two tests at 1/2 of the VLs faulty on 2x2 are not significant or against the design | THR +0.1 % (n.s.); LAT -3.7 % (n.s.) | **2 of 2** |  |
| 19 | Loads up to 4 x Lsat | the comparisons of the design (THR against `DeFT_P_T` and against the best of seven; the six traffic models and the three further ones) move by less than 1.5 points against the nine-load values | six, `DeFT_P_T`, 3.0 x Lsat: -0.3 / -0.1 / -0.3; six, `DeFT_P_T`, 4.0 x Lsat: -0.3 / -0.6 / -0.8; six, best of seven, 3.0 x Lsat: -0.4 / +0.1 / +0.0; six, best of seven, 4.0 x Lsat: -0.6 / +0.2 / -0.1; three further, `DeFT_P_T`, 3.0 x Lsat: +0.1 / -0.1 / -0.3; three further, `DeFT_P_T`, 4.0 x Lsat: +0.8 / -0.5 / -0.7; three further, best of seven, 3.0 x Lsat: -1.2 / -1.0 / -0.4; three further, best of seven, 4.0 x Lsat: -2.2 / -2.0 / -1.4 points | **22 of 24** |  |

The 14 that are not met:

* **`LaBFAR_N` (statements 1, 4, 5 and 6; six values).** The throughput loss under uniform traffic is smaller than stated on 3x3
  and 4x4 (-0.2 and -0.1 %; -0.3 to -2.5 % was stated). Pooled as in the rule, 2x2 and 3x3 are not close to the throughput limit
  (-0.4 and -0.3 %), 4x4 is not inside both limits (LAT +2.6 %), and the latency of 2x2 is above the stated +1 to +5 % (+12.6 %). The
  rule fails on the latency on every size; `PREREGISTRATION.md` had named the latency limit as the one that may decide.
* **`LaBFAR_T` in Part E (statements 7 and 8; two values).** Under tornado on 2x2 the table for the traffic costs 2.3 % of THR
  where a gain was stated, and under randperm on 2x2 it gives 2.9 % where a change within 1 % was stated.
* **The fault patterns under hotspot traffic (statements 12 and 15; four values).** `DeFT_P_T` gains 6.3 % on 4x4 where 10 to 30 %
  was stated, and the lead of the design shrinks by more than 2 points in three of the 24 comparisons (LAT on 2x2 at 1/16, 1/8 and
  1/4).
* **Loads up to 4 x Lsat (statement 19; two values).** With eleven loads tornado, neighbour and randperm against the best of seven
  move by 2.2 and 2.0 points on 2x2 and 3x3 where less than 1.5 was stated.

Met, among others: the equal-router-area result (statements 9 to 11: `DeFT_B_T_i7` the best of the six references under the chiplet
patterns on every size; the three tests against the design or not significant; 2x2 below -3.5 %, 3x3 negative, 4x4 near zero), the
small effect of the table for hotspot traffic on `DeFT_B` and on the main row under faults (13 and 14), and the two tests at 1/2 on
2x2 (18).

## Limits

* **The design rule reads the latency at one load.** Lsat is that of `DeFT_P` with the table for uniform traffic under the mask, for
  every row; it was not measured again. `LaBFAR_N` loses most exactly there: pooled as in the rule its latency against `LaBFAR` is
  +1.5 / +0.6 / +0.3 % at 0.8 x Lsat, +12.6 / +4.5 / +2.6 % at 1.0 x Lsat and +10.9 / +4.0 / +3.0 % at 1.2 x Lsat (`report/extra.md`).
  The verdict is the one of the rule as it was written before the runs; a rule on another load or on the throughput alone would
  have read differently.
* **The fault patterns have two seeds and two traffic models.** The unit of every test under faults is the pattern (16 per share and
  size, seeds 151 and 152, uniform and hotspot traffic). No other traffic model was run with a fault pattern, and the tables for the
  traffic under faults exist for hotspot only (under uniform traffic the table for the traffic is the table of round 23).
* **`LaBFAR_N` on 2x2 still reads a file.** The bias term of the 2x2 configuration has no other source than a table, and no option
  was added. The file holds what a router can compute itself (its nearest functional VL), so the row needs no generator, no
  optimization and no traffic assumption, but a simulator in which `near` needs no file was not built. On 3x3 and 4x4 the file is
  read by nothing.
* **`near` is one rule.** Ties go to the lowest VL id and nothing balances the VLs. A rule that splits ties, or one that balances
  with local knowledge, was not tried; the round measures the table against the rule that the simulator has.
* **One table is not the proven optimum of the generator** (4x4, 1/4 of the VLs faulty, mask `0x0330100471A81014`; within 0.023 % of
  the bound). Only `DeFT_B_T` reads the part of the table that is concerned.
* **A `_T` row exists only where its table differs** in a key with demand that the row reads; elsewhere it is the existing row by
  construction, not by a run.
* **"Its own table" is the table of DeFT's generator** with the cost of round 23 and the demand of the traffic model at the Lsat
  load, not the best table there is. The `_T` rows are given the traffic matrix of the cell under test; `LaBFAR` and `LaBFAR_N` are
  not.
* **The best reference is chosen after the results,** per pattern or scenario, traffic model and metric, by the mean over the seeds.
  That favours the references: a comparison with "the best of six" is harder than one with any single row.
* **THR is a lower bound** where the accepted throughput still rises at the last load of the ladder; answer 7 has two more loads for
  the fault-free cells, none for the fault patterns.
* **Not examined:** why the main row is behind `DeFT_B_T` under tornado and under chipperm on 3x3 (round 31), why the table for
  tornado traffic costs the main row throughput on 2x2, and why, on 2x2 and 3x3, `LaBFAR_N` loses more on the patterns in which the
  rule moves fewer routers. No setting of the main row was changed.
* **Only Family 32 is tested** (Holm over 27 tests); everything else is descriptive and unadjusted. `report/expect.md` and
  `report/extra.md` were written after the runs with the north VLs faulty had been looked at, and the rounding of three scripts was
  changed after the design rule had been read (`DECISIONS.md`).
* **The paper is not changed in this round.** Which sentences change is for the round that edits the draft.
