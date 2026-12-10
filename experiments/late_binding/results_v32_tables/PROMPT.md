# Round 32: tables for the traffic where round 31 left them out, and LaBFAR without a table

Version of 10 December. It replaces the version of 8 December; new are the row `LaBFAR_N`, Part N, gate A5
and the design rule.

Repository `YusufTahirOrhan/noxim`, branch `feat/parametric-topology`, start from `78eb4cd` (round 31). Work
in `experiments/late_binding/`, results in `results_v32_tables/`. This file is the whole order; copy it to
`results_v32_tables/PROMPT.md`.

**Scope of this run: all parts** (about 20,000 runs). To shorten, the first line of your answer may say so:
Parts A and N alone are about 7,500 runs; Parts A, N, E, C and D about 9,800.

## Why

1. Round 31 gave DeFT and DeFT-B tables computed for the traffic model of the run, without faults and with
   the north VLs faulty. Four comparisons of the paper still use tables for uniform traffic: the 192 random
   fault patterns under hotspot traffic, the references with 7-flit interposer buffers (equal router area),
   the loads of 3 and 4 x Lsat, and the main row itself, which reads DeFT's table.
2. The main row takes its exit VL from DeFT's table (`-deft_lb exit lut`). Without faults that table selects
   the nearest VL (round 24, FINDINGS: `DeFT_P` and `DeFT_Dis` coincide on 810 of 810 run pairs without
   faults, and on none of 270 with a faulty VL per chiplet). If the main row with `-deft_lb exit near` loses
   little under faults, LaBFAR needs no table, no offline optimization and no assumption about the traffic.
   This round measures what the table is worth.

No source file of the simulator changes.

## Method: that of round 31, unchanged

Use `experiments_v31.py` as the model (`job_t`: the run of the base row with another file after
`-deft_vl_lut`; `a2_tables`; the reuse check; `chain_v31.sh`; `check_v31_family.py`) and the decisions of
`results_v31_review/DECISIONS.md`: the generator call, the demand of a cell (its traffic table at its Lsat
load), "key with demand", and "a row is run only where a selection that it reads differs in a key with
demand; elsewhere the existing row is the row". Loads, seeds and fault masks of a new row are those of the
stored row that it stands next to. Lsat stays that of `DeFT_P` with tables for uniform traffic. Write
`DECISIONS.md` as you go; where there is a choice, take the option that does not favour the main row.

## Rows

| Row | Is |
|---|---|
| `DeFT_P_T`, `DeFT_B_T` | as in round 31 |
| `LaBFAR_T` | the main row (`CI_heurLA_X_LF` with the configuration of its size) with the table for the traffic in place of the table for uniform traffic |
| `LaBFAR_N` | the main row without DeFT's table: the exit VL is the nearest functional VL (`-deft_lb exit near`); on 2x2, where `lut_bias` is 2, the default VL of the bias term is the functional VL nearest to the destination router |
| `DeFT_P_T_i7`, `DeFT_B_T_i7` | the `_i7` rows of rounds 29 and 30 (7-flit interposer buffers) with the table for the traffic |

Before anything runs, establish from the source and write into `DECISIONS.md` with file and line:

* which selections of a table the main row reads (`exits` for the exit VL; `entries_by_destination` for
  `lut_bias` > 0; anything else?). `LaBFAR_T` is run where one of these differs in a key with demand;
* how `near` chooses: the distance, the ties, and what a router has to know for it;
* how `LaBFAR_N` gets its default VL on 2x2 without a change of the source. If no option does it, use a table
  file whose `entries_by_destination` select the nearest functional VL of every destination router, checked
  key by key against the rule, and say so.

## Part A: gates (stop the round if one fails)

* **A0.** `git diff --name-only 1bc919f -- src bin/Makefile` is empty; md5 of `bin/noxim` as in round 31.
* **A1, reuse check.** Repeat 12 stored runs from each file that a new row stands next to
  (`results_v30_grid/fault_grid_runs.csv`, `results_v26_faults/fault_rate_runs.csv`,
  `results_v30_grid/ipos7_grid_runs.csv`, `results_v29_review/ipos7_runs.csv`,
  `results_v30_grid/beyond_runs.csv`, `results_v31_review/tm_eval_runs.csv`), spread over sizes and rows. All
  must be identical, statistic for statistic.
