# v31: decisions

Choices that `PROMPT.md` leaves open, in the order in which they came up. Where there was a choice, the option that does not favour the
main row was taken. Nothing here was decided after a result of Part B was seen, except where a section says so.

## Before the gates (7 December)

**No source file of the simulator is changed and no option is added.** `bin/noxim` is the binary of rounds 29 and 30 (md5 in
`regression.md`). The two new rows are `DeFT_P` and `DeFT_B` of round 25 with another table file: `experiments_v31.job_t` builds the run of
the base row with the code of rounds 25 and 29 (`experiments_v24.job`) and replaces the one argument after `-deft_vl_lut`.

**The reference of the regression (A0).** The 1bc919f build, the last commit of round 29, as in round 30: rounds 30 and 31 change no source
file, so a build of a later commit would be the same program. `regression.md` shows this with `git diff --name-only 1bc919f -- src
bin/Makefile`, and the stage fails if that list is not empty.

**A1 compares 120 runs, not 72.** The first group of `PROMPT.md` is "the main row, `DeFT_P`, `DeFT_B` and `MTR` on hotspot and chipperm,
three sizes, at 1.0 and 2.4 x Lsat, seeds 121 and 122 (48 runs)". Four rows, two scenarios, three sizes, two loads and two seeds are 96
runs; 48 would be one of the two loads or one of the two seeds, and the text does not say which. The whole product is run, so the 48 that
were meant are among them. With the two other groups (12 and 12) the check has 120 runs, and all of them must be identical.

**Which table is "the table for uniform traffic".** The file of round 23 that the old runs read, `luts/v23/lut_<size>_<mask>.yaml`, as it
is on disk (A1 shows that it is the table the old runs used). It is not made again. Uniform traffic is also one of the nine scenarios of
A2: its table for the traffic is generated from the traffic table of uniform traffic like every other one, and `lut_diff.md` shows whether
that reproduces the file of round 23.

**The generator call (A2).** The call of `experiments_v23._gen` (`--chiplets-x`, `--chiplets-y`, `--rho` of the size from
`experiments_v10.CH5`: 0.01 / 0.01 / 0.001, `--fault-mask` of the cell, `--entry-model both`) plus `--demand-table` and
`--traffic-profile-id table-<pattern>-time-averaged`. The profile id is a name that the generator writes into the head of the file; rounds
2 to 8 set it the same way (`experiments_v5._gen`), and no code of the simulator reads it. Without it the head of a table for the traffic
would carry the name of the uniform profile.

**The demand of a cell.** The traffic table of the cell at its Lsat load, the fourth load of the stored ladder (`load_points_v25.json`;
`load_points_v29.json` for tornado, neighbour and randperm). The two cells with the north VL of every chiplet faulty use their own ladder
(the Lsat of `DeFT_P` under that mask).

**Where the tables are, and what is in the repository.** `results_v31_review/luts_v31/lut_<size>_<pattern>_<mask>.yaml`. The 33 files
have about 40 MB together and are not committed, like the tables of every earlier round (`luts/` is not in the repository). What is
committed is `tables_v31.json`: for every table the selected VL of every key (the slot, one digit per key), the md5 of the file, and the
counts of `lut_diff.md`. `python3 experiments_v31.py a2_tables` makes the tables again and fails if a table that was made again has
another selected VL than this record.

**What "identical table" means, and why an identical table is not run.** The simulator looks a table up per packet, by the source router
and the destination (chiplet or router) of that packet, and reads the selected VL of the item; the other fields of an item
(`ranked_vl_ids`, the endpoint ids, the costs) are parsed and checked when the file is loaded and are read by no routing code
(`src/DeftVerticalLinkLut.cpp`, `src/routingAlgorithms/Routing_DEFT.cpp`, `src/DeftVirtualNetwork.cpp`; `ranked_vl_ids` occurs in no
other source file). So two tables that select the same VL in every key that the traffic of a scenario uses give the same run, statistic
for statistic. A **key with demand** is: for `exits`, a source router with demand to another chiplet; for `entries_by_destination`, a
destination router with demand from another chiplet; for `entries`, a (source router, destination chiplet) with demand between them. The
exit VL is stored per (source router, destination chiplet) but depends on the source router only (checked for every table), so `exits` is
counted per source router, as `PROMPT.md` counts it ("routers with demand whose VL changes").

**When a `_T` row is run.** `DeFT_P` reads `exits` and `entries_by_destination`; `DeFT_B` reads `exits` and `entries`. `DeFT_P_T` is run in
a cell if `exits` or `entries_by_destination` differ in a key with demand, `DeFT_B_T` if `exits` or `entries` differ. `PROMPT.md` says
"every (size, scenario) whose `entries` differ" for B2; a cell in which only the exit VLs differed would be another row for `DeFT_B` too,
so both are counted. B2 is without faults: where the table of `DeFT_B` differs with the north mask, `lut_diff.md` says so and the row is
not run.

