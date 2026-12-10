# A1: stored runs of rounds 26 to 31 are reproduced (experiments_v32.py a1)

Every new run of this round is put next to stored runs of the same cell, load and seed. So 12 stored runs of each of six per-run files are made again
with `bin/noxim` as it is now (md5 cceaf1100ea42de89b88709ad4657253), the row definitions of their round, the tables of round 23 as they are on disk (for `tm_eval_runs.csv`: the tables
of round 31, whose md5 was compared with `tables_v31.json` first), and compared with the row of the file in every column, as text (accepted throughput,
mean latency, P99, injected and received packets, dead-end events, the VL counters and the counters of the selection). The 12 runs of a file: four per
size; the rows of the file in a list shuffled by `random.Random(3201)` and repeated to twelve entries, and within a (size, row) one stored run drawn by the
same generator.

| per-run file | runs made again | found in the file | identical in every column | rows | sizes |
|---|---|---|---|---|---|
| round 30, `results_v30_grid/fault_grid_runs.csv` | 12 | 12 | 12 | CI_heurLA_O_LF 2, CI_heurLA_X_LF 2, DeFT_B 2, DeFT_Dis 2, DeFT_P 2, DeFT_Ran 2 | 4 per size |
| round 26, `results_v26_faults/fault_rate_runs.csv` | 12 | 12 | 12 | CI_heurLA_O_LF 2, CI_heurLA_X_LF 2, DeFT_B 2, DeFT_Dis 2, DeFT_P 2, DeFT_Ran 2 | 4 per size |
| round 30, `results_v30_grid/ipos7_grid_runs.csv` | 12 | 12 | 12 | DeFT_B_i7 3, DeFT_P_i7 3, MTR_i7 3, RC_i7 3 | 4 per size |
| round 29, `results_v29_review/ipos7_runs.csv` | 12 | 12 | 12 | DeFT_B_i7 3, DeFT_P_i7 3, MTR_i7 3, RC_i7 3 | 4 per size |
| round 30, `results_v30_grid/beyond_runs.csv` | 12 | 12 | 12 | CI_heurLA_X_LF 2, DeFT_B 2, DeFT_Dis 1, DeFT_P 2, DeFT_Ran 1, MTR 2, RC 1, XY_SP 1 | 4 per size |
| round 31, `results_v31_review/tm_eval_runs.csv` | 12 | 12 | 12 | DeFT_B_T 6, DeFT_P_T 6 | 4 per size |

**72 / 72 runs identical in every column.**

The runs:

* `fault_grid_runs.csv`: CI_heurLA_O_LF 2x2-uniform 0x4000 0.013 s151; DeFT_Dis 2x2-hotspot 0x6420 0.005 s152; CI_heurLA_X_LF 2x2-hotspot 0x0808 0.0105 s152; DeFT_B 2x2-hotspot 0xC473 0.0034 s151; DeFT_Ran 3x3-hotspot 0x000000028 0.0025 s152; DeFT_P 3x3-uniform 0x200000800 0.01 s152; CI_heurLA_O_LF 3x3-hotspot 0x000001700 0.0007 s151; DeFT_Dis 3x3-uniform 0xC40181282 0.0055 s152; CI_heurLA_X_LF 4x4-uniform 0x1000008008800000 0.0105 s152; DeFT_B 4x4-uniform 0x29EA885D5E4E2DA6 0.0007 s152; DeFT_Ran 4x4-uniform 0x0220002000406005 0.0105 s152; DeFT_P 4x4-uniform 0x0808002000000004 0.018 s151
* `fault_rate_runs.csv`: DeFT_Ran 2x2-uniform 0x0020 0.006 s152; CI_heurLA_O_LF 2x2-hotspot 0x0892 0.003 s151; CI_heurLA_X_LF 2x2-hotspot 0x0001 0.0035 s151; DeFT_B 2x2-hotspot 0x7C49 0.0062 s152; DeFT_Dis 3x3-uniform 0x000800800 0.004 s151; DeFT_P 3x3-uniform 0xA4E3D9923 0.0038 s152; DeFT_Ran 3x3-hotspot 0x409141980 0.0066 s151; CI_heurLA_O_LF 3x3-hotspot 0x096000000 0.0015 s151; CI_heurLA_X_LF 4x4-hotspot 0x1008000800207001 0.0021 s152; DeFT_B 4x4-uniform 0x0420000004000200 0.014 s152; DeFT_Dis 4x4-uniform 0x726A7CC0AA6CCE65 0.0014 s152; DeFT_P 4x4-uniform 0x4000080008000100 0.014 s151
* `ipos7_grid_runs.csv`: MTR_i7 2x2-chipperm 0x0000 0.0025 s124; RC_i7 2x2-chiptrans 0x0000 0.009 s125; DeFT_P_i7 2x2-localized 0x0000 0.0255 s125; DeFT_B_i7 2x2-localized 0x0000 0.019 s126; MTR_i7 3x3-chipperm 0x0 0.012 s126; RC_i7 3x3-uniform 0x0 0.008 s130; DeFT_P_i7 3x3-chiptrans 0x0 0.0065 s122; DeFT_B_i7 3x3-localized 0x0 0.023 s129; MTR_i7 4x4-chipperm 0x0 0.0095 s127; RC_i7 4x4-hotspot 0x0 0.0038 s121; DeFT_P_i7 4x4-movinghot 0x0 0.0006 s126; DeFT_B_i7 4x4-movinghot 0x0 0.0045 s121
* `ipos7_runs.csv`: DeFT_P_i7 2x2-movinghot 0x0000 0.004 s121; RC_i7 2x2-chipperm 0x0000 0.016 s126; DeFT_B_i7 2x2-uniform 0x0000 0.018 s125; MTR_i7 2x2-chipperm 0x0000 0.006 s125; DeFT_P_i7 3x3-chipperm 0x0 0.0075 s125; RC_i7 3x3-chipperm 0x0 0.0105 s130; DeFT_B_i7 3x3-chipperm 0x0 0.0105 s128; MTR_i7 3x3-chiptrans 0x0 0.0075 s122; DeFT_P_i7 4x4-localized 0x0 0.025 s122; RC_i7 4x4-hotspot 0x0 0.0022 s127; DeFT_B_i7 4x4-localized 0x0 0.0175 s130; MTR_i7 4x4-chiptrans 0x0 0.0043 s125
* `beyond_runs.csv`: MTR 2x2-neighbour 0x0000 0.0315 s184; DeFT_B 2x2-randperm 0x0000 0.05 s182; DeFT_P 2x2-uniform 0x0000 0.039 s127; CI_heurLA_X_LF 2x2-hotspot 0x1111 0.024 s130; DeFT_Ran 3x3-hotspot 0x111111111 0.0112 s121; XY_SP 3x3-neighbour 0x0 0.0255 s188; RC 3x3-chiptrans 0x0 0.0165 s125; DeFT_Dis 3x3-hotspot 0x111111111 0.0112 s122; MTR 4x4-hotspot 0x0 0.0048 s124; DeFT_B 4x4-neighbour 0x0 0.038 s185; DeFT_P 4x4-chipperm 0x0 0.024 s126; CI_heurLA_X_LF 4x4-randperm 0x0 0.0225 s184
* `tm_eval_runs.csv`: DeFT_B_T 2x2-chiptrans 0x0000 0.023 s130; DeFT_P_T 2x2-hotspot 0x1111 0.005 s128; DeFT_B_T 2x2-chiptrans 0x0000 0.009 s122; DeFT_P_T 2x2-hotspot 0x0000 0.009 s121; DeFT_B_T 3x3-chiptrans 0x0 0.001 s124; DeFT_P_T 3x3-hotspot 0x0 0.0015 s130; DeFT_B_T 3x3-chipperm 0x0 0.012 s127; DeFT_P_T 3x3-hotspot 0x111111111 0.0056 s129; DeFT_B_T 4x4-chiptrans 0x0 0.0034 s130; DeFT_P_T 4x4-hotspot 0x0 0.0016 s123; DeFT_B_T 4x4-hotspot 0x0 0.0013 s122; DeFT_P_T 4x4-hotspot 0x1111111111111111 0.0032 s129