* **A2, tables.** Generate the table for hotspot traffic of each of the 192 fault patterns of round 26
  (`masks_v26.json`), with the demand at the Lsat load of the pattern. Record every table as round 31 did
  (`tables_v32.json`: selected VL per key, md5) and write `lut_diff.md`: per pattern, the keys with demand
  whose VL differs from the table for uniform traffic of that mask, for `exits`, `entries_by_destination`
  and `entries`. Control: for 12 of the patterns (4 per size), the table generated from the traffic table of
  uniform traffic selects the same VL in every key with demand as the stored table for uniform traffic. If
  not, stop.
* **A3, drain.** Every new row on a sample of 24 cells (8 per size, faults included) at 1.0 x Lsat: no dead
  end, every injected packet delivered after the drain, as `drain_v31.csv`.
* **A4.** Timing runs and `runtime_estimate.md` before the parts start.
* **A5, `LaBFAR_N` without faults.** On the three sizes, `LaBFAR_N` under uniform, hotspot and chipperm at
  1.0 and 2.4 x Lsat with seeds 121 and 122 (36 runs) against the stored main row. If all are identical,
  statistic for statistic, `LaBFAR_N` is not run without faults: the stored runs of the main row are its
  runs. If not, report the first difference, do not stop, and run `LaBFAR_N` on the 27 cells without faults
  (nine traffic models, three sizes, nine loads, ten seeds: 2,430 runs) before Part N. Also write
  `near_diff.md`: per fault mask of this round, the source routers whose nearest functional VL differs from
  the exit VL of the table for uniform traffic.

## Preregistration (before Part N starts; `PREREGISTRATION.md`)

**Design rule, fixed now.** The authors may change the two thresholds before the run starts, not afterwards.

1. Test of `LaBFAR_N`: on the 192 fault patterns, both traffic models and the four shares of faulty VLs
   together, per size, the effect of `LaBFAR_N` against `LaBFAR` (mean log ratio over patterns, as in round
   30). `LaBFAR_N` passes if on every size its saturation throughput over the nine loads is not lower by more
   than 1.0 % and its average latency at Lsat is not higher by more than 2.0 % (point estimates; give the
   intervals).
2. If it passes, the design of the paper is `LaBFAR_N` in every comparison; without faults its runs are those
   of the main row if A5 holds. `LaBFAR` and `LaBFAR_T` are reported next to it.
3. If it fails, the design is `LaBFAR_T` wherever the references have tables for the traffic and that row
   exists, and `LaBFAR` elsewhere. `LaBFAR_N` is reported as an ablation.

"The design" below is the row by this rule.

Family 32, Holm over 27 tests, two-sided, effects as in round 31 (mean log ratio over seeds or patterns):

1. Faults: the design against the best DeFT variant of six (`DeFT_P`, `DeFT_B`, `DeFT_Dis`, `DeFT_Ran`,
   `DeFT_P_T`, `DeFT_B_T`; chosen per pattern, traffic model and metric), both traffic models together, for
   each share of faulty VLs (1/16, 1/8, 1/4, 1/2) and size, saturation throughput over the nine loads and
   average latency at Lsat: 24 tests. Under uniform traffic the stored rows of the references are used.
2. Equal router area: the design against the best of the references with 7-flit interposer buffers
   (`DeFT_P_i7`, `DeFT_B_i7`, `MTR_i7`, `RC_i7`, `DeFT_P_T_i7`, `DeFT_B_T_i7`), saturation throughput over the
   six traffic models, per size: 3 tests.

Everything else is descriptive.

## Parts (in this order)

* **N. The main row without a table, under faults.** `LaBFAR_N` with the north VLs faulty (uniform and
  hotspot, three sizes, nine loads, ten seeds: 540 runs) and on the 192 patterns (uniform and hotspot, nine
  loads, the two seeds of the stored rows: 6,912 runs).
