# Decisions v30 (what the prompt left open)

The rule: where the prompt leaves a choice, the option that does not favour our methods; each choice is written here when it is made.

## Before the gates (2 December)

* **The reference of the regression (A0).** The prompt asks for the regression "with the current build". The reference is the build of
  the last commit of round 29 (1bc919f), exported with `git archive` and built in a separate tree by `build_ref.sh`; the second
  reference is the e7569b1 build, against which round 29 was checked. `bin/noxim` is the binary that ran round 29 (built on
  24 November); the reference build has the same md5 (cceaf110...), so the sources of the last commit build the binary that is used.
  No source file of the simulator is touched in this round, and nothing is built again.
* **One driver, `experiments_v30.py`, and no change of an earlier file.** Rows are built by the code of the round that defined them
  (`experiments_v25.row_args` for the rows of rounds 25 and 26, `experiments_v28_eval.row_args` for `EB_best` and `LB_noVLrep`,
  `experiments_v29_rows.row_args` for `X_i7`). The two new rows `DeFT_Dis_i7` and `DeFT_Ran_i7` are `experiments_v25.row_args` of
  `DeFT_Dis` and `DeFT_Ran` with `-buffer_ipos 7` appended, exactly as `experiments_v29_rows.py` builds `DeFT_P_i7`.
* **Per-run files that two parts write.** The prompt sends F1 to `fault_grid_runs.csv` (with Part B) and E1, E2 and E3 to
  `ipos7_fault_runs.csv`. Each part has a raw folder of its own; the stage that writes its CSV adds its rows to the file (refused if
  a row of the part is in the file already) and deletes its raw folder. No file of an earlier round is written.
* **E1 in two halves.** "The rates 1/16 and 4/16 first" and "within E1, the rates 2/16 and 8/16 go before the rates 1/16 and 4/16":
  E1 is run as two parts, `e1a` (1/16, 4/16) and `e1b` (2/16, 8/16), in that order, and `e1b` is one item of the drop order. The order
  of work is B, C, D, e1a, e1b, E2, F1, F2, F3, E3; the drop order is its end backwards (E3, F3, F2, F1, E2, e1b).
* **The reuse check compares text.** A run that is made again is written with the CSV code of its round and compared with the row of
  the per-run file in every column, as text (the full precision that the file holds), as rounds 28 and 29 did.
* **The loads beyond the ladder** are computed by the expression of the ladder and, like a load of the ladder, raised by one grid step
  if not above the load before them (it does not happen: `load_points_v30.md`).

## The timing runs and the hand-over (2 December, 12:00)

* **The timing sets** are in `PREREGISTRATION.md` ("Time rule"): per size, runs of Part B (240), Part C (72), Part D (92) and E1 (96), one
  set after the other with 12 processes. The loads of a set are chosen so that their mean is close to the mean of the loads of the
  part (Part B: 0.2, 1.2, 2.4 x Lsat for the five new loads 0.2 to 2.4; E1: 0.5, 1.2, 2.4 for its nine loads, a little above their
  mean, so E is estimated a little long). F1, F2 and F3 are estimated with the set of Part B, E2 and E3 with the set of E1.
* **The clock** starts when the timing runs start (`~/lbraw/v30/t_start.txt`, 12:00:20 on 2 December). Nothing else of this round ran
  next to them; the gates were finished before.
* **The hand-over to the chain of the parts does not wait for the session**: `after_t_v30.sh` (detached) starts `chain_v30.sh run`
  when the timing chain has ended with code 0. `runtime_estimate.md` and `drops.json` are committed when I am back.

## After the timing runs (2 December, 13:55)

* **The estimate and the first drop.** The timing runs ended at 13:53:55 (1 h 54 min, 1,500 runs, none missing). Estimate of all
  ten parts: 81.8 h for 63,888 runs, above the 80 h; by the rule E3 (the last item of the order of work) is dropped, and what is run
  is estimated at 71.8 h (`runtime_estimate.md`, `drops.json`). E3 is taken back by the rule of the restore if the measured speed
  allows it (`time_rule.md`, written at the end of every part).
* **What else ran on the PC during the timing runs:** nothing of this round; the session wrote the report script and a check script
  (an editor, no run). The Windows side was not looked at beyond that.
* **The watcher did not start the chain; it was started by hand 53 s after the end of the timing runs (13:54:48).** `after_t_v30.sh`
  tested `tmux has-session -t lb_v30`, and tmux matches a session name by its beginning: the session of the watcher itself, `lb_v30w`,
  answered the test, and the watcher wrote "the chain of the parts exists already". Nothing was run twice and nothing was lost; the
  53 s are inside the 80 h. The test now asks for the exact name (`-t =lb_v30`).

## While the chain ran (2 to 5 December)

