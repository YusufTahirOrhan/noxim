# DEFT_LB experiments: directions A, B and C

Code: `src/DeftLateBinding.{h,cpp}`, routing `DEFT_LB`, selections `DEFT_HEUR`, `DEFT_QL`.

## What is compared

| Variant | Direction | Routing relation | VL decision | Information used |
|---|---|---|---|---|
| `DeFT` | baseline | DeFT (XY, fixed pair) | offline LUT (rho = 0.01) | none at run time |
| `A_mindist` | A | DeFT (XY, fixed pair) | at injection: minimal total hops | static distance |
| `A_random` | A | DeFT (XY, fixed pair) | at injection: uniform random pair | none |
| `A_oracle` | A (upper bound) | DeFT (XY, fixed pair) | at injection: hops + beta * occupancy near both VLs | instantaneous global state (not implementable) |
| `CI_random` | control | interposer-only late binding (chiplets XY, exit from LUT, interposer OE) | random among legal outputs | none |
| `CI_heur` | C | same as CI | stateless heuristic | router-local |
| `CI_ql` | B | same as CI | Q-learning | router-local + learned residual |
| `FULL_random` | control | full late binding (OE on chiplets and interposer) | random | none |
| `FULL_heur` | C | full late binding | stateless heuristic | router-local |
| `FULL_heurLA` | C (wider budget) | full late binding | heuristic with one-hop lookahead | router-local + neighbour's downstream occupancy |
| `FULL_ql` | B | full late binding | Q-learning | router-local + learned residual |

### Boundaries of the heuristic (direction C)

A heuristic here is a fixed, stateless rule:
* it uses only what the router observes in the current cycle: for each legal output,
  the number of flits in the downstream input buffer of the output VC (what a credit
  counter reports) and whether the output VC is held by another packet;
* it adds static topology knowledge: the minimal remaining hop count after the move
  (towards the best remaining exit/entry candidate);
* cost(o) = heur_w * downstream_flits(o) + heur_busy * [output VC busy] + hops_after(o);
  the minimum wins, ties are broken at random;
* no memory, no learning, no global or remote information; the two weights are chosen
  once on tuning seeds (101, 102) from a 3x3 grid and frozen.
`FULL_heurLA` widens the budget by one hop (the neighbour's downstream occupancy on its
cheapest continuation) to show what more information buys without learning.

### Q-learning (direction B)

cost(o) = ql_w * downstream_flits(o) + ql_busy * [busy] + hop_cost * hops_after(o) + R(o).
R is a learned residual (time beyond the static hop estimate), kept per router, output
port and destination chiplet (`ql_key 1`) or destination router (`ql_key 0`). When a head
flit reaches the front of an input buffer, the router that sent it updates
R <- R + alpha * (1 + V_here - hop_cost * hops_after - R), where V_here is the receiving
router's minimum cost over its legal outputs (TD(0), observed local costs as step costs).
With alpha = 0 the learner is exactly the heuristic (checked: identical runs). The local
weights are set to the heuristic's tuned values, so B and C differ only by learning.
Safety does not depend on the selection: both choose only among legal outputs of the
routing relation.

### Safety evidence
* `formal/impl_relation_check.py`: model check of the implemented relations (fixed pair,
  CI, FULL) on 897 fault masks (CDG acyclic, no dead ends, no livelock).
* `drain_tests.py`: drain-mode runs for every variant (all-pairs burst on 11 masks x 2
  seeds, over-saturated random tables on 4 masks): every packet delivered, no dead ends.

## Tuning budget (seeds 101, 102 only; never used for evaluation)

Each configuration is run on 4 cells (uniform, hotspot, chipperm on the fault-free
network, uniform on 0x1111) x 2 loads (~0.8 and ~1.1 x DeFT Lsat, `results/load_points.json`)
x 2 seeds = 16 runs. Selection criterion: geometric mean of the mean packet latency over
those 16 runs (`choose_tuning.py`; tables in `results/tuning_*.txt`).

| Method | Parameters searched | Configurations | Runs | Chosen |
|---|---|---|---|---|
| DeFT | none (LUT with the default rho = 0.01) | 0 | 0 | - |
| A_mindist, A_random | none | 0 | 0 | - |
| A_oracle | oracle_beta in {0.25, 0.5, 1, 2} | 4 | 64 | beta = 0.5 |
| CI/FULL_random | none | 0 | 0 | - |
| C: FULL_heur (CI_heur, FULL_heurLA reuse it) | heur_w in {0.5, 1, 2} x heur_busy in {0, 4, 8} | 9 | 144 | w = 1.0, busy = 0.0 |
| B: FULL_ql (CI_ql reuses it) | ql_alpha in {0.05, 0.2, 0.5} x ql_key in {0, 1} x ql_eps in {0, 0.05}, local weights fixed to C's choice | 12 (+9 inherited) | 192 (+144) | alpha = 0.05, key = 1 (destination chiplet), eps = 0 |

Notes:
* B received more tuning than C: its own 12 configurations on top of the 9 that fixed
  its local weights. Any B-over-C gain must be read with this asymmetry in mind.
* All tuning was done on FULL and applied unchanged to CI (and to FULL_heurLA).
* The chosen ql_alpha (0.05) is the smallest value of its grid, so a smaller rate may be
  better; the grid was not extended, to keep the budget fixed in advance.
* The heuristic ranking is flat at the top (the four best configurations lie within 3 %
  of each other in geometric-mean latency), so its choice is weakly determined.
* The drain tests were re-run with the frozen parameters
  (`results/drain_summary.csv`; the pre-tuning run is kept as `drain_summary_pretuning.csv`).

## Reproduce
```
python3 gen_traffic.py traffic
mkdir -p luts && python3 ../../other/deft_vl_lut_generator.py $(sed 's/^/--fault-mask /' drain_masks.txt) --output luts/lut_rho001.yaml
python3 formal/impl_relation_check.py all 2
python3 drain_tests.py 2
python3 experiments.py sat 2  && python3 analyze.py sat   # then choose load points (results/load_points.json)
python3 experiments.py tune 2 && python3 choose_tuning.py heur && python3 experiments.py tune_ql 2 && python3 choose_tuning.py ql && python3 analyze.py tune
python3 experiments.py eval 2 && python3 analyze.py eval
python3 experiments.py eval_vl 2 && python3 report_eval.py   # figures, paired differences, summary.md
```

## Results
`results/eval_report/FINDINGS.md` (read its caveats first; 5 seeds, preliminary),
`results/eval_report/summary.md`, the latency curves `latency_<pattern>_<mask>.png` and
`saturation.png`. Safety: `results/impl_relation_check_all.txt`, `results/drain_summary.csv`.
Plain DEFT routing does not count VL usage, so DeFT's VL counts come from `eval_vl`
(DEFT_LB with the LUT pairs, exit and entry). Its traffic statistics are identical to
DeFT's: all 385 runs give the same latency, p99 and packet counts; only the energy
model differs.

## Second evaluation (results_v2/)
Traffic-matched DeFT baseline (DeFT_tm), information-matched learners (ql_lookahead), per-scope
tuning, per-scenario load points, 10 seeds, pre-registered primary analysis (Holm), HL-fault
coverage and hardware-cost estimates. Start with `results_v2/FINDINGS.md`; the decisions taken
without the author are in `results_v2/DECISIONS.md`.
```
python3 gen_traffic.py traffic half                       # 0.0005-grid tables
python3 ../../other/deft_vl_lut_generator.py $(sed 's/^/--fault-mask /' drain_masks.txt) \
    --demand-table traffic/<pattern>_0.0100.txt --output luts/lut_rho001_tm_<pattern>.yaml
python3 check_lut_tm.py && python3 check_qlla.py BIN_BEFORE BIN_AFTER
python3 experiments_v2.py sat 11 && python3 experiments_v2.py points
python3 experiments_v2.py tune 11 && python3 experiments_v2.py choose_tune
python3 experiments_v2.py tune_ql 11 && python3 experiments_v2.py choose_tune_ql   # then freeze variants_v2.py
python3 experiments_v2.py drain 11 && python3 experiments_v2.py timing 11
python3 experiments_v2.py eval 11 all && python3 experiments_v2.py evalvl 11 all && python3 report_v2.py
(cd formal && python3 impl_relation_check.py hl 4 ../results_v2/hl_coverage.md)
```

## Third round (results_v3/)
Confirmatory near-saturation latency test on new seeds 11-20 (pre-registered), window
sensitivity, exploratory tuning beyond the v2 grid edges, per-run CSVs, and HL-fault exists-path /
fault-aware-pruning coverage. Start with `results_v3/FINDINGS.md`.
```
python3 make_eval_csv.py results_v2 eval && python3 primary_from_csv.py
python3 experiments_v3.py confirm 11 && python3 experiments_v3.py window 11 && python3 experiments_v3.py tunex 11
python3 make_eval_csv.py results_v3 confirm && python3 make_eval_csv.py results_v3 window
python3 report_v3.py && python3 report_tunex.py
(cd formal && python3 impl_relation_check.py hl3 11 ../results_v3/hl_coverage_v3.md ../results_v2/hl_coverage.csv)
```

## Fourth round (results_v4/, branch feat/parametric-topology)
Parametric DEFT_2_5D topology (Noxim -deft_chiplets_x/-y, -deft_chiplet_w/-h; default 2x2 of 4x4
unchanged, regression in results_v4/regression.md) and a pre-registered replication on 3x3 and 4x4
chiplets. Start with `results_v4/FINDINGS.md`.
```
python3 gen_traffic.py traffic_3x3 --chiplets 3 3 --upto 0.024   (and 'half'; same for 4x4)
python3 ../../other/deft_vl_lut_generator.py --chiplets-x 3 --chiplets-y 3 --fault-mask 0x0 \
    --fault-mask 0x111111111 [--demand-table traffic_3x3/<pattern>_0.0100.txt] --output luts/lut_3x3_rho001[_tm_<pattern>].yaml
python3 check_param_regression.py BIN_OLD BIN_NEW && python3 check_lut_milp.py
(cd formal && python3 impl_relation_check.py size 3 3 4 ../results_v4/formal_sizes.md 20 && \
              python3 impl_relation_check.py size 4 4 3 ../results_v4/formal_sizes.md 0 lean)
python3 experiments_v4.py drain 6 && python3 experiments_v4.py sat 10 && python3 experiments_v4.py points_coarse
python3 experiments_v4.py satfine 10 && python3 experiments_v4.py points && python3 experiments_v4.py tables
python3 experiments_v4.py timing 10 && python3 experiments_v4.py eval 10 all && python3 experiments_v4.py evalvl 10 all
python3 make_eval_csv.py results_v4 eval && python3 report_v4.py && python3 sensitivity_v4.py
```

## Fifth round (results_v5/): tuned DeFT baseline
The DeFT LUT weight rho is tuned per size (seeds 101/102, same protocol as the other methods), and
the size results are re-tested against DeFT_tm(rho*) on new seeds 21-30. Start with
`results_v5/FINDINGS.md`.
```
python3 lut_scaling.py
python3 experiments_v5.py luts 8 && python3 experiments_v5.py tune 10 && python3 experiments_v5.py choose
python3 experiments_v5.py sat 10 && python3 experiments_v5.py satfine 10 && python3 experiments_v5.py points
python3 experiments_v5.py drain 6 && python3 experiments_v5.py timing 10
python3 experiments_v5.py eval 10 all && python3 experiments_v5.py evalvl 10 all
python3 make_eval_csv.py results_v5 eval && python3 report_v5.py
```

## Sixth round (results_v6/): bottleneck diagnosis and per-size tuning of the proposed methods
Optional statistics (`-deft_lb stats_file PATH`, off by default; regression in results_v6/stats_regression.md),
the 4x4 bottleneck diagnosis, per-size tuning of CI_heurLA/FULL_heurLA/CI_qlLA/FULL_qlLA, and a pre-registered
re-test on 3x3/4x4 against DeFT_tm(rho*), seeds 31-40. Start with `results_v6/FINDINGS.md`.
```
python3 check_stats_regression.py BIN_OLD BIN_NEW
python3 bottleneck_v6.py run 12 && python3 bottleneck_v6.py analyze cleanup
python3 experiments_v6.py tune_heur 12 && python3 experiments_v6.py extend 12 && python3 experiments_v6.py choose_heur
python3 experiments_v6.py tune_ql 12 && python3 experiments_v6.py choose_ql && python3 experiments_v6.py alpha0 12
python3 experiments_v6.py drain 12 && python3 experiments_v6.py timing 12
python3 experiments_v6.py eval 12 all && python3 experiments_v6.py evalvl 12 all
python3 make_eval_csv.py results_v6 eval && python3 report_v6.py
```

## Seventh round (results_v7/): bounded-deviation entry for CI
Optional bound on CI's (and FULL's) entry candidates at injection (`-deft_lb entry_bound_mode off|min|lut`,
`-deft_lb entry_bound_k K`; off by default; regression in results_v7/regression.md), selection on 4x4, bottleneck
statistics with the tuned and bounded variants, and a pre-registered test on 3x3/4x4 against DeFT_tm(rho*) and the
unbounded parents, seeds 31-40 (reference and parent runs reused from v6). Start with `results_v7/FINDINGS.md`.
```
python3 formal/impl_relation_check.py size 3 3 6 results_v7/formal_bounded.md 4 lean bounded
python3 experiments_v7.py regress 12 BIN_V6 && python3 experiments_v7.py determinism 12
python3 experiments_v7.py select 12 && python3 experiments_v7.py choose
python3 bottleneck_v7.py run 12 && python3 bottleneck_v7.py analyze cleanup
python3 experiments_v7.py drain 12 && python3 experiments_v7.py timing 12
python3 experiments_v7.py eval 12 all && python3 experiments_v7.py vlref 12 && python3 experiments_v7.py evalcand
python3 make_eval_csv.py results_v7 eval && python3 make_eval_csv.py results_v7 vlref && python3 report_v7.py
```

## Eighth round (results_v8/): plain DeFT(rho*) reference and the layer-weighted hop cost
Step 1 compares the v6-tuned variants with plain DeFT(rho*) (uniform LUT for every pattern) on seeds 31-40. Steps 2-5
add `-deft_lb hop_weight_ipos GAMMA` (default 1.0; weight of a horizontal interposer hop in the selection's static
remaining-path cost; regression in results_v8/regression.md), select gamma on 4x4 and test CI_heurLA_G, CI_qlLA_G,
FULL_qlLA_G against DeFT_tm(rho*) and their gamma = 1 parents. Start with `results_v8/FINDINGS.md`.
```
python3 experiments_v8.py deft 12 && python3 make_eval_csv.py results_v8 deft && python3 report_v8_step1.py
python3 experiments_v8.py regress 12 BIN_V7 && python3 experiments_v8.py alpha0 12
python3 experiments_v8.py select 12 && python3 experiments_v8.py choose 12
python3 bottleneck_v8.py run 12 && python3 bottleneck_v8.py analyze cleanup
python3 experiments_v8.py drain 12 && python3 experiments_v8.py timing 12
python3 experiments_v8.py eval 12 all && python3 experiments_v8.py vlref 12
python3 make_eval_csv.py results_v8 eval && python3 make_eval_csv.py results_v8 vlref && python3 report_v8.py
```

## Ninth round (results_v9/): confirmatory test of gamma = 2 against plain DeFT(rho*)
Frozen design on 2x2/3x3/4x4, new seeds 41-50 (chosen by a pre-registered timing rule), no tuning, no C++ change.
Start with `results_v9/FINDINGS.md`.
```
python3 experiments_v9.py drain 12 && python3 experiments_v9.py timing 12
python3 experiments_v9.py eval 12 all
python3 make_eval_csv.py results_v9 eval && python3 report_v9.py
```

## Rounds 10-13 (results_v10/, results_v11/, results_v12_energy/, results_v13_apps/): baselines, faults, energy, applications
New simulator options, all off by default. With the defaults, the regression set is byte-identical
(`results_v10/regression.md`, `results_v11/regression.md`).
* **DEFT_LB injection policies:**
  - `near` (DeFT-Dis, RC);
  - `ran` (DeFT-Ran, separate RNG);
  - `mtr` with `-deft_lb mtr_table PATH` (MTR; tables from `formal/mtr_search.py`).
* **Baseline mechanisms:**
  - `-deft_lb vn_rules 0`: DeFT's VN rules off (MTR, RC);
  - `-deft_lb rc 1 rc_slots N`: RC buffer and injection permission.
* `-deft_lb count_vl 1`: VL counts for plain DEFT.
* `-netrace FILE -netrace_window CYCLES -netrace_deps 0|1`: Netrace-driven traffic, from packet lists cut by
  `netrace/netrace_cut`.
* `runner.py` accepts `--shard i/n` (deterministic partition); `merge_csv.py` merges per-shard CSVs.
```
python3 formal/mtr_search.py results_v10 && python3 formal/mtr_cdg_check.py results_v10/mtr_config.json results_v10/mtr_cdg_check.md
python3 experiments_v10.py regress 12 BIN_V9 && python3 experiments_v10.py reuse 12 && python3 experiments_v10.py drain 12
python3 experiments_v10.py sanity 12 && python3 sanity_diag_v10.py 12 && python3 reach_v10.py
python3 experiments_v10.py timing 12 && python3 experiments_v10.py eval 12
python3 make_eval_csv.py results_v10 eval && python3 report_v10.py
python3 experiments_v11.py regress 12 BIN_V10 && python3 experiments_v11.py luttime 3 && python3 experiments_v11.py luts 12
python3 experiments_v11.py drain 12 && python3 experiments_v11.py timing 12 && python3 experiments_v11.py eval 12
python3 make_eval_csv.py results_v11 eval && python3 report_v11.py
python3 experiments_v12.py energy 12 && python3 cost_v12.py
curl -sL https://www.cs.utexas.edu/~netrace/download/TRACE.tra.bz2 | netrace/netrace_cut - 2 1000000000 3000000 WINDOWS/TRACE_r2.txt
python3 experiments_v13.py timing 12 && python3 experiments_v13.py eval 12 && python3 experiments_v13.py csv && python3 report_v13.py
```
Start with `results_v10/FINDINGS.md` (Parts A-B), `results_v11/FINDINGS.md` (Part C), `results_v12_energy/FINDINGS.md`
(Part D) and `results_v13_apps/FINDINGS.md` (Part E).

## Rounds 14-16 (results_v14_faultload/, results_v15_apps2/, results_v16_qbits/): faults below saturation, two applications, Q-table width
New simulator options, all off by default. With the defaults, the 84-configuration regression set is byte-identical
(`results_v15_apps2/regression.md`: whole stats files compared).
* **Second trace:** `-netrace2 FILE` overlays a second Netrace window. It has its own dependency tracking on all 64
  nodes and shares the network and NI queues with the first.
* **Compression:** `-netrace_compress S` divides the trace timestamps by S. Dependencies are still enforced, and the
  post-dependency delay stays 8 cycles.
* **Fixed-point Q table:** `-deft_lb ql_bits B ql_frac F`: signed B-bit residuals with F fractional bits, rounded to
  nearest and saturating (0 = float32).
* **Residual range:** `-deft_lb ql_range 1` logs it as extra JSON fields.
```
python3 experiments_v14.py choose && python3 experiments_v14.py timing 12 && python3 experiments_v14.py eval 12
python3 make_eval_csv.py results_v14_faultload eval && python3 report_v14.py
python3 experiments_v15.py regress 12 BIN_V14 && python3 experiments_v15.py v13check
python3 experiments_v15.py timing 12 && python3 experiments_v15.py eval 12 && python3 experiments_v15.py csv && python3 report_v15.py
python3 experiments_v16.py range 12 && python3 experiments_v16.py reuse 12 && python3 experiments_v16.py eval 12
python3 experiments_v16.py qlstats && python3 make_eval_csv.py results_v16_qbits eval && python3 report_v16.py && python3 explore_v16.py
```

### v14 (Part F): fault sweep below the faulty saturation point
* **Test load:** for each (size, k, pattern), the highest v11 load at which DeFT(rho*) stays within 3x its zero-load
  latency. This is 0.2-1.0x the fault-free Lsat.
* **Primary (Holm over 18; seeds 53-57): 15 / 18 supported, none against.** CI_qlLA_G and FULL_qlLA_G lower mean latency
  by 9-20 % at k = 1-2 and by 2-5 % at k = 3 on 3x3 and 4x4.
* **Not supported:**
  - 2x2 at k = 3 (both variants), where one VL per chiplet leaves no choice;
  - FULL_qlLA_G on 2x2 at k = 2 (-2.1 %).
* **P99:** -25 to -39 % at k = 1-2 on 3x3 and 4x4.

### v15 (Part G): two PARSEC applications at once
* **Setup:** 6 pairs of the four heaviest benchmarks, s = 1 and 2, 648 runs; every run delivered both windows.
* **Latency:** FULL_qlLA_G has the lowest geometric-mean latency in every setting: -7 % fault-free and -10 to -11 % with
  0x1111. Its p99 with 0x1111 is 0.65-0.73 of DeFT(rho*).
* **Completion time:**
  - s = 1: identical across methods (within 0.2 %).
  - s = 2: differs. FULL_qlLA_G is 3.6-4.3 % faster, and DeFT-Ran 4-6 % slower.

### v16 (Part H): Q-table entry width
* **Pre-registered equivalence** (LAT +-3 %, P99 +-5 %, THR +-1 %, 5 seeds): **no tested width (16, 12, 8) is equivalent
  everywhere.**
  - At 16 and 12 bits the point estimates are mostly within the margins. The CIs are too wide: latency at 1.0x Lsat
    under hotspot and movinghot is very seed-sensitive.
* **8 bits:** learning stalls. FULL_qlLA_G changes 0 % of the stored values, and CI_qlLA_G 5-11 %.
  - CI_qlLA_G loses 2 % throughput on 3x3 and 4x4.
  - FULL_qlLA_G's latency is +7 % on 4x4.
* **Cost table:** keeps 16 bits.

Start with `results_v14_faultload/FINDINGS.md`, `results_v15_apps2/FINDINGS.md` and `results_v16_qbits/FINDINGS.md`.

## Rounds 17-18 (results_v17_vcdiag/, results_v18_area/): VC usage and area / timing
New simulator option, off by default. With the default, the 84-configuration regression set is byte-identical to the 3ac1bae build (`results_v17_vcdiag/regression.md`):
* `-deft_lb vc_stats FILE`: per link direction and VC, flits forwarded, head-flit cycles waiting for that VC (held or no credit), mean downstream occupancy, flits by packet phase; RC buffer occupancy and the measured permission wait. Own output file, the stats file stays the same (`oncheck.md`).

Tools for round 18 (no root; versions in `results_v18_area/tools.md`): Yosys + ABC and Icarus Verilog from OSS CAD Suite, OpenSTA built from source, NanGate45 typical from OpenROAD-flow-scripts, all under `~/eda`.
```
python3 experiments_v17.py regress 12 BIN_3AC1BAE && python3 experiments_v17.py oncheck 10
python3 experiments_v17.py run 12 && python3 experiments_v17.py csv && python3 report_v17.py
bash results_v18_area/rtl/tb/run_vectors.sh 20000 && bash results_v18_area/rtl/tb/mutation_check.sh && bash results_v18_area/rtl/tb/run_router_smoke.sh
python3 synth_v18.py tools && python3 synth_v18.py hier 10 && python3 synth_v18.py flat 10
python3 synth_v18.py pipe 10 && python3 synth_v18.py relax 10 && python3 synth_v18.py csv && python3 report_v18.py
```

### v17 (Part I): VC usage per link (descriptive, 270 runs)
* **The VN rules cause the imbalance.** VC imbalance over chiplet links at 1.0 x Lsat: DeFT(rho*) 0.66-0.82, LB-I 0.67-0.86, LB-F 0.47-0.73, MTR and RC 0.10-0.22; MTR's routes with DeFT's VN rules 0.74-0.94.
* **The explanation needed two corrections:**
  - The largest split is off the chiplets: interposer and Down VL 87:13 (LB-F 100:0), Up VL 0:100, against 50:50 for MTR and RC. A packet in VN0 keeps it across the interposer.
  - "Towards VL = VC0" holds only for routes to the nearest VL (89-98 %). It is 67-76 % for DeFT, and LB-F's links away from a VL are nearly balanced.
* **The wait shows at the VLs,** mostly as "VC held": on MTR's routes the rules raise the Down VL wait by 1.8-2.6 times and the Up VL wait by 1.8-1.9 times.
* **Imbalance alone does not predict latency:** LB-I and LB-F have DeFT-like or lower imbalance and the lowest latency. This round does not measure saturation throughput.

### v18 (Part J): area and timing, NanGate45 (pre-layout, flip-flop storage, 156 designs)
* **Functional check:** 1,011,642 vectors from the simulator's own code, 0 mismatches.
* **System-level router area relative to DeFT (2x2 / 3x3 / 4x4):**

  | method | hierarchical | flat |
  |---|---|---|
  | LB-I heuristic | 1.17 / 1.17 / 1.17 | 1.09 / 1.11 / 1.11 |
  | LB-I Q-learning | 1.38 / 1.47 / 1.63 | 1.28 / 1.38 / 1.51 |
  | LB-F heuristic | 1.39 / 1.39 / 1.39 | 1.23 / 1.25 / 1.25 |
  | LB-F Q-learning | 1.77 / 1.98 / 2.30 | 1.58 / 1.79 / 2.07 |
  | MTR | 1.03 / 1.06 / 1.11 | 1.01 / 1.03 / 1.08 |
  | RC | 1.06 / 1.06 / 1.05 | 1.04 / 1.03 / 1.02 |

