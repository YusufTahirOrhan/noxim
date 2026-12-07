# Pre-registration v31: DeFT and DeFT-B with tables for the traffic under test

Written and committed, with `lut_diff.md` and `tables_v31.json`, before any run of Part B (the timing runs included). The prompt of the
round is `PROMPT.md`; choices that it left open are in `DECISIONS.md`. **The round takes no side: the new values go into the paper
whichever way they move.** Nothing is retuned, no existing row is changed, no simulator option is added and no source file of the
simulator is touched; no file of an earlier round is modified. Packet order, the fault masks of round 26 and long runs are not part of
this round.

The question: every DeFT row of the paper ran with tables made for uniform traffic, in every scenario. Does the main row keep its lead
over DeFT when DeFT gets the table that its own generator makes for the traffic under test?

## Gates (done; results)

* **A0, regression** (`regression.md`): `bin/noxim` has the md5 of the build of 1bc919f, the last commit of round 29; the 84
  configurations are byte-identical to that build with the options absent and with every option given at its default, and to the
  e7569b1 build (84 / 84 three times). No source file of the simulator differs from 1bc919f.
* **A1, reuse check** (`reuse_check.md`): 120 runs of rounds 25 and 29 made again with this binary and the tables of round 23 on disk
  (the main row, `DeFT_P`, `DeFT_B`, `MTR` on hotspot and chipperm at 1.0 and 2.4 x Lsat, seeds 121 and 122: 96 runs; the main row and
  `DeFT_P` on hotspot with the north VL of every chiplet faulty: 12; on tornado and randperm, seed 181: 12). **120 / 120 are identical
  in every column of their per-run file**, so the files in `luts/v23/` are the tables the old runs used.
* **A2, tables** (`lut_diff.md`, `tables_v31.json`): 33 tables for the traffic (nine scenarios fault-free, uniform and hotspot with the
  north VL of every chiplet faulty, three sizes). **`DeFT_P` agrees with the table of `PROMPT.md` in 33 of 33 cells**: its selected VLs
  differ, in keys with demand, under hotspot (`exits` / `entries_by_destination`: 0 / 12, 0 / 9, 0 / 9 on 2x2, 3x3, 4x4), under hotspot
  with the north mask (6 / 18 on every size), under tornado on 2x2 (12 / 8) and under randperm (4 / 3, 3 / 3, 1 / 2), and nowhere else.
  The VL of the hot router carries 49.0 -> 36.2, 65.7 -> 57.1 and 76.5 -> 70.6 per cent of the inter-chiplet demand into its chiplet,
  as in `PROMPT.md`. `DeFT_B`: its `entries` differ under chipperm, chiptrans, tornado, neighbour and randperm on every size (on 2x2:
  44 of 64, 24 of 32, 32 of 48, 44 of 128, 11 of 49 keys with demand) and under hotspot on 3x3 and 4x4 (390 of 1,152 and 1,440 of
  3,840, with the same largest share of one VL), and not under uniform, localized and movinghot. With the tables for uniform traffic
  the busiest VL of `DeFT_B` takes 75.0 / 43.8 / 81.2 per cent of the demand into a chiplet under chipperm and 75.0 / 62.5 / 93.8 under
  chiptrans; with the tables for the traffic 25.0.
* **A3, drain tests** (`drain_v31.csv`): `DeFT_P_T` with its 10 tables and `DeFT_B_T` with its 17 tables, all pairs, as round 26:
  **27 / 27 pass**, every packet delivered, no dead-end event.

## Rows

| row | definition | runs |
|---|---|---|
| `CI_heurLA_X_LF` (**main**), `DeFT_P`, `DeFT_B`, `MTR`, `RC`, `XY_SP` | as rounds 25 and 29 | read from `results_v25_confirm/eval_runs.csv` and `results_v29_review/heldout_runs.csv`; not rerun |
| `DeFT_P_T` | `DeFT_P` (`experiments_v25.row_args`) with the table of the cell in `luts_v31/` in place of the table of round 23 | new, B1 |
| `DeFT_B_T` | `DeFT_B` with the same table file (it reads `exits` and `entries`) | new, B2 |

