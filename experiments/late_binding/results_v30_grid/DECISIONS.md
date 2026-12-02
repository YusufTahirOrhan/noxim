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
