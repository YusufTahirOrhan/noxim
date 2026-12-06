# v30: the two tested families computed a second time (check_v30_family.py)

A script that shares no code with `report_v30.py` or `report_v26.py` reads the per-run CSVs, the masks of round 26 and `load_points_v30.json`, and computes each
test again: per mask the mean over the two traffic patterns and the two seeds of ln(main row / best reference), the reference chosen per (mask, traffic, metric) by
its mean over the two seeds; the t interval and the two-sided t test over the 16 masks; Holm over the family. Compared with the report: effect and interval ends
(the report rounds to 0.01), adjusted p and verdict.

* **Family 26' (Part B): 24 tests, 0 different.** Largest difference of an effect or of an interval end: 0.0050 percentage points; verdicts here: 22 supported, 0 against, 2 n.s.
* **Family 30 (Part E): 24 tests, 0 different.** Largest difference of an effect or of an interval end: 0.0050 percentage points; verdicts here: 16 supported, 0 against, 8 n.s.

**All compared tests agree: yes.**