**The stop rule of A2.** The counts of `DeFT_P` (`exits`, `entries_by_destination`) of all 33 cells are compared with the table of
`PROMPT.md`, zero for every cell that it does not list. One cell that differs stops the round (`a2_tables` ends with an error).

**Drain tests (A3).** Every (row, table) that Part B runs: `DeFT_P_T` with the tables of its B1 cells (the cells with the north mask
included), `DeFT_B_T` with the tables of its B2 cells. The protocol of round 26 (`experiments_v26_eval.drain_jobs`): all pairs, seed 1,
`-pipe_all 2`, `-traffic_rng 1`. An all-pairs test uses every key of a table, also the keys without demand.

**Per-run files.** `tm_eval_runs.csv` for the scenarios of round 25 (it extends `results_v25_confirm/eval_runs.csv`) and
`tm_heldout_runs.csv` for tornado, neighbour and randperm (it extends `results_v29_review/heldout_runs.csv`); both have the columns of
those two files, which are the same. The rows are named `DeFT_P_T-p2` and `DeFT_B_T-p2`.

**The time rule.** One timing set per part and size (the runs of the part on that size at 0.2, 1.2 and 2.4 x Lsat with the first seeds,
from 121, or from 181 for tornado, neighbour and randperm; as many seeds as make the set at least as large as the number of processes, so
that a set runs at the width of the part), one after the other; the runs are runs of the design and are kept. The order of work is the order
of priority: B1 (hotspot, then tornado and randperm), then `DeFT_B_T` under chipperm and chiptrans, then the rest of B2 (the order
within the rest is decided in the section "After the gates"). At the end of the timing runs and of every part the time
since the start of the timing runs plus the estimate of what is still to run, at the speed measured until then, is compared with 8 h;
above it, parts are dropped from the end, and B1 and the two chiplet patterns are never dropped. What was dropped is taken back in the
reverse order if it fits again.

**The paper is not in the repository.** Answer 8 (which sentences of the abstract and the conclusion change) is written against the
claims that `PROMPT.md` and the prompts of rounds 25 to 30 attribute to the paper, not against the text of draft v13. Which sentence
carries which number is for the author to check.

## After the gates, before the pre-registration (7 December)

**What A2 found for `DeFT_B` beyond the prompt.** `PROMPT.md` expects `DeFT_B_T` "under hotspot only where A2 finds a difference on 3x3 or
4x4". A2 finds one on both: 390 of 1,152 `entries` with demand differ on 3x3 and 1,440 of 3,840 on 4x4, while the largest share of one VL
is the same with both tables (25.2 and 25.1 per cent). The problem has many assignments of almost the same cost, and with unequal weights
the solver returns another one. By the rule of this round ("a key with demand whose selected VL differs") the row is another row there
and is run (180 runs). Under uniform, localized and movinghot the tables of `DeFT_B` do not differ on any size.

**The order within "the rest of B2".** `PROMPT.md` fixes: B1, then chipperm and chiptrans of B2, then the rest of B2. Within the rest,
`DeFT_B_T` under hotspot on 3x3 and 4x4 (180 runs) is run before tornado, neighbour and randperm (810 runs), and is dropped after them:
hotspot is one of the six scenarios of round 25, so the comparison "the main row against the best of seven references over the six" is
complete only with it, and it is the smaller part. The order of work is b1a, b1b, b2a, b2e, b2b, b2c, b2d; the time rule drops b2d
(randperm), b2c (neighbour), b2b (tornado), b2e (hotspot), in this order.

**`DeFT_B_T` with the north mask is not run.** The tables of `DeFT_B` differ under hotspot with the north VL of every chiplet faulty on
every size (`lut_diff.md`). B2 is "without faults" in `PROMPT.md`, so these three cells are not run and no comparison of this round uses
`DeFT_B` with its own tables under a fault mask. The seven references are used for the fault-free scenarios only.

**"DeFT with its own tables" in a group of scenarios.** In a comparison over several scenarios (the six of round 25, the five scenarios
not used for tuning, the three further scenarios) the reference "`DeFT_P` with its own tables" is, per (size, scenario), `DeFT_P_T` where
that row is run and `DeFT_P` where its table for the traffic is its table for uniform traffic; the same for `DeFT_B`. In the set of
seven references a `_T` row is counted as the best reference of a (size, scenario, metric) only where it was run and its mean over the
seeds is strictly better than that of every other reference.

**The analysis code is committed with the pre-registration.** `report_v31.py` and `check_v31_family.py` were written before any run of
Part B and tried on a stand-in directory in which the two new rows are existing rows of rounds 25 and 29 under another name (`DeFT_P_T` :=
`DeFT_B`, `DeFT_B_T` := `DeFT_P`), so that the known values of those rows had to come out (they did). The stand-in is not in the
repository.

