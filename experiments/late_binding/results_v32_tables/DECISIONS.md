# v32: decisions

Choices that `PROMPT.md` leaves open, in the order in which they came up. Where there was a choice, the option that does not favour the
main row was taken. The method is that of round 31 (`experiments_v31.py`, `results_v31_review/DECISIONS.md`); what is not said here is
done as there. Nothing here was decided after a result of a part was seen, except where a section says so.

## Before anything ran (10 December)

**The state at the start.** Branch `feat/parametric-topology` at `78eb4cd`, the working tree clean except `results_v32_tables/PROMPT.md`;
no run, no file and no process of round 32 existed. The round starts from the beginning.

**No source file of the simulator is changed and no option is added.** Every new row is an existing row with another table file, and
`LaBFAR_N` has one existing option value changed (`-deft_lb exit near` instead of `exit lut`). "LaBFAR" is the main row of rounds 25 to 31,
`CI_heurLA_X_LF`; the per-run files of the earlier rounds keep that name, and the new rows are named `LaBFAR_T-p2` and `LaBFAR_N-p2`.

### (a) Which selections of a table the main row reads

A table has three selections (`results_v31_review/lut_diff.md`): `exits` (`source_exit` of the `entries` items), `entries_by_destination`,
and `entries` (`destination_entry` of the `entries` items). The main row is `-routing DEFT_LB -deft_lb exit lut -deft_lb entry late`, with
`-deft_lb lut_bias 2` on 2x2 and `lut_bias 0` on 3x3 and 4x4, and without `-deft_lut_entry` (so `src`). It reads a table in two places:

1. **`exits`, at injection, on every size.** `chooseMasks` (`src/DeftLateBinding.cpp:484-502`): with `exit lut` it calls
   `DeftVerticalLinkLut::lookupPair` (line 495) and sets the exit mask of the packet to `entry.source_exit.selected_vl_id` (lines 499-500).
   `entry.destination_entry` is taken only with `entry lut` (lines 501-502), which the main row does not have: its entry mask stays the set
   of all functional VLs of the destination chiplet (line 490). `prepareHeadPacket` (lines 1567-1606) passes that exit mask to the VN
   assignment, and `sourceCanUseEitherVirtualNetwork` (`src/DeftVirtualNetwork.cpp:78-112`) reads no table when it is given an exit mask
   (only `-routing DEFT` looks the exit VL up there).
2. **`entries_by_destination`, in the selection, on 2x2 only.** `selectHeuristic` (`src/DeftLateBinding.cpp:2448-2476`) adds
   `lutBias(rd, o)` to the cost of an offered output only if `lut_bias > 0` (lines 2465-2466). `lutBias` (lines 2047-2059) asks `defaultVl`
   (lines 2018-2041) for the default VL of the phase. On the interposer that is `lookupDestinationEntry(dst)` (lines 2035-2039), the
   `entries_by_destination` item of the destination router, "whatever -deft_lut_entry says" (comment at lines 2015-2017). In the source
   chiplet it is `lookup(...).source_exit.selected_vl_id` (lines 2027-2032), which is the `exits` value again; there the exit mask of the
   main row is that one VL, the chiplet routing is XY, so one output is offered and the term decides nothing.

Nothing else is read for a route. `destination_entry` of the `entries` items is not used by the main row; `lookup`
(`src/DeftVerticalLinkLut.cpp:703-745`) only checks that both selected VLs of the item are functional under the current mask, which is true
for every item of a table that was generated for that mask. The other callers of `defaultVl` are the rows with `-deft_lb entry_commit`
(`commitEntry` and `commitFirst`, lines 2126, 2234 and 2288), the oracle rows (line 531) and the counters of `-deft_lb entry_stats`
(line 1840); the per-packet comparison with the table in `statsForward` / `statsConsumed` (lines 1645-1775) runs only with
`-deft_lb stats_file`. The main row has none of these options. `ranked_vl_ids`, the endpoint ids and the costs of an item are parsed and
checked when the file is loaded and are read by no routing code (round 31).

So **`LaBFAR_T` is another row than `LaBFAR` in a cell if `exits` differ in a key with demand (any size), or, on 2x2 only, if
`entries_by_destination` differ in a key with demand.** Elsewhere it is the stored main row and is not run. With the record of round 31
(`tables_v31.json`) this gives the eight cells that `PROMPT.md` expects for Part E: hotspot with the north VLs faulty on three sizes
(`exits` 6 keys), tornado on 2x2 (`exits` 12, `entries_by_destination` 8), randperm on three sizes (`exits` 4 / 3 / 1) and hotspot on 2x2
(`entries_by_destination` 12). Hotspot on 3x3 and 4x4 differs in `entries_by_destination` only (9 keys), which the main row does not read
there, so `LaBFAR_T` is the main row in those two cells.