* **What dominates:** the lookahead selection for the heuristic (about 84 % of the added area); the Q table for Q-learning on large sizes (54-58 % on 4x4). The routing relation itself is 1-5 %.
* **Timing:** routing + selection does **not** fit one 1 GHz cycle: 4.1-6.5 ns against the baselines' 0.8-1.1 ns. Five stages still leave 1.9-2.6 ns per stage (timing-only experiment). The simulated latencies assume zero extra cycles.
* **DeFT paper:** DeFT / MTR is 0.82-0.95 here against its 1.016 (1.01-1.04 without MTR's NI table in flip-flops); RC boundary / MTR is 1.18-1.35 against 1.133.
* **Cross-check:** DSENT gives 0.93-0.94 of this flow's reference router area.

Start with `results_v17_vcdiag/FINDINGS.md` and `results_v18_area/FINDINGS.md`.

## Rounds 19-21 (results_v19_vnrr/, results_v20_delay/, results_v21_fastsel/): the round-robin, decision delay, a fast selection
New simulator options, all off by default. With the defaults, the 84-configuration regression set is byte-identical (`results_v19_vnrr/regression.md`, `results_v21_fastsel/regression.md`).
* `-deft_vn_rr 1`: DeFT's boundary round-robin (Algorithm 1 except the F1 source rule), R3 on the input VN, per-router counters.
* `-deft_lb decision_delay N`: N extra cycles on hops with more than one offered output. `-deft_lb hop_stats 1`: counts those hops.
* `-sel DEFT_FAST`, `-deft_lb fast_ql 1`, `-deft_lb fast_stale K`: the fast selection, its learner, and K more cycles of age of the registered terms.

Long jobs run detached: `bash detach.sh NAME COMMAND...` (tmux, log in `~/lbraw/logs`), with `keepalive.sh` started on the Windows side to hold the distro open. Runners skip completed runs.
```
python3 experiments_v19.py regress 12 BIN_3AC1BAE,BIN_D6F65F8 && python3 experiments_v19.py drain 12 && python3 experiments_v19.py vcbal 12
python3 experiments_v19.py sat 12 && python3 experiments_v19.py points && python3 experiments_v19.py timing 12 && python3 experiments_v19.py eval 12
python3 experiments_v19.py check 1 eval && python3 experiments_v20.py n0check 12 && python3 experiments_v19.py csv 1 && python3 report_v19.py k5
python3 experiments_v19.py fsweep 12 && python3 experiments_v19.py fchoose 1
python3 experiments_v20.py drain 12 && python3 experiments_v20.py sanity 12 && python3 experiments_v20.py pre 2 && python3 experiments_v20.py precsv 1
python3 experiments_v20.py eval 12 && python3 experiments_v20.py csv 1 && python3 report_v20.py
python3 experiments_v21.py regress 12 BIN_3AC1BAE,BIN_K5 && python3 experiments_v21.py alpha0 12 && python3 experiments_v21.py drain 12
bash results_v21_fastsel/tb/run_rom_check.sh OBJDIR && bash results_v21_fastsel/tb/run_fast_vectors.sh OBJDIR 20000 && bash results_v21_fastsel/tb/run_router_smoke.sh
V21_CUT=1 python3 experiments_v21.py synth 12 && V21_CUT=0 python3 experiments_v21.py synth 12 flat && V21_CUT=1 python3 experiments_v21.py synthcsv && V21_CUT=0 python3 experiments_v21.py synthcsv && python3 experiments_v21.py nfast
python3 experiments_v21.py tune 12 heur && python3 experiments_v21.py tune 12 ext && python3 experiments_v21.py choose 1 heur && python3 experiments_v21.py tune 12 ql && python3 experiments_v21.py choose 1 ql
python3 experiments_v21.py k5check 12 && python3 experiments_v21.py drain 12 tuned && python3 experiments_v21.py eval 12 && python3 experiments_v21.py csv 1 && python3 report_v21.py
```

### v19 (Part K): DeFT's round-robin
* **H1 (K5, Holm over 60): 12 / 12.** Gains over DeFT are smaller than in v9: LAT -10 % to -24 %, P99 -27 % to -42 %.
* **H2: 41 / 48, 6 n.s., 1 against.** All 7 misses are on 2x2 against MTR and RC, so "beats MTR and RC on all sizes" no longer stands.
* **The fix does not close the gap to the DeFT paper:** DeFT stays below MTR and RC in throughput on every size. It worsens DeFT's latency on 2x2 (+9 %) and improves p99 on 3x3 and 4x4.
* **K6 and K7:** the load choice is committed; the confirmatory runs were postponed by v21 and not run.

### v20 (Part L): decision delay (descriptive)
* **At 1.0 x Lsat,** the gain over DeFT shrinks with N and is gone by N = 4 on 3x3 and 4x4. **At 0.2 x Lsat, N = 1 already reverses it** (+8 % to +18 %).
* p99 and throughput hold up, with a caveat: the delay reduces the collapse beyond saturation, for a reason not separated here.
* **L3:** computing terms in the previous cycle helps only with a different function: 4-5 cycles, against 5-7.

### v21: DEFT_FAST
* **Timing:** no variant decides in one cycle. N_fast = 2 (CI_fast), 3 (the others). RTL against the simulator: 1,450,802 vectors, 0 mismatches.
* **At its N_fast, against DeFT with the round-robin (Holm over 36):**
  - Mean latency at saturation: a gain only on 2x2 CI (-12.4 %). 5 of 6 tests n.s.
  - Mean latency at 0.2 x Lsat: **worse everywhere,** +23 % to +67 %.
  - p99 at saturation: 6 / 6, -30 % to -44 %.
* **Against MTR and RC:** 9 / 24 supported, all p99; 7 significantly against ours, all mean latency.
* **Area relative to DeFT, one unit per port (the form simulated):** CI_fast 1.5, CI_fastQL 2.0-2.4, FULL_fast 2.2, FULL_fastQL 3.2-4.0. With one unit per router it is 1.16-2.32, but slower and not simulated as such.

Start with `results_v19_vnrr/FINDINGS.md`, `results_v20_delay/FINDINGS.md` and `results_v21_fastsel/FINDINGS.md`.

## Round 23 (results_v23_fidelity/): DeFT as in the paper, modelling fixes, cross-validation, new reference measurements
Follows the independent review `review_v22/REVIEW.md` (findings R1-R15). New simulator options, all off by default; with the
defaults, and with every option given explicitly off, the 84-configuration regression set is byte-identical to the 780fa6b and
3ac1bae builds (`results_v23_fidelity/regression.md`).
* `-deft_up_keep 1` (R1): the Up link keeps the packet's VN; `-deft_rr_fallback 1` (R2): the boundary and source round-robin take
  the other VC when the counter's VC is held; `-deft_lut_entry dst` (R4): the paper's entry per destination router
  (`entries_by_destination` in the LUT, `deft_vl_lut_generator.py --entry-model`); `-traffic_rng 1` (R10): the traffic generator
  on its own `mt19937`.
* `-pipe_all N`: every head waits N cycles at the input-buffer front (one hop = 2 + N); `-deft_lb lookahead_route 1`: the
  next router's decision is computed when the head leaves and carried in the header; `-vc_per_hop 1`: MTR and RC take any free
  VC per hop (RC's buffer drains onto any free Up VC); `-deft_lb hysteresis D`: the default (fewest-hops) output unless another
  wins by more than D.
* **DeFT-P** = `-deft_up_keep 1 -deft_rr_fallback 1 -deft_vn_rr 1 -deft_lut_entry dst` is the reference of every later round;
  **DeFT-B** = the same VN rules with the v1-v21 entry. LUTs: `luts/v23/` (`python3 experiments_v23.py luts 12`, not committed).
```
python3 experiments_v23.py regress 12 BIN780,BIN3AC && python3 experiments_v23.py luts 12 && python3 experiments_v23.py lutcheck
python3 experiments_v23.py probe 12 && python3 experiments_v23.py formal 6 && python3 experiments_v23.py drain 12 && python3 experiments_v23.py vcsplit 4
python3 experiments_v23.py sat 12 && python3 experiments_v23.py points && python3 experiments_v23.py timing 12 && python3 experiments_v23.py eval 12
python3 experiments_v23.py check 1 eval && python3 experiments_v23.py csv 1 && python3 experiments_v23.py look 12 && python3 experiments_v23.py lookcsv 1
python3 experiments_v23.py herd 12 && python3 experiments_v23.py herdcsv 1 && python3 report_v23.py all
python3 cea_crossval.py config && python3 cea_crossval.py sweep 4 && python3 cea_crossval.py eval 4 && python3 cea_crossval.py report
```

### Gates (A2, B)
* **Model check with the paper's Up rule** (`formal_upkeep.md`): all 897 masks of 2x2 and the sampled masks of 3x3 and 4x4, four
  relations (fixed pair XY and odd-even, CI, FULL): acyclic CDG, no dead end, no livelock; the negative control fails as it should.
* **Drain tests** (`drain_summary.csv`): 948 / 948 pass, 0 dead-end events (every VN-based method with the DeFT-P options, the
  lookahead variants, MTR and RC with the per-hop VC).
* **VC split** (`vc_split.md`): with the paper's rule the Up VL carries 50:50 (the old reference: 0:100) and the VC wait on the
  Up VL falls from 1.21 to 0.38 cycles per flit (2x2) and from 0.85 to 0.27 (4x4).
* `-pipe_all N` adds exactly N cycles per router (`probe_pipe.md`).

### Part D (pre-registered, `PREREGISTRATION.md`; seeds 91-95, 9 loads up to 2.4 x Lsat, pipe_all 0 and 2)
* D1 load points of DeFT-P per size, scenario and pipe depth (`load_points_v23.md`); D2 8,370 runs (`eval_runs.csv`); D5 180
  lookahead runs (`look_runs.csv`); D4 384 hysteresis runs (`herd_runs.csv`); 0 missing, 0 dead ends. Report: `report/summary.md`
  (v10-format tables per size and pipe depth, `latency_load.png`, the VC-split table), `report/primary.csv` (Holm over 18).
* **H1** (DeFT-P against the old DeFT, pipe_all 0): supported on 2x2 (THR +17 %, LAT -52 %) and 4x4 (THR +10 %, LAT -36 %),
  n.s. on 3x3. Per scenario DeFT-P wins on uniform (THR +5 to +10 %) and chipperm (THR +6 to +92 %) and **loses on hotspot**
  (THR -13 to -14 % on every size; the per-destination entry funnels the hot chiplet's traffic through one VL). The gap to MTR
  and RC is not closed: uniform LAT +13 to +21 %, THR -3.6 to -7.7 % (1.4-3.3 % against the static-VC MTR and RC of v19-v21).
* **H2** (ideal learners against DeFT-P): P99 gains supported on 2x2 and 3x3 (-33 to -55 %), LAT supported for CI on 2x2 only;
  on 4x4 LAT goes against (+32 to +37 %) because of chipperm (LAT +14x, THR -31 %), while uniform, hotspot and the faulty-VL
  scenario keep gains of LAT -8 to -60 %.
* **D5:** the lookahead model keeps none of the learners' gain at pipe_all 2 except 16 % for FULL on 4x4 (LAT +22 to +521 %
  against the ideal learner at 1.0 x Lsat; 5-6 % of stored decisions differ at the next router).
* **D4:** hysteresis matters only for FULL_qlLA_G beyond saturation (D = 4: +17 to +23 % accepted throughput on 4x4 uniform at
  pipe_all 0, peak unchanged); for CI no D changes anything by more than 5 %. Next grid for FULL: D in {2, 4, 6, 8}.

### Part C: CEA's simulator
Our 2x2 system expressed in `noxim3.5d-sop`'s format (`cea/`): the paper's per-destination-router entry cannot be expressed, so
the comparison is with DeFT-B. Saturation loads agree within 5 % (CEA 0.0115 / 0.011 against ours 0.011; L0 19.5 against 19.2
cycles), the latency ratio CEA / ours is 0.94-1.05 up to saturation and the accepted throughput agrees to 1 % at every load
(`report/cea_crossval.md`).

Start with `results_v23_fidelity/FINDINGS.md`.

## Round 24 (results_v24_xy/): late binding without path adaptivity (XY and a VN-split order on the interposer)
Follows a review of round 23: the chipperm loss of the late-binding variants comes from the odd-even turn model on the interposer,
not from the VL choice. New simulator options, all off by default; with the defaults, and with every option given explicitly off,
the 84-configuration regression set is byte-identical to the 8d84634 build (`results_v24_xy/regression.md`).
* `-deft_lb ipos_tm YX | O1`: `YX` = dimension order with Y first; `O1` = the order of the packet's VN on the interposer, XY in
  VN0 and YX in VN1 (the VN does not change on the interposer, so each VN's interposer channels carry one order; cf. O1TURN, ReD).
* `-deft_lb lut_bias D`: +D in the selection cost of an output whose move drops DeFT-P's VL (the LUT's exit, the per-destination
  entry) from the candidate mask. Candidate masks and pruning are untouched.
* `-deft_lb lookahead_fallback 1`: with lookahead routing, a head that holds no output asks for the stored output if it is free,
  else for the first other offered output that is free, else for the stored one.
* `-deft_lb busy_state 1`: the busy term read from the reservation entries of the output (the v23 lookahead lost it when the
  packet ahead in the same input VC still held an output).
* `gen_traffic.py --patterns chiptrans`: chiplet (cx, cy) sends to chiplet (cy, cx).
* **Names.** Relation **X** = `chip_tm XY ipos_tm XY`, **O** = `chip_tm XY ipos_tm O1`, **G** = the v23 odd-even variants.
  Mechanisms of a candidate: ideal (decision_delay 0), **LF** (lookahead + fallback + busy state at the residual delay), **DLY**
  (no lookahead, decision_delay N_fast).
```
python3 experiments_v24.py repro 10 && python3 experiments_v24.py regress 6 BIN_8D84634 && python3 experiments_v24.py busy 6 && python3 experiments_v24.py equiv 6
python3 experiments_v24.py repro2 6 && python3 experiments_v24.py formal 6 && python3 experiments_v24.py sat 12 && python3 experiments_v24.py points
python3 experiments_v24.py drain 12 v10 && python3 experiments_v24.py drain 12 bias && python3 experiments_v24.py drain 12 lf && python3 experiments_v24.py b5 6
python3 experiments_v24.py tunerule && python3 experiments_v24.py tune1 12 && python3 experiments_v24.py choose1 && python3 experiments_v24.py tune2 12 && python3 experiments_v24.py choose2
python3 experiments_v24.py cut 4 && python3 experiments_v24.py timing 12 && python3 experiments_v24.py eval 12 && python3 experiments_v24.py check
python3 experiments_v24.py csv && python3 experiments_v24.py sanity 9 && python3 report_v24.py
```

### Gates and tuning
* **Reproduction** (`reproduction.md`): the review's 22 probe rows reproduce (10 with existing options to the last digit, 12 with
  the options of this round to the printed digits).
* **Model check** (`formal_xy.md`): late binding with XY and with O1, fixed pair with O1: all 897 masks of 2x2 and the sampled
  masks of 3x3 and 4x4, acyclic CDG, no dead end, no livelock. **Drain tests** (`drain_summary.csv`): 1,254 / 1,254 pass.
* **Centre cut** (`centre_cut.md`): with fixed VLs odd-even is already saturated at 0.8 x Lsat on 4x4 chipperm (0.0204 of 0.0320
  accepted): the turn rules put the vertical crossings on the odd columns (0.25-0.42 against 0.01-0.11 flits/cycle).
* **Tuning** (`tuning.md`, seeds 101-102, 4,560 runs): heur_w 2, heur_busy 0, hop_weight_ipos 1 on every size and relation;
  lut_bias 2 on 2x2 and 0 on 3x3 and 4x4; ql_alpha 0.01. The hop weight 2 of rounds 8-23 is not kept.

### Part D (pre-registered, `PREREGISTRATION.md`; pipe_all 2, seeds 111-115, 14,850 runs, 0 missing, 0 dead ends)
* **Primary family (Holm over 18): 17 supported, 1 against.** `CI_qlLA_X` and `CI_qlLA_O` in mechanism LF against the best of
  DeFT-P, DeFT-B, MTR and RC per scenario, over five scenarios (uniform, hotspot, chipperm, chiptrans, one faulty VL per chiplet):

  | size | row | THR | LAT at 1.0 x Lsat | P99 |
  |---|---|---|---|---|
  | 2x2 | X | +3.7 % | -18.9 % | -40.1 % |
  | 2x2 | O | -0.5 % (against) | -12.9 % | -35.5 % |
  | 3x3 | X | +9.7 % | -17.8 % | -45.3 % |
  | 3x3 | O | +9.8 % | -19.0 % | -50.1 % |
  | 4x4 | X | +9.1 % | -22.5 % | -48.0 % |
  | 4x4 | O | +10.8 % | -26.8 % | -56.8 % |

* **Orders (ideal decision):** XY wins uniform, chipperm and the faulty scenario; the VN-split order wins chiptrans (THR +17 % and
  +28 % over XY on 3x3 and 4x4) and gives up about 3 % on uniform and faulty and 3-14 % on chipperm; odd-even wins none and loses
  chipperm (4x4: THR 0.0292 against 0.0583).
* **Mechanisms:** LF keeps the latency of the ideal decision (the heuristic within 1.5 %, Q-learning +2-4 %) for 1-3 % of THR; DLY
  keeps the THR and costs 5-12 % of latency at every load. With X and O only 11-17 % of the hops offer a choice (odd-even: 42-50 %).
* **Information:** occupancy is nearly all of the gain over a random choice (THR +7 to +11 %); the one-hop lookahead adds 1-2 % of
  THR and 4-10 % of latency; Q-learning adds nothing.
* **Low load:** no cost against DeFT-P for the ideal decision and for LF with the heuristic (2-3 % faster at 0.2 x Lsat).
* **Beyond saturation:** the candidates keep 98.6-100 % of their peak on average, like the baselines.
* **Recommended main configuration for the confirmatory round:** `CI_heurLA_X` in mechanism LF, with `CI_heurLA_O` in LF as the
  second configuration (it removes XY's weakness on transpose-like traffic and is ahead on 4x4).

Start with `results_v24_xy/FINDINGS.md`.

## Round 25 (results_v25_confirm/): the frozen configuration confirmed on fresh seeds, and its hardware
Nothing is tuned and no simulator option is added. The configuration is the one round 24 chose
(`results_v24_xy/tuning_choice.json`), the simulator is the ce6ab6a build (`results_v25_confirm/regression.md`: the
84-configuration set byte-identical), and the tests are fixed in `results_v25_confirm/PREREGISTRATION.md` before any evaluation
run.
* **Frozen rows.** `CI_heurLA_X_LF` (**main**: late entry, XY on both layers, the lookahead heuristic with W 2, B 0, G 1 and D 2
  on 2x2 / D 0 on 3x3 and 4x4; lookahead routing with the fallback and the busy state, no residual delay), `CI_heurLA_O_LF`
  (**second**: the same with the VN-split order), `CI_heurLA_X_DLY` (the main row's selection at the buffer front,
  decision_delay 2), `CI_qlLA_X_LF` (Q-learning with alpha 0.01, one residual cycle). References: DeFT_P, DeFT_B on every
  scenario, MTR, RC and XY_SP on the fault-free ones, DeFT_Dis and DeFT_Ran on those with faults.
* **Scenarios** (the same eight on every size): uniform, localized, hotspot, chipperm, chiptrans, movinghot fault-free, and
  uniform and hotspot with one faulty VL per chiplet. The tuning of round 24 did not see localized, movinghot and hotspot with
  faults.
* **Drivers.** `experiments_v25.py` (Part A) dispatches to `experiments_v25_eval.py` (B), `_faults.py` (C, stages `c_*`),
  `_apps.py` (D, `d_*`), `_pipe0.py` (E, `e_*`), `_hw.py` and `_hw2.py` (F, `f_*`); `experiments_v25_add.py` runs the addendum
  row. `chain_v25.sh` and `chain_v25_add.sh` run the steps after Part B's runs unattended and stop at the first failed check.
  `report_v25.py` and `report_v25_hw.py` write `report/` and `paper_data/`; `extra_v25.py` writes the descriptive tables
  `report/extra_D.md`, `extra_E.md` and `extra_A.md` that `FINDINGS.md` quotes; `check_v25_families.py` computes the three
  pre-registered families (Part B, Part C, the addendum) a second time without the report's code
  (`report/families_check.md`). `build_ref.sh COMMIT` makes the reference build.
```
bash build_ref.sh ce6ab6a && python3 experiments_v25.py regress 12 && python3 experiments_v25.py reuse 12
python3 experiments_v25.py sat 12 && python3 experiments_v25.py points && python3 experiments_v25.py drain 12
python3 experiments_v25.py timing 10 && python3 experiments_v25.py eval 10 && python3 experiments_v25.py check && python3 experiments_v25.py csv && python3 experiments_v25.py sanity 12
python3 experiments_v25.py c_formal 2 && python3 experiments_v25.py c_drain 2 && python3 experiments_v25.py c_sat 2 && python3 experiments_v25.py c_points
python3 experiments_v25.py c_eval 12 && python3 experiments_v25.py c_check && python3 experiments_v25.py c_csv
python3 experiments_v25.py d_eval 12 && python3 experiments_v25.py d_check && python3 experiments_v25.py d_csv
python3 experiments_v25.py e_eval 12 && python3 experiments_v25.py e_check && python3 experiments_v25.py e_csv
python3 experiments_v25.py f_build && python3 experiments_v25.py f_smoke && python3 experiments_v25.py f_vec && python3 experiments_v25.py f_mut && python3 experiments_v25.py f_lat
python3 experiments_v25.py f_synth && python3 experiments_v25.py f_semi && python3 experiments_v25.py f_csv && python3 report_v25_hw.py
python3 experiments_v25_add.py drain 12 && python3 experiments_v25_add.py eval 12 && python3 experiments_v25_add.py check && python3 experiments_v25_add.py csv
python3 report_v25.py && python3 extra_v25.py && python3 check_v25_families.py
```

### Gates
* **Regression** (`regression.md`): 84 / 84 byte-identical to a fresh build of ce6ab6a (the 8d84634 build, the options absent,
  every option of rounds 23-24 explicitly off). **Reuse** (`reuse_check.md`): 24 / 24 runs of round 24 reproduced with this
  round's row definitions.
* **Ladders** (`load_points_v25.md`): the ladders of the three scenarios the tuning did not see, made again by the D1 rule, equal
  round 23's. **Drain tests** (`drain_summary.csv`): 336 / 336 pass (the four frozen rows at pipe_all 2, the two late-binding
  rows of Part E at pipe_all 0).
* **Fault-sweep masks:** model check of `CI_XY_XY` and `CI_XY_O1` on all 27 masks, 54 / 54 pass (`formal_faults.md`); all-pairs
  drain tests of every row of the sweep on every mask, 162 / 162 pass (`drain_faults.csv`).

### Part B: the frozen rows on eight scenarios (`report/summary_B.md`; 18,900 runs, seeds 121-130, no dead-end event)
* **Primary family (Holm over 18): 17 supported, 1 against.** Against the best baseline over the eight scenarios (2x2 / 3x3 /
  4x4): the main row THR +1.5 / +6.7 / +6.6 %, LAT at 1.0 x Lsat -13.1 / -10.5 / -15.0 %, P99 -27.8 / -27.9 / -34.2 % (9 of 9
  supported); the second row THR -2.7 / +5.9 / +7.3 %, LAT -6.2 / -8.7 / -16.1 %, P99 -21.3 / -29.6 / -40.9 % (THR on 2x2 is
  against; the pre-registration had named that test as the one not expected to be supported).
* **Seen against not seen.** On the five scenarios of the tuning the effects of round 24 come again on the new seeds (main row:
  THR +4.1 / +10.5 / +9.1 %, LAT -20.1 / -16.4 / -23.6 %). On the three it did not see the main row is level with the best
  baseline (THR -2.7 / +0.7 / +2.5 %, LAT 0.0 / +0.3 / +1.4 %): it gains on hotspot with faults, and it is behind RC on 2x2
  localized and behind MTR and RC on the moving hotspot.
* **Per reference row.** Ahead of DeFT_B in THR and LAT in 24 of 24 cells (a cell is one scenario on one size), of DeFT_P in 23
  and behind in none, of XY_SP, DeFT_Dis and DeFT_Ran in all; against MTR better in 13 and worse in 4 of 18 cells in THR,
  against RC in 12 and 2.
* **Q-learning** adds nothing to the heuristic (THR -0.2 %, LAT +2 to +3 %). **DLY** buys 1-2 % of THR with 3-7 % more latency.
* **Low load and beyond the peak** as in round 24: LAT at 0.2 x Lsat against DeFT_P -2.1 / -3.1 / -2.5 % (one to two cycles);
  the accepted throughput beyond the peak stays at 0.992-0.997 of the peak on average.

### Part C: fault sweep (`report/summary_C.md`; 3,240 runs, seeds 131-135, no dead-end event)
* **Family (Holm over 12): 12 of 12 supported.** Main row against the best reference row of each mask, uniform traffic: THR
  +7.8 / +13.5 / +22.1 % with one faulty VL in every chiplet and +3.8 / +8.8 / +13.9 % with two; LAT at 1.0 x Lsat -19 to -37 %.
* **k = 3 check passed:** with one functional VL per chiplet the main row is identical to DeFT_P in all 180 run pairs.

### Part D: application traces (`report/summary_D.md`; 630 runs, none excluded, no dead-end event)
* The main row's mean latency is 2-4 % below DeFT_P's on every trace and pair (geometric mean 0.973 for one application,
  0.973-0.974 for two; 0.969-0.975 with one faulty VL per chiplet); its completion time is equal for one application (0.997)
  and 1-2 % shorter for two. The traces offer at most 3-9 % of the saturation load: they show the low-load gain of Part B and
  say nothing about its throughput gain.

### Part E: one-cycle router model (`report/summary_E.md`, `report/extra_E.md`; 2,970 runs, seeds 141-145, no dead-end event)
* Descriptive, no test: `-pipe_all 0`, uniform, hotspot, chipperm and uniform with one faulty VL per chiplet; `CI_heurLA_X`
  with an ideal decision and `CI_heurLA_X_DLY` against DeFT_P, DeFT_B, MTR and RC. Against the best baseline (2x2 / 3x3 / 4x4):
  the ideal decision THR +6.0 / +13.5 / +10.8 %, LAT at 1.0 x Lsat -9.4 / -12.8 / -9.9 %, P99 -24.3 / -28.8 / -23.8 %; DLY THR
  +6.4 / +14.6 / +11.2 %, LAT -6.4 / -9.6 / -6.9 %.
* **Against the four-cycle model on the same four scenarios** (Part B runs: LF THR +4.5 / +11.8 / +9.8 %, LAT -18.6 / -17.3 /
  -16.8 %; DLY THR +6.2 / +15.2 / +11.0 %): the throughput gain is the same; the latency gain at 1.0 x Lsat is half to three
  quarters as large, because Lsat lies earlier on the curve with the shorter pipeline (at 1.2 x Lsat the gain is 42-51 %
  against 49-63 %); the low-load gain against DeFT_P is the same in per cent (-2.7 / -3.5 / -2.8 %) and half in cycles; the
  decision delay of DLY costs the same three cycles per packet, which is 9-14 % of the low-load latency instead of 5-8 %.
* One cell differs beyond the peak: on 4x4 chipperm every row except DeFT_B loses 11-17 % of its peak throughput above
  1.4 x Lsat (the late-binding rows 17 %; they still accept more than every reference row at every load above 1.0 x Lsat).

### Part F: hardware of the final design (`hw/FINDINGS_hw.md`, `report/summary_F.md`)
RTL of the interposer router of the three heuristic rows (`hw/rtl/`: LF with XY, LF with the VN-split order, DLY with XY) around
the reference core of round 18; flow of rounds 18 and 21 (Yosys + ABC, NanGate45, OpenSTA, pre-layout).
* **Check against the simulator:** 6.12 M, 6.21 M and 4.97 M vectors from simulator runs (offered outputs, pruned masks, costs,
  the stored decision, the output requested through the fallback), 0 mismatches; every instrumented run byte-identical to
  `bin/noxim`; 23 of 25 mutations caught (the other two change logic no reachable input exercises); 140 / 140 router
  configurations pass the router-level test.
* **The lookahead needs no header bit and no sideband wire:** the decision unit of an input port reads the head on the link and
  the result is stored in the router. Header: 2 bits more than DeFT (the 4-bit entry mask), 4 on 2x2 (the default entry VL).
* **Area** relative to DeFT (hierarchy kept / router core kept / flattened): interposer router of the main row 1.41-1.50 /
  1.23-1.31 / 1.12-1.21; chiplet router 1.01-1.02 (2x2: 1.05-1.06); all routers of a system 1.22-1.25 / 1.13-1.16 /
  1.08-1.10. The VN-split order: 1.34-1.38 / 1.21-1.24 / 1.17-1.20 per system. Round 18's area parser counted sub-modules
  without parameters as zero area (its ratios to DeFT were about 1 % too high); this round's totals are checked against the
  tool's design area.
* **Timing:** the reference pipeline reaches 1.27-1.32 ns in this flow (T_ref). The main row's decision takes two cycles at
  T_ref (margin +0.23 ns) and three at 1 ns; a hop with one offered output keeps the reference's four cycles; the router's
  longest stage is 0.90-0.96 x T_ref.
* **F5:** LF with residual delay 0 can be built at the reference period, so the evaluated main row is the mechanism that is
  built. Two conditions: the first decision stage reads the head on the link (0.28-0.42 ns of the link cycle left for the wire,
  DeFT 0.82-0.90 ns) and the clock is the reference's. If either fails the same RTL has one residual cycle; that row
  (`CI_heurLA_X_LF1`) is the pre-registered addendum (`PREREGISTRATION_addendum.md`). DLY fits only with one unit per input port
  and without margin.

### Addendum: the main row with one residual cycle (`report/summary_A.md`, `report/extra_A.md`; 2,160 runs, seeds 121-130, no dead-end event)
* `CI_heurLA_X_LF1` is the main row with `decision_delay 1`: what the RTL of Part F does if either condition of F5 fails.
  Defined in `PREREGISTRATION_addendum.md` before any of its runs; the Part B design; drain tests 56 / 56
  (`drain_summary_addendum.csv`).
* **A family of its own (Holm over 9), reported next to the primary family: 9 of 9 supported.** Against the best baseline
  THR +1.5 / +6.7 / +6.5 %, LAT at 1.0 x Lsat -11.1 / -8.5 / -13.2 %, P99 -27.4 / -27.3 / -33.3 %.
* **The cycle costs latency and no throughput.** Against the main row: THR -0.0 / -0.0 / -0.1 %, LAT +3.7 / +2.7 / +2.4 % at
  0.2 x Lsat and +2.2 / +2.3 / +2.2 % at 1.0 x Lsat: one cycle per hop with a choice, 1.4-2.4 cycles per packet. The main
  row's latency advantage over DeFT_P at low load is gone (+1.5 / -0.5 / -0.1 % instead of -2.1 / -3.1 / -2.5 %).
* With the same residual cycle, Q-learning and the heuristic are within 1 % of each other in every metric
  (`report/extra_A.md`, Y.6; descriptive).

Start with `results_v25_confirm/FINDINGS.md`. The tables for the paper are in `results_v25_confirm/paper_data/` (one CSV per
table or figure; `paper_data/README.md` lists them).

## Round 26 (results_v26_faults/): fault coverage. The model check on all fault patterns, and random VL faults at four rates
Nothing is tuned, no row is changed and no simulator option is added. The configuration is the frozen one of round 25, the
simulator is the ee0e247 build (`results_v26_faults/regression.md`: the 84-configuration set byte-identical; no simulator source
changed in this round), and the masks and the tests are fixed in `results_v26_faults/PREREGISTRATION.md` and `masks_v26.json`
before any run of Parts A and B.
* **Frozen rows.** `CI_heurLA_X_LF` (**main**) and `CI_heurLA_O_LF` (**second**), as defined in round 25. References under
  faults: DeFT_P, DeFT_B, DeFT_Dis, DeFT_Ran. MTR and RC are not run with faults: they cannot deliver every pair (B5).
* **Masks.** A mask is a set of faulty VLs that leaves every chiplet a functional VL. Part A: every mask of 2x2 (15^4 = 50,625)
  and four sets on 3x3 and 4x4. Part B: 16 random masks per size and fault rate (1/16, 2/16, 4/16, 8/16 of the VLs), 192 in all
  (`masks_v26.md`), each with a LUT of its own.
* **Drivers.** `experiments_v26.py` (A0, the masks, the LUTs) dispatches to `experiments_v26_formal.py` (the model check: `aneg`,
  `a1`, `a1csv`, `a2`, `a2sub`), `experiments_v26_conf.py` (conformance of the model with the simulator: `a3_*`) and
  `experiments_v26_eval.py` (Part B: `b_*`). `chain_v26_formal.sh` and `chain_v26_b.sh` run Part A and Part B unattended, share
  the machine through a width file and stop at the first failed check. `reach_v26.py` is B5. `report_v26.py` writes `report/`
  and `paper_data/`; `extra_v26.py` writes the descriptive tables `report/extra_B.md` that `FINDINGS.md` quotes;
  `check_v26_family.py` computes the primary family a second time without the report's code (`report/families_check.md`).
```
bash build_ref.sh ee0e247 && python3 experiments_v26.py regress 12 && python3 experiments_v26.py masks && python3 experiments_v26.py luts 12
python3 experiments_v26.py aneg && python3 experiments_v26.py a1 10 && python3 experiments_v26.py a1csv
python3 experiments_v26.py a2 6 3x3 && python3 experiments_v26.py a2 6 4x4 && python3 experiments_v26.py a2sub 6
python3 experiments_v26.py a3_build && python3 experiments_v26.py a3_control && python3 experiments_v26.py a3_run 2 1
python3 experiments_v26.py a3_run 2 2:2x2 && python3 experiments_v26.py a3_run 2 2:3x3:base && python3 experiments_v26.py a3_report
python3 experiments_v26.py b_drain 12 && python3 experiments_v26.py b_sat 12 && python3 experiments_v26.py b_points
python3 experiments_v26.py b_timing 12 && python3 experiments_v26.py b_eval 12 && python3 experiments_v26.py b_check && python3 experiments_v26.py b_csv
python3 reach_v26.py && python3 report_v26.py && python3 extra_v26.py && python3 check_v26_family.py
```
(`a3_run NPROC SEEDS[:SIZES[:base]]`: seed 1 on the six masks of every size, then further seeds for a row and size with fewer
than 1,000,000 compared hops; `a3_report` lists those. The raw outputs stay under `~/lbraw/v26` until the stage that writes
the CSV.)

### Gates
* **Regression** (`regression.md`): 84 / 84 byte-identical to a fresh build of ee0e247 (the ce6ab6a build, the options absent,
  every option explicitly off).
* **Controls** (`formal_controls.md`, `conformance_controls.md`): the model check finds the cycle when R3 and the F1 source rule
  are removed, the subset check fails between two different relations, and the conformance replay reports 9,770 to 54,171
  mismatches when it is given a model that is not the one of the run. The checks can fail.
* **Drain tests** (`drain_v26.csv`): the six rows of Part B on the 192 masks, 1,152 / 1,152 pass, no dead-end event.

### Part A: the model check on all fault patterns (`formal_all_2x2.md`, `formal_a2.md`, `formal_subset_2x2.md`, `conformance.md`)
Four checks per mask and relation (`CI_XY_XY` for the main row, `CI_XY_O1` for the second): the CDG is acyclic, no reachable
state is a dead end, the state graph is acyclic (its longest path is the hop bound), and the CDG is a subset of the fault-free
CDG of the relation. The model (`formal/impl_relation_check.py` with the settings of `formal/xy_check.py`) is not changed.
* **A1, 2x2, exhaustive: 50,625 masks, 101,250 checks, all pass.** The subset check holds on every mask; the longest path is
  24 hops (16-24 over the masks). The 2x2 result no longer rests on a sample (round 24: 897 masks).
* **A2, 3x3 and 4x4: 1,480 checks on 739 masks, all pass**: the fault-free mask, every fault pattern of a single chiplet
  (126 and 224 masks), 200 and 60 random masks from the whole space, and the 64 masks of Part B per size. Longest path 32 and
  40 hops.
* **The argument for the patterns not enumerated** (15^9 and 15^16): the fault mask enters the model only where the initial
  states are built, so (1) a fault only removes channel dependencies (check 4, on every mask checked) and (2) the packets to
  one chiplet see only that chiplet's faults (tested directly on 2x2: 8,000 comparisons, the subset holds in all). With the
  fault-free mask and all single-chiplet patterns passing, every combination passes. For 3x3 and 4x4 this is an argument
  confirmed on every mask tried, not an enumeration.
* **A3, the model against the simulator:** every head-flit hop of simulator runs is looked up in the model's state graph (the
  state must be a node, the offered outputs must equal the moves of the node, the hop taken must be an edge).
  **11,999,425 hops in 156 runs, 0 mismatches**: DeFT_P and the two frozen rows, more than 1,000,000 hops for every row on
  every size, six masks per size (fault-free, the same VL in every chiplet, mask 1 of each rate of Part B), uniform and
  hotspot at 1.0 x Lsat. Every instrumented run has a statistics file byte-identical to `bin/noxim`. This is a test on
  runs, not a proof that the two agree in states the runs did not visit.

