# A1: the runs of earlier rounds are reproduced by the build of this round (experiments_v30.py a1_reuse)

Every new run of this round is put next to runs of an earlier round at other loads. So runs of those rounds are made again with `bin/noxim` as it is now
(md5 cceaf1100ea42de89b88709ad4657253) and the row definitions of their round, and compared with the rows of the per-run file: every column of that file, as text
(accepted throughput, mean latency, P99, injected and received packets, dead-end events, the VL counters and the counters of the selection).

| per-run file | runs made again | found in the file | identical in every column |
|---|---|---|---|
| round 26, `fault_rate_runs.csv`: the six rows on mask 1 of every (size, rate), uniform and hotspot traffic, at 1.0 and 2.0 x Lsat of the mask, seed 151 | 288 | 288 | 288 |
| round 25, `eval_runs.csv`: the main row, DeFT_P and MTR on hotspot and chiptrans traffic, three sizes, at 2.4 x Lsat, seeds 121 and 122 | 36 | 36 | 36 |
| round 29, `ipos7_runs.csv`: `DeFT_P_i7` and `RC_i7` on uniform and hotspot traffic, three sizes, at 1.0 x Lsat, seeds 121 and 122 | 24 | 24 | 24 |
| round 29, `heldout_runs.csv`: the main row and DeFT_P on tornado traffic, three sizes, at 2.4 x Lsat, seed 181 | 6 | 6 | 6 |
| round 28, `fault_runs.csv`: `EB_best` on mask 1 of every (size, rate) it has (the rates 1/16 and 4/16), uniform traffic, at 1.0 x Lsat, seed 151 | 6 | 6 | 6 |
| round 28, `novlrep_runs.csv`: `LB_noVLrep` on mask 1 of every (size, rate) (four rates), uniform traffic, at 1.0 x Lsat, seed 151 | 12 | 12 | 12 |

**372 / 372 runs identical in every column.**