### (b) How `near` chooses

`-deft_lb exit near` sets the exit mask to `nearestMember(fs, src)` (`src/DeftLateBinding.cpp:508-509`; `entry near` does the same with the
destination router, lines 510-511; option value parsed at line 471). `nearestMember` (lines 395-409): over the functional VLs of the
router's own chiplet (`functionalMask`, lines 374-382), the VL whose chiplet-side endpoint has the smallest Manhattan distance to the
router in footprint coordinates (`manhattanXY`, line 222; `vlChipX` / `vlChipY`, lines 212-220, from
`DeftTopology::chipletEndpointForVerticalLink`). **Ties go to the lowest VL id**: the loop runs over the ids upwards and replaces the best
only if the distance is strictly smaller (line 403). The VL ids of a chiplet are 4 x chiplet + slot, slots in the order north, east, south,
west, at the local positions (1, 0), (3, 1), (2, 3), (0, 2) of a 4x4 chiplet (`src/DeftTopology.cpp:26-46`, the same positions as in the
table generator).

What a router has to know: its own position in the chiplet, the positions of the (at most four) VLs of its own chiplet, and which of them
are functional. Nothing about the destination, the traffic, the other chiplets or the load; no table and no offline step. Without faults
every router has one nearest VL (no ties) and each VL gets four routers of its chiplet; with faults ties occur, and `near` does not balance.

### (c) The default VL of `LaBFAR_N` on 2x2

No option sets it. `defaultVl` has no other source than the table, and `validateConfiguration` refuses `lut_bias > 0` without a loaded
table that has `entries_by_destination` (`src/DeftLateBinding.cpp:1037-1040`: "lut_bias needs -deft_vl_lut with entries_by_destination").
So, as `PROMPT.md` allows, **`LaBFAR_N` is given a table file that is written from the rule, not by the generator**
(`experiments_v32.py near_tables`, files `luts_v32/near_<size>_<mask>.yaml`): for every fault mask of the round,

* `entries_by_destination` of a destination router = the functional VL of its chiplet nearest to it (footprint Manhattan distance, ties to
  the lowest VL id), which is what `near` would choose for that router;
* `source_exit` of every `entries` item = the same rule for the source router (what `exit near` chooses; the row does not read it, see (a));
* `destination_entry` of an `entries` item (source router, destination chiplet) = the functional VL of the destination chiplet nearest to
  the source router by the same distance and tie rule. No row of this round that is given this file reads it; the loader wants the field.
* `ranked_vl_ids` = the selected VL, then the other functional VLs of the chiplet by distance and id (the loader checks the list; no
  routing code reads it).

The file is checked key by key against the rule by a second implementation that shares no code with the writer (it reads the file with a
YAML parser and computes the positions from the slot coordinates itself), and the simulator's own loader checks the rest (VL of the right
chiplet, functional, endpoints) at the start of every run. `near_tables_v32.json` records the selected VL of every router and the md5 of
each file; `near_diff.md` has the result of the check.

**`LaBFAR_N` gets this file on every size.** On 3x3 and 4x4 (`lut_bias` 0, `exit near`, `entry late`) no selection of a table is read for
a route, so any valid table of the mask gives the same run; the rule-built file is used so that the row needs nothing from the generator
on any size. A control in gate A5 makes runs of `LaBFAR_N` on 3x3 and 4x4 with the table of round 23 instead and compares them statistic
for statistic.

## The gates

**A0.** As `PROMPT.md` words it: `git diff --name-only 1bc919f -- src bin/Makefile` is empty, and the md5 of `bin/noxim` is that of round
31 (`cceaf1100ea42de89b88709ad4657253`, `results_v31_review/regression.md`). The 84-configuration regression is not repeated: the binary
is the same file.

**A1: which 12 runs of each file.** Per file, the rows are grouped by (size, row); the rows of the file are put in a list that a seeded
generator shuffles (`random.Random(3201)`), the list is repeated to twelve entries, and the first four go to 2x2, the next four to 3x3,
the last four to 4x4 (so every row of a file with up to twelve rows appears, and a file with four rows has each row on each size). Within
a (size, row) one stored run is drawn by the same generator. 72 runs; each is built by the code of the round that made it and compared in
every column of the file, as text.