**What was looked at before the pre-registration.** The per-run files of rounds 25 and 29 (existing rows only: effects per scenario
against `DeFT_P` and `DeFT_B`, the best reference per scenario, the mean accepted throughput per load and the busiest VL per load), the
tables of A2 and `lut_diff.md`. No run of Part B existed.

## After the pre-registration (7 December)

**A second report script, written before any result.** `report_v31_more.py` (`report/more.md`) was written after the pre-registration was
committed and while the first part of B1 was running, and it was committed before any result of Part B was looked at. It sets the ranges
of `PREREGISTRATION.md` and the statements of `PROMPT.md` next to the measured values and says for each whether it was met, and it adds
descriptive tables that `report_v31.py` does not have (the `_T` rows against single references, the busiest VL into a chiplet per load,
the accepted throughput per load under tornado and randperm). It changes nothing of `report_v31.py` and of the family. A measured value
is compared with its range after rounding to one decimal, the precision in which the ranges were stated. It was tried on the stand-in
directory first, and it compares every effect that is also in `paper_data/tables_effects.csv` with that file.

**The chain commits each part; the push is made from the Windows side.** `chain_v31.sh` commits the per-run file and `time_rule.md` at the
end of every part. Git under WSL has no credentials for the remote, so a loop on the Windows side pushes each of these commits within a
minute.

**A report on the first part before the other parts were done.** When part b1a had ended (`DeFT_P_T` under hotspot, 540 runs), the report
scripts were run on a copy of the per-run file in a scratch folder, so that the answers whose cells were complete could be written while
the other parts ran. Family 31 needs only these cells and the runs of round 25, so its result was known from then on. No line of
`report_v31.py`, `check_v31_family.py` and `report_v31_more.py` was changed after that, and the design did not change: the parts still
to run were those of the pre-registration, in its order, under its time rule.

**A third report script, written after results had been seen.** `report_v31_extra.py` (`report/extra.md`) was written after the result of
part b1a had been seen, and its header says so. The reason: LAT and P99 are read at 1.0 x Lsat, and Lsat is the knee of `DeFT_P` with the
tables for uniform traffic, which the prompt fixes ("it is not recomputed for a new row"). With the table for the traffic the knee of
`DeFT_P` moves above that load under hotspot, so the LAT effect of the round depends on where the fixed load falls between the two
knees. The script prints the mean latency and the LAT effects at each of the nine loads in the cells in which a `_T` row was run (X1 to
X4). It is descriptive, tests nothing and replaces no number: the LAT and P99 of the round, of Family 31 and of `paper_data/` are those
at 1.0 x Lsat, as pre-registered. Its column of 1.0 x Lsat is compared with `paper_data/tables_effects.csv`.

**One more table in that script, also after results (X5).** With the north VL of every chiplet faulty `summary.md` gives the hotspot cell
only, per size. The paper's figure with that mask is over its two scenarios together (uniform and hotspot; round 30 quotes +21.1 / +24.2 /
+23.6 % against `DeFT_P`), so X5 gives that group against `DeFT_P` and against `DeFT_P` with its own tables, and under hotspot the main
row against the better of `DeFT_P_T` and `DeFT_B`. `DeFT_B` is there with the table for uniform traffic: `DeFT_B_T` was not run with a
fault mask, because B2 is without faults.

**A last table in that script, after the results of the chiplet patterns (X6).** Family 31 compares the main row with `DeFT_P` with its
own tables, as the prompt defines it. After part b2a `DeFT_B_T` is the better DeFT row under chipperm and chiptrans, so a reader who asks
for the gain over DeFT may mean the better of the two DeFT rows, each with its own table. X6 gives the main row against the better of
`DeFT_P` and `DeFT_B` per (size, scenario, metric), with the tables for uniform traffic and with their own tables: per scenario, over the
six scenarios of round 25 and over tornado, neighbour and randperm. By construction it is the less favourable comparison for the main row.
It is descriptive and replaces no number of the family.

**The time rule dropped nothing.** The timing runs put the seven parts at 2.66 h. The rule was applied at the end of every part and
never came near the budget: the chain ended 2.62 h after the start of the timing runs (0.985 times the estimate), of 8 h.

**The session was interrupted once while the last part ran** (a usage limit, at about 20:30 on 7 December). The chain ran on
unattended and committed the per-run file of the last part by itself. The report was run and the findings were written after the
interruption, from the complete per-run files. Drafts of the answers had been written on partial data before it; answers 6 and 8 and
the short answer were rewritten for the complete data, because the results of `DeFT_B_T` under tornado, neighbour and randperm came
last and changed them (under tornado `DeFT_B_T` is ahead of the main row on every size).

**The numbers of `FINDINGS.md` and of the README section were checked by a script** against `report/*.md`, the other files of the
round and the findings of rounds 25 to 30: every decimal outside the copied tables has a source. The triples that the script could not
find as a triple are differences in points, values without their sign or values read from three rows of a table; they were checked by
hand.