A `_T` row is run in a cell only if the part of the table that its base row reads selects another VL than the table of round 23 in at
least one key with demand (`lut_diff.md`). In every other cell the simulator looks up the same VL for every packet, so the `_T` row
**is** the existing row there and is not run. "`DeFT_P` with its own tables" means `DeFT_P_T` where it is run and `DeFT_P` elsewhere; the
same for `DeFT_B`.

Every run as in round 25: `-pipe_all 2`, `-deft_up_keep 1 -deft_rr_fallback 1 -deft_vn_rr 1`, `-traffic_rng 1`, 10,000 cycles with
2,000 of warm-up. A run of a `_T` row is the run of its base row built by the code of rounds 25 and 29 with the one argument after
`-deft_vl_lut` replaced (`experiments_v31.job_t`).

## Loads and seeds

No ladder is measured. Every cell keeps its nine stored loads (`results_v25_confirm/load_points_v25.json`;
`results_v29_review/load_points_v29.json` for tornado, neighbour and randperm): 0.2, 0.5, 0.8, 1.0, 1.2, 1.4, 1.6, 2.0 and 2.4 x Lsat,
where Lsat is the Lsat of `DeFT_P` with the tables for uniform traffic. It is not recomputed for a new row. No new seed: 121 to 130 for
the scenarios of round 25, 181 to 190 for tornado, neighbour and randperm. Every new run is paired with the existing runs of the same
cell, load and seed.

## Part B: the runs (2,430)

Nine loads and ten seeds per cell, 90 runs per (row, cell).

| part | row | cells | runs | per-run file |
|---|---|---|---|---|
| b1a (B1) | `DeFT_P_T` | hotspot on 2x2, 3x3, 4x4, fault-free and with the north VL of every chiplet faulty | 540 | `tm_eval_runs.csv` |
| b1b (B1) | `DeFT_P_T` | tornado on 2x2; randperm on 2x2, 3x3, 4x4 | 360 | `tm_heldout_runs.csv` |
| b2a (B2) | `DeFT_B_T` | chipperm and chiptrans on 2x2, 3x3, 4x4 | 540 | `tm_eval_runs.csv` |
| b2e (B2) | `DeFT_B_T` | hotspot on 3x3 and 4x4 | 180 | `tm_eval_runs.csv` |
| b2b, b2c, b2d (B2) | `DeFT_B_T` | tornado, neighbour, randperm on 2x2, 3x3, 4x4 | 810 | `tm_heldout_runs.csv` |

B1 has 900 runs, B2 1,530. The per-run files have the columns of `eval_runs.csv` of round 25 and `heldout_runs.csv` of round 29; the
rows are named `DeFT_P_T-p2` and `DeFT_B_T-p2`. `DeFT_B_T` is not run with the north mask (B2 is without faults).

## Metrics, units and tests

* **THR** of a row in a cell and seed = its largest accepted throughput over the nine loads. **LAT**, **P99** = mean and
  99th-percentile latency at 1.0 x Lsat (the fourth load).
* As rounds 25 and 29: per seed R_s = the mean over the scenarios of a group of ln(row / reference), paired by seed; the effect is
  100 x (exp(mean of R_s) - 1) % with the 95 % t interval and the two-sided one-sample t test over the ten seeds. The best of a set of
  references is taken per (size, scenario, metric): the reference with the best mean over the seeds.
* The mean over the five scenarios not used for tuning (localized, movinghot on seeds 121 to 130; tornado, neighbour, randperm on
  seeds 181 to 190) is, as in round 29, the mean of the five per-scenario mean log ratios as a percentage, each scenario on its own
  seeds, without a test.