* **E. The main row with the table for the traffic.** `LaBFAR_T` in every cell of round 31's `lut_diff.md`
  (33 cells: nine traffic models and the two cases with the north VLs faulty, three sizes) in which a
  selection that it reads differs. Expected: tornado 2x2; randperm on the three sizes; hotspot with the north
  VLs faulty on the three sizes; hotspot 2x2 (8 cells, 720 runs). Nine loads, the ten seeds of the cell.
* **C. Equal router area.** `DeFT_P_T_i7` under hotspot (three sizes); `DeFT_B_T_i7` under chipperm and
  chiptrans (three sizes) and under hotspot (3x3, 4x4). Nine loads, ten seeds (11 cells, 990 runs).
* **D. Loads of 3 and 4 x Lsat.** Every `_T` cell of round 31 without faults (24 cells) and every `LaBFAR_T`
  cell of Part E without faults, ten seeds, as `beyond_runs.csv` of round 30 (about 580 runs).
* **B1. Random fault patterns, hotspot traffic.** `DeFT_P_T` and `LaBFAR_T` on the 192 patterns, nine loads,
  the two seeds of the stored rows (at most 3,456 runs each).
* **B2. DeFT-B with its table for hotspot traffic under faults.** `DeFT_B_T` with the north VLs faulty (three
  sizes, ten seeds, 270 runs) and on the 192 patterns (at most 3,456 runs). If time is short, the patterns of
  B2 are the part to leave out; say so.

Per-run files with the columns of `results_v31_review/tm_eval_runs.csv`: `tm_nolut_runs.csv` (N and A5),
`tm_main_runs.csv` (E), `tm_ipos7_runs.csv` (C), `tm_beyond_runs.csv` (D), `tm_fault_runs.csv` (B1, B2; the
270 runs with the north VLs faulty go to `tm_main_runs.csv`). Variant names as in round 31 (`-p2` where the
base row has it).

## Report

`FINDINGS.md`, `report/`, `paper_data/`, `check_v32_family.py`, commit and push. End with a short summary
that answers, with numbers for 2x2 / 3x3 / 4x4:

1. Gates: A0 to A5, the number of runs per part, dead ends, drops, runs that failed.
2. Which selections the main row reads; how `near` chooses and what a router has to know for it; how the
   default VL of 2x2 was set; in how many source routers per fault mask the nearest functional VL differs
   from the exit VL of the table.
3. `LaBFAR_N` against `LaBFAR` under faults: throughput and latency at Lsat per share and size, with the
   north VLs faulty, and pooled as in the design rule; the verdict of the rule. `LaBFAR_N` against the best
   DeFT variant of six.
4. `LaBFAR_T` against `LaBFAR`, throughput and latency at Lsat, per cell of Part E; and the design against
   `DeFT_P_T`, `DeFT_B_T` and the best reference of seven in these cells.
5. Six traffic models and three further models with the design: throughput and latency against DeFT with its
   own tables and against the best reference of seven (round 31 gave +4.9 / +12.6 / +11.2 % and -0.7 / -1.1 /
   +3.9 % for the six with `LaBFAR`).
6. Equal router area: the design against the best of the six references with 7-flit buffers, six traffic
   models, per size (with tables for uniform traffic: -3.5 / +3.2 / +1.3 %); the same per traffic model.
7. Loads up to 4 x Lsat: the values of answer 5 with eleven loads in place of nine.
8. Faults, hotspot traffic: `DeFT_P_T` against `DeFT_P`, `DeFT_B_T` against `DeFT_B`, `LaBFAR_T` against
   `LaBFAR`, per share and size; the design against `DeFT_P_T` and against the best variant of six.
9. Family 32: the 27 tests with effect, interval, p and Holm; how many of the 24 fault comparisons the design
   is ahead in, and in how many pairs of pattern and traffic model it is behind the best variant, with the
   largest deficit.
10. Anything that you did not expect, and every decision that this file left open.