**The tables for the traffic that already exist.** The 33 tables of round 31 (`results_v31_review/luts_v31/`) are used as they are, after
their md5 has been compared with `tables_v31.json`; they are not made again. Parts E, C and D and the 270 north-mask runs of B2 read them.

**A2: the tables of the 192 fault patterns.** The generator call of round 31 (`experiments_v31.gen_cmd`: `--rho` of the size,
`--fault-mask` of the pattern, `--entry-model both`, `--demand-table`, `--traffic-profile-id table-hotspot-time-averaged`), with the
hotspot traffic table at the Lsat load of the pattern: the fourth of its nine loads in `results_v30_grid/load_points_v30.json`, which is
the Lsat of `DeFT_P` with the table for uniform traffic under that mask (round 26). Files `luts_v32/lut_<size>_hotspot_<mask>.yaml`, not
in the repository, like the tables of every round; `tables_v32.json` is.

**The control of A2.** Mask 1 of every (size, share): 12 patterns, 4 per size, one per share. The table generated from the uniform traffic
table at the Lsat load of the pattern under uniform traffic is compared with `luts/v23/lut_<size>_<mask>.yaml` in every key with demand
(under uniform traffic every key has demand) for the three selections. One key that differs stops the round.

**Under uniform traffic a `_T` row is the stored row.** The table for uniform traffic is the table of round 23 (the control above shows it
for 12 patterns; round 31 showed it without faults and with the north masks). So under uniform traffic `DeFT_P_T`, `DeFT_B_T` and
`LaBFAR_T` are `DeFT_P`, `DeFT_B` and the main row of rounds 26 and 30, and no table is generated and nothing is run for them.

**When a `_T` row is run under a fault pattern (hotspot).** `DeFT_P_T`: `exits` or `entries_by_destination` differ in a key with demand.
`DeFT_B_T`: `exits` or `entries` differ. `LaBFAR_T`: (a) above. `DeFT_P_T_i7` and `DeFT_B_T_i7` read what `DeFT_P` and `DeFT_B` read, so
they are run in the cells in which round 31 ran `DeFT_P_T` and `DeFT_B_T` among the six fault-free scenarios of round 25, the scenarios
for which the references with 7-flit interposer buffers exist (11 cells).

**A3: the sample and the protocol.** 8 cells per size: hotspot, chipperm and randperm without faults, hotspot with the north VLs faulty,
and hotspot on mask 1 of each of the four shares. Every one of the six new rows is run in every cell of the sample with the table that it
would read there (a `_T` row with the table for the traffic of the cell also where that table does not differ in a key with demand;
`LaBFAR_N` with the rule-built file). Two workloads per (row, cell): the traffic of the cell at 1.0 x Lsat in drain mode (the protocol of
the over-saturated drain tests of round 10, `experiments_v10.DRAIN_OVERSAT*`: the sources stop at cycle 3000, the run ends when the network
is empty), and the all-pairs burst of round 31 (`drain_v31.csv`), which uses every key of a table. Seed 1, `-pipe_all 2`, `-traffic_rng 1`.
A test passes if the run ends with `drain_completed`, every measured packet was received and there is no dead-end event.

**A5: against which rows, and the control.** The 36 runs are compared with the rows `CI_heurLA_X_LF-p2` of
`results_v25_confirm/eval_runs.csv` in every column except the row name. In addition 16 runs of `LaBFAR_N` on 3x3 and 4x4 (hotspot, mask 1
of each share, at 1.0 and 2.4 x Lsat, seed 151) are made twice, with the rule-built file and with the table of round 23, and compared in
every column: the control of (c).

**`near_diff.md`.** For every fault mask of the round (the 192 patterns, the north masks and the fault-free masks): the number of routers
whose nearest functional VL is not the exit VL of the table for uniform traffic, and, for the entry side that `lut_bias` uses on 2x2, the
number of routers whose nearest functional VL is not the `entries_by_destination` VL of that table.

## During the gates (10 December, before any run of a part)