* A dead-end event in any run stops the round. A part is reported when none of its runs is missing.
* Where a row has its largest accepted throughput at the last load of the ladder, its THR is a lower bound; the report counts these
  cells for the `_T` rows, their base rows and the main row.

### Family 31 (the only family; Holm at 0.05 over its 12 two-sided tests)

For each size (2x2, 3x3, 4x4):

* (a) the main row against `DeFT_P_T` under hotspot, fault-free, in THR and in LAT (6 tests);
* (b) the main row against `DeFT_P` with its own tables over the six scenarios of round 25 (uniform, localized, hotspot, chipperm,
  chiptrans, movinghot), that is `DeFT_P_T` under hotspot and `DeFT_P` under the other five, in THR and in LAT (6 tests).

A test is *supported* if its adjusted p is below 0.05 and the effect is on the side of the main row (THR higher, LAT lower), *against*
if it is below 0.05 on the other side, *not significant* otherwise. The family is computed a second time by `check_v31_family.py`,
which shares no code with `report_v31.py`. Both scripts are committed with this file; they were tried on a stand-in in which the new
rows are existing rows under another name (`DECISIONS.md`).

### Descriptive (unadjusted, in the report)

* `DeFT_P_T` against `DeFT_P` per cell, and `DeFT_B_T` against `DeFT_B` per cell: THR, LAT, P99.
* Hotspot with the north VL of every chiplet faulty: `DeFT_P_T` against `DeFT_P` and the main row against `DeFT_P_T`, next to the
  values against `DeFT_P`.
* The main row against the best reference per scenario and over the six scenarios, with the reference set of the paper (`DeFT_P`,
  `DeFT_B`, `MTR`, `RC`, `XY_SP`) and with the two `_T` rows added (seven); under which scenarios a `_T` row becomes the best reference.
  The three further scenarios the same way.
* The five scenarios not used for tuning against `DeFT_P` and against `DeFT_P` with its own tables (`DeFT_P_T` under tornado on 2x2
  and under randperm).
* `DeFT_B_T` against `DeFT_P` with its own tables and against the best of `MTR` and `RC`.
* P99 next to every LAT; the mean accepted throughput per load of the rows under hotspot, chipperm and chiptrans.
* Every value next to the value of the paper that it stands beside. The report computes the values of the paper again from the runs of
  rounds 25 and 29 (+7.3 / +14.1 / +12.0 % and -33.0 / -34.3 / -33.9 % against `DeFT_P` over the six scenarios; +21.3 / +21.5 / +24.4 %
  under hotspot; 0.0 / +6.7 / +6.0 % against the best of five; +4.9 / +9.0 / +9.6 % over the five scenarios not used for tuning) and
  says so if one does not come out.

## What `PROMPT.md` states in advance

Quoted: "If the VL of the hot router alone limits DeFT under hotspot, its throughput can rise by up to 35 / 15 / 8 % (2x2 / 3x3 / 4x4)
with the table for the traffic. I expect a smaller rise, because the link from the boundary router to the hot router carries the same
traffic with both tables. I expect the lead of the main row over DeFT under hotspot to shrink on every size, most on 2x2, and the
six-scenario gain over DeFT (paper: +7.3 / +14.1 / +12.0 %) to fall by one to three points. For `DeFT_B_T` I expect a large rise under
the two chiplet patterns (rounds 2 to 8), and I do not know whether it then passes MTR and RC there."

## What I expect

Written before any run of Part B existed. What I looked at: the per-run files of rounds 25 and 29 (existing rows), the tables of A2 and
`lut_diff.md`. `FINDINGS.md` will set every range below next to the measured value and say whether it was met.

