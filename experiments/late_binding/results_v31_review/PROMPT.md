# Prompt v31 (short form): DeFT and DeFT-B with tables for the traffic under test

Repository: the Noxim fork, branch `feat/parametric-topology` (last commit 369a36a, round v30). Work
in `experiments/late_binding/results_v31_review/`. Save this prompt there as `PROMPT.md` and commit
it with step A0.

If this is a fresh session, read `experiments/late_binding/README.md` (rounds 23 to 30),
`results_v30_grid/FINDINGS.md`, `other/deft_vl_lut_generator.py` (the docstring: `--demand-table`,
`--entry-model`), `experiments_v5.py` (`_gen` and the row `DeFT_tm`: how rounds 2 to 8 made tables
for the traffic of a scenario), `experiments_v23.py` (`luts`: how today's tables were made),
`experiments_v25.py` (`points`, the nine-load ladder) and `experiments_v29_eval.py`.

## Where we are

Draft v12 of the paper was reviewed twice from outside. All findings were checked against the code,
the per-run files and the RTL; draft v13 has the corrections and no result changed. One finding
cannot be settled without runs. **The round takes no side: the new values go into the paper
whichever way they move.**

**DeFT ran with tables for uniform traffic in every scenario.** The referee: the paper may show
that late binding "beats the wrong table". I checked this with the generator, without simulation
(the load term weighted with the demand of the scenario, `--demand-table`):

- `DeFT_P` (exit VL by source router, entry VL by destination router): the tables for the traffic
  are **identical** to the tables for uniform traffic under uniform, localized, chipperm,
  chiptrans, movinghot and neighbour, on 2x2, 3x3 and 4x4, without faults and with the north VL of
  every chiplet faulty. The routers of a chiplet send and receive equal inter-chiplet demand there.
- They differ in these cases (routers with demand whose VL changes; fault-free unless stated):

  | scenario | 2x2 exit / entry | 3x3 | 4x4 |
  |---|---|---|---|
  | hotspot | 0 / 12 | 0 / 9 | 0 / 9 |
  | hotspot, north VLs faulty | 6 / 18 | 6 / 18 | 6 / 18 |
  | tornado | 12 / 8 | 0 / 0 | 0 / 0 |
  | randperm | 4 / 3 | 3 / 3 | 1 / 2 |

  Under hotspot the table for the traffic leaves the hot router alone on its VL: that VL carries
  49.0 -> 36.2 % (2x2), 65.7 -> 57.1 % (3x3) and 76.5 -> 70.6 % (4x4) of the inter-chiplet traffic
  into its chiplet. The paper's gain of the main row over DeFT_P under hotspot is +21.3 / +21.5 /
  +24.4 % in THR.
- `DeFT_B` (entry VL by source router; the model that rounds 1 to 22 called DeFT): on 2x2 its
  tables for the traffic differ under chipperm (44 of 64 entries with demand), chiptrans (24 of
  32), tornado, neighbour and randperm, and not under uniform, localized, hotspot and movinghot.
  With the tables for uniform traffic, up to 75 % of the traffic into a chiplet uses one VL under
  the two chiplet patterns. Rounds 2, 6 and 8 ran the matched tables (`DeFT_tm` against `DeFT`):
  THR under chipperm +16.9 % (2x2), +19.5 % (3x3), +32.4 % (4x4); within 1 % under the other four
  scenarios of those rounds. That was before rounds 19 and 23, with seven loads and other seeds.

This prompt is the short form of the round. Packet order, the fault masks of round 26 and long runs
are not in it and are not to be started.

## Standing rules

- Commit and push after every step; commit only in the noxim repo.
- Never stop to ask; take the conservative option (the one that does not favour our methods) and
  record it in `DECISIONS.md`.
- Stop only on a drain-test FAIL, a failed regression check, a dead-end event, a mismatch in the
  reuse check (A1) or in the table check (A2).
- **No source file of the simulator is changed and no simulator option is added.** If you think a
  change is needed, stop and say why.
- No file of an earlier round is modified. New runs go to new per-run files with the columns of the
  files they extend.
- WSL keepalive before the first detached job. Long jobs detached in tmux, logged, resumable. Raw
  outputs deleted after aggregation.
- `PREREGISTRATION.md` before any run of Part B, with your own expectations; `DECISIONS.md`,
  `FINDINGS.md`, per-run CSVs, `report/`.
- Every option of the rows as in round 25 (`-pipe_all 2`, the VN options, `-traffic_rng 1`).
- **Loads: the stored ladders.** Every cell keeps the nine loads of `load_points_v25.json`
  (`load_points_v29.json` for tornado, neighbour, randperm). Lsat stays the Lsat of `DeFT_P` with
  the tables for uniform traffic; it is not recomputed for a new row.
- **Seeds: no new seed.** 121 to 130 for the scenarios of round 25, 181 to 190 for tornado,
  neighbour and randperm. Every new run is paired with existing runs of the same seed.

## Rows

| Row | Definition |
|---|---|
| `DeFT_P`, `DeFT_B`, `MTR`, `RC`, `XY_SP`, `CI_heurLA_X_LF` (**main**) | as rounds 25 and 29; not rerun except in A1 |
| `DeFT_P_T` | new: `DeFT_P` with the table generated for the traffic of the scenario: the generator call of `experiments_v23.luts` (same rho, same mask, `--entry-model both`) plus `--demand-table <traffic table of the scenario>`. The demand is the table of the cell at its Lsat load (the result does not depend on the load; for movinghot the generator averages over the phases) |
| `DeFT_B_T` | new: `DeFT_B` with the same table file (it reads `entries`, as `DeFT_B` does) |

---

## Part A: gates

- **A0.** Regression with the current build (84 / 84). Commit `PROMPT.md`.
- **A1. Reuse check.** Rerun and compare every statistic of the CSV row: the main row, `DeFT_P`,
  `DeFT_B` and `MTR` on hotspot and chipperm, three sizes, at 1.0 and 2.4 x Lsat, seeds 121 and 122
  (48 runs, `results_v25_confirm/eval_runs.csv`); the main row and `DeFT_P` on hotspot with the
  north VL of every chiplet faulty, three sizes, at 1.0 x Lsat, seeds 121 and 122 (12 runs); the
  main row and `DeFT_P` on tornado and randperm, three sizes, at 1.0 x Lsat, seed 181 (12 runs).
  All 72 must be identical. If one differs, **stop** and say which. The tables for uniform traffic
  are those of round 23 (regenerate them with `experiments_v23.luts` if the files are gone); this
  check shows that they are the tables the old runs used.
- **A2. Tables** -> `luts_v31/` and `lut_diff.md`.
  - Generate the table for the traffic of every scenario (nine scenarios, three sizes; fault-free,
    and the north mask for uniform and hotspot). For 3x3 and 4x4 the `entries` problems go to the
    MILP, as in round 5; record the solver, its version and the time.
  - `lut_diff.md`: per (size, scenario, mask) the number of keys with demand whose selected VL
    differs from the table for uniform traffic, separately for `exits`, `entries_by_destination`
    (`DeFT_P`) and `entries` (`DeFT_B`), and the largest share of a chiplet's incoming and outgoing
    inter-chiplet demand on one VL with each table.
  - **Check against my numbers:** for `DeFT_P` (`exits` and `entries_by_destination`) the table
    above must come out, and zero for every other scenario. If `DeFT_P`'s table differs where I
    found none, or not where I found a difference, **stop** and report.
  - A row whose table for the traffic is identical to its table for uniform traffic is **not
    run**: its `_T` row is the existing row. Say so per cell in `lut_diff.md`.
- **A3. Drain tests** of `DeFT_P_T` and `DeFT_B_T` with every new table that differs (all pairs, as
  round 26).
- **A4.** `PREREGISTRATION.md`: the design below, Family 31, what I state in advance, and what you
  expect. Committed with `lut_diff.md` before any run of Part B.

---

## Part B: tables for the traffic under test

**B1. `DeFT_P_T`** (pre-registered). Nine loads, ten seeds: hotspot on three sizes, fault-free (270
runs) and with the north VL of every chiplet faulty (270); tornado on 2x2 (90); randperm on three
sizes (270). 900 runs.

**B2. `DeFT_B_T` without faults** (pre-registered for chipperm and chiptrans, descriptive for the
rest). Nine loads, ten seeds, every (size, scenario) whose `entries` differ by A2: I expect
chipperm and chiptrans on three sizes (540 runs), tornado, neighbour and randperm (up to 810), and
hotspot only where A2 finds a difference on 3x3 or 4x4.

**Family 31** (Holm over 12 two-sided tests, as Family 26'; effect = mean log ratio over the seeds,
THR = largest accepted throughput over the nine loads, LAT = average latency at the Lsat load):
for each size, the main row against `DeFT_P_T` under hotspot, THR and LAT (6 tests); for each size,
the main row against "DeFT with its own tables" over the six scenarios of round 25, i.e. `DeFT_P_T`
under hotspot and `DeFT_P` under the other five, THR and LAT (6 tests).

**Descriptive, in the report:** `DeFT_P_T` against `DeFT_P` per cell (what the table gives DeFT);
the same for `DeFT_B_T` against `DeFT_B`; the main row against the best reference per scenario and
over the six, with the reference set of the paper (five) and with the two `_T` rows added (seven);
under which scenarios a `_T` row becomes the best reference; the three further scenarios the same
way; the 99th percentile next to LAT.

**What I state in advance.** If the VL of the hot router alone limits DeFT under hotspot, its
throughput can rise by up to 35 / 15 / 8 % (2x2 / 3x3 / 4x4) with the table for the traffic. I
expect a smaller rise, because the link from the boundary router to the hot router carries the
same traffic with both tables. I expect the lead of the main row over DeFT under hotspot to shrink
on every size, most on 2x2, and the six-scenario gain over DeFT (paper: +7.3 / +14.1 / +12.0 %) to
fall by one to three points. For `DeFT_B_T` I expect a large rise under the two chiplet patterns
(rounds 2 to 8), and I do not know whether it then passes MTR and RC there.

---

## Time rule

- Timing runs after the gates, as in round 30; nothing of their results is looked at before the
  pre-registration is committed. From the seconds per run of round 30 I expect about 1.5 h for B1
  and 2 h for B2.
- Order of priority: **B1, then chipperm and chiptrans of B2, then the rest of B2**. Budget: **8 h**
  from the start of the timing runs; above it, drop from the end. B1 and the two chiplet patterns
  of B2 are never dropped.

## Report

`report/summary.md` and `FINDINGS.md` answering:

1. Regression, reuse check, drain tests: all pass? How many runs compared, identical in every
   statistic?
2. `lut_diff.md`: does `DeFT_P` agree with my table? For `DeFT_B`: under which scenarios and sizes
   do the tables for the traffic differ, and how uneven are the tables for uniform traffic there?
3. Family 31: how many of 12 supported, which against?
4. Hotspot: `DeFT_P_T` against `DeFT_P` and the main row against `DeFT_P_T`, THR, LAT and the 99th
   percentile per size, fault-free and with the north mask, next to the paper's values against
   `DeFT_P`.
5. The six scenarios with DeFT's own tables: the THR and LAT effect per size, next to +7.3 / +14.1
   / +12.0 % and -33.0 / -34.3 / -33.9 %. The same for the five scenarios not used for tuning
   (localized, movinghot, tornado, neighbour, randperm; paper: +4.9 / +9.0 / +9.6 % against
   `DeFT_P`), with `DeFT_P_T` under tornado on 2x2 and under randperm.
6. `DeFT_B_T`: the rise over `DeFT_B` per scenario and size. Does a `_T` row become the best
   reference anywhere? The main row against the best of seven references, per scenario and over
   the six, next to the paper's values against the best of five (0.0 / +6.7 / +6.0 % in THR).
7. Tornado on 2x2 and randperm: the same two comparisons.
8. In one paragraph: which sentences of the paper's abstract and conclusion change after this
   round, and which hold with a new number.

Also write `paper_data/`: `tables_effects.csv` (per size, scenario or scenario group, pair of rows
and metric: effect, 95 % interval, p, Holm) and `tables_per_cell.csv`.

## Order

A0 -> A1 -> A2 -> A3 -> A4 (pre-registration) -> timing runs -> B1 -> B2 -> report. Update the
README (round 31) and `ARTIFACT.md` (the `_T` rows). Give a short summary at the end with the eight
answers.
