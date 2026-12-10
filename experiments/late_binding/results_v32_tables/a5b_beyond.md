# A5, an addition: `LaBFAR_N` without faults at 3.0 and 4.0 x Lsat (experiments_v32_more.py a5b)

Gate A5 compares `LaBFAR_N` with the stored main row at 1.0 and 2.4 x Lsat (`a5_nolut.md`). Part D and answer 7 use the two loads beyond the ladder, so the
same comparison was made there: three sizes, uniform, hotspot and chipperm traffic, 3.0 and 4.0 x Lsat, seeds 121 and 122, 36 runs, each compared with the row
`CI_heurLA_X_LF-p2` of `results_v30_grid/beyond_runs.csv` of the same scenario, load and seed in every column of the file except the row name, as text.

**36 / 36 runs identical in every column.** Dead-end events: 0.

So at the eleven loads, too, the stored runs of the main row without faults are the runs of `LaBFAR_N`.