### Part B: random VL faults at four rates (`report/summary_B.md`, `report/extra_B.md`; 18,432 runs, seeds 151, 152, no dead-end event)
Uniform and hotspot traffic; one ladder per mask and traffic pattern (DeFT_P, the D1 rule, `load_points_v26.md`); loads 0.5,
1.0, 1.4 and 2.0 x Lsat; six rows. The unit of every test is the mask (16 per size and rate).
The 40 h rule dropped nothing (`runtime_estimate.md`).
* **Primary family (Holm over 24: three sizes, four rates, THR and LAT at 1.0 x Lsat; the main row against the best of the
  four DeFT variants): 22 of 24 supported, none against.** Not significant: 2x2 at 8/16, both metrics. Computed a second
  time by `check_v26_family.py`: all 24 tests agree.

  | size | THR at 1/16, 2/16, 4/16, 8/16 | LAT at 1/16, 2/16, 4/16, 8/16 |
  |---|---|---|
  | 2x2 | +3.3, +3.0, +2.6, +0.6 % | -18.9, -17.3, -16.9, -6.0 % |
  | 3x3 | +5.5, +4.6, +3.2, +1.4 % | -18.4, -16.6, -16.0, -7.1 % |
  | 4x4 | +8.9, +6.8, +4.9, +2.0 % | -19.6, -19.6, -18.0, -13.2 % |
* **The gain shrinks as the rate grows**, most under uniform traffic (4x4: THR +14.4 % at 1/16, +2.7 % at 8/16). Under
  hotspot traffic it is +2 to +4 % up to 4/16 and nearly flat.
* **What costs the gain is a chiplet that is left one functional VL**, not the number of faults as such. Within one rate
  the masks without such a chiplet keep the gain and those with one lose most of the throughput gain: 4x4 at 4/16 +7.9 %
  against +3.1 %, 3x3 at 4/16 +4.3 % against +1.5 %, 2x2 at 8/16 +3.7 % against -0.5 %. The main row is behind the best
  reference in 15 of the 192 masks in THR (by at most 2.0 %) and in 6 in LAT; 15 of the 17 masks concerned have such a
  chiplet. It is behind DeFT_P in 2 masks in THR and in 1 in LAT.
* **Against each reference row** the main row is ahead in THR, LAT and P99 in all 12 cells. Against DeFT_P: THR +12 to
  +21 % and LAT -44 to -52 % up to 4/16, +3.6 to +7.0 % and -20 to -33 % at 8/16. DeFT_B is the strongest reference.
* **The second row** has 1.6 to 2.7 % less throughput than the main row in 11 of the 12 cells and an equal or higher latency
  at 1.0 x Lsat. Against the best reference it is ahead in LAT in every cell, in THR only on 3x3 and 4x4 at the lower rates.
* **Random against even patterns** (round 25, uniform traffic). At the same share of faulty VLs a random pattern gives about
  three tenths of the even pattern's THR gain at 4/16 (+2.1 / +4.0 / +6.8 % against +7.8 / +13.5 / +22.2 %) and less than a
  fifth at 8/16 (+0.7 / +0.6 / +2.7 % against +3.8 / +8.8 / +13.9 %). The random masks of 2x2 that happen to be even give
  round 25's numbers: the fault numbers of round 25 are those of the most favourable placement of the faults.
* THR is the largest accepted throughput over loads up to 2.0 x Lsat; in about half of the cells it is reached at the last
  load and is then a lower bound, for every row alike. Everything outside the primary family is descriptive.

### B5: reachability (`reachability_v26.md`)
* **MTR and RC lose exactly the faulty share of the VLs**: 93.75 / 87.5 / 75 / 50 % of the inter-chiplet pairs can be delivered
  at the rates 1/16, 2/16, 4/16, 8/16 (94.44 / 88.89 % at the first two on 3x3), on every mask, the same for both methods: a
  faulty VL cuts a quarter of the sources (RC) or of the destinations (MTR) of its chiplet off from every other chiplet. The
  rows of the three old rates equal round 10's.
* **DeFT and the two late-binding rows deliver every pair on all 192 masks** (the drain tests).

Start with `results_v26_faults/FINDINGS.md`. The tables for the paper are in `results_v26_faults/paper_data/` (one CSV per
table or figure; `paper_data/README.md` lists them).

## Round 27 (results_v27_early/): early against late binding. Does the gain come from binding late, or from choosing the entry VL by congestion at all?
Every reference of rounds 23 to 26 chooses the entry VL without looking at the network, so those rounds cannot say how much of
the main row's gain over DeFT comes from binding the entry VL late and how much from choosing it by congestion at all. This
round adds rows that choose by congestion but bind early, and the main row without its occupancy reports across the VLs. The
frozen configuration of round 25 is not retuned and no existing row is changed. The simulator gets four options, all off by
default (`results_v27_early/regression.md`: the 84-configuration set is byte-identical to the d641861 build with the options
absent and with every option given at its default). The rows, the tuning rule, the tests and what I expected are fixed in
`results_v27_early/PREREGISTRATION.md` before any run of Parts B, C and E; its addendum freezes the tuned values before Part C.

**The answer.** Without faults the gain comes from binding late: all 18 tests are supported, and the rows that choose by
congestion and bind early are not between DeFT_P and the main row but behind DeFT_P. The exception is hotspot traffic, where
choosing by congestion at all is what counts. With a quarter of the VLs faulty the early rows are ahead of DeFT_P, and the
best of them comes within about 1 % of the main row's throughput on 3x3 and 4x4 (descriptive, Part E).
* **New options of `-deft_lb`:** `oracle_scope vl|route` (what the injection-time choice reads: the occupancy at the entry VL,
  or the queues on the interposer route to it), `oracle_period P` (the occupancies are sampled every P cycles; 0 = read at
  the moment of the choice), `entry_commit off|down` (the head commits to one entry VL at the Down move), `up_report 0|1`
  (the occupancy reports across the VLs). `entry_stats 1` only counts; `commit_check N` is a diagnostic of the unit checks.
* **Rows** (pipe_all 2; every row with DeFT-P's VN options and `-traffic_rng 1`; LUTs `luts/v23`).

  | row | what binds the entry VL, and when |
  |---|---|
  | `DeFT_P` | the LUT, at injection (round 25) |
  | `CI_heurLA_X_LF` (**main**) | the selection on the interposer, hop by hop (round 25, frozen) |
  | `EB_vl` | at injection: fewest hops + `oracle_beta` x the occupancy at the entry VL, read at that moment |
  | `EB_route` | at injection: fewest hops + `oracle_beta` x the queues on the interposer route to the entry VL |
  | `EB_vl64` | `EB_vl` with occupancies sampled every 64 cycles |
  | `EB_down` | the main row until the Down move, where it commits to its cheapest entry VL |
  | `LB_noVLrep` | the main row without the occupancy reports across the VLs |

  The three injection-time rows read the state of the whole network at no cost and with no delay, which no real source
  could. They are the favourable case for early binding in what they know, and greedy in what they do with it.
* **Drivers.** `experiments_v27.py` (the regression; dispatches to `experiments_v27_eval.py`: the gates `a2_*`, the tuning
  `b_*`, Part C `c_*`, Part E `e_*`). `chain_v27.sh a|b` and `chain_v27c.sh` run the round unattended and stop at the first
  failed check; `restore_v27.py` is the time rule after the timing runs. `tune_scen_v27.py` writes the tuning by scenario.
  `report_v27.py` writes `report/` and `paper_data/`; `extra_v27.py` writes the descriptive tables `report/extra_C.md` and
  `report/extra_E.md` that `FINDINGS.md` quotes; `check_v27_family.py` computes the primary family a second time without the
  report's code (`report/families_check.md`).
```
bash build_ref.sh d641861 && python3 experiments_v27.py regress 12 before && make && python3 experiments_v27.py regress 12 after
python3 experiments_v27.py a2_anchor 12 && python3 experiments_v27.py a2_units 12 && python3 experiments_v27.py a2_drain 12
python3 experiments_v27.py e_reuse 12 && python3 experiments_v27.py b_rule && python3 experiments_v27.py b_tune 12 && python3 experiments_v27.py b_choose
python3 experiments_v27.py a2_drain 12 tuned && python3 tune_scen_v27.py
python3 experiments_v27.py c_timing 12 && python3 experiments_v27.py c_eval 12 && python3 experiments_v27.py c_check && python3 experiments_v27.py c_csv
python3 experiments_v27.py e_eval 12 && python3 experiments_v27.py e_check && python3 experiments_v27.py e_csv
python3 report_v27.py all && python3 check_v27_family.py && python3 extra_v27.py
```
(The raw outputs stay under `~/lbraw/v27` until the stage that writes the CSV.)

### Gates
* **Regression** (`regression_before.md`, `regression.md`): 84 / 84 byte-identical to the d641861 build before the change, and
  after it with the options absent and with every option at its default.
* **Anchor** (`anchor.md`): DEFT_LB with both VLs from the LUT and XY in both layers gives DeFT_P's results in 18 / 18 runs,
  so the early rows are compared with DeFT_P itself.
* **Unit checks** (`unit_checks.md`): `entry_stats` changes no statistic (18 / 18); `entry_commit down` changes nothing when
  every chiplet has one functional VL (3 / 3); the committed candidate is a cheapest output of the main row's selection in
  12,000 of 12,000 sampled heads on 3x3 and 4x4.
* **Drain tests** (`drain_v27.csv`, `drain_v27_tuned.csv`): the five new rows on six masks per size, 90 / 90 pass; the three
  tuned rows again with their chosen values, 54 / 54 pass. No dead-end event, and no hop of an `EB` run offers more than one
  output, in any run of the round.
* **Safety** (`FINDINGS.md`, A3): each new row restricts the checked relation or leaves it unchanged, so no new proof and no
  new model check are needed.

### Part B: tuning of `oracle_beta` (`tuning_v27.md`, `tuning_by_scenario_v27.md`; 1,840 runs, seeds 101, 102)
The rule of round 24 on 2x2 and 4x4 (3x3 takes the 4x4 value), grid {0.125, ..., 8}, separately for the three rows.

| | `EB_vl` | `EB_route` | `EB_vl64` | main row (frozen) |
|---|---|---|---|---|
| 2x2: value (score) | 0.5 (-0.893) | 2 (-0.597) | 0.25 (-1.094) | (+0.530) |
| 4x4 and 3x3: value (score) | 1 (-1.276) | 4 (-0.116) | 1 (-1.406) | (+0.648) |
* No chosen value is at an end of the grid. **With its best value every early row scores below DeFT-P** (score 0); the main
  row scores +0.53 and +0.65.
* By scenario the mean hides a split: under hotspot traffic the early rows are close to the main row, under chipperm and
  chiptrans traffic they are behind DeFT-P at every value of the grid. No value brings an early row to the main row's score
  in any tuning scenario.

### Part C: the evaluation (`report/summary_C.md`, `report/extra_C.md`; 11,340 runs, seeds 161-170, no dead-end event)
Six fault-free scenarios, nine loads (0.2 to 2.4 x Lsat of DeFT-P), seven rows, ten seeds. The 30 h rule dropped nothing
(`runtime_estimate.md`). Effects are means over the six scenarios with the 95 % interval over the ten seeds.
* **Primary family (Holm over 18: three sizes; the main row against `EB_vl`, `EB_route` and `EB_down`; THR and LAT at
  1.0 x Lsat): 18 of 18 supported, none against.** Computed a second time by `check_v27_family.py`: all 18 tests agree.

  | size | THR: the main row against `EB_vl`, `EB_route`, `EB_down` | LAT at 1.0 x Lsat: against `EB_vl`, `EB_route`, `EB_down` |
  |---|---|---|
  | 2x2 | +20.0, +17.3, +6.9 % | -68.0, -59.9, -46.8 % |
  | 3x3 | +23.6, +15.8, +32.8 % | -73.5, -32.4, -81.4 % |
  | 4x4 | +31.8, +12.4, +42.9 % | -77.2, -41.0, -80.3 % |
* **The early rows are behind DeFT_P, not between DeFT_P and the main row.** THR against DeFT_P on 2x2 / 3x3 / 4x4: `EB_vl`
  -10.4 / -8.0 / -15.2 %, `EB_route` -8.3 / -1.9 / -0.6 %, `EB_down` +0.6 / -14.4 / -21.8 %, `EB_vl64` -12.4 / -10.5 /
  -16.5 %; the main row +7.5 / +13.6 / +11.7 %. Of the 18 shares of the main row's gain that the three rows of the family
  reach (three sizes, THR and LAT), 16 are negative; the largest is 17 %.
* **Hotspot traffic is the exception.** There every row that looks at the network is 17 to 23 % ahead of DeFT_P in THR, the
  early rows reach 77 to 100 % of the main row's THR gain, and on 3x3 and 4x4 the injection-time rows are level with the
  main row in THR (within 0.7 %). In the other five scenarios every early row is behind the main row on every size in
  both metrics, and behind DeFT_P in all but 9 of 120 cells. In no cell is an early row ahead of the main row with an
  interval that excludes 0.
* **`EB_route` is the better injection-time row** (THR +2.3 / +6.7 / +17.2 % against `EB_vl`): the queues on the route say
  more than the occupancy at the entry VL. It is level with DeFT_P on 3x3 and 4x4 and behind it on 2x2.
* **`EB_down` is the cleanest test of "late".** It commits at the Down move to what is the main row's own first choice
  (unit checks) and has 6.5 / 24.7 / 30.0 % less throughput than the main row; on 3x3 and 4x4 it is the weakest row.
* **Age of the information:** `EB_vl64` has 1.5 to 2.7 % less THR and 8 to 41 % more LAT at 1.0 x Lsat than `EB_vl`.
* **Why the early rows lose.** `EB_vl` and `EB_down` give up the balance of DeFT-P's table and drift to the nearest VL (the
  busiest VL of `EB_vl` carries 3.2 times the mean VL under chipperm traffic on 4x4, DeFT_P's 1.1). `EB_route` keeps the
  balance, with 5 to 7 % more hops than DeFT_P, and still gains nothing. An injection-time choice is 35 to 72 cycles old
  when it takes effect below saturation and 110 to 290 cycles at 1.0 x Lsat. Under hotspot traffic the hot spot does not
  move and the rest of the network is not loaded, so the early choice is still true on arrival; under movinghot traffic
  the injection-time rows are 4 to 15 % behind DeFT_P.
* **`LB_noVLrep`: the occupancy reports across the VLs buy nothing measurable** (THR within 0.2 %, LAT within 0.1 %, P99
  within 0.8 % of the main row on every size, every interval including 0).
* **Below saturation:** at 0.2 x Lsat all rows are within 3 % of each other; from 0.5 x Lsat on the early rows are slower
  than DeFT_P (+3 to +8 % for the injection-time rows at 0.5 x Lsat) and the main row is faster (-2 %).
* **The main row's gain over DeFT_P is the same on a third set of seeds:** THR +7.5 / +13.6 / +11.7 % and LAT -35.5 / -37.6 /
  -37.4 % here, +7.3 / +14.1 / +12.0 % and -33.0 / -34.3 / -33.9 % in round 25 on the same six scenarios.
* THR is the largest accepted throughput over loads up to 2.4 x Lsat; in a quarter to two thirds of the cells it is
  reached at the last load and is then a lower bound, for every row alike. LAT at 1.0 x Lsat of DeFT-P compares rows of
  which some are past their own saturation. Everything outside the primary family is descriptive. The early rows are
  greedy choices of one kind with exact and free information; a method that reserves or randomizes at injection was not
  tried (`FINDINGS.md`, "Limits").

### Part D: latency at every load (`report/summary_D.md`; no new runs, from `results_v25_confirm/eval_runs.csv`)
Mean latency of the main row against the best of DeFT_P, DeFT_B, MTR, RC and XY_SP at each of the nine loads (the best
reference per scenario, size and load), six fault-free scenarios, seeds 121-130; negative = the main row is faster.

| load (x Lsat) | 0.2 | 0.5 | 0.8 | 1.0 | 1.2 | 1.4 | 1.6 | 2.0 | 2.4 |
|---|---|---|---|---|---|---|---|---|---|
| 2x2 | +2.0 % | -0.5 % | -0.1 % | -11.0 % | -29.2 % | +1.1 % | +5.9 % | +5.0 % | +7.7 % |
| 3x3 | +1.5 % | 0.0 % | -0.6 % | -9.7 % | -49.7 % | -40.3 % | -11.9 % | +6.0 % | +4.7 % |
| 4x4 | +0.9 % | +0.4 % | +0.7 % | -13.2 % | -39.4 % | -21.8 % | -9.5 % | +8.5 % | +16.6 % |
* Below saturation the main row buys nothing and costs little: 0.9 to 2.0 % slower than the best reference at 0.2 x Lsat
  (which there is XY_SP, shortest paths), within 0.7 % at 0.5 and 0.8 x Lsat.
* The gain is around saturation: 10 to 13 % at 1.0 x Lsat and 29 to 50 % at 1.2 x Lsat, where the main row still delivers
  99 % of the offered load and no reference more than 95 %.
* Far above saturation the sign turns, and the number no longer compares like with like: no row delivers the offered load,
  the mean is that of the packets that arrived, and the main row delivers 2 to 10 % more of them.

### Part E: the early rows under random VL faults (`report/summary_E.md`, `report/extra_E.md`; 2,304 new runs, seeds 151, 152, no dead-end event)
The 48 masks of rate 4/16 of round 26 (16 per size), uniform and hotspot traffic, four loads; `EB_vl`, `EB_route` and `EB_down`
are new runs, the DeFT variants and the main row are the runs of round 26 (`reuse_check.md`: 192 / 192 runs reproduced by
the build of this round). Unit = mask. Descriptive, no test.
* **Under faults the early rows are ahead of DeFT_P and much closer to the main row.** The order of the rows is that of
  the fault-free runs.

  | size | THR against the main row: `EB_vl`, `EB_route`, `EB_down` | LAT against the main row | THR against DeFT_P | share of the main row's THR gain |
  |---|---|---|---|---|
  | 2x2 | -4.9, -4.1, -2.0 % | +22.5, +22.4, +18.4 % | +7.5, +8.3, +10.7 % | 59, 65, 83 % |
  | 3x3 | -5.4, -1.1, -6.6 % | +33.3, +10.5, +70.4 % | +6.2, +11.0, +4.9 % | 52, 90, 41 % |
  | 4x4 | -5.2, -0.5, -6.6 % | +27.9, +6.2, +53.6 % | +7.3, +12.6, +5.8 % | 57, 96, 45 % |
* **The main row is still ahead of every early row** on every size in both metrics; one interval includes 0 (THR against
  `EB_route` on 4x4). `EB_route` has the higher throughput in 6 of the 16 masks of 4x4.
* **The change against the fault-free runs is under uniform traffic.** Under hotspot traffic the early rows reach 73 to
  101 % of the main row's THR gain with faults and 77 to 100 % without. Under uniform traffic `EB_route` reaches 73 and 84 %
  of it on 3x3 and 4x4 with faults and -13 and 11 % without; `EB_vl` and `EB_down` stay level with DeFT_P or behind it
  on those two sizes.
* **There is less to bind late.** Under uniform traffic the main row's own gain over DeFT_P is +4.1 / +6.4 / +7.9 % with
  these faults and +5.2 / +15.2 / +18.6 % without. In the masks with a chiplet that is left one functional VL the early
  rows are within 3.2 % of the main row's throughput on 3x3 and 4x4.
* Against the best of the four DeFT variants only `EB_route` on 3x3 and 4x4 is ahead (THR +2.1 and +4.4 %, LAT -7.2 and
  -13.0 %; the main row +3.2 and +4.9 %, -16.0 and -18.0 %).
* So "the gain needs late binding" is the result without faults. With a quarter of the VLs faulty an injection-time
  choice that reads the queues on the route, with exact and instant knowledge of the whole network, gets most of the
  throughput gain. One fault rate, two traffic patterns, two seeds; `EB_vl64`, which would show what that knowledge is
  worth at a realistic age, was not run under faults.

Start with `results_v27_early/FINDINGS.md` (the thirteen questions, the comparison with what was stated in advance, the
limits). The tables for the paper are in `results_v27_early/paper_data/` (`paper_data/README.md` lists them).

## Round 28 (results_v28_anchor/): the strongest early binder. An early family that contains DeFT, a tuned commit at the Down move, and the reports across the VLs under faults
Round 27's early rows were a weak class of early binders: their family did not contain DeFT (any `oracle_beta` leaves DeFT-P's balanced
table) and they herded (every source read the same state; nothing counted the packets already on their way to a VL). This round builds the
strongest early binder we can and gives it the tuning of the main row: ideal information (global, instantaneous, free), a count of the
packets already bound to each VL, and an anchor at DeFT-P's entry VL with a threshold T, so that the family contains DeFT_P (T = infinity).
Also: the main row without the occupancy reports across the VLs (`LB_noVLrep`) under random VL faults. The frozen configuration of round 25
is not retuned and no existing row is changed. The simulator gets two options and two diagnostics, all off by default
(`results_v28_anchor/regression.md`: the 84-configuration set is byte-identical to the b164e9e build with the options absent and with every
option given at its default). The rows, the tuning rule, the tests and what I expected are fixed in `results_v28_anchor/PREREGISTRATION.md`
(the expectations committed separately before any performance result, `stated_in_advance.md`); its addendum freezes the tuned rows before
Part C.