**Reasoning.** (1) Per unit of injection rate, the entry VL of a hot router carries 6.5 / 14.7 / 26.0 packets with the table for uniform
traffic and 4.8 / 12.8 / 24.0 with the table for the traffic (2x2 / 3x3 / 4x4); the link from its boundary router to the hot router
carries 5.2 / 13.2 / 24.4 with both. In the stored runs the accepted throughput of `DeFT_P` under hotspot flattens just above the Lsat
load on every size, with the busiest VL into a chiplet at about 0.40 flits per cycle on all three sizes (a link carries at most 0.5 with
`-pipe_all 2`): the VL of the hot router is the likely limit. If the link behind it is the next limit at the same level, the rise is
bounded by about +25 / +11.5 / +6.6 %, below the 35 / 15 / 8 % of `PROMPT.md`. (2) `DeFT_B`, whose entry VL depends on the source router
and which therefore spreads the traffic of a hot router over all the VLs of its chiplet, is +17.9 / +18.6 / +21.5 % above `DeFT_P` in THR
under hotspot in the stored runs and is the best of the five references there on every size; the main row is +2.9 / +2.5 / +2.4 % above
`DeFT_B`. A table by destination router keeps all inter-chiplet traffic of a hot router on one VL and one link, so I expect `DeFT_P_T`
below `DeFT_B` on 3x3 and 4x4 and near it on 2x2. (3) LAT is taken at the Lsat load, which is the knee of `DeFT_P` with the table for
uniform traffic; a row whose knee moves up by a few per cent has a much lower latency at that load, so the LAT lead of the main row
should shrink more than the THR lead. (4) Under chipperm and chiptrans `DeFT_P` is within 2 % of the best of `MTR` and `RC` in THR, and
its tables are balanced (25 % per VL); `DeFT_B_T` gets the same balance, so I expect it near `DeFT_P`. On 3x3 under chipperm `DeFT_B` is
already the best of the five references (+7.5 % above `DeFT_P`) with 43.8 % on one VL, so there a balanced `DeFT_B_T` should be the best
reference.

**B1, THR, in per cent** (2x2 / 3x3 / 4x4; in brackets the stored value of the main row against `DeFT_P`):

| comparison | hotspot | hotspot, north VLs faulty | tornado on 2x2 | randperm |
|---|---|---|---|---|
| `DeFT_P_T` against `DeFT_P` | +10 to +20 / +5 to +13 / +3 to +8 | +15 to +30 / +8 to +18 / +4 to +11 | +6 to +14 | +3 to +9 / -1.5 to +1.5 / 0 to +3 |
| the main row against `DeFT_P_T` | +1 to +10 / +7.5 to +15.5 / +15 to +21 (+21.3 / +21.5 / +24.4) | +0.5 to +13.5 / +10 to +20 / +14 to +21 (+30.6 / +29.6 / +26.2) | 0 to +7.5 (+13.8) | -12 to -7 / +16 to +19.5 / +11.5 to +15 (-4.3 / +17.6 / +15.0) |

**LAT at the Lsat load, the main row against `DeFT_P_T` under hotspot, fault-free:** -5 to -25 / -10 to -35 / -20 to -45 %
(stored against `DeFT_P`: -60.0 / -54.7 / -52.5).

**Family 31.** (a) THR and LAT under hotspot: the ranges above; all six on the side of the main row. The one I am least sure of is THR
on 2x2, where `DeFT_P_T` may come close to the main row; I put the chance that it is not supported at about one in four. (b) The six
scenarios against `DeFT_P` with its own tables: THR +4.1 to +5.6 / +11.8 to +13.1 / +10.5 to +11.5 % (paper +7.3 / +14.1 / +12.0; a
fall of 1.7 to 3.2, 1.0 to 2.3 and 0.5 to 1.5 points), LAT -22.5 to -25.5 / -26.5 to -30 / -28 to -32.5 % (paper -33.0 / -34.3 /
-33.9); all six supported. So I expect 12 of 12 supported, or 11 with THR under hotspot on 2x2 not significant.

**The five scenarios not used for tuning** against `DeFT_P` with its own tables, THR: +0.5 to +3.1 / +8.7 to +9.3 / +8.9 to +9.6 %
(paper +4.9 / +9.0 / +9.6): a clear fall on 2x2, where the tables of `DeFT_P` are uneven under tornado (33.3 % of a chiplet's demand
on one VL, 25.0 with the table for the traffic) and under randperm (40.0 -> 30.8), and almost none on 3x3 and 4x4.