**A5 holds.** 36 of 36 runs of `LaBFAR_N` without faults are identical to the stored main row in every column (`a5_nolut.md`), and the
control of the table file on 3x3 and 4x4 is identical in 16 of 16 pairs. So, as `PROMPT.md` says, `LaBFAR_N` is not run without faults:
there is no part n0, and in every fault-free cell (the 27 cells; also at equal router area and in the tests 25 to 27 of Family 32) the
stored runs of the main row are the runs of `LaBFAR_N`. The 36 runs of A5 stay in `tm_nolut_runs.csv` (`PROMPT.md`: "`tm_nolut_runs.csv`
(N and A5)").

**A5 at the two loads beyond the ladder (an addition).** Gate A5 is defined at 1.0 and 2.4 x Lsat. Answer 7 reads 3.0 and 4.0 x Lsat,
where the stored runs of the main row would again stand for `LaBFAR_N`. That every router gets the same VL does not depend on the load,
but the check costs 36 runs: the cells of A5 at 3.0 and 4.0 x Lsat, seeds 121 and 122, against the main row in
`results_v30_grid/beyond_runs.csv` (`experiments_v32_more.py a5b`, `a5b_beyond.md`). Result: 36 of 36 identical in every column. These
36 runs are in `tm_nolut_runs.csv` too. The stage is in a second file because the driver is not edited while a chain that imports it
runs.

**A2: a table that the generator does not finish (rule fixed at 12:05, while the plain call of that pattern was still running).** The
generator computes `exits` and `entries_by_destination` with an exact dynamic programme (16 demand points per chiplet) and `entries`, the
selection of `DeFT_B` (the entry VL per source router and destination chiplet), as a MILP per destination chiplet on 3x3 and 4x4 (128
and 240 demand points, above its limit of 64 points for the dynamic programme), with a relative gap of 0 and a time limit of 3,600 s per
MILP; at the limit it ends with "MILP failed" and writes no table. 191 of the 192 tables for hotspot traffic and the 12 control tables
were written by the plain generator call (seconds per table: 2x2 median 104, largest 204, all in the dynamic programme with 48 weighted
points; 3x3 at most 8; 4x4 median 34, with four between 756 and 1,401). For one pattern, 4x4 with 4/16 of the VLs faulty, mask
`0x0330100471A81014`, the plain call was still running after 28 minutes. A trial with a limit of 5 s per MILP (output to a scratch
folder) showed where: the MILP of destination chiplet 0. After 5 s the solver holds an assignment whose objective (3.27468) is within
0.024 % of its bound (3.27389) and cannot prove that it is the optimum; the other 15 chiplets are solved in at most 1 s each.

The rule: **if the plain generator call of a pattern ends with "MILP failed", the table of that pattern is made by `gen_limit_v32.py`:
the same generator code and arguments (through the generator's own `main`), the generator's own limit of 3,600 s per MILP, and one
change, that a MILP which stops at the limit with a feasible assignment counts as solved, so that the table carries the best assignment
found.** Every MILP call of such a table is logged in `tables_limit_v32.json` (seconds, status, objective, bound, gap). If the plain
call ends with a proof after all, its file is the table and the other is discarded. On a mask without a hard MILP the script writes the
file of the plain generator, byte for byte (tried on 4x4 `0x26E020A00402D804`).

Why this option. Only `DeFT_B_T` reads `entries`; `DeFT_P_T` and `LaBFAR_T` read `exits` and `entries_by_destination`, which are the
proven optimum of the dynamic programme in every table, so B1 is not touched by this. The other options were to leave the pattern
without a table for `DeFT_B_T` (the stored `DeFT_B` would then stand for it, which favours the main row wherever the table helps
`DeFT_B`) or to take the pattern out of the tests (15 patterns in two tests of the family). A table whose `entries` for one chiplet are
within a few hundredths of a per cent of the generator's optimum is the nearest thing to what `PROMPT.md` orders, and it is said
wherever `DeFT_B_T` under the fault patterns is reported.

**A2: what happened to that table (13:10).** The plain call ended at 12:37:23 with "MILP failed: Time limit reached. (HiGHS Status 13:
Time limit reached)", so stage `a2` of the gates session ended with an error (code 15) before it had written its record. The call by
the rule (`gen_limit_v32.py 4x4 0x0330100471A81014`, started at 12:05:39 with the generator's limit of 3,600 s per MILP) wrote the
table at 13:05:52. Of its 16 MILP calls, 15 were solved to the optimum in at most 1 s each; call 1, the `entries` of destination
chiplet 0 (723 variables), stopped at the limit after 1,832,244 nodes with objective 3.274678 against a bound of 3.273933, a gap of
0.023 % (`tables_limit_v32.json` has every call). The assignment that the solver holds at a time limit is not reproducible: the trial
with a limit of 5 s had the same objective to six digits and another assignment (the two files differ in 734 lines). So this one
table is in the repository, compressed: `lut_limit_4x4_hotspot_0x0330100471A81014.yaml.gz` (md5 of the unpacked file
`41894e09e635a0562cc867b9210e9ee6`, as in `tables_v32.json` and `tables_limit_v32.json`). To make the runs of `DeFT_B_T` on this
pattern again, unpack it to `luts_v32/lut_4x4_hotspot_0x0330100471A81014.yaml`; the stages skip a table that exists. Stage `a2` was
then run again (13:06 to 13:07, exit 0): it found all 192 tables and the 12 of the control, wrote `tables_v32.json` and `lut_diff.md`,
and the control holds (0 of 12 patterns with a different key). Against the table for uniform traffic this table differs in 4 of 256
`exits`, 16 of 256 `entries_by_destination` and 1,013 of 3,840 `entries`, so all three `_T` rows are run on the pattern.

What the rule can change in the results: only `DeFT_B_T` under hotspot on this one pattern, in the tests of 4x4 at 1/4 (two of the 27
tests, 16 patterns each) and only if `DeFT_B_T` is the best variant there. If the assignment is not the optimum, the optimum is at most
0.023 % better in the generator's objective. `report_v32_more.py` (written while the chain runs) gives these two tests without the
pattern as well.

**A3 in its own session.** The drain tests read the tables of mask 1 of every size and share, the tables of round 31 and the
rule-built files, not the table that was missing. So `a3` was run in its own session (12:05:39 to 13:02:45) while the last table was
generated, not after it; the gates session ended at `a2` and never reached its own `a3`. 288 of 288 tests pass (`drain_v32.csv`). The
table made by the rule is not in the sample of A3 (mask 8 of its share); a table decides which functional VL a packet takes, not
whether the route exists, and a dead-end event in any run of a part stops the chain.

**The numbers of runs (13:10, from `tables_v32.json`).** `DeFT_P_T` is run on all 192 patterns under hotspot (3,456 runs), `LaBFAR_T`
on 133 (64 / 37 / 32; 2,394 runs), `DeFT_B_T` on 180 (52 / 64 / 64; 3,240 runs). With the other parts 19,102 runs
(`python3 experiments_v32.py status`). From the timings of round 30 about 25 hours on this PC; the timing runs give the estimate.

**No budget of hours, no time rule.** `PROMPT.md` sets none ("Scope of this run: all parts"). The chain runs the parts in the order of
`PROMPT.md`: n1 and n2 (Part N), e, c, d, b1, b2a, b2b. "If time is short, the patterns of B2 are the part to leave out": that is the
case only if the user says so or the machine fails. Then a file `~/lbraw/v32/stop_before_b2b` ends the chain before that part, the
report says so, and on a pattern whose `DeFT_B_T` table differs the best variant is taken over the five rows that exist there (`DeFT_B`
with the table for uniform traffic stays among them). "Drops" in answer 1 are parts or cells that were not run; none is planned.

**The thresholds of the design rule.** 1.0 % and 2.0 %, as `PROMPT.md` gives them; nobody changed them before the run. The comparison
is made with the unrounded point estimate; a value exactly at a limit passes ("not lower by more than", "not higher by more than").

**The design if the rule fails.** "`LaBFAR_T` wherever the references have tables for the traffic and that row exists, and `LaBFAR`
elsewhere." In this round the references have their table for the traffic in every cell (the `_T` rows of round 31 and of this round;
under uniform traffic the table for the traffic is the table of round 23, which the control of A2 checks on 12 patterns). `LaBFAR_T`
has runs of its own where a selection that the main row reads differs (Part E, Part B1) and is the stored main row in every other
cell. So the design is then the main row with its own table everywhere: the runs of `LaBFAR_T` where they exist, the stored main row
elsewhere.

**Reference sets.** With faults (the north VLs, the 192 patterns) the references are the six DeFT variants; `MTR`, `RC` and `XY_SP`
have no runs with faults. Without faults they are the five of the paper and the two `_T` rows. The best of a set is chosen per pattern
or scenario, traffic model and metric by the mean over the seeds, that is after the results and in favour of the references, as in
rounds 26 to 31. Where a `_T` row is the stored row, the stored row is named as the best.

**Timing runs (A4).** One set per part and size, about 12 to 50 runs: the loads 0.2, 1.2 and 2.4 x Lsat (Part D: its two loads), the
first seeds of a cell, or seed 151 on masks 1 and 2 of every share for the parts on the fault patterns. They are runs of the parts and
are kept, so they are made after `PREREGISTRATION.md` is committed. Nothing else of this round runs next to a timing set.

**The report scripts were written before any run of a part.** `report_v32.py` and `check_v32_family.py` (which shares no code with the
report or with the report scripts of earlier rounds) were tried on two stand-in result folders in which the new rows are stored rows
under the new names (`DeFT_P_T` := `DeFT_Dis`, `DeFT_B_T` := `DeFT_Ran`, `LaBFAR_T` := `CI_heurLA_O_LF`, the `_i7` rows := `MTR_i7` and
`RC_i7`, the loads beyond the ladder := `MTR`, `RC`, `XY_SP`): one with `LaBFAR_N` := `CI_heurLA_O_LF`, which fails the rule, and one
with `LaBFAR_N` := the main row with a made-up change of at most half a per cent, which passes it. In both, the 6 values of the rule
and the 27 tests agree between the two scripts within 0.005 percentage points, the three values that `PROMPT.md` quotes from rounds 30
and 31 come out, and the family of round 30 under the fault patterns is reproduced in 24 of 24 tests.

## While the chain runs

**The chain (13:11).** `chain_v32.sh all` was started at 13:11:06, after the commit of the pre-registration (`787450f`, pushed at
13:10): the timing runs, then the parts. A loop on the Windows side pushes each commit of the chain (git under WSL has no credentials).

**Two additions to the report, announced at 13:15** (the timing runs had started; no result of a run of a part had been read; the
script is `report_v32_more.py`, its output `report/more.md`). Both are descriptive and outside Family 32.

1. *The pattern whose table is not the proven optimum* (gate A2): the two tests of Family 32 on 4x4 at 1/4 are given again without
   the pattern `0x0330100471A81014`, the Holm adjustment over the 27 tests is repeated with these two replaced, and the rows are shown
   on the pattern itself under hotspot.
2. *Where `LaBFAR_N` loses*: per size, the rank correlation over the 64 patterns between the number of routers whose nearest
   functional VL is not the exit VL of the table for uniform traffic (`near_tables_v32.json`) and the log ratio `LaBFAR_N` / `LaBFAR`
   of the pattern, in THR and in LAT, and the effect in the patterns with at most the median number of such routers and in those with
   more. If the loss of `LaBFAR_N` comes from the routers that the rule moves, it grows with their number.

**The timing runs and the estimate (13:48).** The timing runs took from 13:11 to 13:47 (`runtime_estimate.md`): 20.6 hours for the
19,102 runs with 12 processes, so the chain is expected to end at about 10:00 on 11 December. Nothing is dropped.

**Part n1 (14:22).** 540 of 540 runs, no dead-end event; the chain committed the per-run file (`0082218`). At 14:22 the report scripts
were run on the per-run files as they were then, in a scratch folder outside the repository, to see that they read real runs, and the
table of `LaBFAR_N` with the north VLs faulty (section 3.2 of the summary) was read. Nothing was decided from it: the design rule
reads the 192 patterns, and every part runs whatever the rule gives.

**A third report script, written at 16:00** (part n2 was running; the north-mask runs of n1 had been looked at; no run on a fault
pattern and no run of Parts E, C, D and B had been looked at, and most did not exist). `report_v32_expect.py` -> `report/expect.md`
sets the statements of `PREREGISTRATION.md`, "What I expect", next to the measured values and counts how many are met, as
`report_v31_more.py` did in round 31. The statements are transcribed and none is changed; a value is compared with its range after
rounding to one decimal. Where a statement has no number, the reading was fixed when the script was written:

* "THR between -0.3 and -2.5 % under uniform traffic", "within 1 % under hotspot": per size, over the 64 patterns of the size.
* "The larger losses on 2x2": the THR effect is the lowest on 2x2 under uniform traffic and with both traffic models together (one
  statement, met only if both hold).
* "2x2 and 3x3 close to the 1.0 % limit": the pooled THR effect of the rule lies between -1.5 and -0.5 %.
* "LAT at the Lsat load: +1 to +5 %": the pooled value of the rule, per size.
* "A gain under tornado on 2x2": THR above zero after rounding. "Within 1 % in the other seven cells": THR.
* "4x4 near zero": within 1.0 of zero.
* `DeFT_P_T` "gains 10 to 30 %", `DeFT_B_T` "changes by less than 2 %", `LaBFAR_T` "within 1 %": THR under hotspot per size, over the
  64 patterns (the 12 cells of share and size are given as a note and are not counted).
* "The lead of the design in the 24 tests shrinks by up to 2 points, most on 2x2": per test, the effect against the best variant of
  four minus the effect against the best of six for the same row (for LAT the other way round), between 0 and 2.0 points; "most on
  2x2" is the mean over the four shares, counted once for THR and once for LAT.
* "The comparisons move by less than 1.5 points": THR of the design against `DeFT_P_T` and against the best of seven, for the six
  traffic models and for the three further ones, per size, with ten and with eleven loads against nine (24 values).

That makes 94 ranges and yes-or-no statements. "The latency limit may be the one that decides" is not counted; the table says which
limit decided. The script was tried on the three stand-in folders and on the per-run files of 14:22.

**A fourth report script, written at 16:05** (the same state: the north-mask runs of n1 looked at, no run on a fault pattern looked
at). What prompted it is a result, so it is said here: with the north VLs faulty under uniform traffic `LaBFAR_N` has 0.7 to 1.0 %
less throughput than `LaBFAR` and a latency at 1.0 x Lsat that is 5.9 to 18.2 % higher. The design rule reads the latency at that one
load. `report_v32_extra.py` -> `report/extra.md` gives, for `LaBFAR_N` against `LaBFAR`, the mean latency and the accepted throughput
at each of the nine loads of the ladder (the 192 patterns per size, unit = pattern; the north masks, unit = seed), the number of
patterns in which the latency is more than 2 % higher at each load, and three counters of the two rows at 0.5 and 1.0 x Lsat (hops per
packet in the chiplets and on the interposer, and the load of the busiest functional VL relative to the mean). It is descriptive and
unadjusted and changes nothing in the rule: the verdict of the rule is that of `summary.md`, section 1, with the thresholds and the
load of `PREREGISTRATION.md`.

**Part n2 and the design rule (21:45).** 6,912 of 6,912 runs, no dead-end event (14:21 to 21:44; the estimate was 7.47 h, the part
took 7.37 h); the chain committed the per-run file (`2a06fec`). With this part the test of the design rule is complete, because it
sets `LaBFAR_N` against stored runs of the main row. The report scripts were run in the scratch folder and section 1 was read: THR
-0.4 / -0.3 / -0.1 % (2x2 / 3x3 / 4x4), inside the limit of 1.0 % on every size; LAT at the Lsat load +12.6 / +4.5 / +2.6 %, above the
limit of 2.0 % on every size. **`LaBFAR_N` does not pass, so by the rule of `PREREGISTRATION.md` the design is `LaBFAR_T` where that
row has runs and the stored main row elsewhere, and `LaBFAR_N` is an ablation.** Nothing in the order of the parts depends on the
verdict; every part runs.

**The rounding of the three later scripts, changed at 21:50, after that result had been read.** `report_v32.py` rounds an effect to
two decimals, the value that it writes into its CSV files, and prints that value with one decimal (`report_v25.eci`, as the reports
since round 25 do for comparisons over seeds). `report_v32_more.py`, `report_v32_expect.py` and `report_v32_extra.py` printed the
unrounded effect with one decimal. The two ways differ by 0.1 in about one value of twenty, and they differed in the first number
that was read: the LAT of the rule on 2x2 is 12.55 to two decimals and a little less unrounded, so `summary.md` has +12.6 where the
other files had +12.5. The three scripts now round as `report_v32.py` does (a function `eff` in two of them; in
`report_v32_expect.py` the two-decimal effect is the value that is rounded to one decimal and compared with its range, and a
difference of two effects is taken between two-decimal values). What it changed: in `expect.md` on the runs of that moment one
printed value (+12.5 to +12.6) and no verdict (7 of the 13 statements that could be evaluated are met, before and after); on the
stand-in folders the counts are the same before and after (53 of 94, and 25 of 63 without the last part). The test of the design
rule is not touched: it compares the unrounded values with the limits.

**Parts e, c and d (21:44 to 00:19).** Part e: 720 of 720 runs (21:44 to 22:19; commit `09212e7`). Part c: 990 of 990 (22:19 to
23:41; `a592dcc`). Part d: 580 of 580 (23:41 to 00:19 on 11 December; `7212f1d`). No dead-end event in any of them, and every stage
ended with exit code 0 at its first attempt. The report scripts were run in the scratch folder at 23:19, while part c ran, and at
00:20, after part d, and the sections on Parts E, C and D were read while Part B1 ran. Parts C and D and the cells of Part E without
faults read no run of Part B, so what these sections give is final from 00:20 on; the two columns of Part E that set the design with
the north VLs faulty under hotspot traffic against `DeFT_B_T` and against the best reference wait for part b2a, and the three tests
of the comparison with equal router area have their effect and interval but no Holm verdict until the 24 fault tests exist. Nothing
was decided from what was read: no part, row, load, threshold or script was changed after 21:50.

**Part b1 (00:19 to 05:57 on 11 December).** 5,850 of 5,850 runs (`DeFT_P_T` 3,456, `LaBFAR_T` 2,394), no dead-end event; the
estimate was 5.70 h, the part took 5.62 h; commit `a6238f0`. The report scripts were run in the scratch folder at 05:57 and section 8
was read for `DeFT_P_T` and `LaBFAR_T`. The 24 fault tests of that moment are not the tests of the family: `DeFT_B_T` had no runs on
the patterns yet (part b2b), so the best variant was the best of five in 180 patterns under hotspot traffic. Nothing was decided from
them.

**Part b2a (05:57 to 06:12).** 270 of 270 runs of `DeFT_B_T` with the north VLs faulty under hotspot traffic, no dead-end event;
commit `cd75a4a`. With it the table of Part E is complete (its columns against `DeFT_B_T` and against the best reference in the
three cells with faults).

**Part b2b (06:12 to 09:45).** 3,240 of 3,240 runs of `DeFT_B_T` on the 180 patterns in which the part of the table that it reads
differs under hotspot traffic, no dead-end event; the estimate was 3.66 h, the part took 3.54 h; commit `44502cd`, pushed at 09:48.
With it the 24 fault tests of Family 32 have all six references on every pattern.

## After the chain (11 December)

**The chain ended at 09:45:21 with exit code 0,** 20 h 34 min after its start (13:11:06 on 10 December, the timing runs included);
the timing runs had estimated 20.6 h. Each of the 25 commands of the chain ended with exit code 0 at its first attempt; no run failed
and none was made again. All 19,102 runs exist and no part was dropped; what `PROMPT.md` says for a run that has to be cut (leave out
the last part) was not needed.

**The final report (09:45 to 09:46).** The five scripts were run on the complete per-run files in the folder of the round, in the
order of the README: `report_v32.py`, `check_v32_family.py`, `report_v32_more.py`, `report_v32_expect.py`, `report_v32_extra.py`. Each
ended with exit code 0. `summary.md` (its head): no cell in which a row should have been run and was not, no dead-end event in the new
runs, no run that is in two files or twice in one. `summary.md`, section 9: the three values of earlier rounds that `PROMPT.md` quotes
come out, and the 24 tests of round 30 computed again from the stored runs are identical. `family_check.md`: the 6 values of the
design rule and the 27 tests agree with the report (largest difference of an effect or of an interval end 0.0050 percentage points,
where the report rounds to 0.01), and the 27 verdicts are the same: 22 supported, 2 against the design, 3 not significant. No
report script was changed after 21:50 on 10 December (`report_v32.py` and `check_v32_family.py` not since the commit of the
pre-registration).

**What the complete data changed in the drafts.** The answers and the README section were drafted while the chain ran. Every number
that depended on a part that had not ended was marked in the draft, and after the final report each mark was replaced with the
value of the report. Answers 8 and 9, the answer in short and the section on what was stated in advance were written again on the
complete data, because `DeFT_B_T` on the patterns came last and is one of the six references of the 24 fault tests. Nothing was
decided at the end: no row, reference set, test, threshold or reading of a statement was changed after the results.

**The numbers of `FINDINGS.md` and of the README section.** The tables of `FINDINGS.md` are copied from the report files by a script
(21 tables). Every decimal outside the copied tables (620 with a sign, 189 without) and every decimal of the README section, its
tables included (547 and 65), was looked up by a script in `report/*.md`, the other files of the round and the reports and findings
of rounds 25 to 31: each has a source. Nine triples that the script could not find as a triple are differences in points, values
without their sign or values read from three rows of a table; they were checked by hand. After that the whole of `FINDINGS.md` was
read once more against the final report. The two scripts are tools of the session and are not in the repository;
`check_v32_family.py` is the check of the tested numbers that anyone can run.

**`README.md` and `ARTIFACT.md`.** Both describe the whole experiment. The round adds a section "Round 32" at the end of the README
and, in `ARTIFACT.md`, its seeds (section 1), its rows (section 5), its tables and the table files of `LaBFAR_N` (section 7) and its
files of `paper_data/` (section 10). No statement about an earlier round is changed.
