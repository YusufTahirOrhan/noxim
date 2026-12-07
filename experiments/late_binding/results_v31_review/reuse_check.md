# A1: the runs of rounds 25 and 29 are reproduced with the tables of round 23 (experiments_v31.py a1_reuse)

Every new run of this round is paired with existing runs of the same seed. So runs of rounds 25 and 29 are made again with `bin/noxim` as it is now
(md5 cceaf1100ea42de89b88709ad4657253), the row definitions of their round and the tables for uniform traffic of round 23 as they are on disk, and compared with the rows of the
per-run file: every column of that file, as text (accepted throughput, mean latency, P99, injected and received packets, dead-end events, the VL counters
and the counters of the selection). Identity shows that the files in `luts/v23/` are the tables the old runs used.

| per-run file | runs made again | found in the file | identical in every column |
|---|---|---|---|
| round 25, `eval_runs.csv`: the main row, DeFT_P, DeFT_B and MTR on hotspot and chipperm, three sizes, at 1.0 and 2.4 x Lsat, seeds 121 and 122 | 96 | 96 | 96 |
| round 25, `eval_runs.csv`: the main row and DeFT_P on hotspot with the north VL of every chiplet faulty, three sizes, at 1.0 x Lsat, seeds 121 and 122 | 12 | 12 | 12 |
| round 29, `heldout_runs.csv`: the main row and DeFT_P on tornado and randperm, three sizes, at 1.0 x Lsat, seed 181 | 12 | 12 | 12 |

**120 / 120 runs identical in every column.**

The first group is the full product of what `PROMPT.md` lists (4 rows x 2 scenarios x 3 sizes x 2 loads x 2 seeds = 96 runs; the prompt counts 48, see
`DECISIONS.md`), so the 72 runs of the prompt are among the 120.

Tables of round 23 that these runs read (md5 of the file on disk):

* `luts/v23/lut_2x2_0x0000.yaml`: cef5529853c151e36636ad9108fca7ea
* `luts/v23/lut_2x2_0x1111.yaml`: c58183ed518215f87230b61df190bd5c
* `luts/v23/lut_3x3_0x0.yaml`: 652819a51a8bd3f685dbdd6e026a29bf
* `luts/v23/lut_3x3_0x111111111.yaml`: 9cb6f5a23f500fed951a0d88297b7f1a
* `luts/v23/lut_4x4_0x0.yaml`: 2e2cbe4a79fd1790d10aea03a4a076f6
* `luts/v23/lut_4x4_0x1111111111111111.yaml`: 90ffb6d60a77a7a07fb0dfb4fa17a82c