**B2, `DeFT_B_T` against `DeFT_B`, THR, in per cent** (2x2 / 3x3 / 4x4):

| chipperm | chiptrans | tornado | neighbour | randperm | hotspot (3x3 / 4x4) |
|---|---|---|---|---|---|
| +50 to +65 / +3 to +20 / +80 to +100 | +9 to +16 / +25 to +36 / +38 to +52 | +32 to +58 / +14 to +23 / +3 to +9 | +15 to +26 / +2 to +9 / +13 to +23 | +10 to +24 / +5 to +11 / +9 to +17 | -2 to +2 / -2 to +2 |

**Does `DeFT_B_T` pass `MTR` and `RC` under the chiplet patterns?** I expect it within 3 % of the best of the two in THR under chipperm
on 2x2 and 4x4 and under chiptrans on every size, and I cannot say on which side; under chipperm on 3x3 I expect it above both, by 3 to
20 %. Under tornado, neighbour and randperm I expect it to stay below `RC`.

**The best of seven references.** I expect `DeFT_B_T` to become the best reference in THR under chipperm on 3x3, and there the lead of
the main row to fall from +25.4 % to between +8 and +20 %; under hotspot `DeFT_B` (or, on 3x3 and 4x4, `DeFT_B_T` within noise of it)
stays the best, and `DeFT_P_T` becomes the best reference in THR nowhere. Over the six scenarios, the main row against the best of
seven in THR: -0.7 to 0.0 / +4.0 to +6.2 / +5.2 to +6.0 % (paper, against the best of five: 0.0 / +6.7 / +6.0).

**Where I differ from `PROMPT.md`.** Not in direction. I expect the lead under hotspot on 2x2 to shrink to a few per cent, which is more
than "shrinks"; and I expect the cost to the paper to be larger in LAT than in THR.

## Time rule

* Timing runs first (`experiments_v31.py t_timing`): one set per part and size, the runs of the part on that size at 0.2, 1.2 and 2.4 x
  Lsat with the first seeds, as many seeds as make the set at least as large as the number of processes (12). They are runs of the
  design and are kept. Nothing of their results is looked at before this file is committed: this file is committed before they start,
  and `chain_v31.sh` refuses to start otherwise.
* Order of work = order of priority: b1a, b1b (B1), b2a (chipperm and chiptrans of B2), b2e (hotspot of B2), b2b, b2c, b2d (tornado,
  neighbour, randperm of B2).
* Budget: 8 h from the start of the timing runs. At the end of the timing runs and of every part: the time since the start plus the
  estimate of what is still to run, at the speed measured until then. Above 8 h, parts are dropped from the end of the order (b2d, b2c,
  b2b, b2e); **B1 and the two chiplet patterns of B2 are never dropped**. What was dropped is taken back, in the reverse order, if it
  fits again. Every decision is written to `time_rule.md` by a stage that reads the clock and counts finished runs and opens no result.
* From the seconds per run of round 30 I expect about 3 h for the 2,430 runs, so I expect nothing to be dropped.

## What stops the round

A dead-end event in any run; a failed check of a raw folder (a missing or unreadable run). The gates have passed.

## Files

`PROMPT.md`, `DECISIONS.md`, `regression.md`, `reuse_check.md`, `lut_diff.md`, `tables_v31.json`, `luts_v31/` (the tables; not in the
repository, made again by `experiments_v31.py a2_tables` and checked against `tables_v31.json`), `drain_v31.csv`, `runtime_estimate.md`,
`time_rule.md`, `drops.json`, `tm_eval_runs.csv`, `tm_heldout_runs.csv`, `report/` (`summary.md`, `primary.csv`, `family_check.md`),
`paper_data/` (`tables_effects.csv`, `tables_per_cell.csv`), `FINDINGS.md`.
