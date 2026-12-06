# paper_data (round 30)

One CSV per table. Written by `report_v30.py` from the per-run CSVs of `results_v30_grid/` together with those of the rounds that they extend
(`results_v26_faults/fault_rate_runs.csv`, `results_v25_confirm/eval_runs.csv`, `results_v29_review/ipos7_runs.csv`, `heldout_runs.csv`, `depth_fault_runs.csv`,
`results_v28_anchor/fault_runs.csv`, `novlrep_runs.csv`); nothing here is edited by hand. Definitions: `../PREREGISTRATION.md`.

**THR** = the largest accepted throughput over the nine loads of the ladder (0.2 to 2.4 x Lsat of DeFT_P); columns named `four_loads` hold the value with THR over the
loads 0.5, 1.0, 1.4 and 2.0 x Lsat, as the earlier rounds reported it. LAT, P99 = mean and 99th-percentile latency at 1.0 x Lsat. Under faults the unit is the mask
(effects, intervals and tests over the 16 masks of a size and rate); without faults the unit is the seed (ten seeds).

| file | table | rows |
|---|---|---|
| `fault_rate_effects_9.csv` | Part B: `fault_rate_effects.csv` of round 26 with THR over the nine loads: the main row against the best reference and against each DeFT variant, per size and fault rate, with the four-load value of round 26 and the difference; the verdicts of family 26' and of round 26 | size x rate x reference x metric |
| `fault_rate_per_mask_9.csv` | Part B: `fault_rate_per_mask.csv` of round 26 with THR over the nine loads (and over the four loads in further columns): per mask and traffic pattern, the best reference and THR, LAT and P99 of the five rows (mean over the two seeds) | size x rate x mask x traffic |
| `equal_area_i7_9.csv` | Part C: the main row against the best of the four references with 7-flit interposer buffers, the best of the two DeFT variants and the best of MTR and RC with these buffers, without faults, THR over the nine loads on both sides, with the four-load value of round 29 | size x scenario group x set of references x metric |
| `equal_area_faults_i7.csv` | Part E: under random VL faults the main row (4-flit buffers) against the DeFT variants with 7-flit interposer buffers (the best of two, the best of four where run, each row), next to the comparisons with 4-flit and with 6-flit buffers; each variant against itself with 4-flit buffers | size x rate x row x references x traffic x metric |
| `beyond_ladder.csv` | Part D: mean accepted throughput, mean latency and delivered share of every row at the eleven loads (0.2 to 4.0 x Lsat) | scenario x size x row x load |
| `beyond_effects.csv` | Part D: the THR effect of the main row against DeFT_P and against the best reference with the highest load at 2.4, 3.0 and 4.0 x Lsat | scenarios x size x reference x highest load |
| `grid_more.csv` | Part F: `CI_heurLA_O_LF`, `EB_best` and `LB_noVLrep` under faults with THR over the nine loads, next to the four-load values; the share of the main row's gain that `EB_best` reaches | part x size x rate x row x reference x metric |