* **The chain ran without a stop and without me for most of the time.** The session ended twice while it ran. Each part checked its
  runs (none missing, none twice, no dead-end event), wrote its per-run file, deleted its raw folder and applied the time rule by
  itself (`time_rule.md` has the moment of every part). What needed the session was the commit: the per-run files of B, C, D and of
  the first half of E1 were committed on 4 December, those of the second half of E1, E2, F1, F2 and F3 on 6 December, not at the end
  of each part as the prompt asks. Nothing was run twice and no file was changed between its writing and its commit.
* **The report tables of B, C and D were written while E and F still ran** (commit b5dcda4). No run of a later part depended on
  them, and nothing of the design was changed after they were seen.

## At the end of the runs (5 and 6 December)

* **E3 was not run, and it is not run after the budget.** The time rule kept E3 dropped at the end of every part; at the end of the
  last part 72.69 h had passed and E3 was estimated at 10.05 h, 82.74 h together. The 80 h ended on 5 December at 20:00. The prompt
  takes a dropped part back "if the measured speed allows it"; it did not, so I did not start E3 in the 7.3 h that were left (it would
  have been cut off or have run past the budget), and I did not run it after the budget either. This is not the option that favours
  our methods less in its effect: E3 can only add references to the comparison at the rates 1/16 and 2/16. It is the option that
  keeps the rule that was stated in advance. `FINDINGS.md` says in its first paragraph, in answer 9 and in its limits that this
  comparison is not measured, and gives what is known without it (E2 at 4/16; the 4-flit variants at 1/16 and 2/16). Family 30 does
  not need E3: it is against the two variants of E1 and is complete.
* **Nothing was retuned and no row was changed; the simulator was not touched.** `bin/noxim` is the binary of the regression (A0)
  through all parts.
* **The four-load values of round 26 are computed again here**, from `fault_rate_runs.csv`, and equal round 26's `primary.csv` in
  24 of 24 tests. They are the values against the best of the four DeFT variants (at 4/16: THR +2.6 / +3.2 / +4.9 %). The findings of
  round 29 quote +2.6 / +3.3 / +5.2 % for the same rate; that is the comparison with the best of two variants and is not used here.
* **Tables that the prompt did not ask for** and that are in the report because they explain a number: B.6 to B.9 (the structure of
  the mask, which variant is the best, where the largest accepted throughput is, THR over nine against four loads per row), C.3
  (the main row against `MTR_i7` and `RC_i7` alone), C.5, D.2 to D.4, E.2 (next to the 4-flit and the 6-flit variants), E.4 to E.6.
  They are descriptive and unadjusted. Only the two families are tested.
* **Changes of the report script after results were seen.** `report_v30.py f` stopped twice on a per-cent sign in a formatted line;
  both were fixed before a table of Part F had been read. Then two columns were added to F.3 (the bound with four loads, the bound in
  LAT) so that the clause of round 28 can be read from one table. No definition and no verdict was changed.
* **Facts of Part D that are in `FINDINGS.md` and in no table** were computed after the results were seen, from
  `paper_data/beyond_ladder.csv`: the share of the offered load that is delivered (22 to 80 % at 2.4 x Lsat, 13 to 62 % at 4.0), the
  load at which the mean accepted throughput of a row is the largest, the rows that are more than 3 % below their largest value at
  4.0 x Lsat, the (scenario, size) in which every row rises by more than 2 % or stays within 2 %, and the rank of the main row by its
  rise. They are descriptive. The thresholds (2 %, 3 %) are those of the expectations in `PREREGISTRATION.md`.
* **The rule for the abstract** (`PREREGISTRATION.md`, Part D: a change above 2 points of an effect over the six scenarios) does not
  apply: the largest change is 0.9 points. The nine-load values stay.
* **`FINDINGS.md`: the tables are copies.** A scratch tool copies each table from `report/` by the heading of its section; no figure
  of a table is typed. The figures of the text were compared with the report files by a second scratch tool (every signed decimal,
  every "a / b / c" and "a / b / c / d"); what it did not find are differences computed by hand and values of rows that are not next
  to each other in a table (B.6, D.2), and these were checked by hand.
* **Answer 11 is written without the paper.** The draft is not in the repository. As in round 29 the answer goes through the claims
  that the prompt attributes to the paper and the headline numbers of rounds 25 to 29.
* **README and `ARTIFACT.md`** are the two files of the directory that the prompt asks to update. In the README a section for round
  30 is added and no earlier section is changed. In `ARTIFACT.md` the sentence on the loads of the fault runs, the list of the report
  scripts, the variables and the check scripts get round 30.
* **The keepalive of WSL** was started before the first detached job and is stopped when the last commit of the round is pushed.
  `~/lbraw/v30` holds only the file with the start time.