**The answer.** The strongest early binder reaches the main row on 2x2, where it is slightly ahead, and most of the main row's gain on
3x3 and 4x4: without faults 66 and 75 % of the throughput gain over DeFT_P and 93 and 82 % of the latency gain, and under random VL faults
what it reaches without faults under the same traffic. So round 27's answer ("without faults the gain comes from binding late") was an
answer about early binders that herd; it does not hold for an early binder that counts the packets already bound to each VL. That binder
has to know the whole network at the moment of injection. With the same state 64 cycles old, or with the main row's own information
bound at the Down move, an early row reaches about half of the gain on 3x3 and 4x4. Primary family 1: 10 of 12 supported, 2 against;
primary family 2: 20 of 24 supported, 3 against, 1 not significant; the six tests that are not supported are the ones against `EB_best`
on 2x2. The occupancy reports across the VLs are unnecessary under faults by the margin stated before the runs.

* **New options of `-deft_lb`:** `oracle_bias D` (the cost of an entry candidate that is not DeFT-P's entry VL is raised by D = B x T),
  `oracle_pending 0|1` (one counter per VL of the flits bound to it at injection whose head has not moved Up, added to the occupancy term),
  and `oracle_period P` for `oracle_scope route` and for the counters (a snapshot every P cycles). Diagnostics: `pending_check K` (the
  counters against a scan of the network at three cycles) and `tie_stream 1` (the tie-breaks of the early rows draw from a stream of their
  own instead of `rand()`, from which the routers' crossbar arbitration draws).
* **Rows** (pipe_all 2; every row with DeFT-P's VN options and `-traffic_rng 1`; LUTs `luts/v23`).

  | row | what binds the entry VL, and when |
  |---|---|
  | `DeFT_P` | the LUT, at injection (round 25) |
  | `CI_heurLA_X_LF` (**main**) | the selection on the interposer, hop by hop (round 25, frozen) |
  | `EB_best` | at injection: the entry VL of least hops + B (occupancy + P x pending) + B T [not DeFT-P's VL], the best member of the family by the tuning score |
  | `EB_best64` | `EB_best` with occupancies and pending counts sampled every 64 cycles, T tuned again |
  | `EB_down_t` | `EB_down` of round 27 (the main row until the Down move, where it commits) with its own tuned `lut_bias` |
  | `EB_inf`, `EB_down_inf` | the T = infinity members (anchors): DeFT_P's routing with the row's draws of the random stream |
  | `LB_noVLrep` | the main row without the occupancy reports across the VLs (Part E only) |

* **Drivers.** `experiments_v28.py` (the regression; dispatches to `experiments_v28_eval.py`: the gates `a2_*`, the reuse check `d_reuse`, the
  tuning `b_*`, Parts C, D and E `c_*`, `d_*`, `e_*`). `chain_v28.sh a|b` and `chain_v28c.sh` run the round unattended and stop at the first
  failed check; `restore_v28.py` is the time rule after the timing runs. `report_v28.py` writes `report/` and `paper_data/`;
  `check_v28_family.py` computes both primary families a second time without the report's code (`report/families_check.md`);
  `extra_v28.py` writes the descriptive tables `report/extra_D.md` and `report/extra_E.md` that `FINDINGS.md` quotes (added after the
  results of those parts were seen).
```
bash build_ref.sh b164e9e && python3 experiments_v28.py regress 12 before && make && python3 experiments_v28.py regress 12 after
python3 experiments_v28.py a2_anchor 12 && python3 experiments_v28.py a2_repro 12 && python3 experiments_v28.py a2_units 12
python3 experiments_v28.py a2_drain 12 && python3 experiments_v28.py d_reuse 12
python3 experiments_v28.py b_rule && python3 experiments_v28.py b_tune 12 && python3 experiments_v28.py b_choose && python3 experiments_v28.py a2_drain 12 tuned
python3 experiments_v28.py c_timing 12 && python3 experiments_v28.py c_eval 12 && python3 experiments_v28.py c_check && python3 experiments_v28.py c_csv
python3 experiments_v28.py d_eval 12 && python3 experiments_v28.py d_check && python3 experiments_v28.py d_csv
python3 experiments_v28.py e_eval 12 && python3 experiments_v28.py e_check && python3 experiments_v28.py e_csv
python3 report_v28.py all && python3 check_v28_family.py && python3 extra_v28.py
```
(The raw outputs stay under `~/lbraw/v28` until the stage that writes the CSV; the tuning keeps its state in `~/lbraw/v28/tune_state.json`.)

### Gates
* **Regression** (`regression_before.md`, `regression.md`): 84 / 84 byte-identical to the b164e9e build before the change, and after it with
  the options absent and with every option given at its default.
* **The anchors** (`anchor.md`): the T = infinity members (`oracle_bias 1e9`; `EB_down` with `lut_bias 1e9`) take DeFT-P's entry VL for
  every packet but are byte-identical to DeFT_P in 0 / 21 runs: the routers' crossbar arbitration draws from `rand()`, and the early rows
  draw once more per packet. With their tie-breaks on a stream of their own (`tie_stream 1`) both are identical in 21 / 21. So the families
  contain DeFT_P's routing exactly; the anchor rows `EB_inf` and `EB_down_inf` (DeFT_P with another arbitration sequence) join Parts C and D.
* **Round 27 reproduced** (`repro_v27.md`): 320 / 320 tuning runs identical (two early rows of round 27, DeFT_P, the main row).
* **Unit checks** (`unit_checks.md`): the pending counters equal a scan of the network at three cycles in 12 / 12 runs; the check reads only.
* **Drain tests:** 90 / 90 (`drain_v28.csv`) and 54 / 54 for the tuned rows (`drain_v28_tuned.csv`), every pending counter 0 at the end, no
  dead-end event, no hop of an early row that offers more than one output. **Reuse check** (`reuse_check.md`): 768 / 768 runs of round 26
  reproduced. **Safety** (`FINDINGS.md`, A3): each new row binds one functional entry VL; no new proof or model check is needed.

### Part B: tuning (`tuning_v28.md`; 8,800 runs, seeds 101, 102)
The rule of round 24 on 2x2 and 4x4 (3x3 takes the 4x4 choice). B1: S in {vl, route} x P in {0, 1} x B in {0.5, 1, 2, 4} x T in {0, 2, 4, 8,
16} with the extensions the rule asks for (T to 32 and 64, B to 0.25 and 8); B2: T of `EB_best64`; B3: `lut_bias` of `EB_down_t`.

| | `EB_best` | `EB_best64` | `EB_down_t` | main row (frozen) |
|---|---|---|---|---|
| 2x2: configuration (score) | vl, P 1, B 0.5, T 8 (+0.551) | T 32 (+0.347) | `lut_bias` 4 (+0.260) | (+0.530) |
| 4x4 and 3x3: configuration (score) | vl, P 1, B 1, T 2 (+0.494) | T 16 (+0.345) | `lut_bias` 4 (+0.225) | (+0.648) |
* **The count of the bound packets buys most of it:** at T = 0 the best member scores +0.530 / +0.484 with it and -0.597 / -0.116 without
  it (round 27's rows). **The anchor buys much without the count** (+0.204 / +0.219 at T = 16 / 32) **and little with it** (+0.02 / +0.01).
  Round 27's early rows lost because they herded.
* On the tuning seeds `EB_best` is about level with the main row on 2x2 and has three quarters of its score on 4x4.

### Part C: the evaluation without faults (`report/summary_C.md`; 11,340 runs, seeds 171-180, no dead-end event)
Six fault-free scenarios, nine loads (0.2 to 2.4 x Lsat of DeFT-P), seven rows, ten seeds. The 30 h rule dropped nothing
(`runtime_estimate.md`). Effects are means over the six scenarios with the 95 % interval over the ten seeds.
* **Primary family 1 (Holm over 12: three sizes; the main row against `EB_best` and `EB_down_t`; THR and LAT at 1.0 x Lsat):
  10 of 12 supported, 2 against.** The two against are the tests against `EB_best` on 2x2, where the early row is ahead in
  both metrics. Computed a second time by `check_v28_family.py`: all 12 tests agree.

  | size | THR: the main row against `EB_best`, `EB_down_t` | LAT at 1.0 x Lsat: against `EB_best`, `EB_down_t` |
  |---|---|---|
  | 2x2 | -0.9, +1.8 % | +3.9, -17.7 % |
  | 3x3 | +4.4, +7.1 % | -3.0, -17.1 % |
  | 4x4 | +2.9, +6.4 % | -7.8, -22.5 % |
* **The strongest early binder reaches the main row on 2x2 and most of its gain over DeFT_P on 3x3 and 4x4.** Share of the
  main row's gain that a row reaches (THR / LAT at 1.0 x Lsat; above 100 % = ahead of the main row), 2x2 / 3x3 / 4x4:

  | row | all six scenarios: THR | LAT | hotspot alone: THR | LAT | the other five: THR | LAT |
  |---|---|---|---|---|---|---|
  | `EB_best` | 113 / 66 / 75 % | 109 / 93 / 82 % | 96 / 93 / 95 % | 102 / 98 / 97 % | 129 / 58 / 66 % | 114 / 90 / 74 % |
  | `EB_best64` | 82 / 46 / 58 % | 72 / 48 / 51 % | 97 / 93 / 95 % | 94 / 95 / 95 % | 70 / 31 / 40 % | 56 / 21 / 29 % |
  | `EB_down_t` | 74 / 46 / 46 % | 56 / 58 / 43 % | 83 / 65 / 55 % | 80 / 72 / 72 % | 66 / 41 / 41 % | 37 / 50 / 29 % |

  Against DeFT_P: the main row THR +7.2 / +13.7 / +12.0 %, LAT -35.5 / -35.7 / -36.0 %; `EB_best` +8.2 / +8.8 / +8.9 % and -37.9 /
  -33.8 / -30.6 %; `EB_best64` +5.9 / +6.0 / +6.8 % and -27.1 / -19.0 / -20.4 %; `EB_down_t` +5.3 / +6.1 / +5.3 % and -21.6 / -22.5 /
  -17.5 %. No tuned row is behind DeFT_P on any size (in round 27 every early row was behind it in THR, `EB_down` on 2x2 excepted).
* **`EB_best` is not DeFT with a correction for hot spots.** At 1.0 x Lsat it leaves DeFT-P's entry VL for 24.6 / 49.4 / 49.4 %
  of the packets, in every scenario alike (19.2 / 44.2 / 43.6 % at 0.5 x Lsat; the main row 36.4 / 56.7 / 57.9 %), and it is
  ahead of DeFT_P in THR and LAT in 34 of the 36 cells of size and scenario and level in two. Its VLs are balanced like
  the main row's or better (busiest VL / mean VL 1.28 / 1.32 / 1.40; the main row 1.30 / 1.52 / 1.67, DeFT_P 1.33 / 1.50 /
  1.77), with 1 to 5 % more hops per packet than DeFT_P.
* **Per scenario** (unadjusted intervals): in 42 of the 162 cells (size x scenario x tuned early row x THR, LAT, P99) an early
  row is ahead of the main row (24) or level with it (18). `EB_best` is ahead in THR and LAT under uniform (+3.2 / -3.2 %) and
  localized traffic (+4.8 / -3.9 %) on 2x2, and in LAT under hotspot and movinghot traffic there. On 3x3 and 4x4 it is behind
  in every scenario except movinghot; its largest deficits are chipperm on 3x3 (THR -13.8 %), uniform on 4x4 (THR -6.6 %) and
  chiptrans on 4x4 (LAT +38.9 %). `EB_down_t` is ahead in THR under movinghot traffic on every size (+1.1 / +1.8 / +2.6 %).
* **Old information costs a quarter to a half of the gain.** `EB_best64` against `EB_best`: THR -2.1 / -2.6 / -1.9 %, LAT +17.4 /
  +22.3 / +14.7 %. Under hotspot traffic nothing is lost in THR (+0.2 / 0.0 / +0.1 %); in the other five scenarios THR -2.6 /
  -3.1 / -2.3 % and LAT +19.0 / +26.5 / +17.4 %.
* **`EB_down_t`** (the main row until the Down move, the commit there with its own tuned `lut_bias`) is the weakest tuned
  row: the main row is ahead of it in all six tests, by 1.8 to 7.1 % in THR and 17 to 22 % in LAT. Tuned, it is no longer
  behind DeFT_P as `EB_down` was in round 27; it leaves DeFT-P's entry VL for 5.7 / 4.5 / 3.1 % of the packets.
* **Below saturation** no tuned early row costs anything worth naming: at 0.2 and 0.5 x Lsat each is within 0.9 % of DeFT_P
  or faster, and at 0.8 x Lsat `EB_best` is as fast as the main row (6 to 10 % faster than DeFT_P). At 0.2 and 0.5 x Lsat the
  main row keeps a lead of 1.2 to 2.4 % over `EB_best` on 3x3 and 4x4, where `EB_best` takes 2 to 3 % more hops than DeFT_P.
  **Above DeFT-P's saturation load the main row carries on and `EB_best` does not on 3x3 and 4x4:** at 1.2 x Lsat `EB_best` has
  39 and 35 % more latency than the main row there, at 1.4 x Lsat 47 and 18 % more (2x2: +5.2 and -3.5 %). That is where
  the THR shares of 66 and 75 % come from.
* **The anchors** `EB_inf` and `EB_down_inf` are level with DeFT_P (THR within 0.1 %, LAT within 1.6 %, every interval over
  the six scenarios including 0), so the tuned rows' effects are not an effect of the other draws of the random stream.
* **The main row's gain over DeFT_P is the same on a fourth set of seeds:** THR +7.2 / +13.7 / +12.0 % and LAT -35.5 / -35.7 /
  -36.0 % here; +7.5 / +13.6 / +11.7 % and -35.5 / -37.6 / -37.4 % in round 27.
* THR is the largest accepted throughput over loads up to 2.4 x Lsat; in 24 to 43 of 60 (scenario, seed) cells per size and
  row it is reached at the last load and is then a lower bound, for every row alike. LAT at 1.0 x Lsat of DeFT-P compares
  rows of which some are past their own saturation. Everything outside the primary family is descriptive.

### Part D: the early rows under random VL faults (`report/summary_D.md`, `report/extra_D.md`; 6,912 new runs, seeds 151, 152, no dead-end event)
The 96 masks of the rates 1/16 and 4/16 of round 26 (16 per size and rate), uniform and hotspot traffic, four loads. `EB_best`,
`EB_down_t` and the two anchors at both rates, `EB_best64` at 4/16; the DeFT variants and the main row are the runs of round 26
(`reuse_check.md`: 768 / 768 runs reproduced by the build of this round). Unit = mask. Nothing was dropped by the 30 h rule.
* **Primary family 2 (Holm over 24: three sizes, two rates; the main row against `EB_best` and `EB_down_t`; THR and LAT at
  1.0 x Lsat): 20 of 24 supported, 3 against, 1 not significant.** The four that are not supported are the tests against
  `EB_best` on 2x2. Computed a second time by `check_v28_family.py`: all 24 tests agree.

  | size | rate | THR: the main row against `EB_best`, `EB_down_t` | LAT at 1.0 x Lsat: against `EB_best`, `EB_down_t` |
  |---|---|---|---|
  | 2x2 | 1/16 | -1.7 (against), +1.2 % | +3.1 (against), -14.4 % |
  | 2x2 | 4/16 | -0.3 (n.s.), +2.8 % | +2.2 (against), -14.8 % |
  | 3x3 | 1/16 | +1.3, +6.7 % | -5.2, -26.1 % |
  | 3x3 | 4/16 | +1.5, +4.8 % | -4.4, -24.0 % |
  | 4x4 | 1/16 | +3.9, +9.5 % | -5.6, -22.5 % |
  | 4x4 | 4/16 | +2.5, +6.7 % | -7.6, -27.2 % |
* **Under faults `EB_best` reaches what it reaches without faults.** Share of the main row's gain over DeFT_P, THR and LAT,
  2x2 / 3x3 / 4x4: 113 / 92 / 80 % and 105 / 93 / 91 % at 1/16, 102 / 87 / 80 % and 104 / 92 / 87 % at 4/16; without faults under
  the same two traffic patterns 110 / 85 / 82 % and 104 / 95 / 93 % (`extra_D.md`, descriptive). The shares are larger than
  Part C's because the fault design has uniform and hotspot traffic only. Under hotspot traffic 92 to 101 % and 97 to 103 %
  at every size and rate. Under uniform traffic at 4/16 the share is below the fault-free one on every size (THR 117 / 64 /
  50 % against 158 / 70 / 62 %, LAT 105 / 78 / 61 % against 115 / 88 / 81 %).
* **Against the best of DeFT's four variants on each mask** `EB_best` is ahead at every size and rate (THR +5.1 / +4.2 / +4.8 %
  at 1/16, +2.9 / +1.8 / +2.4 % at 4/16; LAT -21.3 / -13.9 / -14.8 % and -18.7 / -12.2 / -11.3 %); the main row +3.3 / +5.5 / +8.9 %
  and +2.6 / +3.2 / +4.9 %, -18.9 / -18.4 / -19.6 % and -16.9 / -16.0 / -18.0 %. `EB_down_t` is level with the best DeFT variant
  or behind it on 3x3 and 4x4.
* **`EB_down_t`** reaches 91 / 58 / 52 % and 77 / 60 / 48 % of the THR gain and 74 / 59 / 61 % and 73 / 53 / 46 % of the LAT gain;
  the main row is ahead of it in all twelve tests (THR 1.2 to 9.5 %, LAT 14 to 27 %).
* **Old information costs less under faults:** `EB_best64` against `EB_best` at 4/16 THR -0.6 / -0.3 / 0.0 % and LAT +9.8 / +7.7 /
  +4.4 % (without faults under the same traffic -1.6 / -2.5 / -1.6 % and +11.5 / +19.8 / +10.4 %); it reaches 97 / 85 / 80 % of the
  main row's THR gain and 88 / 80 / 79 % of its LAT gain.
* **On 4x4 at 4/16 the tuned row is not the strongest early row** (`extra_D.md` X.2, descriptive, added after the results
  were seen). Round 27's `EB_route`, the member (route, P = 0, T = 0) of this round's family, ran on the same masks: `EB_best`
  against it THR +4.6 / -0.3 / -1.9 %, LAT -20.1 / -5.3 / +1.9 %. On 4x4 `EB_route` is level with the main row in THR (-0.5 %
  [-1.2, +0.1]) and 6.2 % slower, so there the main row's lead over the best early row that was run is a lead in latency
  only. The best member with S = route and the count, (route, P 1, B 0.5, T 4), scored above `EB_best` in the tuning's faulty
  scenario (+0.630 against +0.540) and was not run in Part D.
* **The anchors** are level with DeFT_P (THR within 0.23 %, LAT within 1.7 %; one of 24 intervals excludes 0, barely).
* Two traffic patterns, two seeds, four loads; THR is the largest accepted throughput over loads up to 2.0 x Lsat of DeFT-P
  on the mask. Everything outside the primary family is descriptive.

### Part E: the reports across the VLs under faults (`report/summary_E.md`, `report/extra_E.md`; 3,072 new runs, seeds 151, 152, no dead-end event)
`LB_noVLrep` (the main row with `-deft_lb up_report 0`) on the 192 masks of round 26 (rates 1/16, 2/16, 4/16, 8/16; 16 per size and rate),
uniform and hotspot traffic, four loads; the main row is the runs of round 26. Stated before the runs: the reports are called
unnecessary if at every size and rate the 95 % interval over the masks lies within +-1 % in THR and +-3 % in LAT.
* **They are unnecessary by that margin: all 24 intervals are inside.** The row without the reports is within 0.3 % of the main row
  in THR and in LAT in every cell (THR -0.1 to +0.3 %, LAT -0.2 to +0.3 %). The widest intervals are [-0.1, +0.6] in THR (2x2 at 1/16)
  and [-1.2, +1.9] in LAT (3x3 at 8/16).
* **The same where a chiplet is left one functional VL** (66 of the 192 masks; in the cells with 6 or more such masks THR -0.1 to
  +0.2 % and LAT -0.4 to +0.3 %, every interval including 0) and under each traffic pattern alone (THR -0.2 to +0.4 %, LAT -0.5 to
  +0.8 %).
* **Single masks** lose up to 1.0 % in THR and 5.9 % in LAT and gain up to 1.9 % and 5.0 %, each value from four pairs of runs. The row
  without the reports is behind the main row in 78 of the 192 masks in THR and in 95 in LAT (`extra_E.md`, a table added after the
  results were seen).
* With round 27 (no faults: within 0.2 % in THR and 0.1 % in LAT) this says that the main row does not need the occupancy wires across
  the VLs (12 per VL). The frozen configuration keeps them; no row was changed.

### How much of the gain needs late binding (`FINDINGS.md`, question 12)
* **Against an early binder with ideal information:** none on 2x2. On 3x3 and 4x4 a third and a quarter of the THR gain and 7 and 18 %
  of the LAT gain without faults, 8 to 20 % and 7 to 13 % under faults.
* **With the main row's own information, bound at the Down move instead of hop by hop:** about half (a quarter of the THR gain on
  2x2).
* **How sure.** The direction on each size rests on tests fixed before the runs (both families adjusted by Holm and computed twice) and
  has the same sign on the tuning seeds, on ten fresh seeds and under faults. The sizes of the shares are descriptive. `EB_best` is the
  best member of one family of early binders, so the parts that need late binding are upper bounds; on 4x4 at the rate 4/16 a member
  that the tuning did not choose is level with the main row in THR. And `EB_best` uses what no source has: the fill of every entry
  buffer and the count of every bound packet, at the instant of injection.

Start with `results_v28_anchor/FINDINGS.md` (the twelve questions, the comparison with what was stated in advance, the limits). Every
table of the report is in `results_v28_anchor/report/summary.md`; the tables for the paper are in `results_v28_anchor/paper_data/`
(`paper_data/README.md` lists them).

## Round 29 (results_v29_review/): what two reviews of the paper ask for. Held-out scenarios, references with the area of the main row, the VC policy of MTR and RC, the cost of the lookahead term, power
Two reviews of the paper draft raised three objections that only runs can answer: the advantage over the best reference rests on the four
scenarios used for tuning; the cost (22 to 25 % more router area) is never weighed against the gain; and MTR and RC are ahead of DeFT here
while the DeFT paper has them behind. This round runs three traffic patterns that no round had used (Part B), gives the references the main
row's area as buffers (Part C), runs MTR and RC with one VC per packet and the set-up of the DeFT paper (Part D), prices the lookahead term
and the reports across the VLs in simulation and in RTL and measures power (Part E), adds two more early binders in three rows (Part F),
and compresses the application traces of round 25 in time to see which of them then load the network (Part G). The frozen
configuration of round 25 is not retuned and no existing row is changed. The simulator gets two options and one diagnostic, all off by
default (`results_v29_review/regression.md`: the 84-configuration set is byte-identical to the e7569b1 build with the options absent and with
every option given at its default). Rows, tests and what I expected are fixed in `results_v29_review/PREREGISTRATION.md` (the expectations
committed separately before the gates, `stated_in_advance.md`); `ARTIFACT.md` in this folder collects what a reader needs to run a row again.

**The answer.** Of the three objections, the first holds for the smallest system, the second takes away most of the lead over MTR and RC
and leaves the lead over DeFT, and the third has its cause in the VC policy of MTR and RC. On three scenarios that no round had run the
main row is ahead of the best of the five references on 3x3 and 4x4 (THR +6.8 / +7.5 %, LAT -29.9 / -20.0 %) and behind it in throughput
on 2x2 (-1.7 %); primary family 1: 11 of 12 supported, 1 against. With 4-flit buffers it is ahead of every reference with 6-flit buffers on
3x3 and 4x4 and behind in throughput on 2x2; primary family 2: 9 of 12 supported, 2 against, 1 not significant. Against a reference that
has the main row's area as buffers in its interposer routers it has THR -3.4 / +3.4 / +1.8 % and LAT -0.5 (n.s.) / -1.6 / -2.4 %, is
behind under `localized` and `movinghot` traffic on every size, and keeps its throughput lead on 3x3 through one scenario. Against DeFT
with that area it has THR +0.1 (n.s.) / +5.5 / +3.6 % and 9 to 11 % less latency. Its routers take 6 to 8 % more power than DeFT's (before
layout, without clock gating); the lookahead term is a fifth of the area overhead and buys half a per cent of throughput and at most 4 %
of latency. MTR and RC are ahead of DeFT here because they may take any free VC at every hop, which is worth 2.4 to 4.1 % of throughput
and a fifth of the latency at DeFT's saturation load; with one VC per packet DeFT is the fastest of the three at low and medium load, by
at most 2.1 %, and the main row is ahead of the best reference on every size (THR +3.6 / +8.8 / +8.3 %, LAT -22.3 / -22.4 / -25.3 %). On
early against late binding: most of the gain is that of one decision made late (71 to 81 % of the throughput gain when the entry VL is
bound once, at the first interposer router with a choice), and a source that binds at injection keeps what ideal knowledge gives it
only while its knowledge of the whole network is at most 16 cycles old. Compressed in time by up to 32, one of the nine application
traces of round 25 loads the network (x264 at S = 16); on it MTR, RC and the main row have 8 to 9 % less latency than DeFT_P, and the main
row is level with MTR and RC.

* **New options:** `-buffer_ipos N` (the depth of every input buffer of an interposer router; 0 = as `-buffer`), `-deft_lb entry_commit first`
  (the main row until the head is forwarded to the first interposer router that would offer it more than one output; there the entry VL is
  bound to the least-cost candidate of the selected output), the diagnostic `-deft_lb buffer_stats 1`, and the traffic patterns `tornado`,
  `neighbour` and `randperm` of `gen_traffic.py`. `-buffer 5` and `-buffer 6` stopped the simulator before this round (its power table has
  the depths 2, 4, 8, ...); the entry is now interpolated.
* **Rows** (pipe_all 2 unless a part says otherwise; `-traffic_rng 1`; LUTs `luts/v23`).

  | row | definition |
  |---|---|
  | `DeFT_P`, `DeFT_B`, `MTR`, `RC`, `XY_SP`, `CI_heurLA_X_LF` (**main**) | round 25, unchanged |
  | `LB_b0` | the main row with `lut_bias 0` (2x2 only, where the main row has 2) |
  | `X_d5`, `X_d6`, `X_i7` | reference X with `-buffer 5`, `-buffer 6`, or `-buffer_ipos 7` (X = DeFT_P, DeFT_B, MTR, RC) |
  | `LB_d6` | the main row with `-buffer 6`, nothing retuned |
  | `MTR_static`, `RC_static` | MTR and RC without `-vc_per_hop 1`: a packet keeps the VC drawn at injection |
  | `LB_noLA` | the main row with `heur_lookahead 0` |
  | `EB_first` | the main row with `entry_commit first` and its own tuned `lut_bias` |
  | `EB_best16`, `EB_best256` | `EB_best` of round 28 with information 16 or 256 cycles old and its own tuned T |

* **Drivers.** `experiments_v29.py` (the regression; dispatches to `experiments_v29_gates.py` for `a2_*`, `experiments_v29_eval.py` for the
  ladders, the timing runs, the parts `b1` ... `f2` and the tuning of Part F, `experiments_v29_hw.py` and `experiments_v29_hw2.py` for
  `e3_*`, `e2_*`, `e4_*`, `experiments_v29_apps.py` for `g_*`); `experiments_v29_rows.py` builds every row from the arguments of an existing row. `chain_v29.sh a|b`,
  `chain_v29c.sh c|d` and `chain_v29h.sh e3|e2|e4` run the round unattended and stop at the first failed check; `restore_v29.py` is the time
  rule after the timing runs. `report_v29.py` and `report_v29_hw.py` write `report/` and `paper_data/`; `check_v29_family.py` computes both
  primary families a second time without the report's code (`report/families_check.md`); `extra_v29.py` writes the descriptive tables that
  were added after results were seen; `lut_rho_v29.py` is the table comparison of `ARTIFACT.md`. Helpers of the unattended run:
  `restore_watch.sh` (the time rule at the ends of the parts of chain b, then chain c), `after_c_v29.sh` and `addendum_v29.py` (the
  addenda with the tuned values of Part F between chain c and chain d), `g_clock_v29.sh` (the 3 h of Part G), `extra_v29_age.py` (a
  check of T beyond the cap of the tuning rule for `EB_best256` on 2x2).
```
bash build_ref.sh e7569b1 && python3 experiments_v29.py regress 12 before && make && python3 experiments_v29.py regress 12 after
bash chain_v29.sh a          # the gates: a2_bufid a2_fanchor a2_funits a2_traffic a2_reuse a2_fdrain a2_bufdrain a2_formal
bash chain_v29.sh b          # b_sat b_points a2_traffic a2_tdrain t_timing, then b1 b2 c1 d2 e1 (each <part>_eval, _check, _csv)
bash chain_v29c.sh c         # c3 d1 c2, f_rule f1_tune f1_choose f2_tune f2_choose (restore_v29.py after every part)
bash chain_v29c.sh d         # after the two addenda: a2_fdrain tuned, f1, f2, g_find g_eval g_csv
bash chain_v29h.sh all 3     # e3_tb e3_synth e3_csv, e2_build e2_vec e2_smoke e2_lat e2_synth e2_csv, e4_loads e4_power
python3 report_v29.py all && python3 report_v29_hw.py && python3 check_v29_family.py && python3 extra_v29.py b c d e f g && python3 lut_rho_v29.py
```
(The raw outputs stay under `~/lbraw/v29` until the stage that writes the CSV.)

### Gates
* **Regression** (`regression_before.md`, `regression.md`): 84 / 84 byte-identical to the e7569b1 build before the change, and after it with
  the options absent and with every option given at its default.
* **Buffer options** (`buffer_checks.md`, `drain_buffers.csv`): `-buffer_ipos 4` with `-buffer 4` is byte-identical to the option absent
  (12 / 12); every buffer has the depth asked for (24 / 24); drain tests with `-buffer 5`, `-buffer 6`, `-buffer_ipos 7`: 72 / 72.
* **`entry_commit first`** (`anchor_first.md`, `unit_checks_first.md`, `drain_first.csv`, `drain_first_tuned.csv`): with `lut_bias 1e9` every
  packet takes DeFT-P's entry VL (byte-identical to DeFT_P in 21 / 21 runs with `tie_stream 1`); the committed VL is a least-cost candidate
  of the selected output for 12,000 heads per size; no head is bound twice and no hop offers a head more than one output; drain tests 36 / 36
  before the tuning (with `lut_bias` 4 and with the main row's value) and 18 / 18 with the tuned value.
* **Traffic tables** (`traffic_checks.md`, `drain_traffic.csv`): every table of the three new patterns is what its definition says; the rows
  of Part B drain on them at 0.5 and 1.0 x Lsat (114 / 114).
* **The referee's check** (`formal_independent/`): `formal/lb_cdg_check.py`, unedited, with `python3 -I`: no dead end, no path longer than
  d0 and an acyclic channel dependency graph for XY and for the VN-split order on 4, 9 and 16 chiplets; a cycle when R1, R2 or R3 is dropped.
* **Reuse** (`reuse_check.md`): the rows of rounds 25, 26 and 28 are reproduced by this round's build (24 / 24, 24 / 24, 60 / 60 runs).
* **Time rule** (`runtime_estimate.md`, `time_rule.md`): the timing runs estimate Parts B to G at 54.0 h against the limit of 48 h, so Part G
  and Part F2 were dropped in the pre-registered order. On 25 November the user lifted the limit, and both were taken back and run
  (`DECISIONS.md`). The parts that the rule had kept ended 43.96 h after the start of the timing runs (0.98 times their estimate), F2 at
  47.75 h and Part G at 48.3 h; Part G took 31 minutes of its 3 h, which `g_clock_v29.sh` would have enforced.

### Part B: three scenarios that no round had run (`report/summary_B.md`; 5,130 + 540 runs, seeds 181-190)
`tornado`, `neighbour` and `randperm`, fault-free, with their own ladders (`load_points_v29.md`). **Primary family 1 (Holm over 12): 11 of 12
supported, 1 against.**

| the main row over the three scenarios | 2x2 | 3x3 | 4x4 |
|---|---|---|---|
| THR against DeFT_P | +6.6 [+6.2, +7.0] | +11.9 [+11.5, +12.2] | +11.1 [+10.5, +11.7] |
| LAT against DeFT_P | -33.8 [-36.5, -31.1] | -37.6 [-40.1, -35.0] | -31.6 [-34.6, -28.5] |
| THR against the best of the five references | **-1.7 [-2.0, -1.4] (against)** | +6.8 [+6.5, +7.0] | +7.5 [+7.1, +7.9] |
| LAT against the best of the five references | -11.7 [-13.3, -10.1] | -29.9 [-32.5, -27.1] | -20.0 [-22.6, -17.3] |

* The best reference is RC in 15 of the 18 cells and MTR in the other three. The test against comes from `randperm` on 2x2 (THR -10.8 %
  against RC, -4.3 % against DeFT_P): up to 1.2 x Lsat the main row carries the most traffic there with the lowest latency; from 1.4 x Lsat
  on MTR and RC accept more (`report/extra_B.md`).
* **The five scenarios that the tuning never saw** (these three with localized and movinghot of round 25), mean of the five per-scenario
  effects against the best reference: THR -3.3 / +3.8 / +5.6 %, LAT -5.7 / -18.2 / -11.1 % (2x2 / 3x3 / 4x4); against the best of DeFT_P and
  DeFT_B: THR +4.9 / +9.0 / +9.6 %, LAT -29.0 / -33.6 / -26.3 %. Behind the best reference in throughput on 2x2, ahead on 3x3 and 4x4;
  under movinghot the main row stays slower than the best reference on 3x3 and 4x4.
* **`LB_b0`:** `lut_bias 2` buys the main row 1 % of throughput and 4 % of latency on 2x2 (THR -1.0 %, LAT +4.1 % without it on the new
  scenarios; -0.8 % and +4.2 % on the six of round 25). The paper can use one configuration for all sizes at that price.

### Part C: references with the area of the main row (`report/summary_C.md`, `report/extra_C.md`; C1 14,580 runs, seeds 121-130; C2 2,880 runs on four loads; C3 3,072 runs, seeds 151 and 152; no dead-end event)
The four references with 5-flit and 6-flit buffers everywhere (C1) and with 7-flit buffers in the interposer routers only (C2), on the six
fault-free scenarios of round 25 at the loads of DeFT_P's ladder with 4-flit buffers; the main row and the references with 4-flit buffers are
the runs of round 25. **Primary family 2 (Holm over 12: the main row with 4-flit buffers against the best of `DeFT_P_d6` and `DeFT_B_d6` and
against the best of the four references with 6-flit buffers; THR and LAT at 1.0 x Lsat): 9 of 12 supported, 2 against, 1 not significant.**
Computed a second time by `check_v29_family.py`: all 12 tests agree.

| the main row with 4-flit buffers against | system area of the references | THR (2x2 / 3x3 / 4x4) | LAT at 1.0 x Lsat |
|---|---|---|---|
| the best of the four references with 4-flit buffers (round 25) | 1.00 | 0.0 / +6.7 / +6.0 | -11.1 / -9.7 / -13.2 |
| with 5-flit buffers | 1.17 | -1.8 / +4.8 / +4.0 | -5.1 / -4.7 / -7.8 |
| with 6-flit buffers | 1.32 to 1.34 | **-3.4 (against)** / +2.9 / +2.3 | -1.2 (n.s.) / -2.2 / -4.3 |
| with 7-flit buffers in the interposer routers (C2; THR over the four loads of C2 for both rows) | 1.24 to 1.25 | **-3.4** / +3.4 / +1.8 | -0.5 (n.s.) / -1.6 / -2.4 |
| the best of `DeFT_P_d6` and `DeFT_B_d6` | 1.32 to 1.34 | **-0.5 (against)** / +3.9 / +3.8 | -10.1 / -9.9 / -10.1 |

* **What the buffers buy a reference** (against itself with 4-flit buffers): with 6-flit buffers THR +5.1 to +6.4 % for DeFT_P and DeFT_B and
  +3.0 to +4.1 % for MTR and RC, LAT at 1.0 x Lsat -16 to -23 % and -10 to -12 %; with 5-flit buffers a little more than half of that.
* **On 3x3 and 4x4 no reference that was run reaches the main row over the six scenarios**: not with 6-flit buffers in every router
  (8 to 24 % more area than the main row has) and not with 7-flit buffers in the interposer routers.
* **At the area of the main row.** With the hierarchy kept (the main row: 1.22 to 1.25 times DeFT's area) an `X_i7` reference has the
  main row's area within two points, so that comparison is measured: against the best of the four THR -3.4 / +3.4 / +1.8 %, LAT
  -0.5 (n.s.) / -1.6 / -2.4 %, P99 -4.4 (n.s.) / -8.6 / -12.5 %. On 3x3 and 4x4 a half and a quarter of the throughput lead over references
  with 4-flit buffers and a sixth of the latency lead are left; on 2x2 nothing. With the core kept or flattened the main row (1.13 to
  1.16 and 1.08 to 1.10 times DeFT's area) is smaller than every reference with deeper buffers that was run; read between the measured
  rows (`extra_C.md`, X.2 and X.7: linear in the area, on the way to deeper buffers everywhere and on the way to `X_i7`) it keeps THR
  +4.0 to +5.8 % and LAT -5.5 to -10.7 % on 3x3 and 4x4 and is 1.1 to 2.2 % behind in throughput on 2x2 with 4 to 8 % less latency.
* **The interposer is where a reference should spend the area** (`extra_C.md`, X.7, added after the results were seen; THR over the
  same four loads for every row): the best `X_i7` reference is level with the best reference with 6-flit buffers in every router (THR
  0.0 / -0.5 / +0.9 %, LAT -0.7 / -0.6 / -2.0 %), which has 8 to 9 points more area. MTR and RC get from the interposer buffers alone
  what 6-flit buffers everywhere give them; the DeFT variants get less on 2x2 and 3x3.
* **On 2x2 a reference with the main row's area is ahead in throughput** (the main row is 1.1 to 3.4 % behind; level with 4-flit
  buffers on both sides) and reaches the main row's latency with 6-flit buffers or with 7-flit buffers in the interposer routers.
* **By scenario.** The main row keeps its lead over the references with 6-flit buffers under `chipperm` and `chiptrans` on every size and
  under uniform traffic on 3x3 and 4x4; under hotspot traffic it is level in THR with 5 to 8 % less latency; under `localized` and
  `movinghot` it is behind in both metrics on every size (THR -9.9 / -4.5 / -1.6 %, LAT +15.2 / +13.4 / +18.1 % over the two). RC is the
  best reference with 6-flit buffers in 21 of the 36 cells of size, scenario and metric, MTR in 7, DeFT_B in 7, DeFT_P in 1.
  Against the `X_i7` references the split is the same (over `localized` and `movinghot` THR -9.6 / -5.5 / -2.3 %, LAT +14.6 / +13.5 /
  +20.2 %).
* **How much one scenario carries** (`extra_C.md`, X.8, each comparison with one scenario left out; added after the results were
  seen). On 3x3 the throughput lead over references with deeper buffers is the lead under `chipperm`: without that scenario the main
  row has THR -0.9 % against the best `X_i7` and -0.3 % (n.s.) against the best reference with 6-flit buffers. On 4x4 the throughput
  lead holds whichever scenario is left out (+1.1 to +3.3 %), and the latency lead is the lead under `chiptrans`.
* **`LB_d6`** (the main row with 6-flit buffers, nothing retuned): THR +4.2 / +4.6 / +4.3 % and LAT -6.6 / -4.9 / -6.2 % against the main
  row; against the best of the four references with 6-flit buffers THR +0.6 / +7.6 / +6.7 % and LAT -7.7 / -7.0 / -10.3 %. The throughput
  gain of late binding is the same with 6-flit buffers on both sides as with 4-flit buffers on both sides (0.0 / +6.7 / +6.0 %); the
  latency gain at DeFT's saturation load is about three quarters of it.
* **C3, under random VL faults** (`DeFT_P_d6` and `DeFT_B_d6` on the 96 masks of the rates 1/16 and 4/16 of round 26, uniform and hotspot
  traffic, four loads; unit = mask, no test). Against the better of the two the main row with 4-flit buffers has THR -2.0 / +0.7 / +5.3 %
  and LAT -7.9 / -8.7 / -9.0 % with 1/16 of the VLs faulty, and THR -2.3 / -0.3 (n.s.) / +1.6 % and LAT -4.6 / -0.4 (n.s.) / -2.8 (n.s.) %
  with 4/16. With 4-flit buffers on both sides (round 26) it was ahead on every size: THR +3.3 / +5.5 / +8.9 % and +2.6 / +3.3 / +5.2 %,
  LAT -16 to -20 %. The variant to beat is `DeFT_B_d6`. Counted over the 64 cells of mask and traffic pattern per size, the main row has
  the higher throughput in 14 / 40 / 51 and the lower latency in 61 / 55 / 56 (`extra_C.md`, X.5, added after the results were seen).

### Part D: the references against the DeFT paper (`report/summary_D.md`, `report/extra_D.md`, figures `report/deft_setup_*.png`; descriptive, no test; no dead-end event)
* **D1, one VC per packet for MTR and RC** (`MTR_static`, `RC_static`: the rows of round 23 at pipe_all 2; 3,240 runs, seeds 121-130,
  paired with the rows of round 25). The per-hop VC choice gives MTR THR +4.1 / +3.0 / +2.4 % and RC +3.6 / +3.1 / +2.6 % (2x2 / 3x3 /
  4x4) and both 18 to 21 % less latency at 1.0 x Lsat (2 to 3 % at 0.5 x Lsat); most under uniform and localized traffic (THR +4.8 to
  +6.5 %), least under hotspot traffic and `chiptrans` (under 2 %). With one VC per packet DeFT_P is the fastest of the three at 0.2 and
  0.5 x Lsat in all 18 cells of size and scenario (with the per-hop rows only at 0.2 x Lsat), level with the better static row at
  0.8 x Lsat, 6 % slower at 1.0 x Lsat on 2x2 and 3x3 and level on 4x4, and accepts 0.6 to 1.6 % less (against the per-hop rows it is
  21 to 32 % slower at 1.0 x Lsat and accepts 2.9 to 5.4 % less). **The main comparison with that policy:** against the best of DeFT_P,
  DeFT_B, `MTR_static`, `RC_static` and XY_SP the main row has THR +3.6 / +8.8 / +8.3 % and LAT -22.3 / -22.4 / -25.3 % (with the
  per-hop rows 0.0 / +6.7 / +6.0 % and -11.1 / -9.7 / -13.2 %), and on localized and movinghot THR +0.6 / +3.9 / +6.8 % and LAT -16.3 /
  -18.9 / -16.2 % (with the per-hop rows -5.6 / -0.5 / +2.9 % and +4.2 / +3.1 / +4.2 %). The best of the five is then a DeFT variant in
  25 of the 36 cells of size, scenario and metric (`report/extra_D.md`, added after the results were seen); with the per-hop rows it
  is MTR or RC in 28.
* **D2, the set-up of the DeFT paper** (1,800 runs, seeds 191-195): 2x2, 8-flit packets, 4-flit buffers, two VCs, rho = 0.01; uniform,
  localized (40 % in the chiplet) and hotspot traffic; DeFT_P, MTR, RC, `MTR_static`, `RC_static` at twelve loads from 0.1 to 1.2 x Lsat of
  DeFT_P, at pipe_all 2 and at pipe_all 0. Loads (x Lsat) at which DeFT_P has the lowest mean latency of the three (the interval of its
  effect against the better of the two others is below 0):

  | traffic | pipe_all | against `MTR` and `RC` (a VC per hop) | against `MTR_static` and `RC_static` (a VC per packet) |
  |---|---|---|---|
  | uniform | 2 | 0.1, 0.2 (slower from 0.4) | 0.1 to 0.7 (level from 0.8 to 1.2, nowhere slower) |
  | localized | 2 | 0.1, 0.2 (slower from 0.3) | 0.1 to 0.6 (slower at 0.8 to 1.0) |
  | hotspot | 2 | 0.1 to 0.3 (slower from 0.4) | 0.1 to 0.5 (slower at 0.8 and from 1.0) |
  | uniform | 0 | 0.1, 0.2 (slower from 0.4) | 0.1 to 0.5 (slower from 0.7 to 1.1) |
  | localized | 0 | 0.1, 0.2 (slower from 0.3) | 0.1 to 0.4 (slower from 0.7) |
  | hotspot | 0 | 0.1 (slower from 0.5) | 0.1 to 0.3 (slower from 0.6) |

  Where DeFT_P is the fastest it is by 0.4 to 2.1 % at pipe_all 2 (under a cycle) and by up to 3.5 % at pipe_all 0. Against the per-hop
  rows it is 22 % (uniform), 29 % (localized) and 136 % (hotspot) slower than RC at 1.0 x Lsat (pipe_all 2); against the static rows
  -0.5 [-13.1, +14.0] %, +7.1 [+1.2, +13.3] % and +87 [+30, +170] %. At 1.2 x Lsat `MTR` and `RC` accept 3.0 to 3.8 % more than DeFT_P under
  uniform and localized traffic and the static rows what DeFT_P accepts (-0.7 to +0.8 %). So the order of the DeFT paper (DeFT the
  fastest of the three) is this simulator's order with one VC per packet for MTR and RC under uniform traffic, and with either policy
  at 0.1 to 0.2 x Lsat; it is not its order with the per-hop VC choice above 0.3 x Lsat, nor under localized and hotspot traffic near
  saturation with either policy. Not explained: the size of DeFT's lead in the DeFT paper (here never more than 2.1 % at pipe_all 2
  and 3.5 % at pipe_all 0), and what
  `review_v22/REVIEW.md`, section 6, lists as not testable here (the DeFT paper's interposer size, its round-robin on a busy VC, its entry
  selection, its VC allocation for MTR and RC, its link timing).

### Part E1: the main row without the lookahead term (`report/summary_E.md`, `report/extra_E.md`; 1,620 runs, seeds 121-130, no dead-end event)
`LB_noLA` on the six fault-free scenarios of round 25, paired with the main row's runs of round 25. Descriptive, no test.
* **Against the main row** (2x2 / 3x3 / 4x4): THR -0.3 / -0.6 / -0.6 %, LAT at 1.0 x Lsat +0.4 / +3.9 / +3.0 %, P99 +0.8 / +6.6 / +6.4 %; within
  0.5 % at 0.2 and 0.5 x Lsat. The row keeps 94 to 99 % of the main row's gain over DeFT_P (THR 95 / 96 / 94 %, LAT 99 / 91 / 93 %).
* **Against the best of the five references:** THR -0.3 / +6.1 / +5.3 % and LAT -10.7 / -6.2 / -10.5 % (the main row: 0.0 / +6.7 / +6.0 % and
  -11.1 / -9.7 / -13.2 %). The term counts under `movinghot` on 3x3 (LAT +13.1 % without it), under `chipperm` on 4x4 (+7.3 %) and under
  uniform and localized traffic on 3x3 and 4x4 (+3 to +4 %); under hotspot traffic and `chiptrans` it buys nothing.
* **At equal area, measured** (`extra_E.md`, added after the results were seen): with the hierarchy kept `LB_noLA` has the area of a
  reference with 5-flit buffers on 3x3 and 4x4 (1.170 and 1.172 against 1.167 and 1.166 times DeFT's). Against the best of the four
  references with 5-flit buffers it has THR +4.2 and +3.3 %, LAT -1.1 [-2.2, +0.1] and -4.9 %, P99 -11.4 and -16.6 %; on 2x2 (1.203 against
  1.168) THR -2.1 % and LAT -4.7 %.
* With E2 below: the lookahead term costs a fifth of the main row's area above DeFT, all report wires and three of the six to eight
  points of its extra power, and buys half a per cent of throughput and, on 3x3 and 4x4, 3 to 4 % of latency at the saturation load.

### Part E, hardware (`report/summary_hw_E3.md`, `summary_hw_E2.md`, `summary_hw_E4.md`; the flow of round 25: NanGate45 typical, Yosys + ABC at 1 GHz, OpenSTA on the flattened netlists, before layout)
* **E3: what deeper buffers cost a reference.** DeFT's four routers with 5-flit and 6-flit buffers, and with 7-flit buffers in the interposer
  routers only (`hw/rtl/router_core29.v`, the reference core of round 18 with the depths as macros; functional check of the depths with two
  controls in `hw/buffer_core_check.txt`), synthesised in one run with DeFT at depth 4 and with the main row. The buffers are 59 to 64 % of
  DeFT's router.

  | system area relative to DeFT at depth 4 (hierarchy kept / core kept / flattened) | 2x2 | 3x3 | 4x4 |
  |---|---|---|---|
  | `X_d5` | 1.168 / 1.175 / 1.175 | 1.167 / 1.172 / 1.170 | 1.166 / 1.171 / 1.168 |
  | `X_d6` | 1.321 / 1.341 / 1.340 | 1.319 / 1.336 / 1.333 | 1.317 / 1.335 / 1.332 |
  | `X_i7` | 1.239 / 1.249 / 1.254 | 1.237 / 1.246 / 1.247 | 1.236 / 1.246 / 1.246 |
  | the main row (identical to round 25) | 1.251 / 1.161 / 1.103 | 1.217 / 1.130 / 1.077 | 1.218 / 1.133 / 1.079 |

  The main row has the area of a reference with 5.3 to 5.5-flit buffers when the hierarchy is kept, with 4.8 to 4.9 when the core is kept
  and with 4.5 to 4.6 flattened. `X_d5` therefore has less area than the main row in the first form and more in the other two, `X_d6` has
  more in every form, and `X_i7` has the paper's figure within two points.
* **E2: two RTL variants of the interposer router** (`hw/rtl/lb29_units.v`, the units of round 25 with two macros): `LB_noVLrep` (no reports
  across the VLs) and `LB_noLA` (no report wires or registers at all). Each is checked against 1.85 million recorded selections of its own
  simulator row in all eight cut configurations (0 mismatches; the same vectors through the main row's units: 9,181 and 309,078), under
  random packets (96 / 96) and for the cycles of a head through an idle router (96 / 96), and synthesised next to the main row.

  | | main row | `LB_noVLrep` | `LB_noLA` |
  |---|---|---|---|
  | report inputs an interposer router reads (without / with a VL) | 72 / 84 | 72 / 72 | 0 / 0 |
  | system area relative to DeFT, hierarchy kept (2x2 / 3x3 / 4x4) | 1.251 / 1.216 / 1.218 | 1.248 / 1.214 / 1.215 | 1.203 / 1.170 / 1.172 |
  | core kept | 1.161 / 1.129 / 1.132 | 1.159 / 1.128 / 1.131 | 1.133 / 1.104 / 1.107 |
  | flattened | 1.101 / 1.077 / 1.078 | 1.101 / 1.075 / 1.076 | 1.075 / 1.051 / 1.052 |
  | registers in the decision unit at T_ref | 1 (after M) | 1 (after M) | 1 (after B, or after M) |
  | left for an interposer link in the link cycle (DeFT 0.82 to 0.90 ns) | 0.25 to 0.41 ns | 0.19 to 0.44 ns | 0.35 to 0.53 ns (cut M) |

  The lookahead term is about a fifth of the main row's area above DeFT (all 150 report wires into an interposer router and the 72 or 84
  bits it registers); the reports across the VLs are about 1 % of it. No variant gets back to a one-cycle decision at DeFT's clock period,
  and the link budget gains about 0.1 ns without the lookahead term, which is the spread of this flow on unchanged logic (0.13 ns).
* **E4: power** (OpenSTA `report_power`, 4x4 routers, 1 ns clock). The recorded vectors are evaluations of the decision unit and cannot
  drive a router, so the load is replayed: an instrumented copy of the simulator counts the flits per input port of every router (4x4,
  uniform, 0.5 and 1.0 x Lsat; `hw/port_loads.csv`), the benches `hw/tb/tb_act18.v` and `tb_act25.v` drive each synthesised netlist with
  random 8-flit packets at those rates, and OpenSTA reads the VCD (every pin annotated; the netlist prints the RTL's result line in 24 / 24
  cases). Average router of a system, the main row relative to DeFT: **1.063** (0.5 x Lsat) and **1.077** (1.0 x Lsat); `LB_noVLrep` 1.061
  and 1.075; `LB_noLA` 1.034 and 1.045; with the tool's default activity 1.123. Per router: interposer 1.14, interposer with a VL 1.17 to
  1.18, chiplet and boundary 0.98 to 1.01. With the simulated activity 88 to 98 % of the power is in the flip-flops (no clock gating, no
  clock tree, no wires, zero-delay simulation), so the ratio is close to the ratio of the flip-flop counts; the direction and the size
  class can be quoted, the second digit cannot.

### Part F: two more early binders, one bound at its first choice and one with aged knowledge (`report/summary_F.md`, `report/extra_F.md`; 4,860 runs; descriptive, no test; seeds 171-180, paired with the rows of round 28)
* **Tuning** (`tuning_v29.md`: the rule of round 24, written out before the tuning runs; 2x2 and 4x4, 3x3 takes the 4x4 choice; five
  scenarios, four loads, seeds 101 and 102; 560 + 1,120 runs). `EB_first`: `lut_bias` 4 on every size (score +0.33 on 2x2 and +0.34 on
  4x4; the main row +0.53 and +0.65). `EB_best16`: T 16 / 8 / 8 (+0.49, +0.46). `EB_best256`: T 128 / 64 / 64 (+0.10, +0.15); on 2x2 that is
  the largest T the rule allows, and a check beyond it (`extra_v29_age.py`, `tuning_v29_extra.md`, 80 runs) found no better T (T = 256:
  +0.01). No score is below 0. The values went into `PREREGISTRATION.md` (Addenda F1 and F2) before any evaluation run of the rows; the
  drain tests of `EB_first` were run again with its value.
* **F1, `EB_first`** (1,620 runs; none missing, no dead-end event, no head bound twice): the main row with the entry VL bound at the first
  interposer router that offers the head more than one output. Share of the main row's gain over DeFT_P: THR 80 / 81 / 71 %, LAT at
  1.0 x Lsat 66 / 80 / 56 % (2x2 / 3x3 / 4x4); for comparison `EB_down_t`, the same decision made at the Down move, 74 / 46 / 46 % and
  56 / 58 / 43 %, and `EB_best` 113 / 66 / 75 % and 109 / 93 / 82 %. Against the main row THR -1.4 / -2.4 / -3.3 % and LAT +16.1 / +9.2 /
  +21.8 %; against `EB_down_t` THR +0.4 / +4.6 / +2.9 % and LAT -4.5 / -9.5 / -5.5 %. It is behind the main row under `chipperm` and
  `chiptrans` (THR -2.9 to -8.6 %) and from saturation on (LAT +49 to +51 % at 1.2 x Lsat), and has the main row's throughput under
  `localized` and `movinghot`. Only 21 to 23 / 22 / 13 to 14 % of its heads are bound at the router below the exit VL. A head of the main
  row has a choice at about two interposer routers (1.7 to 2.2; `extra_F.md`, added after the results were seen); at 1.0 x Lsat
  `EB_first` leaves DeFT-P's entry VL for 14.1 / 12.8 / 13.6 % of its heads, the main row for 36.5 / 56.5 / 57.5 %. So most of the gain of
  late binding is the gain of one decision made late; deciding again adds a fifth to three tenths of the throughput gain.
* **F2, `EB_best16` and `EB_best256`** (3,240 runs; none missing, no dead-end event): `EB_best` of round 28 with the occupancies and the
  counts of the bound packets read from a snapshot that is taken every 16 or 256 cycles. Share of the main row's gain over DeFT_P against
  the age of the source's knowledge (2x2 / 3x3 / 4x4):

  | the source's knowledge | all six scenarios: THR | LAT at 1.0 x Lsat | hotspot alone: THR | LAT | the other five: THR | LAT |
  |---|---|---|---|---|---|---|
  | read at injection (`EB_best`, round 28) | 113 / 66 / 75 % | 109 / 93 / 82 % | 96 / 93 / 95 % | 102 / 98 / 97 % | 129 / 58 / 66 % | 114 / 90 / 74 % |
  | every 16 cycles (`EB_best16`) | 110 / 62 / 73 % | 100 / 87 / 76 % | 95 / 96 / 95 % | 100 / 98 / 97 % | 122 / 52 / 63 % | 100 / 81 / 66 % |
  | every 64 cycles (`EB_best64`, round 28) | 82 / 46 / 58 % | 72 / 48 / 51 % | 97 / 93 / 95 % | 94 / 95 / 95 % | 70 / 31 / 40 % | 56 / 21 / 29 % |
  | every 256 cycles (`EB_best256`) | 39 / -4 / 20 % | 18 / 15 / 22 % | 84 / 96 / 92 % | 39 / 78 / 80 % | 0 / -35 / -15 % | 3 / -21 / -7 % |

  Against `EB_best`: `EB_best16` THR -0.3 / -0.5 / -0.2 (n.s.) % and LAT +3.8 / +2.6 / +2.4 %; `EB_best256` THR -5.0 / -8.7 / -6.1 % and LAT
  +48.8 / +41.5 / +30.6 %. Up to 16 cycles the age costs little; at 64 cycles a quarter to a half of the gain is gone; at 256 cycles what
  is left is the hotspot scenario. Outside it the 256-cycle row is DeFT_P on 2x2 (it leaves DeFT-P's entry VL for at most 0.4 % of its
  heads at 1.0 x Lsat) and behind DeFT_P on 3x3 in four of the five scenarios (THR -4.6 to -5.9 %; 3x3 takes the T of 4x4), and under
  `movinghot` it has 39.3 / 20.1 % more latency than DeFT_P on 3x3 and 4x4 (`extra_F.md`, X.10, added after the results were seen). The
  tuned T grows with the age (8; 2 at injection, then 16; 8, 32; 16 and 128; 64, on 2x2; on 4x4 and 3x3): the older the knowledge, the
  less the tuning lets the row act on it. For scale, a packet of DeFT_P is 39 / 51 / 63 cycles under way at 0.2 x Lsat. One late
  decision from local occupancies (`EB_first`) is worth about what a source reaches with the state of the whole network 16 to 64
  cycles old, and on 3x3 more in throughput than a source reaches at any age.

### Part G: application traces compressed in time (`trace_compress.md`, `report/summary_G.md`, `report/extra_G.md`; 65 runs, seeds 41-43, no dead-end event; optional, descriptive)
The trace runs of round 25 (2x2, the first 700,000 cycles of region 2 of the nine PARSEC traces, dependency mode) with `-netrace_compress S`.
Per trace the smallest S in {2, 4, 8, 16, 32} at which DeFT_P's mean latency is at least 1.5 times its latency at S = 1; at that S DeFT_P,
MTR, RC and the main row on three seeds. The nine runs at S = 1 equal the rows of round 25.
* **One trace of nine reaches the factor: x264 at S = 16** (88 cycles against 46 at S = 1; factor 1.92). For the other eight the largest
  factor is 1.30 (ferret at S = 32); canneal and vips get faster under a mild compression (0.89 and 0.91 at S = 4).
* **On x264 at S = 16**, relative to DeFT_P: mean latency 0.921 (MTR), 0.908 (RC) and 0.918 (the main row); P99 0.858, 0.820 and 0.841. The
  main row against DeFT_P -8.2 [-9.3, -7.0] %, against MTR -0.3 [-1.5, +1.0] % and against RC +1.2 [-0.4, +2.7] % (interval over the three
  seeds); it delivers the window 1.5 % earlier than DeFT_P. Without compression (round 25) the same trace gave 1.012, 1.013 and 0.980.
* **Why the others are not loaded** (`extra_G.md`, X.11, added after the results were seen): a packet waits for its time stamp and for the
  packets it depends on, and the compression moves only the time stamps. At S = 32 80 to 99 % of the packets wait for a dependency, the
  windows stop getting shorter (blackscholes: 774,000 cycles at S = 1, 767,000 at S = 32), and the offered load is 2.4 to 7.2 % of the load
  at which DeFT_P saturates under uniform traffic. x264 offers 4 % of it at S = 16: it is loaded by the criterion, a ratio of latencies,
  and not by its mean load. So the comparisons under load rest on synthetic traffic.

### Limits (`FINDINGS.md`, "Limits")
* Only the two primary families are tested; everything else is descriptive. The tables of `extra_v29.py` (X.1 and X.3 to X.11) were added
  after results were seen and are marked as such where they are quoted (`DECISIONS.md`).
* The new scenarios are three synthetic patterns; `randperm` is one permutation per size, and the one test against the main row in family 1
  comes from it at loads far beyond saturation.
* "Equal area" is router area before layout from one synthesis flow in three forms, and the references spend it on buffers of flip-flops
  only. With the hierarchy kept the comparison at the main row's area is measured (`X_i7`); in the other two forms it is read between
  measured rows.
* Against references with deeper buffers single scenarios carry the means over the six: the throughput lead on 3x3 is the lead under
  `chipperm`, the latency lead on 4x4 the lead under `chiptrans`, and under `localized` and `movinghot` the main row is behind on every size.
* Nothing was retuned (`LB_d6`, `LB_noLA`, `LB_b0`). Under faults: two traffic patterns, two seeds, four loads, no DeFT variant with 5-flit
  buffers.
* D2 is the set-up of the DeFT paper as far as the paper gives it; the size of DeFT's lead there stays unexplained.
* Hardware: before layout, one corner, no clock gating, no wires; the power ratio is close to a ratio of flip-flop counts.
* Part F: the knowledge of the `EB_best` rows is the simulator's, and carrying it to the sources is not priced; 3x3 takes the tuned values of
  4x4. Part G: one trace of nine.
* Answer 15 of `FINDINGS.md` (which sentences of the abstract no longer hold) is written without the paper draft, against the claims that
  the prompt attributes to it.
* By the count of the time rule the runs took 48.3 h from the start of the timing runs, above its 48 h, which the user had lifted.

Start with `results_v29_review/FINDINGS.md` (the answer in short, the fifteen answers with what was stated in advance, Part G, the limits).
Every table of the report is in `results_v29_review/report/summary.md`; the tables for the paper are in `results_v29_review/paper_data/`
(`paper_data/README.md` lists them).

## Round 30 (results_v30_grid/): one load grid. The fault runs and the references with 7-flit interposer buffers on the nine loads, DeFT with the main row's area under faults, and two loads beyond the ladder
The paper defines throughput (THR) as the largest accepted throughput over the nine loads of the ladder, 0.2 to 2.4 x Lsat of DeFT_P. The
runs under random VL faults (rounds 26 to 28) and the references with 7-flit interposer buffers (`X_i7`, round 29) had four of the nine
loads. This round runs the five missing loads for the fault runs of round 26 (Part B) and for `X_i7` without faults (Part C); adds two
loads beyond the ladder, 3.0 and 4.0 x Lsat, on the eleven scenarios of rounds 25 and 29 (Part D); runs the DeFT variants with 7-flit
interposer buffers under random faults on all nine loads, which is the comparison at equal area under faults that no round had (Part E);
and puts three rows that the paper cites under faults on the nine loads (Part F: `CI_heurLA_O_LF`, `EB_best`, `LB_noVLrep`). The round
takes no side: the nine-load values replace the four-load values whichever way they move. Nothing is retuned, no row is changed, no
simulator option is added and no source file of the simulator is touched (`results_v30_grid/regression.md`: `bin/noxim` is the binary
that ran round 29). No file of an earlier round is modified: the new runs are in new per-run files with the columns of the files they
extend, and the report reads the old and the new file together. Rows, the two tested families and what was expected are fixed in
`results_v30_grid/PREREGISTRATION.md`, committed before any run of Parts B to F.

**The answer.** The nine loads change no verdict and almost no number. Under random VL faults the main row keeps its lead over the best
of the four DeFT variants: THR +3.0 / +5.6 / +8.7 % with 1/16 of the VLs faulty and +0.5 (n.s.) / +1.4 / +2.2 % with 8/16 (2x2 / 3x3 / 4x4;
with four loads +3.3 / +5.5 / +8.9 and +0.6 (n.s.) / +1.4 / +2.0). Family 26': 22 of 24 supported, none against, and the two tests that
are not significant are those of round 26. No effect moves by more than 0.3 points, and the gains under hotspot traffic, which the
prompt of this round suspected of being about a point too high, move by -0.85 to +0.52 points (mean +0.03). Without faults, against references with the main row's
area, THR becomes -3.5 / +3.2 / +1.3 % against the best of the four `X_i7` (four loads: -3.4 / +3.4 / +1.8) and +0.3 (n.s.) / +5.6 / +3.2 %
against the better DeFT variant (+0.1 / +5.5 / +3.6). New in this round: under faults a DeFT variant with the main row's area is behind
the main row up to a quarter of the VLs faulty (THR +1.3 / +2.9 / +5.2 % at 1/16 and +1.0 (n.s.) / +1.7 / +3.1 % at 4/16, 7 to 12 % less
latency on every size) and level with it at half (THR -0.6 / -0.1 / +0.3 %, LAT +3.2 / +5.7 / +3.6 %, none significant); family 30: 16 of
24 supported, none against, 8 not significant. Beyond the ladder the effects over the six scenarios of round 25 hold within 0.9 points
(against DeFT_P +7.1 / +13.6 / +11.3 % with the highest load at 4.0 x Lsat, +7.3 / +14.1 / +12.0 % with nine loads), but single scenarios
do not: where the accepted throughput of every row still rises beyond 2.4 x Lsat the main row rises least, the effect against the best
reference over `tornado`, `neighbour` and `randperm` goes from -1.7 / +6.8 / +7.5 % to -7.5 / +4.5 / +4.9 %, and the hotspot gain against
DeFT_P on 4x4 keeps falling (+24.4, +20.9, +18.5 %). The three clauses of the paper on `CI_heurLA_O_LF`, `EB_best` and `LB_noVLrep` hold
with nine loads. **E3 was not run** (`DeFT_Dis_i7` and `DeFT_Ran_i7` at the rates 1/16 and 2/16, 6,912 runs): the time rule dropped it.

* **Rows.** No row is changed. Two rows are new, built as round 29 builds `DeFT_P_i7`: `DeFT_Dis_i7` and `DeFT_Ran_i7` (`DeFT_Dis` and
  `DeFT_Ran` of round 26 with `-buffer_ipos 7`). Every run: `-pipe_all 2`, `-traffic_rng 1`, the LUTs of `luts/v23`, 10,000 cycles with
  2,000 of warm-up. No new seed: 151 and 152 on the fault masks of round 26, 121 to 130 on the scenarios of round 25, 181 to 190 on
  `tornado`, `neighbour` and `randperm`; every new run is paired with existing runs of the same seed.
* **Per-run files** (56,976 runs, none missing, no dead-end event):

  | file | runs | extends |
  |---|---|---|
  | `fault_grid_runs.csv` | 23,040 (Part B 19,200; F1 3,840) | `results_v26_faults/fault_rate_runs.csv`: the five new loads of the 384 cells |
  | `ipos7_grid_runs.csv` | 3,600 | `results_v29_review/ipos7_runs.csv`: the loads 1, 3, 5, 7 and 9 of the ladders of round 25 |
  | `beyond_runs.csv` | 3,840 | `results_v25_confirm/eval_runs.csv` and `results_v29_review/heldout_runs.csv`: 3.0 and 4.0 x Lsat |
  | `ipos7_fault_runs.csv` | 20,736 (E1 13,824; E2 6,912) | new rows on the masks of round 26, all nine loads |
  | `early_fault_grid_runs.csv` | 1,920 | `results_v28_anchor/fault_runs.csv` (`EB_best`, the rates 1/16 and 4/16) |
  | `novlrep_grid_runs.csv` | 3,840 | `results_v28_anchor/novlrep_runs.csv` (`LB_noVLrep`) |

* **Drivers.** `experiments_v30.py` (every stage; rows are built by the code of the round that defined them), `chain_v30.sh timing|run`
  (the round unattended; stops at the first failed check, applies the time rule at the end of every part), `after_t_v30.sh` (starts the
  chain of the parts when the timing runs have ended), `report_v30.py` (`report/` and `paper_data/`), `check_v30_family.py` (both families
  a second time without the report's code, `report/families_check.md`).
```
bash build_ref.sh 1bc919f && python3 experiments_v30.py regress 12          # A0; nothing is built in bin/
python3 experiments_v30.py a1_reuse 12 && python3 experiments_v30.py a2_loads && python3 experiments_v30.py a3_drain 12
bash detach.sh v30t bash chain_v30.sh timing    # the timing runs and the 80 h rule -> runtime_estimate.md, drops.json
bash detach.sh v30 bash chain_v30.sh run        # b c d e1a e1b e2 f1 f2 f3 e3 (each <part>_eval, _check, _csv, then the time rule)
python3 report_v30.py all && python3 check_v30_family.py
```
(The raw outputs stay under `~/lbraw/v30` until the stage that writes the CSV.)

### Gates
* **Regression** (`regression.md`): 84 / 84 byte-identical to the build of the last commit of round 29 (1bc919f), with the options absent
  and with every option given at its default, and to the e7569b1 build.
* **Reuse check** (`reuse_check.md`): 372 runs of rounds 25, 26, 28 and 29 made again (288 of `fault_rate_runs.csv`, 36 of `eval_runs.csv`,
  24 of `ipos7_runs.csv`, 6 of `heldout_runs.csv`, 6 of `fault_runs.csv`, 12 of `novlrep_runs.csv`): 372 / 372 identical in every column
  of their per-run file.
* **Loads** (`load_points_v30.json`, `load_points_v30.md`): no ladder is measured again. In all 384 fault cells the loads 2, 4, 6 and 8 of
  the nine-load ladder computed from the stored Lsat are the four loads that round 26 ran; every cell gets five new loads (1,920 pairs of
  cell and load). The 33 ladders of rounds 25 and 29 get the loads 3.0 and 4.0 x Lsat.
* **Drain tests** (`drain_v30.csv`): the four DeFT variants with 7-flit interposer buffers on mask 1 of every (size, rate), all pairs:
  48 / 48, no dead-end event.
* **Time rule** (`runtime_estimate.md`, `time_rule.md`, `drops.json`): the timing runs estimated the ten parts at 81.8 h against the budget
  of 80 h, so E3, the last part of the order of work, was dropped. The rule was applied again at the end of every part and never took
  E3 back: the chain ended 72.69 h after the start of the timing runs (1.012 times the estimate), and E3 would have taken about 10 h more.

### Part B: the fault runs of round 26 on the nine loads (`report/summary_B.md`; 19,200 new runs, seeds 151, 152)
The five rows of round 26 (`DeFT_P`, `DeFT_B`, `DeFT_Dis`, `DeFT_Ran`, the main row) now have 34,560 runs on nine loads; all 384 cells
have nine distinct loads and no (row, cell, seed) has a load missing or twice. The four-load values are computed here from the file of
round 26 and equal its `primary.csv` in 24 of 24 tests. **Family 26' (Holm over 24): 22 supported, none against, 2 not significant; no
test changed its verdict against round 26.**

| rate of faulty VLs | THR against the best DeFT variant, nine loads | four loads (round 26) | LAT at 1.0 x Lsat (the runs of round 26) |
|---|---|---|---|
| 1/16 | +3.0 / +5.6 / +8.7 | +3.3 / +5.5 / +8.9 | -18.9 / -18.4 / -19.6 |
| 2/16 | +3.0 / +4.7 / +6.7 | +3.0 / +4.6 / +6.8 | -17.3 / -16.6 / -19.6 |
| 4/16 | +2.5 / +3.3 / +5.2 | +2.6 / +3.2 / +4.9 | -16.9 / -16.0 / -18.0 |
| 8/16 | +0.5 (n.s.) / +1.4 / +2.2 | +0.6 (n.s.) / +1.4 / +2.0 | -6.0 (n.s.) / -7.1 / -13.2 |

* **Per traffic pattern** (B.2): against the best variant the change is between -0.82 and +0.38 points under uniform traffic (largest on
  4x4 at 2/16, +10.9 against +11.8 %) and between -0.85 and +0.52 points under hotspot traffic (largest on 2x2 at 1/16, +2.2 against
  +3.0 %). The hotspot gain is lower with nine loads in 5 of the 12 (size, rate) and higher in 7.
* **Against DeFT_P alone** the nine loads lower the gain where DeFT_P's accepted throughput still rises at the top of the ladder: by 1.6
  points on 4x4 at 1/16 over both patterns and by 3.0 points there under hotspot traffic (+23.2 against +26.2 %).
* **Masks and cells** (B.5): the main row is behind the best variant in THR in 10 of the 192 masks and 34 of the 384 cells (four loads:
  15 and 41); 7 of the 10 masks are on 2x2 at 8/16. In LAT in 6 masks and 16 cells, as in round 26.
* **Why so little moves** (B.7 to B.9): the THR of a row over nine loads is 0.2 to 6.1 % above its THR over four, and the main row and
  DeFT_B, which is the best variant in 74 % of the cells, rise by about the same amount. The largest accepted throughput is still at
  the ninth load in 324 of the 1,920 (row, cell) pairs, so THR stays a lower bound there.

### Part C: `X_i7` without faults on the nine loads (`report/summary_C.md`; 3,600 new runs, seeds 121-130)
C2 of round 29 with THR over the nine loads on both sides. LAT and P99 are the runs of round 29.

| the main row over the six scenarios, THR | nine loads | four loads (round 29) |
|---|---|---|
| against the best of the four `X_i7` | -3.5 [-3.7, -3.2] / +3.2 [+2.7, +3.8] / +1.3 [+0.9, +1.6] | -3.4 [-3.7, -3.1] / +3.4 [+3.0, +3.9] / +1.8 [+1.4, +2.1] |
| against the better of `DeFT_P_i7` and `DeFT_B_i7` | +0.3 [-0.1, +0.6] / +5.6 [+5.2, +6.1] / +3.2 [+3.0, +3.5] | +0.1 [-0.1, +0.4] / +5.5 [+5.0, +5.9] / +3.6 [+3.3, +4.0] |

* What round 29 found holds: at the main row's area the best reference is ahead in throughput on 2x2, the main row on 3x3 and 4x4, and
  under `localized` and `movinghot` traffic the main row is behind the best of the four on every size (-9.5 / -5.3 / -2.8 %).
* The largest change of a single scenario is -1.8 points (`chipperm` on 3x3, +25.9 against +27.7 %). Against `MTR_i7` and `RC_i7` alone
  the effect on 4x4 falls by 1.6 points (+3.6 against +5.2 % over the six scenarios; C.3).
* The THR of each of the five rows is 3.3 to 4.1 % higher over nine loads than over four (C.5).

### Part D: two loads beyond the ladder (`report/summary_D.md`; 3,840 runs; descriptive, no test)
3.0 and 4.0 x Lsat on the six scenarios of round 25, on its two scenarios with the north VL of every chiplet faulty, and on `tornado`,
`neighbour` and `randperm`. A row delivers 22 to 80 % of the offered load at 2.4 x Lsat and 13 to 62 % at 4.0 x Lsat.

| THR of the main row, with the highest load at | 2.4 x Lsat (the paper) | 3.0 x Lsat | 4.0 x Lsat |
|---|---|---|---|
| the six scenarios, against DeFT_P | +7.3 / +14.1 / +12.0 | +7.1 / +14.1 / +11.7 | +7.1 / +13.6 / +11.3 |
| the six scenarios, against the best of the five references | +0.0 / +6.7 / +6.0 | -0.6 / +6.4 / +6.0 | -0.9 / +6.0 / +6.0 |
| `tornado`, `neighbour`, `randperm`, against DeFT_P | +6.6 / +11.9 / +11.1 | +5.3 / +11.6 / +10.7 | +5.3 / +11.2 / +10.2 |
| `tornado`, `neighbour`, `randperm`, against the best of the five references | -1.7 / +6.8 / +7.5 | -5.0 / +5.7 / +7.0 | -7.5 / +4.5 / +4.9 |
| the north VL faulty (two scenarios), against DeFT_P | +21.1 / +24.2 / +23.6 | +21.3 / +23.2 / +22.3 | +21.0 / +23.3 / +22.2 |
| the north VL faulty, against the best of the four DeFT variants | +6.1 / +6.8 / +8.5 | +6.2 / +6.5 / +8.5 | +6.2 / +6.5 / +8.9 |

* **Where the accepted throughput still rises** (D.2, D.3): for every row under `chiptrans` on every size (by 13.0 to 40.2 % from 2.4 to
  4.0 x Lsat), under `randperm` on every size (3.2 to 18.5 %), under `chipperm` on 3x3 (11.1 to 20.3 %) and under `tornado` on 2x2 (3.9 to
  19.6 %). In seven of these eight cases the main row rises least of the six rows. Under uniform, `localized` and `neighbour` traffic no
  row changes by more than 2.4 %.
* **Single scenarios:** 17 of the 66 cells (scenario, size, reference) change by more than 1 point, 15 of them against the main row:
  `randperm` on every size (against the best reference -10.8 / +11.4 / +12.2 % becomes -14.5 / +4.4 / +7.5 %), `tornado` on 2x2 (+1.3 to
  -12.0 %) and on 4x4 (+1.9 to -1.3 %), `chipperm` on 3x3, `chiptrans` on 2x2 (+2.7 to -1.6 %).
* **Hotspot traffic on 4x4** (D.4): the gain against DeFT_P is +24.4, +20.9 and +18.5 % with the highest load at 2.4, 3.0 and 4.0 x Lsat,
  because DeFT_P's accepted throughput still climbs; against the best of the five references it is +2.4, +2.6 and +2.8 %.
* The rule stated in advance for the abstract (a change above 2 points over the six scenarios) does not apply: the nine-load values stay.

### Part E: DeFT with the main row's area under random VL faults (`report/summary_E.md`; 20,736 runs, seeds 151, 152)
The main row with 4-flit buffers against DeFT variants with 7-flit interposer buffers (1.24 times DeFT's router area; the main row has
1.22 to 1.25), on the masks of round 26, all nine loads. **Family 30 (Holm over 24): 16 supported, none against, 8 not significant.**

| rate of faulty VLs | THR against the better of `DeFT_P_i7` and `DeFT_B_i7` | LAT at 1.0 x Lsat |
|---|---|---|
| 1/16 | +1.3 / +2.9 / +5.2 | -12.1 / -9.6 / -9.0 |
| 2/16 | +1.2 (n.s.) / +2.5 / +4.1 | -10.8 / -8.7 / -8.1 |
| 4/16 | +1.0 (n.s.) / +1.7 / +3.1 | -10.1 / -7.0 / -8.0 |
| 8/16 | -0.6 (n.s.) / -0.1 (n.s.) / +0.3 (n.s.) | +3.2 (n.s.) / +5.7 (n.s.) / +3.6 (n.s.) |

* **At equal area about half of the lead is left up to 4/16 and none at 8/16.** With 4-flit buffers on both sides the main row has THR
  +3.0 / +5.6 / +8.7 % at 1/16 and LAT -18.9 / -18.4 / -19.6 % (Part B).
* **At 8/16 the variant is level, not ahead, in the family.** Unadjusted, three intervals exclude zero against the main row: THR on 2x2
  (-0.6 [-1.2, -0.1]), LAT on 3x3 (+5.7 [+0.4, +11.2]) and, with the two further variants, LAT on 4x4 (+4.6 [+0.1, +9.3]). Under uniform
  traffic alone the main row is behind at 8/16 in THR on 2x2 and 3x3 and in LAT on 3x3 and 4x4 (THR -0.9 / -1.1 / +0.4 %, LAT +5.0 /
  +10.4 / +8.6 %; E.4); under hotspot traffic every interval includes zero.
* **E2, `DeFT_Dis_i7` and `DeFT_Ran_i7` at 4/16 and 8/16** (E.3): they take 0.00 to 0.27 points of the THR effect and add 0.00 to 0.98
  points to the LAT effect; no comparison changes side.
* **Next to round 29** (E.2): the variants with 6-flit buffers of C3 have 1.32 times DeFT's router area, more than the main row. Against
  them the main row had THR -2.0 / +0.7 / +5.3 % at 1/16 (four loads); against the variants with 7-flit interposer buffers over the same
  four loads it has +1.5 / +2.9 / +5.5 %. The loss on 2x2 under faults belonged to the larger area.

### Part F: three rows of the paper on the nine loads (`report/summary_F.md`; 9,600 runs, seeds 151, 152)
* **F1, `CI_heurLA_O_LF`** (3,840 runs): 1.5 to 2.6 % less throughput than the main row in 11 of the 12 (size, rate); with four loads 1.6
  to 2.7 % in the same 11.
* **F2, `EB_best`** (1,920 runs, the rates 1/16 and 4/16): it reaches 110 / 89 / 82 % of the main row's THR gain over DeFT_P at 1/16 and
  102 / 86 / 81 % at 4/16 (four loads: 113 / 92 / 80 and 102 / 87 / 80).
* **F3, `LB_noVLrep`** (3,840 runs): every 95 % interval of the THR effect against the main row is within +-1 % with nine loads, as with
  four; the effects are between -0.2 and +0.3 %.

### Limits (`FINDINGS.md`, "Limits")
* E3 was not run: against the best of the four variants with 7-flit interposer buffers the comparison exists at the rates 4/16 and 8/16
  only. Family 30 is against the two variants of E1 and is complete.
* Only the two families are tested; everything else is descriptive and unadjusted.
* Under faults: two traffic patterns, two seeds per cell, 16 masks per size and rate. No load beyond 2.4 x Lsat was run under random
  faults.
* Part D has two loads, at which a row delivers as little as 13 % of what is offered. Where the accepted throughput has no plateau by
  2.4 x Lsat (8 of the 33 pairs of scenario and size) the paper's THR is not a saturation throughput and depends on the top of the
  ladder. Why the main row rises least there was not examined.
* Equal area is the router area of round 29 (before layout, one flow); the two new rows were not synthesised.
* The 6-flit variants of round 29 under faults and the rows of rounds 27 and 28 other than `EB_best` and `LB_noVLrep` keep four loads.
* Answer 11 of `FINDINGS.md` (which sentences of the abstract and the conclusion change) is written without the paper draft.
* The session was interrupted twice while the chain ran; the per-run files were committed on 4 and on 6 December, not at the end of
  each part (`DECISIONS.md`).

Start with `results_v30_grid/FINDINGS.md` (the answer in short, the eleven answers, what was stated in advance, the limits). Every
table of the report is in `results_v30_grid/report/summary.md`; the tables for the paper are in `results_v30_grid/paper_data/`
(`paper_data/README.md` lists them).

## Round 31 (results_v31_review/): DeFT and DeFT-B with tables for the traffic under test
Draft v12 of the paper was reviewed twice from outside. One finding could not be settled without runs: DeFT ran with its tables for
uniform traffic in every scenario, so the paper might show that late binding "beats the wrong table". This round makes DeFT's table for
the traffic of every scenario with DeFT's own generator (`other/deft_vl_lut_generator.py --demand-table`, the call of round 23
otherwise) and runs `DeFT_P` and `DeFT_B` with it wherever it selects another VL than the table for uniform traffic: `DeFT_P_T` in 10
cells (Part B1, 900 runs) and `DeFT_B_T` in 17 cells without faults (Part B2, 1,530 runs), on the stored nine-load ladders and with the
seeds of rounds 25 and 29, so that every new run is paired with the existing runs of its seed. The round takes no side: the new values
are reported whichever way they moved. Nothing is retuned, no row is changed, no simulator option is added and no source file of the
simulator is touched (`results_v31_review/regression.md`: `bin/noxim` is the binary that ran rounds 29 and 30). No file of an earlier
round is modified. Rows, the tested family (Family 31, 12 tests) and what was expected are fixed in
`results_v31_review/PREREGISTRATION.md`, committed before any run of Part B.

**The answer.** The referee's point is real. The paper's comparison with `DeFT_P` survives it with smaller numbers; the comparison
with the best reference does not survive it on every size, because `DeFT_B` with a table for the traffic becomes a much stronger
reference. With DeFT's own table for the traffic the main row stays ahead of `DeFT_P` under hotspot and over the six scenarios of
round 25 on every size, in THR and in LAT (Family 31: 12 of 12 supported, none against): under hotspot THR +5.8 / +12.3 / +18.9 % and LAT
-5.4 / -21.4 / -30.1 % (2x2 / 3x3 / 4x4; the paper against `DeFT_P` with the table for uniform traffic: +21.3 / +21.5 / +24.4 and -60.0 / -54.7 /
-52.5), over the six scenarios THR +4.9 / +12.6 / +11.2 % and LAT -22.7 / -28.0 / -29.5 % (+7.3 / +14.1 / +12.0 and -33.0 / -34.3 / -33.9). The table
for hotspot traffic gives `DeFT_P` 14.7 / 8.2 / 4.6 % more throughput, and 27.9 / 18.2 / 13.1 % with the north VL of every chiplet
faulty. Three results go against the main row. Under tornado on 2x2 the table gives `DeFT_P` 26.9 %, and `DeFT_P_T` is then ahead of
the main row (THR -10.3 %, LAT +33.3 % for the main row); the gain over the five scenarios not used for tuning becomes +0.1 / +8.9 / +9.5 %
(paper: +4.9 / +9.0 / +9.6). `DeFT_B` with its table for tornado traffic gains 88.9 / 47.9 / 15.7 % and is ahead of the main row on every
size (THR -16.7 / -11.6 / -5.7 %, LAT +60.7 / +14.4 / +12.5 % for the main row). And under the chiplet patterns `DeFT_B_T` has 68.6 / 51.2 /
109.5 % (chipperm) and 14.3 / 36.4 / 52.4 % (chiptrans) more throughput than `DeFT_B`, passes `MTR` and `RC` in all six cells and is the
best reference there; under chipperm on 3x3 the main row is 17.1 % behind it, where it had its largest lead over the best of five
(+25.4 %). Against the best of seven references (the five of the paper and the two `_T` rows) the main row has THR -0.7 / -1.1 / +3.9 %
over the six scenarios (paper, best of five: 0.0 / +6.7 / +6.0) and -7.9 / +0.1 / +3.6 % over tornado, neighbour and randperm (-1.7 / +6.8 /
+7.5); its latency at the Lsat load stays lower over the six scenarios (-8.2 / -4.2 / -11.0 %; it was -11.1 / -9.7 / -13.2). The main row
stays ahead of `DeFT_B_T` under chiptrans, neighbour, randperm and hotspot on every size and under chipperm on 2x2 and 4x4. The
latency figures are read at the Lsat of `DeFT_P` with the table for uniform traffic, which the round does not measure again; where a
`_T` row has its knee above that load they depend strongly on the load (`report/extra.md`). The comparisons under random VL faults
(rounds 26 to 30) are not in this round and are still against DeFT variants with tables for uniform traffic.

* **Rows.** No row is changed. Two rows are new: `DeFT_P_T` and `DeFT_B_T`, which are `DeFT_P` and `DeFT_B` of round 25 with one other
  argument, the table file after `-deft_vl_lut` (`experiments_v31.job_t`). The table is made by the generator call of round 23 (the same
  rho, the same fault mask, `--entry-model both`) plus `--demand-table`, the traffic table of the cell at its Lsat load. `DeFT_P` reads
  the exit VL of the source router and the entry VL of the destination router of a packet, `DeFT_B` the exit VL and the entry VL of the
  (source router, destination chiplet). A `_T` row is run only where the part of the table that it reads differs from the table for
  uniform traffic in a key with demand: `DeFT_P_T` in 10 cells, `DeFT_B_T` in 17 (`lut_diff.md`); in every other cell it is the existing
  row. Every run: `-pipe_all 2`, `-traffic_rng 1`, the VN options of round 25, 10,000 cycles with 2,000 of warm-up, the nine loads of the
  stored ladders (`load_points_v25.json`, `load_points_v29.json`). No new seed: 121 to 130 on the scenarios of round 25, 181 to 190 on
  `tornado`, `neighbour` and `randperm`; every new run is paired with the existing runs of the same seed.
* **Per-run files** (2,430 runs, none missing, no dead-end event):

  | file | runs | extends |
  |---|---|---|
  | `tm_eval_runs.csv` | 1,260 (`DeFT_P_T` under hotspot, without faults and with the north mask, 540; `DeFT_B_T` under chipperm and chiptrans 540, under hotspot on 3x3 and 4x4 180) | `results_v25_confirm/eval_runs.csv` |
  | `tm_heldout_runs.csv` | 1,170 (`DeFT_P_T` under tornado on 2x2 and under randperm 360; `DeFT_B_T` under tornado, neighbour and randperm 810) | `results_v29_review/heldout_runs.csv` |

* **Drivers.** `experiments_v31.py` (every stage; a run of the base row is built by the code of round 24, `experiments_v24.job`, and gets
  the other table), `chain_v31.sh
  timing|run|all` (the round unattended: the timing runs, then the parts in the order of priority; stops at the first failed check,
  applies the time rule and commits the per-run file at the end of every part), `report_v31.py` (`report/summary.md`, `report/primary.csv`,
  `paper_data/`), `check_v31_family.py` (Family 31 a second time without the report's code, `report/family_check.md`),
  `report_v31_more.py` (`report/more.md`: what was stated in advance next to the results; written before any result was looked at),
  `report_v31_extra.py` (`report/extra.md`: the latency at every load of the ladder; written after the first results, descriptive).
```
bash build_ref.sh 1bc919f && python3 experiments_v31.py regress 12          # A0; nothing is built in bin/
python3 experiments_v31.py a1_reuse 12 && python3 experiments_v31.py a2_tables 12 && python3 experiments_v31.py a3_drain 12
bash detach.sh v31 bash chain_v31.sh all        # the timing runs and the 8 h rule, then b1a b1b b2a b2e b2b b2c b2d
python3 report_v31.py && python3 check_v31_family.py && python3 report_v31_more.py && python3 report_v31_extra.py
```
(The tables are written to `results_v31_review/luts_v31/`, about 40 MB, not in the repository; `a2_tables` makes them again and checks
them against `tables_v31.json`. The raw outputs stay under `~/lbraw/v31` until the stage that writes the CSV.)

### Gates
* **Regression** (`regression.md`): 84 / 84 byte-identical to the build of the last commit of round 29 (1bc919f), with the options absent
  and with every option given at its default, and to the e7569b1 build. `bin/noxim` is the file of that build; nothing was built.
* **Reuse check** (`reuse_check.md`): 120 runs of rounds 25 and 29 made again with the tables of round 23 as they are on disk (108 of
  `eval_runs.csv`, 12 of `heldout_runs.csv`): 120 / 120 identical in every column of their per-run file. So the files in `luts/v23/` are
  the tables that the old runs used.
* **Tables** (`lut_diff.md`, `tables_v31.json`): 33 tables (nine scenarios without faults, uniform and hotspot with the north mask, three
  sizes). For `DeFT_P` the number of routers whose VL changes is the number that the prompt gives in each of the 33 cells: it differs
  under hotspot (with and without the north mask) on every size, under tornado on 2x2 and under randperm on every size, and nowhere
  else. For `DeFT_B` it differs under chipperm, chiptrans, tornado, neighbour and randperm on every size and under hotspot on 3x3 and
  4x4. With the table for uniform traffic `DeFT_B` puts up to 75.0 / 68.8 / 93.8 % of the traffic into a chiplet on one VL in these
  cells; an even split is 25.0 %. The `entries` problems of 3x3 and 4x4 are solved as mixed-integer programmes (`scipy.optimize.milp`,
  scipy 1.18.1, HiGHS), every one to optimality.
* **Drain tests** (`drain_v31.csv`): `DeFT_P_T` with each of its 10 tables and `DeFT_B_T` with each of its 17, all pairs: 27 / 27, no
  dead-end event.
* **Time rule** (`runtime_estimate.md`, `time_rule.md`, `drops.json`): the timing runs estimated the seven parts at 2.66 h against the
  budget of 8 h. Nothing was dropped; the chain ended 2.62 h after the start of the timing runs.

### Family 31 (`report/summary.md`, section 1; Holm over 12 two-sided tests)
12 of 12 supported, none against. A script that shares no code with the report computes the family again from the per-run files and
agrees in every test (`report/family_check.md`).

| test | 2x2 | 3x3 | 4x4 |
|---|---|---|---|
| (a) hotspot, the main row against `DeFT_P_T`, THR | +5.8 [+4.7, +6.9] | +12.3 [+11.0, +13.7] | +18.9 [+15.4, +22.5] |
| (a) hotspot, the main row against `DeFT_P_T`, LAT | -5.4 [-6.8, -4.1] | -21.4 [-28.2, -14.0] | -30.1 [-40.2, -18.2] |
| (b) the six scenarios, the main row against `DeFT_P` with its own tables, THR | +4.9 [+4.7, +5.1] | +12.6 [+12.1, +13.1] | +11.2 [+10.7, +11.7] |
| (b) the six scenarios, the main row against `DeFT_P` with its own tables, LAT | -22.7 [-25.7, -19.6] | -28.0 [-29.7, -26.3] | -29.5 [-32.4, -26.4] |

### Part B1: `DeFT_P_T` (`report/summary.md`, sections 2 to 4; 900 runs)
* **Hotspot.** `DeFT_P_T` against `DeFT_P`: THR +14.7 / +8.2 / +4.6 %, LAT -57.7 / -42.4 / -32.1 %; with the north VL of every chiplet
  faulty THR +27.9 / +18.2 / +13.1 %. The main row against `DeFT_P_T`: THR +5.8 / +12.3 / +18.9 %, LAT -5.4 / -21.4 / -30.1 %, P99 -14.6 /
  -57.2 / -72.8 % (against `DeFT_P`: +21.3 / +21.5 / +24.4, -60.0 / -54.7 / -52.5, -79.5 / -86.2 / -89.1); with the north mask THR +2.1 / +9.6 /
  +11.5 % (+30.6 / +29.6 / +26.2) and LAT -4.0 / -6.5 / -9.7 % (-25.6 / -57.4 / -64.2). The prompt gave 35 / 15 / 8 % as the most that the
  table can give DeFT if the VL of the hot router alone is the limit; the rise is less than half of that on 2x2. The busiest VL into a
  chiplet stops at about 0.40 flits per cycle with either table (`report/more.md`, M4), which is below what a VL carries in other
  scenarios (0.47 to 0.49).
* **The six scenarios against `DeFT_P` with its own tables:** THR +4.9 / +12.6 / +11.2 % (paper: +7.3 / +14.1 / +12.0), LAT -22.7 / -28.0 /
  -29.5 % (-33.0 / -34.3 / -33.9), P99 -38.9 / -53.9 / -55.7 % (-51.8 / -61.8 / -62.0). Only hotspot changes: in the other five scenarios the
  table of `DeFT_P` for the traffic is its table for uniform traffic.
* **Tornado on 2x2.** `DeFT_P_T` against `DeFT_P`: THR +26.9 %, LAT -49.4 %. The main row against `DeFT_P_T`: THR -10.3 [-10.6, -10.0] %,
  LAT +33.3 [+27.0, +39.9] %, P99 +74.6 % (against `DeFT_P`: +13.8, -32.5, -42.4). `DeFT_P_T` passes the five references of the paper
  there; `DeFT_B_T` is 7.7 % above it (Part B2).
* **Randperm.** `DeFT_P_T` against `DeFT_P`: THR -0.5 / +0.6 / +0.2 %. The main row against `DeFT_P_T`: THR -3.9 / +16.8 / +14.8 % (against
  `DeFT_P`: -4.3 / +17.6 / +15.0), LAT -28.9 / -37.5 / -44.1 % (-40.6 / -42.7 / -44.2).
* **The five scenarios not used for tuning** (localized, movinghot, tornado, neighbour, randperm; no test): THR +0.1 / +8.9 / +9.5 %
  against `DeFT_P` with its own tables (paper: +4.9 / +9.0 / +9.6), LAT -15.7 / -32.4 / -26.3 % (-29.0 / -33.6 / -26.3).
* **The latency at every load** (`report/extra.md`, made after the first results; descriptive). Under hotspot the main row against
  `DeFT_P_T` has LAT -2.6 / -8.4 / -9.3 % at 0.8 x Lsat, -5.4 / -21.4 / -30.1 % at 1.0 x Lsat and -43.9 / -68.5 / -70.4 % at 1.2 x Lsat;
  against `DeFT_P` -10.8 / -15.8 / -12.6, -60.0 / -54.7 / -52.5 and -80.8 / -77.5 / -73.0 %.

### Part B2: `DeFT_B_T` without faults (`report/summary.md`, sections 4 and 5; 1,530 runs; pre-registered for chipperm and chiptrans, descriptive for the rest)
* **The chiplet patterns.** `DeFT_B_T` against `DeFT_B`: THR +68.6 / +51.2 / +109.5 % under chipperm and +14.3 / +36.4 / +52.4 % under
  chiptrans (rounds 2 to 8 had +16.9 / +19.5 / +32.4 % under chipperm with the tables of that time). Against the best of `MTR` and `RC`:
  +3.4 / +59.4 / +9.6 % and +1.2 / +3.7 / +4.2 %, above both in all six cells. The main row against `DeFT_B_T`: THR +4.2 / -17.1 / +0.6 %
  under chipperm and +1.5 / +1.6 / +2.1 % under chiptrans (against the best of five: +7.8 / +25.4 / +8.7 and +2.7 / +5.4 / +6.4), LAT -25.9 /
  +4.1 / -18.8 % and -22.1 / -11.2 / -36.7 %.
* **Tornado.** `DeFT_B_T` against `DeFT_B`: THR +88.9 / +47.9 / +15.7 %; against the best of `MTR` and `RC`: +21.6 / +20.0 / +8.1 %. It is
  the best of all rows on every size. The main row against `DeFT_B_T`: THR -16.7 [-16.9, -16.5] / -11.6 [-11.8, -11.3] / -5.7 [-5.8, -5.6] %,
  LAT +60.7 / +14.4 / +12.5 % (against the best of five, `RC`: THR +1.3 / +6.1 / +1.9 %, LAT -17.9 / -40.9 / -8.6 %). At 0.2 x Lsat the
  busiest VL into a chiplet carries 0.072 / 0.062 / 0.064 flits per cycle with `DeFT_B_T` and 0.098 / 0.099 / 0.104 with the main row
  (`report/more.md`, M4); why the main row is behind was not examined.
* **Neighbour and randperm.** `DeFT_B_T` against `DeFT_B`: THR +26.9 / +11.9 / +30.0 % and +4.3 / +6.9 / +16.2 %. The main row stays ahead of
  `DeFT_B_T`: THR +6.5 / +1.7 / +5.3 % and +4.4 / +18.5 / +11.9 %, LAT -22.2 / -14.5 / -17.1 % and -25.6 / -46.3 / -43.5 %.
* **Hotspot on 3x3 and 4x4.** The two tables of `DeFT_B` differ in about a third of the keys and are equally even; `DeFT_B_T` against
  `DeFT_B`: THR +0.3 [-0.2, +0.8] and -0.1 [-1.5, +1.2] %.
* **`DeFT_B_T` against `DeFT_P` with its own tables:** THR +5.5 / +62.6 / +8.0 % under chipperm, +1.8 / +4.3 / +5.0 % under chiptrans, +7.7 /
  +24.2 / +9.5 % under tornado, +4.5 / +6.6 / +9.7 % under neighbour and -7.9 / -1.4 / +2.5 % under randperm. With matched tables `DeFT_B` is
  the better DeFT row in 13 of these 15 cells.

### The best of seven references (`report/summary.md`, section 5; `report/extra.md`, X6)
* A `_T` row is the best reference in THR in 13 of the 27 (scenario, size) without faults, always `DeFT_B_T`: under chipperm,
  chiptrans and tornado on every size, under neighbour on 3x3 and 4x4, under randperm on 4x4 and under hotspot on 3x3. In LAT and P99
  `DeFT_P_T` is the best reference under hotspot on 2x2.
* **The six scenarios of round 25**, the main row against the best of seven: THR -0.7 [-1.0, -0.5] / -1.1 [-1.3, -0.8] / +3.9 [+3.6, +4.2] %
  (best of five: 0.0 / +6.7 / +6.0), LAT -8.2 / -4.2 / -11.0 % (-11.1 / -9.7 / -13.2), P99 -15.9 / -12.0 / -24.3 % (-24.4 / -27.3 / -29.6).
* **Tornado, neighbour and randperm together:** THR -7.9 [-8.2, -7.6] / +0.1 [-0.1, +0.3] / +3.6 [+3.3, +3.9] % (best of five: -1.7 / +6.8 /
  +7.5), LAT +10.4 / -12.6 / -14.3 % (-11.7 / -29.9 / -20.0).
* **Against the better of `DeFT_P` and `DeFT_B`, each with its own table** (X6, a table made after results had been seen): THR +3.2 /
  +1.1 / +6.2 % over the six scenarios (with the tables for uniform traffic: +4.4 / +9.2 / +8.4) and -5.2 / +1.7 / +3.6 % over tornado,
  neighbour and randperm (+6.6 / +11.9 / +11.1).

### What was stated in advance (`report/more.md`; `FINDINGS.md`, "Compared with what was stated in advance")
The three statements of the prompt on `DeFT_P_T` hold: the rise under hotspot is below 35 / 15 / 8 %, the hotspot lead shrinks on every
size and most on 2x2, and the six-scenario gain falls by 2.4 / 1.5 / 0.8 points (one to three were expected). The rise of `DeFT_B_T`
under the chiplet patterns is larger than in rounds 2 to 8, and it passes `MTR` and `RC` there. Of the 72 ranges and statements of
`PREREGISTRATION.md`, 37 are met and 35 are not: the rise that a matched table gives DeFT was expected too low in 14 cells and too high
in 2, and the main row was expected ahead under tornado and under chipperm on 3x3.

### Limits (`FINDINGS.md`, "Limits")
* Lsat and the load of LAT and P99 are those of `DeFT_P` with the tables for uniform traffic, for every row; no ladder was measured for
  a `_T` row. Where the knee of a `_T` row lies above that load the LAT effect changes several-fold from one load to the next.
* THR is a lower bound where the accepted throughput still rises at the last load (`DeFT_P_T`, `DeFT_P` and the main row under
  tornado on 2x2 and under randperm; `DeFT_B_T` in about half to two thirds of its cells). No load beyond 2.4 x Lsat was run for a `_T`
  row.
* Why the main row is behind `DeFT_B_T` under tornado and under chipperm on 3x3 was not examined; no setting of the main row was
  changed.
* "Its own table" is the table of DeFT's generator with the cost of round 23 and the demand of the scenario, not the best table there
  is. The `_T` rows are given the traffic matrix of the scenario under test; the main row is not.
* `DeFT_B_T` was not run with a fault mask, and the random fault masks of rounds 26 to 30 are not in the round: every comparison under
  random faults is still against DeFT variants with tables for uniform traffic.
* A `_T` row exists only where its table differs; elsewhere it is the existing row by construction, not by a run.
* Only Family 31 is tested; everything else is descriptive and unadjusted. `report_v31_extra.py` was written after results had been
  seen (`DECISIONS.md`).
* Answer 8 of `FINDINGS.md` (which sentences of the abstract and the conclusion change) is written without the paper draft.

Start with `results_v31_review/FINDINGS.md` (the answer in short, the eight answers, what was stated in advance, the limits). Every
table of the report is in `results_v31_review/report/summary.md`; what was stated in advance next to the results is in
`report/more.md`, the latency at every load in `report/extra.md`, and the tables for the paper are in `results_v31_review/paper_data/`
(`tables_effects.csv`, `tables_per_cell.csv`).

## Round 32 (results_v32_tables/): tables for the traffic where round 31 left them out, and LaBFAR without a table
Round 31 gave `DeFT_P` and `DeFT_B` the table for the traffic under test in the fault-free scenarios. Four comparisons of the paper
still used tables for uniform traffic: the 192 random fault patterns under hotspot traffic, the references with 7-flit interposer
buffers (equal router area), the loads of 3 and 4 x Lsat, and the main row itself, which reads DeFT's table. This round runs them with
tables for the traffic, and it measures what the table is worth to the main row: `LaBFAR_N` is the main row with `-deft_lb exit near`,
which needs no table, no offline optimization and no assumption about the traffic. Six rows are new, each an existing row with another
table file; 19,102 runs on the stored load ladders and with the seeds of rounds 25, 26 and 29, so that every new run is paired with the
existing runs of its seed. The round takes no side: the values are reported whichever way they moved. Nothing is retuned, no row is
changed, no simulator option is added and no source file of the simulator is touched (`results_v32_tables/regression.md`: `bin/noxim`
is the binary of round 31). No file of an earlier round is modified. Rows, the design rule, the tested family (Family 32, 27 tests) and
what was expected are fixed in `results_v32_tables/PREREGISTRATION.md`, committed before any run of a part.

**The answer.** `LaBFAR_N` does not pass the design rule. Under the 192 fault patterns it keeps the throughput of the main row (THR
-0.4 / -0.3 / -0.1 % for 2x2 / 3x3 / 4x4; the limit is -1.0 %) and loses latency at the Lsat load (LAT +12.6 / +4.5 / +2.6 %; the limit is
+2.0 %), almost all of it under uniform traffic at the knee (+24.7 / +9.0 / +5.1 % at 1.0 x Lsat and +2.6 / +1.1 / +0.7 % at 0.8 x Lsat;
under hotspot traffic +1.6 / +0.2 / +0.2 %). So the design of the round is `LaBFAR_T`, the main row with the table for the traffic,
and `LaBFAR_N` is an ablation; without faults the two are the same runs (gate A5). Without a table the main row is still ahead of the
best DeFT variant of six in THR (+1.0 / +3.1 / +5.4 %), and in LAT on 3x3 and 4x4. The table for the traffic changes the main row
little: by more than 1 % in THR in two of the eight cells of Part E (tornado on 2x2 -2.3 %, randperm on 2x2 +2.9 %) and by +0.6 / +0.1 /
+0.1 % on the fault patterns under hotspot traffic. Family 32: 22 of 27 tests supported, 2 against, 3 not significant. Under
faults the design is ahead of the best DeFT variant of six, each with its own table, in 22 of the 24 comparisons after Holm and by
the point estimate in 24 (THR +2.7 / +5.4 / +8.5 % at 1/16 of the VLs faulty and +0.1 / +1.0 / +2.2 % at 1/2; the two tests
that are not significant are those at 1/2 on 2x2, as in round 30). The table for hotspot traffic gives `DeFT_P` 16.9 / 10.9 / 6.3 % more
throughput on the fault patterns and `DeFT_B` 0.6 / 0.2 / 0.1 %; the design stays ahead of `DeFT_P_T` there (THR +2.0 / +6.7 / +10.8 %,
LAT -4.2 / -17.4 / -22.9 %) and of the best variant of six (THR +1.0 / +2.0 / +2.6 %, LAT -3.2 / -5.6 / -6.5 %).
At equal router area the result goes against the design: THR -3.6 / -4.2 / -0.2 % against the best of the six references with 7-flit
interposer buffers (with tables for uniform traffic: -3.5 / +3.2 / +1.3 %), because `DeFT_B_T_i7` is the best reference under the
chiplet patterns. The traffic models without faults stay where round 31 left them (the six: THR +4.9 / +12.6 / +11.2 % against
`DeFT_P` with its own tables and -0.8 / -1.1 / +3.9 % against the best reference of seven), and with loads up to 4 x Lsat the six move
by at most 0.8 points, while tornado, neighbour and randperm fall to -9.9 / -1.9 / +2.3 % against the best of seven (nine loads: -7.7 /
+0.1 / +3.7 %).

* **Rows.** No row is changed. Six rows are new, each an existing row with another table file after `-deft_vl_lut`
  (`experiments_v32.job_new`): `DeFT_P_T` and `DeFT_B_T` (round 31) under the fault patterns, `LaBFAR_T` (the main row with the table
  for the traffic of the cell), `LaBFAR_N` (the main row with `-deft_lb exit near` in place of `exit lut`), and `DeFT_P_T_i7` and
  `DeFT_B_T_i7` (`DeFT_P_i7` and `DeFT_B_i7` with the table for the traffic of the cell). The main row reads two selections of a table:
  `exits` at injection on every size, and `entries_by_destination` in the bias term of the selection on 2x2 only (`DECISIONS.md`, with
  file and line). `near` takes the functional VL of the router's own chiplet with the smallest Manhattan distance, ties to the lowest
  VL id. No option sets the default VL of the bias term on 2x2, so `LaBFAR_N` reads a table file that is written from that rule and
  checked key by key by a second implementation (`near_diff.md`: 714,912 keys, 0 differ). A `_T` row is run only where a selection that
  its base row reads differs from the table for uniform traffic in a key with demand; in every other cell it is the existing row.
  Every run: `-pipe_all 2`, `-traffic_rng 1`, the VN options of round 25, 10,000 cycles with 2,000 of warm-up, the stored loads, no new
  seed (151 and 152 on the fault patterns, 121 to 130 and 181 to 190 in the scenarios).
* **Per-run files** (19,102 runs of the parts and the 72 of gate A5, none missing, no dead-end event):

  | file | runs | stands next to |
  |---|---|---|
  | `tm_nolut_runs.csv` | 7,524 (`LaBFAR_N`: north VLs faulty 540, the 192 patterns under uniform and hotspot 6,912, gate A5 and its addition 72) | `results_v25_confirm/eval_runs.csv`, `results_v26_faults/fault_rate_runs.csv`, `results_v30_grid/fault_grid_runs.csv`, `results_v30_grid/beyond_runs.csv` |
  | `tm_main_runs.csv` | 990 (`LaBFAR_T` in 8 cells 720; `DeFT_B_T` under hotspot with the north VLs faulty 270) | `eval_runs.csv`, `results_v29_review/heldout_runs.csv`, `results_v31_review/tm_eval_runs.csv`, `tm_heldout_runs.csv` |
  | `tm_ipos7_runs.csv` | 990 (`DeFT_P_T_i7` 270, `DeFT_B_T_i7` 720) | `results_v29_review/ipos7_runs.csv`, `results_v30_grid/ipos7_grid_runs.csv` |
  | `tm_beyond_runs.csv` | 580 (`DeFT_P_T` 140, `DeFT_B_T` 340, `LaBFAR_T` 100, at 3.0 and 4.0 x Lsat) | `results_v30_grid/beyond_runs.csv` |
  | `tm_fault_runs.csv` | 9,090 (the patterns under hotspot: `DeFT_P_T` 3,456, `LaBFAR_T` 2,394, `DeFT_B_T` 3,240) | `fault_rate_runs.csv`, `fault_grid_runs.csv` |

* **Drivers.** `experiments_v32.py` (every stage; a run of a new row is the run of its base row as the round of the base row built it,
  with the other table file), `experiments_v32_more.py` (the addition to gate A5), `gen_limit_v32.py` (the one table on which the
  generator's integer programme reaches its time limit), `gates_v32.sh` (the gates unattended), `chain_v32.sh timing|run|all` (the
  timing runs, then the parts in the order of `PROMPT.md`; stops at the first failed check and commits the per-run file at the end of
  every part), `report_v32.py` (`report/summary.md`, `report/design_rule.csv`, `report/primary.csv`, `paper_data/`),
  `check_v32_family.py` (the design rule and Family 32 a second time without the report's code, `report/family_check.md`),
  `report_v32_more.py` (`report/more.md`: two additions announced before their runs), `report_v32_expect.py` (`report/expect.md`: what
  was stated in advance next to the results), `report_v32_extra.py` (`report/extra.md`: `LaBFAR_N` against `LaBFAR` at every load of the
  ladder).
```
bash detach.sh v32g bash gates_v32.sh           # a0, near_tables, a5, a1, a2, a3; nothing is built in bin/
bash detach.sh v32 bash chain_v32.sh all        # the timing runs, then n1 n2 e c d b1 b2a b2b
python3 report_v32.py && python3 check_v32_family.py && python3 report_v32_more.py && python3 report_v32_expect.py && python3 report_v32_extra.py
```
(The tables are written to `results_v32_tables/luts_v32/`, not in the repository; `near_tables` and `a2` make them again and check them
against `near_tables_v32.json` and `tables_v32.json`. One table cannot be made again by the plain generator call and is in the
repository, packed: unpack `lut_limit_4x4_hotspot_0x0330100471A81014.yaml.gz` into `luts_v32/` before `a2`. The raw outputs stay under
`~/lbraw/v32` until the stage that writes the CSV.)

### Gates
* **A0** (`regression.md`): no source file of the simulator differs from 1bc919f, and `bin/noxim` has the md5 of round 31. Nothing
  was built.
* **A1, reuse check** (`reuse_check.md`): 12 stored runs of each of the six per-run files that a new row stands next to, made again:
  72 / 72 identical in every column.
* **A2, tables** (`lut_diff.md`, `tables_v32.json`): one table for hotspot traffic per fault pattern, by the generator call of round
  31. The control (the same call with the uniform traffic table on 12 patterns) gives the table of round 23 in every key. Under hotspot
  the part of the table that a row reads differs on 192 patterns for `DeFT_P`, 180 for `DeFT_B` (52 / 64 / 64) and 133 for the main row
  (64 / 37 / 32). On one pattern (4x4, 1/4 of the VLs faulty, mask `0x0330100471A81014`) one of the 16 integer programmes of the table
  stopped at the generator's limit of 3,600 s; the table carries the best assignment found, 0.023 % above the solver's bound
  (`tables_limit_v32.json`, `DECISIONS.md`). Only `DeFT_B_T` reads that selection.
* **A3, drain tests** (`drain_v32.csv`): the six new rows in 8 cells per size, with the traffic of the cell and with the all-pairs
  burst: 288 / 288 pass, 4,578,990 of 4,578,990 packets delivered, no dead-end event.
* **A4** (`runtime_estimate.md`): the timing runs estimated the parts at 20.6 h with 12 processes; the chain took 20.6 h.
  `PROMPT.md` sets no budget of hours, and nothing was dropped.
* **A5** (`a5_nolut.md`, `a5b_beyond.md`): without faults `LaBFAR_N` makes the runs of the main row: 36 / 36 identical in every column
  under uniform, hotspot and chipperm at 1.0 and 2.4 x Lsat, and 36 / 36 at 3.0 and 4.0 x Lsat. So `LaBFAR_N` is run with fault masks
  only, and in every fault-free cell the stored runs of the main row are its runs.

### The design rule and `LaBFAR_N` (`report/summary.md`, sections 1 and 3; `report/extra.md`; `report/more.md`; 7,452 runs)
* **The rule** (per size the 64 patterns of the four shares, uniform and hotspot traffic together; the limits are compared with the
  unrounded point estimates). `LaBFAR_N` against `LaBFAR`: THR -0.4 [-0.6, -0.2] / -0.3 [-0.4, -0.1] / -0.1 [-0.2, +0.1] %, where the
  limit is -1.0 %, and LAT at the Lsat load +12.6 [+10.2, +15.0] / +4.5 [+3.1, +5.9] / +2.6 [+1.9, +3.4] %, where the limit is +2.0 %.
  The throughput is inside its limit on every size and the latency is outside it on every size. `LaBFAR_N` does not pass: the design
  is `LaBFAR_T` where that row was run and `LaBFAR` elsewhere, and `LaBFAR_N` is an ablation.
* **Where the loss is.** Under uniform traffic at the Lsat load LAT is +24.7 / +9.0 / +5.1 % and P99 +115.5 / +45.4 / +24.0 %; under
  hotspot traffic LAT is +1.6 / +0.2 / +0.2 %. At 0.8 x Lsat under uniform traffic LAT is +2.6 / +1.1 / +0.7 %, and from 1.4 x Lsat on
  the two rows are within a few per cent of each other again (`report/extra.md`). `LaBFAR_N` saturates slightly earlier, and the rule
  reads the latency at the load where that shows most.
* **Per share of faulty VLs** (16 patterns each): THR is between -0.9 and 0.0 % in the twelve cells of share and size. LAT at 1/16,
  1/8, 1/4 and 1/2 of the VLs faulty: +16.7, +16.9, +12.1 and +4.9 % on 2x2; +7.2, +5.6, +3.2 and +2.0 % on 3x3; +2.6, +2.7, +2.9 and
  +2.4 % on 4x4.
* **With the north VL of every chiplet faulty** (ten seeds): under uniform traffic THR -1.0 / -0.8 / -0.7 % and LAT +18.2 / +5.9 /
  +9.0 %; under hotspot traffic THR +0.1 / -0.3 / +0.1 % and LAT +0.6 / -0.1 / -0.3 %.
* **Where the two rows differ.** Without faults the nearest VL is the exit VL of the table in every router (gate A5). On the fault
  patterns it is another VL in 1.2 to 4.0 / 2.3 to 8.2 / 4.2 to 14.2 routers (the means of the four shares; `near_diff.md`): the table
  has moved these routers to a farther VL to even out the loads of the VLs. With `near` a packet has 0.02 to 0.03 fewer hops in the
  chiplets, and the busiest functional VL carries more against the mean of the functional VLs. The loss does not grow with the number
  of routers that the rule moves: the rank correlation of that number with the latency effect of a pattern is -0.31 / -0.19 / +0.11
  (`report/more.md`, section 2).
* **Against the best DeFT variant of six** (the 64 patterns of a size, uniform and hotspot traffic together; each DeFT variant with
  its own table). `LaBFAR_N`: THR +1.0 [+0.6, +1.4] / +3.1 [+2.6, +3.7] / +5.4 [+4.5, +6.3] %, LAT -1.1 [-3.1, +1.1] / -10.0 [-11.6,
  -8.5] / -15.2 [-17.0, -13.3] %, P99 +19.9 / -12.3 / -26.1 %. The design: THR +1.7 / +3.5 / +5.6 %, LAT -12.2 / -14.0 / -17.4 %. Without
  the table the main row keeps most of its throughput lead and, on 3x3 and 4x4, most of its latency lead; on 2x2 its latency is
  level with that of the best variant and its P99 is higher. Under hotspot traffic alone THR is +0.0 [-0.5, +0.6] / +1.6 / +2.4 %.

### Family 32 (`report/summary.md`, section 2; Holm over 27 two-sided tests)
22 of 27 supported, 2 against, 3 not significant. A script that shares no code with the report computes the design rule and the
family again from the per-run files and agrees in every value (`report/family_check.md`). Tests 1 to 24: the design against the best
DeFT variant of six (`DeFT_P`, `DeFT_B`, `DeFT_Dis`, `DeFT_Ran`, `DeFT_P_T`, `DeFT_B_T`; chosen per pattern, traffic model and metric),
uniform and hotspot traffic together, 16 patterns per share and size. Tests 25 to 27: Part C. A verdict is named where it is not
"supported".

| test | 2x2 | 3x3 | 4x4 |
|---|---|---|---|
| faults, 1/16 of the VLs faulty, the design against the best variant of six, THR | +2.7 [+2.2, +3.2] | +5.4 [+5.0, +5.9] | +8.5 [+7.0, +9.9] |
| faults, 1/16 of the VLs faulty, the design against the best variant of six, LAT | -15.9 [-18.6, -13.0] | -17.8 [-20.0, -15.7] | -19.5 [-22.8, -16.0] |
| faults, 1/8 of the VLs faulty, the design against the best variant of six, THR | +2.5 [+1.9, +3.1] | +4.4 [+3.2, +5.6] | +6.7 [+4.8, +8.6] |
| faults, 1/8 of the VLs faulty, the design against the best variant of six, LAT | -14.7 [-17.4, -11.8] | -16.4 [-20.2, -12.4] | -19.5 [-23.6, -15.3] |
| faults, 1/4 of the VLs faulty, the design against the best variant of six, THR | +1.6 [+0.8, +2.5] | +3.1 [+2.1, +4.0] | +5.1 [+3.8, +6.5] |
| faults, 1/4 of the VLs faulty, the design against the best variant of six, LAT | -13.9 [-17.4, -10.4] | -15.1 [-19.2, -10.7] | -17.7 [-21.8, -13.4] |
| faults, 1/2 of the VLs faulty, the design against the best variant of six, THR | +0.1 [-0.6, +0.8] (n.s.) | +1.0 [+0.3, +1.7] | +2.2 [+1.3, +3.0] |
| faults, 1/2 of the VLs faulty, the design against the best variant of six, LAT | -3.7 [-8.3, +1.1] (n.s.) | -6.1 [-9.0, -3.1] | -12.6 [-16.2, -8.9] |
| equal router area, the design against the best of six references with 7-flit buffers, six traffic models, THR | -3.6 [-3.8, -3.4] (against) | -4.2 [-4.8, -3.7] (against) | -0.2 [-0.5, +0.1] (n.s.) |

* Round 30 had the same 24 comparisons for `LaBFAR` against the best of four, with 22 supported and the same two not significant.
  With `DeFT_P_T` and `DeFT_B_T` among the references the lead of the design is smaller than against the best of four by 0.1 to 1.4
  points in THR and by 0.1 to 3.3 points in LAT; the three largest steps are in LAT on 2x2 (`report/expect.md`, statement 15).
* The design is ahead by the point estimate in 24 of the 24 fault comparisons. In THR it is behind the best variant of six in 44 of
  the 384 pairs of pattern and traffic model (30 of them on 2x2), by at most 1.7 % (2x2 at 1/2, pattern 1 `0x64CE`, hotspot traffic,
  best variant `DeFT_B_T`); in LAT in 24 pairs, by at most 9.4 % (2x2 at 1/2, pattern 12 `0xD474`, uniform traffic, best variant
  `DeFT_P`).
* One of the 192 tables for hotspot traffic is not the proven optimum of the generator (4x4 at 1/4, mask `0x0330100471A81014`; gate
  A2). Without that pattern the two tests of its cell have the same effects to one decimal (THR +5.1 %, LAT -17.7 %) and no verdict
  of the 27 changes (`report/more.md`, section 1).

### Part E: the main row with the table for the traffic (`report/summary.md`, section 4; 720 runs)
* **Where `LaBFAR_T` is another row than `LaBFAR`.** The main row reads `exits` on every size and `entries_by_destination` on 2x2
  only (`DECISIONS.md`, with file and line). With the tables of round 31 these differ from the table for uniform traffic, in a key
  with demand, in eight cells: hotspot, tornado and randperm on 2x2, randperm on 3x3 and 4x4, and hotspot with the north VL of every
  chiplet faulty on the three sizes.
* **`LaBFAR_T` against `LaBFAR`.** Tornado on 2x2: THR -2.3 [-2.6, -1.9] %, LAT -23.4 [-26.6, -20.0] %, P99 -47.1 %. Randperm on 2x2: THR
  +2.9 [+2.4, +3.4] %, LAT -7.0 [-8.3, -5.6] %. Hotspot on 2x2: THR -0.2 [-0.7, +0.4] %, LAT -1.2 [-1.8, -0.6] %. In the other five
  cells THR moves by at most 0.6 % and LAT by at most 0.4 %.
* **The design against `DeFT_P_T` in the eight cells:** ahead in THR in six, by 1.5 to 17.0 %; behind under tornado on 2x2 (-12.3 %)
  and under randperm on 2x2 (-1.1 [-1.6, -0.5] %). LAT is lower in seven cells (by 3.5 to 44.2 %) and 2.1 [+0.2, +4.1] % higher under
  tornado on 2x2.
* **Against `DeFT_B_T`:** THR +2.7 % under hotspot on 2x2, -18.6 % under tornado on 2x2 and +7.4 / +18.7 / +12.2 % under randperm;
  LAT -14.9 %, +23.1 % and -30.8 / -46.2 / -43.7 %. With the north VLs faulty under hotspot traffic (`DeFT_B_T` from part B2): THR
  +3.7 / +3.3 / +3.5 %, LAT -7.8 / -5.2 / -4.2 %.
* **Against the best reference** (of seven without faults, of the six DeFT variants with the north VLs faulty): THR +2.7 % under
  hotspot on 2x2, -18.6 % under tornado on 2x2 (`DeFT_B_T`) and -8.2 / +11.6 / +12.2 % under randperm (`RC`, `RC`, `DeFT_B_T`).
  With the north VLs faulty under hotspot traffic: THR +1.5 / +2.8 / +2.3 % and LAT -3.5 / -5.2 / -4.2 %. So the design is behind the
  best reference in THR in two of the eight cells, both on 2x2 (tornado and randperm), and ahead in six.

### The traffic models without faults, with the design (`report/summary.md`, section 5)
* **The six traffic models of round 25:** THR +4.9 [+4.6, +5.2] / +12.6 [+12.1, +13.1] / +11.2 [+10.7, +11.7] % against `DeFT_P` with its
  own tables and -0.8 [-1.0, -0.5] / -1.1 [-1.3, -0.8] / +3.9 [+3.6, +4.2] % against the best reference of seven (round 31, with
  `LaBFAR`: +4.9 / +12.6 / +11.2 and -0.7 / -1.1 / +3.9); LAT -22.9 / -28.0 / -29.5 % and -8.4 / -4.2 / -11.0 %.
* **Tornado, neighbour and randperm:** THR -1.2 [-1.4, -1.0] / +11.7 [+11.4, +12.0] / +11.1 [+10.6, +11.7] % against `DeFT_P_T` and -7.7
  [-8.0, -7.5] / +0.1 [-0.1, +0.3] / +3.7 [+3.5, +3.9] % against the best of seven (with `LaBFAR`: -1.4 / +11.6 / +11.0 and -7.9 / +0.1 /
  +3.6); LAT -21.3 / -35.7 / -31.6 % and -1.4 / -12.6 / -14.4 % (with `LaBFAR` the last was +10.4 / -12.6 / -14.3: the table for tornado
  traffic takes 23.4 % off the latency of the main row on 2x2).
* **Per traffic model** the design is behind the best of seven in THR in 9 of the 27 cells, the same nine as `LaBFAR`: on 2x2 under
  uniform (-1.4 %), localized (-7.6 %), movinghot (-3.5 %), tornado (-18.6 %) and randperm (-8.2 %), on 3x3 under chipperm (-17.1 %),
  movinghot (-1.8 %) and tornado (-11.6 %), on 4x4 under tornado (-5.7 %).

### Part C: equal router area (`report/summary.md`, section 6; 990 runs; tests 25 to 27 of Family 32)
* **The six traffic models, the design against the best of the six references with 7-flit interposer buffers:** THR -3.6 [-3.8,
  -3.4] / -4.2 [-4.8, -3.7] / -0.2 [-0.5, +0.1] % (against the best of the four of round 30, which have tables for uniform traffic:
  -3.5 / +3.2 / +1.3); LAT +0.8 [-1.5, +3.2] / +2.5 [+1.6, +3.3] / -0.1 [-0.9, +0.8] % (-0.7 / -1.6 / -2.4). The lead that the main row
  had on 3x3 and 4x4 at equal router area is gone.
* **What changes it is `DeFT_B_T_i7` under the chiplet patterns.** The table for the traffic gives `DeFT_B_i7` 68.5 / 52.9 / 109.6 %
  more throughput under chipperm and 14.5 / 37.1 / 54.6 % under chiptrans; it is the best of the six in all six cells. `DeFT_P_T_i7`
  gains 14.1 / 8.4 / 5.2 % under hotspot and does not become the best of the six there.
* **Per traffic model** the design is ahead in 9 of the 18 cells and behind in 9. Ahead: hotspot +1.8 / +1.4 / +1.5 %, chiptrans
  +1.0 / +0.2 / +0.2 %, uniform on 3x3 and 4x4 (+2.8 and +4.5 %), chipperm on 2x2 (+2.2 %). Behind: localized -12.7 / -5.5 / -2.1 %,
  movinghot -6.1 / -5.0 / -3.4 %, uniform on 2x2 (-6.9 %), chipperm on 3x3 and 4x4 (-17.6 and -1.6 %).

### Part D: loads up to 4 x Lsat (`report/summary.md`, section 7; 580 runs)
* **The six traffic models:** THR against `DeFT_P` with its own tables +4.9 / +12.6 / +11.2 % with nine loads (up to 2.4 x Lsat), +4.6 /
  +12.5 / +10.8 % with ten (3.0 x) and +4.6 / +12.0 / +10.4 % with eleven (4.0 x); against the best of seven -0.8 / -1.1 / +3.9, -1.1 /
  -1.0 / +3.9 and -1.4 / -0.8 / +3.9 %.
* **Tornado, neighbour and randperm:** against `DeFT_P_T` -1.2 / +11.7 / +11.1, -1.1 / +11.6 / +10.8 and -0.4 / +11.2 / +10.4 %; against
  the best of seven -7.7 / +0.1 / +3.7, -9.0 / -0.9 / +3.2 and -9.9 / -1.9 / +2.3 %. The move comes mostly from randperm (-8.2 / +11.6 /
  +12.2 % with nine loads, -12.9 / +5.1 / +7.8 % with eleven): the best reference gains more beyond 2.4 x Lsat than the design does.
* The best reference is chosen again for each highest load; no cell of a `_T` row is without its two loads.

### Parts B1 and B2: the fault patterns under hotspot traffic (`report/summary.md`, section 8; 9,360 runs: 9,090 on the patterns with seeds 151 and 152, 270 with the north VLs faulty and ten seeds)
* **What the table for hotspot traffic gives each row** (the 64 patterns of a size). `DeFT_P_T` against `DeFT_P`: THR +16.9 [+14.8,
  +19.2] / +10.9 [+9.2, +12.7] / +6.3 [+5.1, +7.4] %, LAT -50.7 / -48.7 / -41.5 %; the gain is smallest with half of the VLs faulty
  (+5.7 / +9.4 / +3.4 %). `DeFT_B_T` against `DeFT_B`: THR +0.6 [+0.2, +0.9] / +0.2 [-0.0, +0.5] / +0.1 [-0.1, +0.3] %, LAT -0.9 / -0.1 /
  +0.2 %; its table differs in a key that it reads in 52 / 64 / 64 of the 64 patterns. `LaBFAR_T` against `LaBFAR`: THR +0.6 [+0.2,
  +1.1] / +0.1 [-0.1, +0.3] / +0.1 [+0.1, +0.3] %, LAT -0.2 / -0.2 / -0.0 %; run in 64 / 37 / 32 patterns.
* **The design against `DeFT_P_T` under hotspot traffic:** THR +2.0 [+1.5, +2.5] / +6.7 [+5.7, +7.8] / +10.8 [+9.2, +12.4] %, LAT -4.2
  [-4.9, -3.5] / -17.4 [-20.4, -14.4] / -22.9 [-27.4, -18.2] %. It is ahead in THR by the point estimate in all twelve cells of share
  and size (+0.1 to +16.8 %; the interval includes zero in one, 2x2 at 1/2), and the lead grows with the size and falls with the
  share of faulty VLs.
* **Against the best variant of six under hotspot traffic:** THR +1.0 [+0.7, +1.4] / +2.0 [+1.6, +2.4] / +2.6 [+2.2, +3.0] %, LAT -3.2
  [-3.9, -2.5] / -5.6 [-6.5, -4.8] / -6.5 [-7.8, -5.2] % (against the best of the four with tables for uniform traffic: THR +2.7 / +2.6 /
  +3.0 %, LAT -9.3 / -7.2 / -7.2 %). Ahead in THR by the point estimate in eleven of the twelve cells (+1.2 to +3.3 %) and behind in
  one, 2x2 at 1/2: -0.3 [-0.8, +0.1] %. LAT is lower in all twelve (by 0.8 to 9.1 %).
* **With the north VL of every chiplet faulty under hotspot traffic** (ten seeds; Part E and part b2a): the design against
  `DeFT_P_T` THR +1.5 / +9.2 / +11.9 %, against `DeFT_B_T` +3.7 / +3.3 / +3.5 %, against the best of the six variants +1.5 / +2.8 / +2.3 %.

### What was stated in advance (`report/expect.md`; `FINDINGS.md`, "Compared with what was stated in advance")
Of the 94 ranges and statements of `PREREGISTRATION.md`, 80 are met and 14 are not. Not met: six on `LaBFAR_N` (the rule fails on
the latency on every size, where the throughput limit was expected to be the close one and 4x4 was expected inside both limits);
two on `LaBFAR_T` in Part E (tornado on 2x2 loses THR where a gain was stated; randperm on 2x2 gains 2.9 %); four on the fault
patterns under hotspot traffic (`DeFT_P_T` gains 6.3 % on 4x4 where 10 to 30 % was stated; the lead of the design shrinks by more
than 2 points in three of the 24 comparisons, LAT on 2x2); two on the loads up to 4 x Lsat (tornado, neighbour and randperm against
the best of seven move by 2.2 and 2.0 points on 2x2 and 3x3). The equal-router-area result came out as stated.

### Limits (`FINDINGS.md`, "Limits")
* The design rule reads the latency at one load, the Lsat of `DeFT_P` with the table for uniform traffic, which is not measured
  again for a new row. `LaBFAR_N` loses most at that load: pooled as in the rule LAT is +1.5 / +0.6 / +0.3 % at 0.8 x Lsat and +12.6 /
  +4.5 / +2.6 % at 1.0 x Lsat.
* Under the fault patterns there are two seeds and two traffic models (uniform and hotspot); the unit of a test is the pattern, 16 per
  share and size. A table for the traffic under faults exists for hotspot only.
* `LaBFAR_N` on 2x2 reads a table file that is written from the rule: the bias term of that configuration has no other source, and
  no option was added. `near` is one rule (ties to the lowest VL id, no balancing); no other rule was tried.
* One of the 192 tables is the best assignment at the generator's time limit, within 0.023 % of the bound; only `DeFT_B_T` reads the
  part concerned.
* A `_T` row exists only where its table differs in a key with demand that the row reads; elsewhere it is the existing row by
  construction. "Its own table" is the table of DeFT's generator for the traffic of the cell, not the best table there is, and the
  `_T` rows are given the traffic matrix under test.
* The best reference is chosen after the results, per pattern or scenario, traffic model and metric, in favour of the references.
* Not examined: why the table for tornado traffic costs the main row throughput on 2x2, why `LaBFAR_N` loses more where the rule
  moves fewer routers, and (from round 31) why the main row is behind `DeFT_B_T` under tornado and under chipperm on 3x3.
* Only Family 32 is tested; everything else is descriptive and unadjusted. `report/expect.md` and `report/extra.md` were written
  after the runs with the north VLs faulty had been looked at (`DECISIONS.md`). The paper is not changed in this round.

Start with `results_v32_tables/FINDINGS.md` (the answer in short, the ten answers, what was stated in advance, the limits). Every
table of the report is in `results_v32_tables/report/summary.md`; Family 32 a second time in `report/family_check.md`, what was
stated in advance next to the results in `report/expect.md`, the two additions in `report/more.md`, the latency at every load in
`report/extra.md`, and the tables for the paper in `results_v32_tables/paper_data/` (`paper_data/README.md` lists them).
