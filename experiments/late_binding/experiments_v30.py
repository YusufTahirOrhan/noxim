"""v30 (results_v30_grid/): one load grid. The fault runs of rounds 26 to 29 and the references with 7-flit interposer buffers on the nine
loads of the ladder, the references of equal area under faults, and two loads beyond the ladder. No simulator option is added and no
source file of the simulator is touched; no row is changed and nothing is retuned.

Stages (python3 experiments_v30.py STAGE [nproc] [extra]):
  regress    A0: the 84-configuration set, bin/noxim with every option absent and explicitly off, against the 1bc919f build
             (~/lbbin/noxim_1bc919f, made by build_ref.sh) and the e7569b1 build -> regression.md
  a1_reuse   A1: 372 runs of rounds 25, 26, 28 and 29 made again and compared with the rows of their per-run files -> reuse_check.md
  a2_loads   A2: the nine-load ladder of every fault cell of round 26 and two loads beyond the ladders of rounds 25 and 29
             -> load_points_v30.json, load_points_v30.md (and the traffic tables of the new loads)
  a3_drain   A3: all-pairs drain tests of the four DeFT variants with 7-flit interposer buffers on mask 1 of every (size, rate)
             -> drain_v30.csv
  t_timing   timing runs (runs of the designs, kept) and the 80 h rule -> runtime_estimate.md, drops.json
  rule LABEL the time rule at the end of a part: what was dropped is taken back if it fits -> time_rule.md, drops.json
  <part>_eval, <part>_check, <part>_csv   the runs of a part, the integrity of its raw folder, its per-run CSV (raw outputs deleted):
      b    DeFT_P, DeFT_B, DeFT_Dis, DeFT_Ran, the main row: the five new loads of the 384 fault cells  -> fault_grid_runs.csv
      c    X_i7 without faults: loads 1, 3, 5, 7, 9 of the ladders of round 25, seeds 121-130           -> ipos7_grid_runs.csv
      d    3.0 and 4.0 x Lsat on the scenarios of rounds 25 and 29                                      -> beyond_runs.csv
      e1a  DeFT_P_i7, DeFT_B_i7 on the masks of the rates 1/16 and 4/16, nine loads                     -> ipos7_fault_runs.csv
      e1b  the same on the masks of the rates 2/16 and 8/16                                             -> ipos7_fault_runs.csv
      e2   DeFT_Dis_i7, DeFT_Ran_i7 on the masks of the rates 4/16 and 8/16, nine loads                 -> ipos7_fault_runs.csv
      f1   CI_heurLA_O_LF: the five new loads of the 384 fault cells                                    -> fault_grid_runs.csv
      f2   EB_best: the five new loads of the 192 cells of the rates 1/16 and 4/16                      -> early_fault_grid_runs.csv
      f3   LB_noVLrep: the five new loads of the 384 fault cells                                        -> novlrep_grid_runs.csv
      e3   DeFT_Dis_i7, DeFT_Ran_i7 on the masks of the rates 1/16 and 2/16, nine loads                 -> ipos7_fault_runs.csv
Rows are built by the code of the round that defined them (experiments_v25.row_args, experiments_v28_eval.row_args,
experiments_v29_rows.row_args); the two new rows DeFT_Dis_i7 and DeFT_Ran_i7 are the rows of round 26 with -buffer_ipos 7. Raw outputs
under ~/lbraw/v30/<stage> until the stage that writes the CSV. A part that shares its CSV with another part adds its rows to the file.
"""
import csv
import glob
import json
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from runner import BIN, common_args, run_jobs  # noqa: E402
import experiments_v5 as E5  # noqa: E402
import experiments_v10 as E10  # noqa: E402
import experiments_v19 as E19  # noqa: E402
import experiments_v23 as X23  # noqa: E402
import experiments_v24 as X24  # noqa: E402
import experiments_v25 as X25  # noqa: E402
import experiments_v25_eval as EV25  # noqa: E402
import experiments_v26 as X26  # noqa: E402
import experiments_v26_eval as EV26  # noqa: E402
import experiments_v28_eval as EV28  # noqa: E402
import experiments_v29 as X29  # noqa: E402
import experiments_v29_rows as R  # noqa: E402
import make_eval_csv as MK  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'results_v30_grid')
RAW = os.path.join(os.path.expanduser('~'), 'lbraw', 'v30')
REF_COMMIT = '1bc919f'
REF_BIN = os.path.join(os.path.expanduser('~'), 'lbbin', 'noxim_1bc919f')     # the last commit of round 29
OLD_BIN = os.path.join(os.path.expanduser('~'), 'lbbin', 'noxim_e7569b1')     # the reference of the v29 regression
SIZES = ['2x2', '3x3', '4x4']
NL = chr(10)
MAIN, SECOND = X25.MAIN, X25.SECOND
REFS = X26.REFS                                # DeFT_P, DeFT_B, DeFT_Dis, DeFT_Ran
PATTERNS = EV26.PATTERNS                       # uniform, hotspot
MULTS9 = tuple(X25.MULTS9)
BEYOND = (3.0, 4.0)
OLD_IDX = (1, 3, 5, 7)                         # 0.5, 1.0, 1.4, 2.0 x Lsat: the four loads of the fault runs and of C2 of round 29
NEW_IDX = (0, 2, 4, 6, 8)                      # 0.2, 0.8, 1.2, 1.6, 2.4 x Lsat
SEEDS_26 = (151, 152)
SEEDS_25 = tuple(range(121, 131))
SEEDS_29 = tuple(range(181, 191))
I7_PB = ['DeFT_P_i7', 'DeFT_B_i7']
I7_DR = ['DeFT_Dis_i7', 'DeFT_Ran_i7']
C_ROWS = ['DeFT_P_i7', 'DeFT_B_i7', 'MTR_i7', 'RC_i7']
D_ROWS_FF = ['DeFT_P', 'DeFT_B', 'MTR', 'RC', 'XY_SP', MAIN]
D_ROWS_FAULT = [MAIN, 'DeFT_P', 'DeFT_B', 'DeFT_Dis', 'DeFT_Ran']
LP_FILE = os.path.join(RES, 'load_points_v30.json')
DROPS = os.path.join(RES, 'drops.json')
T0 = os.path.join(RAW, 't_start.txt')
LIMIT_H = 80.0
COLS25 = list(R.V25_COLS)                                                       # the columns of eval_runs.csv, fault_rate_runs.csv, ipos7_runs.csv
COLS28 = MK.COLS + ['vl_max_down', 'vl_max_up'] + list(EV28.EXTRA_FIELDS)      # the columns of fault_runs.csv and novlrep_runs.csv of round 28
job, lkey = X24.job, X24.lkey
EXPLICIT_OFF = X29.EXPLICIT_OFF


def raw(stage):
    return os.path.join(RAW, stage)


WIDTH_FILE = os.path.join(RAW, 'width.txt')


def width(default):
    try:
        return max(1, int(open(WIDTH_FILE).read().split()[0]))
    except Exception:
        return default


def wmd(name, L):
    path = os.path.join(RES, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline=NL).write(NL.join(L) + NL)
    print(NL.join(L))


def run_seg(js, out, nproc, timeout, seg=384):
    """run_jobs in segments, each with the number of processes that ~/lbraw/v30/width.txt gives at that moment."""
    res = {}
    for k in range(0, len(js), seg):
        w = width(nproc)
        print('%s runs %d-%d of %d with %d processes' % (time.strftime('%H:%M:%S'), k + 1, min(k + seg, len(js)), len(js), w), flush=True)
        res.update(run_jobs(js[k:k + seg], out, nproc=w, timeout=timeout))
    return res


# =====================================================================================================================
# Rows
# =====================================================================================================================
_ARGS = {}


def row_args(size, row):
    """Noxim arguments of a row, without the pipe depth and -traffic_rng (job() adds both). Built once per (size, row)."""
    if (size, row) not in _ARGS:
        if row in I7_DR:                       # the two new rows of this round
            a = X25.row_args(size, row[:-3]) + R.DEPTH['i7']
        elif row in ('EB_best', 'LB_noVLrep'):  # round 28, Parts D and E
            a = EV28.row_args(size, row)
        elif R.depth_row(row):                 # X_i7 of round 29
            a = R.row_args(size, row)
        else:
            a = X25.row_args(size, row)        # rounds 25 and 26
        _ARGS[(size, row)] = list(a)
    return list(_ARGS[(size, row)])


# =====================================================================================================================
# A0: regression
# =====================================================================================================================
def regress(nproc):
    import check_stats_regression as CSR
    from multiprocessing import Pool
    import subprocess
    out = raw('regress')
    os.makedirs(out, exist_ok=True)
    cf = list(CSR.configs())
    for size in SIZES:
        mm = E10.methods(size)
        r = E10.LP5['%s__uniform__%s' % (size, E5.FREE[size])]['eval'][3]
        for v in E10.NEW:
            n, a = E5.job('x', size, v, mm[v], 'uniform', E5.FREE[size], r, 7, E10.lut(size, v, 'uniform'))
            cf.append(('%s__%s' % (v, size), a))
    new = os.path.join(BIN, 'noxim')
    tags = [('ref', REF_BIN, []), ('old', OLD_BIN, []), ('new', new, []), ('explicit', new, EXPLICIT_OFF)]
    jobs = [((t, b, ex, n, a), out) for t, b, ex in tags for n, a in cf]
    with Pool(nproc) as pool:
        pool.map(E10._run_tagged, jobs, chunksize=1)
    ok, diffs = {t: 0 for t, _, _ in tags[1:]}, []
    for n, _ in cf:
        base = os.path.join(out, 'ref__%s.json' % n)
        for t, _, _ in tags[1:]:
            f = os.path.join(out, '%s__%s.json' % (t, n))
            if os.path.exists(base) and os.path.exists(f) and open(base, 'rb').read() == open(f, 'rb').read():
                ok[t] += 1
            else:
                diffs.append('- %s differs: %s' % (t, n))
    md = {t: E19.md5(b) for t, b, _ in tags[:3]}
    root = os.path.join(HERE, '..', '..')
    changed = subprocess.run(['git', '-C', root, 'diff', '--name-only', REF_COMMIT, '--', 'src', 'bin/Makefile'], capture_output=True, text=True).stdout.split()
    L = ['# A0: regression before round 30 (experiments_v30.py regress)', '',
         'Reference: the %s build (the last commit of round 29), exported with `git archive` and built in a separate tree by `build_ref.sh`, md5 %s.' % (REF_COMMIT, md['ref']),
         'Binary under test `bin/noxim`: md5 %s (%s the reference build). The e7569b1 build (round 28, the reference of the v29 regression): md5 %s.' % (
             md['new'], 'the same file as' if md['new'] == md['ref'] else '**not the same file as**', md['old']),
         'Configurations: %d = the 84-configuration set of v14-v29. Comparison: the whole stats JSON file, byte by byte, against the %s build.' % (len(cf), REF_COMMIT), '',
         '* e7569b1 build: **%d / %d byte-identical**.' % (ok['old'], len(cf)),
         '* `bin/noxim`, options absent: **%d / %d byte-identical**.' % (ok['new'], len(cf)),
         '* `bin/noxim`, `%s` given: **%d / %d byte-identical**.' % (' '.join(EXPLICIT_OFF), ok['explicit'], len(cf)), ''] + (diffs or ['No differences.'])
    L += ['', 'Simulator sources against %s when this file was written (`git diff --name-only %s -- src bin/Makefile`): %s. This round adds no option and' % (
        REF_COMMIT, REF_COMMIT, 'no difference' if not changed else 'changed: ' + ', '.join(changed)), 'changes no source file of the simulator.']
    wmd('regression.md', L)
    if not diffs:
        shutil.rmtree(out)
    return not diffs


# =====================================================================================================================
# A2: loads
# =====================================================================================================================
def grid_load(mult, lsat, grid):
    return round(max(grid, round(mult * lsat / grid) * grid), 4)


def ladder9(lsat, grid):
    """The nine-load ladder by the rule of round 25 (experiments_v25.points)."""
    ev = []
    for mult in MULTS9:
        x = grid_load(mult, lsat, grid)
        if ev and x <= ev[-1]:
            x = round(ev[-1] + grid, 4)
        ev.append(x)
    return ev


def beyond_loads(lsat, grid, last):
    out = []
    for mult in BEYOND:
        x = grid_load(mult, lsat, grid)
        if x <= (out[-1] if out else last):
            x = round((out[-1] if out else last) + grid, 4)
        out.append(x)
    return out


def beyond_cells():
    """[(source, size, pattern, mask)]: the 24 cells of round 25 that eval_runs.csv uses and the 9 cells of round 29."""
    cs = [('v25', z, p, m) for z in SIZES for p, m in X25.scenarios(z)]
    return cs + [('v29', z, p, m) for z in SIZES for p, m in R.new_scenarios(z)]


def loads():
    P26, P25, P29 = EV26.lpf(), X25.lp(), R.lp()
    fault, bad, new_pairs = {}, [], 0
    for e, p in EV26.cells():
        k = EV26.key(e['size'], p, e['mask'])
        c = P26[k]
        ev = ladder9(c['lsat'], c['grid'])
        if [ev[i] for i in OLD_IDX] != c['eval'] or len(set(ev)) != 9:
            bad.append('%s: stored %s, ladder %s' % (k, c['eval'], ev))
        fault[k] = dict(size=e['size'], rate=e['rate'], index=e['index'], mask=e['mask'], pattern=p, lsat=c['lsat'], grid=c['grid'], eval=ev,
                        new=[ev[i] for i in NEW_IDX])
        new_pairs += len(NEW_IDX)
    beyond = {}
    for src, z, p, m in beyond_cells():
        c = (P25 if src == 'v25' else P29)[lkey(z, p, m)]
        if ladder9(c['lsat'], c['grid']) != c['eval']:
            bad.append('%s: the stored ladder %s is not the ladder of the rule %s' % (lkey(z, p, m), c['eval'], ladder9(c['lsat'], c['grid'])))
        beyond[lkey(z, p, m)] = dict(source=src, size=z, pattern=p, mask=m, lsat=c['lsat'], grid=c['grid'], eval=list(c['eval']),
                                     beyond=beyond_loads(c['lsat'], c['grid'], c['eval'][-1]))
    L = ['# Load points of v30 (experiments_v30.py a2_loads)', '',
         'No ladder is measured in this round: every load is computed from an Lsat and a grid that an earlier round stored.', '',
         '## The nine loads of the fault cells of round 26', '',
         'For each of the %d cells (mask, traffic) of `results_v26_faults/load_points_v26.json`: the nine-load ladder by the rule of round 25 from the stored `lsat` and' % len(fault),
         '`grid` (for the multiples 0.2, 0.5, 0.8, 1.0, 1.2, 1.4, 1.6, 2.0, 2.4: `round(max(grid, round(m * lsat / grid) * grid), 4)`, raised by one grid step if it is',
         'not above the load before it). Check: the loads 2, 4, 6 and 8 of this ladder are the four stored loads of the cell.', '',
         '**Cells: %d; cells in which the check fails: %d; new (cell, load) pairs: %d (%d per cell).**' % (len(fault), len(bad), new_pairs, len(NEW_IDX)), '']
    if bad:
        L += ['Failures:', ''] + ['* ' + b for b in bad] + ['']
        wmd('load_points_v30.md', L)
        return False
    raised = sum(1 for c in fault.values() if c['eval'] != [grid_load(m, c['lsat'], c['grid']) for m in MULTS9])
    L += ['Cells in which a load was raised by a grid step because it was not above the load before it: %d.' % raised, '',
          '| size | rate | cells | Lsat (mean, range) | cells on the 0.0001 grid | the lowest new load (0.2 x Lsat): range | the highest new load (2.4 x Lsat): range |', '|---|---|---|---|---|---|---|']
    for z in SIZES:
        for r in X26.RATES:
            cs = [c for c in fault.values() if c['size'] == z and c['rate'] == X26.rate_name(r)]
            ls = [c['lsat'] for c in cs]
            L.append('| %s | %s | %d | %.4f (%.4f-%.4f) | %d | %.4f-%.4f | %.4f-%.4f |' % (
                z, X26.rate_name(r), len(cs), sum(ls) / len(ls), min(ls), max(ls), sum(1 for c in cs if c['grid'] == E5.FINE),
                min(c['eval'][0] for c in cs), max(c['eval'][0] for c in cs), min(c['eval'][8] for c in cs), max(c['eval'][8] for c in cs)))
    L += ['', 'The ladder of every cell is in `load_points_v30.json` (`fault`: `eval` = the nine loads, `new` = the five that this round runs).', '',
          '## Two loads beyond the ladder (Part D)', '',
          'For the 24 cells of `results_v25_confirm/load_points_v25.json` that `eval_runs.csv` uses and the 9 cells of `results_v29_review/load_points_v29.json`: 3.0 and',
          '4.0 x Lsat, rounded to the grid of the cell by the same expression. Check: the stored ladder of each cell is the ladder of the rule.', '',
          '| size | scenario | from | grid | Lsat | the ninth load (2.4 x Lsat) | 3.0 x Lsat | 4.0 x Lsat | offered at 4.0 x Lsat (flits/node/cycle) |', '|---|---|---|---|---|---|---|---|---|']
    for k, c in beyond.items():
        L.append('| %s | %s | %s | %s | %s | %s | %s | %s | %.3f |' % (c['size'], X25.sname(c['size'], c['pattern'], c['mask']), 'round 25' if c['source'] == 'v25' else 'round 29',
                                                                 c['grid'], c['lsat'], c['eval'][-1], c['beyond'][0], c['beyond'][1], 8 * c['beyond'][1]))
    # traffic tables of the new loads, by the function that made the old ones
    n_tab = 0
    for c in fault.values():
        E5.gen_tables(c['size'], c['pattern'], c['eval'])
        n_tab += len(NEW_IDX)
    for c in beyond.values():
        E5.gen_tables(c['size'], c['pattern'], c['beyond'])
    tabs = {(c['size'], c['pattern'], r) for c in fault.values() for r in c['new']} | {(c['size'], c['pattern'], r) for c in beyond.values() for r in c['beyond']}
    miss = [t for t in tabs if not os.path.exists(os.path.join(HERE, E5.tdir(t[0]), '%s_%.4f.txt' % (t[1], t[2])))]
    L += ['', 'Traffic tables of the new loads (`experiments_v5.gen_tables`, which calls `gen_traffic.py` as in every round; a table depends on the size, the pattern and',
          'the rate, not on the mask): %d distinct (size, pattern, rate); missing after the generation: %d.' % (len(tabs), len(miss))]
    json.dump(dict(note='fault: the cells of results_v26_faults/load_points_v26.json with the nine-load ladder (eval) and the five loads that round 30 adds (new). '
                        'beyond: the cells of rounds 25 and 29 with their stored ladder (eval) and the loads at 3.0 and 4.0 x Lsat (beyond).',
                   mults9=list(MULTS9), beyond_mults=list(BEYOND), fault=fault, beyond=beyond), open(LP_FILE, 'w'), indent=1)
    wmd('load_points_v30.md', L)
    return not miss


def lp():
    return json.load(open(LP_FILE))


# =====================================================================================================================
# A1: reuse check
# =====================================================================================================================
def reuse(nproc):
    P25, P26, P29 = X25.lp(), EV26.lpf(), R.lp()
    out = raw('reuse')
    first = [e for e in X26.part_b() if e['index'] == 1]
    parts = []
    js = []
    for e in first:
        z, m = e['size'], e['mask']
        for p in PATTERNS:
            lad = P26[EV26.key(z, p, m)]['eval']
            E5.gen_tables(z, p, lad)
            for row in X26.ROWS:
                js += [job('r26', z, row, X26.row_args(z, row), 2, p, m, lad[i], 151) for i in (1, 3)]
    parts.append(('26', 'r26', js, os.path.join(X26.RES, 'fault_rate_runs.csv'), EV25.to_csv,
                  'round 26, `fault_rate_runs.csv`: the six rows on mask 1 of every (size, rate), uniform and hotspot traffic, at 1.0 and 2.0 x Lsat of the mask, seed 151'))
    js = []
    for z in SIZES:
        for p in ('hotspot', 'chiptrans'):
            m = E5.FREE[z]
            r = P25[lkey(z, p, m)]['eval'][8]
            E5.gen_tables(z, p, [r])
            for row in (MAIN, 'DeFT_P', 'MTR'):
                js += [job('r25', z, row, X25.row_args(z, row), 2, p, m, r, s) for s in (121, 122)]
    parts.append(('25', 'r25', js, os.path.join(X25.RES, 'eval_runs.csv'), EV25.to_csv,
                  'round 25, `eval_runs.csv`: the main row, DeFT_P and MTR on hotspot and chiptrans traffic, three sizes, at 2.4 x Lsat, seeds 121 and 122'))
    v25cols = lambda d, o: R.to_csv(d, o, cols=R.V25_COLS)  # noqa: E731
    js = []
    for z in SIZES:
        for p in ('uniform', 'hotspot'):
            m = E5.FREE[z]
            r = P25[lkey(z, p, m)]['eval'][3]
            E5.gen_tables(z, p, [r])
            for row in ('DeFT_P_i7', 'RC_i7'):
                js += [job('r29i', z, row, R.row_args(z, row), 2, p, m, r, s) for s in (121, 122)]
    parts.append(('29, C2', 'r29i', js, os.path.join(X29.RES, 'ipos7_runs.csv'), v25cols,
                  'round 29, `ipos7_runs.csv`: `DeFT_P_i7` and `RC_i7` on uniform and hotspot traffic, three sizes, at 1.0 x Lsat, seeds 121 and 122'))
    js = []
    for z in SIZES:
        m = E5.FREE[z]
        r = P29[lkey(z, 'tornado', m)]['eval'][8]
        E5.gen_tables(z, 'tornado', [r])
        for row in (MAIN, 'DeFT_P'):
            js.append(job('r29h', z, row, R.row_args(z, row), 2, 'tornado', m, r, 181))
    parts.append(('29, B1', 'r29h', js, os.path.join(X29.RES, 'heldout_runs.csv'), v25cols,
                  'round 29, `heldout_runs.csv`: the main row and DeFT_P on tornado traffic, three sizes, at 2.4 x Lsat, seed 181'))
    js = []
    for e in first:
        z, m = e['size'], e['mask']
        r = P26[EV26.key(z, 'uniform', m)]['eval'][1]
        if e['rate'] in EV28.D_RATES:
            js.append(job('r28e', z, 'EB_best', EV28.row_args(z, 'EB_best'), 2, 'uniform', m, r, 151))
    parts.append(('28, D', 'r28e', js, os.path.join(EV28.RES, 'fault_runs.csv'), EV28.to_csv,
                  'round 28, `fault_runs.csv`: `EB_best` on mask 1 of every (size, rate) it has (the rates 1/16 and 4/16), uniform traffic, at 1.0 x Lsat, seed 151'))
    js = []
    for e in first:
        z, m = e['size'], e['mask']
        r = P26[EV26.key(z, 'uniform', m)]['eval'][1]
        js.append(job('r28n', z, 'LB_noVLrep', EV28.row_args(z, 'LB_noVLrep'), 2, 'uniform', m, r, 151))
    parts.append(('28, E', 'r28n', js, os.path.join(EV28.RES, 'novlrep_runs.csv'), EV28.to_csv,
                  'round 28, `novlrep_runs.csv`: `LB_noVLrep` on mask 1 of every (size, rate) (four rates), uniform traffic, at 1.0 x Lsat, seed 151'))
    alljobs = [j for _, _, js, _, _, _ in parts for j in js]
    print('reuse jobs: %d' % len(alljobs), flush=True)
    run_jobs(alljobs, out, nproc=width(nproc), timeout=14400)
    L = ['# A1: the runs of earlier rounds are reproduced by the build of this round (experiments_v30.py a1_reuse)', '',
         'Every new run of this round is put next to runs of an earlier round at other loads. So runs of those rounds are made again with `bin/noxim` as it is now',
         '(md5 %s) and the row definitions of their round, and compared with the rows of the per-run file: every column of that file, as text' % E19.md5(os.path.join(BIN, 'noxim')),
         '(accepted throughput, mean latency, P99, injected and received packets, dead-end events, the VL counters and the counters of the selection).', '',
         '| per-run file | runs made again | found in the file | identical in every column |', '|---|---|---|---|']
    ok, total, same_all, diffs = True, 0, 0, []
    for rnd, stage, js, path, tocsv, what in parts:
        sub = os.path.join(out, 'csv_' + stage)
        os.makedirs(sub, exist_ok=True)
        for n, _ in js:
            src, dst = os.path.join(out, n + '.json'), os.path.join(sub, n + '.json')
            if os.path.exists(src) and not os.path.exists(dst):
                shutil.copy(src, dst)
        tmp = os.path.join(RAW, 'reuse_%s.csv' % stage)
        tocsv(sub, tmp)
        old = {(r['variant'], r['pattern'], r['mask'], r['rate'], r['seed']): r for r in csv.DictReader(open(path))}
        new = list(csv.DictReader(open(tmp)))
        found = same = 0
        for r in new:
            o = old.get((r['variant'], r['pattern'], r['mask'], r['rate'], r['seed']))
            if o is None:
                diffs.append('%s %s %s %s s%s: no such row in the file' % (r['variant'], r['pattern'], r['mask'], r['rate'], r['seed']))
                continue
            found += 1
            d = [c for c in o if o[c] != r.get(c)]
            if d:
                diffs.append('%s %s %s %s s%s: %s' % (r['variant'], r['pattern'], r['mask'], r['rate'], r['seed'],
                                                     '; '.join('%s %s -> %s' % (c, o[c], r.get(c)) for c in d[:8])))
            else:
                same += 1
        L.append('| %s | %d | %d | %d |' % (what, len(js), found, same))
        total += len(js)
        same_all += same
        ok = ok and len(new) == len(js) and same == len(js)
        os.remove(tmp)
    L += ['', '**%d / %d runs identical in every column.**' % (same_all, total)]
    if diffs:
        L += ['', 'Different:', ''] + ['* ' + d for d in diffs[:80]]
    wmd('reuse_check.md', L)
    if ok:
        shutil.rmtree(out)
    return ok


# =====================================================================================================================
# A3: drain tests
# =====================================================================================================================
def drain_jobs():
    js = []
    for e in X26.part_b():
        if e['index'] != 1:
            continue
        z, m = e['size'], e['mask']
        for row in I7_DR + I7_PB:
            a = common_args(1, m, hardcoded=E5.REL + '%s/allpairs_burst.txt' % E5.tdir(z), lut=X23.lut23(z, m)) + E5.size_args(z) + \
                row_args(z, row) + X23.pipe(2) + X24.TRNG + (E10.DRAIN_ALLPAIRS_2X2 if z == '2x2' else E10.DRAIN_ALLPAIRS)
            js.append(('allpairs__%s-p2__%s-%s-%02d-%s__s1' % (row, z, EV26.rtag(e), e['index'], m), a))
    return js


def drain(nproc):
    js = drain_jobs()
    print('drain jobs: %d' % len(js), flush=True)
    res = run_jobs(js, raw('drain'), nproc=width(nproc), timeout=14400)
    fails = E19.drain_report(res, os.path.join(RES, 'drain_v30.csv'))
    print('drain tests: %d, failures %d' % (len(js), fails), flush=True)
    if not fails:
        shutil.rmtree(raw('drain'))
    return not fails


# =====================================================================================================================
# The designs
# =====================================================================================================================
def entries(rates=None, sizes=SIZES, index=None):
    return [e for e in X26.part_b() if (rates is None or e['rate'] in rates) and e['size'] in sizes and (index is None or e['index'] <= index)]


def fault_jobs(stage, rows, ents, idx, seeds=SEEDS_26):
    P = lp()['fault']
    js = []
    for e in ents:
        z, m = e['size'], e['mask']
        for p in PATTERNS:
            lad = P[EV26.key(z, p, m)]['eval']
            for row in rows:
                a = row_args(z, row)
                for i in idx:
                    js += [job(stage, z, row, a, 2, p, m, lad[i], s) for s in seeds]
    return js


def b_jobs(seeds=SEEDS_26, idx=NEW_IDX, sizes=SIZES, index=None):
    return fault_jobs('fgrid', REFS + [MAIN], entries(sizes=sizes, index=index), idx, seeds)


def c_jobs(seeds=SEEDS_25, idx=NEW_IDX, sizes=SIZES, index=None):
    P = X25.lp()
    js = []
    for row in C_ROWS:
        for z in sizes:
            a = row_args(z, row)
            for p, m in R.ff_scenarios(z):
                lad = P[lkey(z, p, m)]['eval']
                for i in idx:
                    js += [job('i7grid', z, row, a, 2, p, m, lad[i], s) for s in seeds]
    return js


def d_jobs(seeds=None, idx=(0, 1), sizes=SIZES, index=None, sources=('v25', 'v29')):
    P = lp()['beyond']
    js = []
    for z in sizes:
        for src, zz, p, m in beyond_cells():
            if zz != z or src not in sources:
                continue
            rows = D_ROWS_FAULT if X25.faulty(m) else D_ROWS_FF
            ss = seeds if seeds is not None else (SEEDS_25 if src == 'v25' else SEEDS_29)
            for row in rows:
                a = row_args(z, row)
                for i in idx:
                    js += [job('beyond', z, row, a, 2, p, m, P[lkey(z, p, m)]['beyond'][i], s) for s in ss]
    return js


def e_jobs(stage, rows, rates):
    def f(seeds=SEEDS_26, idx=range(9), sizes=SIZES, index=None):
        return fault_jobs(stage, rows, entries(rates, sizes, index), idx, seeds)
    return f


def f1_jobs(seeds=SEEDS_26, idx=NEW_IDX, sizes=SIZES, index=None):
    return fault_jobs('fgrid_o', [SECOND], entries(sizes=sizes, index=index), idx, seeds)


def f2_jobs(seeds=SEEDS_26, idx=NEW_IDX, sizes=SIZES, index=None):
    return fault_jobs('egrid', ['EB_best'], entries(EV28.D_RATES, sizes, index), idx, seeds)


def f3_jobs(seeds=SEEDS_26, idx=NEW_IDX, sizes=SIZES, index=None):
    return fault_jobs('ngrid', ['LB_noVLrep'], entries(sizes=sizes, index=index), idx, seeds)


ORDER = ['b', 'c', 'd', 'e1a', 'e1b', 'e2', 'f1', 'f2', 'f3', 'e3']          # the order of work = the order of priority
PARTS = {      # part: (raw folder, per-run CSV, jobs, columns, timing kind, text)
    'b': ('fgrid', 'fault_grid_runs.csv', b_jobs, COLS25, 'FB', 'Part B'),
    'c': ('i7grid', 'ipos7_grid_runs.csv', c_jobs, COLS25, 'C', 'Part C'),
    'd': ('beyond', 'beyond_runs.csv', d_jobs, COLS25, 'D', 'Part D'),
    'e1a': ('i7fault_a', 'ipos7_fault_runs.csv', e_jobs('i7fault_a', I7_PB, ('1/16', '4/16')), COLS25, 'E', 'E1, the rates 1/16 and 4/16'),
    'e1b': ('i7fault_b', 'ipos7_fault_runs.csv', e_jobs('i7fault_b', I7_PB, ('2/16', '8/16')), COLS25, 'E', 'E1, the rates 2/16 and 8/16'),
    'e2': ('i7fault_2', 'ipos7_fault_runs.csv', e_jobs('i7fault_2', I7_DR, ('4/16', '8/16')), COLS25, 'E', 'E2'),
    'f1': ('fgrid_o', 'fault_grid_runs.csv', f1_jobs, COLS25, 'FB', 'F1'),
    'f2': ('egrid', 'early_fault_grid_runs.csv', f2_jobs, COLS28, 'FB', 'F2'),
    'f3': ('ngrid', 'novlrep_grid_runs.csv', f3_jobs, COLS28, 'FB', 'F3'),
    'e3': ('i7fault_3', 'ipos7_fault_runs.csv', e_jobs('i7fault_3', I7_DR, ('1/16', '2/16')), COLS25, 'E', 'E3'),
}
DROP_ORDER = ['e3', 'f3', 'f2', 'f1', 'e2', 'e1b']                           # from the end of the order of work; b, c, d and e1a are never dropped
NEVER = ('b', 'c', 'd', 'e1a')


def drops():
    return json.load(open(DROPS))['dropped'] if os.path.exists(DROPS) else []


def jkey(name):
    """The key of a run in a per-run CSV, from its name."""
    _, v, p, m, rate, seed = name.split('__')
    return (v, p, m, repr(float(rate)), seed[1:])


def csv_keys(path):
    if not os.path.exists(path):
        return set()
    return {(r['variant'], r['pattern'], r['mask'], r['rate'], r['seed']) for r in csv.DictReader(open(path))}


def part_done(part):
    rawf, fn, jobs, _, _, _ = PARTS[part]
    if os.path.isdir(raw(rawf)):
        return False
    have = csv_keys(os.path.join(RES, fn))
    return all(jkey(n) in have for n, _ in jobs())


def part_eval(part, nproc):
    rawf, fn, jobs, _, _, _ = PARTS[part]
    if part in drops():
        print('%s: dropped by the time rule' % part)
        return True
    if part_done(part):
        print('%s: done' % part)
        return True
    js = jobs()
    print('%s jobs: %d' % (part, len(js)), flush=True)
    t = time.time()
    res = run_seg(js, raw(rawf), nproc, 14400)
    miss = sum(1 for v in res.values() if v is None)
    print('done in %.0f s; missing outputs: %d' % (time.time() - t, miss), flush=True)
    return miss == 0


def part_check(part):
    rawf, fn, jobs, _, _, _ = PARTS[part]
    if part in drops() or part_done(part):
        return True
    return E19.check_raw(raw(rawf), jobs(), 'eval')


def sort_key(r):
    return (r['variant'], r['pattern'], r['mask'], '%.4f' % float(r['rate']), int(r['seed']))


def part_csv(part):
    rawf, fn, jobs, cols, _, _ = PARTS[part]
    if part in drops() or part_done(part):
        return True
    js = jobs()
    out = os.path.join(RES, fn)
    full = os.path.join(RAW, '%s.%s.full' % (fn, part))
    n = R.to_csv(raw(rawf), full)                          # with every counter, for the checks below
    rows = list(csv.DictReader(open(full)))
    dead = sum(int(r['dead_ends']) for r in rows)
    eb = [r for r in rows if r['variant'].startswith('EB')]
    multi = sum(int(r['hops_chip_multi'] or 0) + int(r['hops_ipos_multi'] or 0) for r in eb)
    want = {jkey(nm) for nm, _ in js}
    have = {(r['variant'], r['pattern'], r['mask'], r['rate'], r['seed']) for r in rows}
    print('%s: %d rows of %d; not in the job list %d; dead-end events %d; hops of EB rows that offer more than one output %d' % (
        part, len(want & have), len(js), len(have - want), dead, multi), flush=True)
    ok = have == want and n == len(js) and dead == 0 and multi == 0
    if ok:
        old = list(csv.DictReader(open(out))) if os.path.exists(out) else []
        if old and list(old[0]) != cols:
            print('the columns of %s are not those of the part' % fn)
            return False
        merged = {(r['variant'], r['pattern'], r['mask'], r['rate'], r['seed']): r for r in old}
        before = len(merged)
        for r in rows:
            merged[(r['variant'], r['pattern'], r['mask'], r['rate'], r['seed'])] = {c: r[c] for c in cols}
        if len(merged) != before + len(rows):
            print('%s: %d rows of the part are in %s already' % (part, before + len(rows) - len(merged), fn))
            return False
        tmp = out + '.tmp'
        with open(tmp, 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=cols, lineterminator=NL)
            w.writeheader()
            w.writerows(sorted(merged.values(), key=sort_key))
        os.replace(tmp, out)
        print('%s: %d rows (%d of this part)' % (fn, len(merged), len(rows)), flush=True)
        os.remove(full)
        shutil.rmtree(raw(rawf), ignore_errors=True)
    return ok


# =====================================================================================================================
# Timing runs and the 80 h rule
# =====================================================================================================================
KIND_TEXT = {'FB': 'the new loads of the fault cells (Part B): seed 151, masks 1 and 2 of every (size, rate), the loads 0.2, 1.2 and 2.4 x Lsat',
             'C': 'X_i7 without faults (Part C): seed 121, the loads 0.2, 1.2 and 2.4 x Lsat',
             'D': 'the loads beyond the ladder (Part D): seed 121, the eight scenarios of round 25, 3.0 and 4.0 x Lsat',
             'E': 'DeFT_P_i7 and DeFT_B_i7 under faults (E1): seed 151, masks 1 and 2 of every (size, rate), the loads 0.5, 1.2 and 2.4 x Lsat'}


def timing_sets():
    """[(kind, size, [(raw folder, jobs)])]: runs of the designs, timed one set after the other."""
    sets = []
    for z in SIZES:
        sets.append(('FB', z, [('fgrid', b_jobs(seeds=(151,), idx=(0, 4, 8), sizes=[z], index=2))]))
        sets.append(('C', z, [('i7grid', c_jobs(seeds=(121,), idx=(0, 4, 8), sizes=[z]))]))
        sets.append(('D', z, [('beyond', d_jobs(seeds=(121,), sizes=[z], sources=('v25',)))]))
        sets.append(('E', z, [(PARTS[p][0], PARTS[p][2](seeds=(151,), idx=(1, 4, 8), sizes=[z], index=2)) for p in ('e1a', 'e1b')]))
    return sets


def count_by_size(js):
    c = {z: 0 for z in SIZES}
    for n, _ in js:
        c[n.split('__')[2].split('-')[0]] += 1
    return c


def part_hours(part, per):
    js = PARTS[part][2]()
    c = count_by_size(js)
    return sum(c[z] * per[(PARTS[part][4], z)] for z in SIZES) / 3600.0, len(js)


def start_clock():
    os.makedirs(RAW, exist_ok=True)
    if not os.path.exists(T0):
        open(T0, 'w').write('%f' % time.time() + NL)


def timing(nproc):
    nproc = width(nproc)
    start_clock()
    T, miss = {}, {}
    for kind, z, groups in timing_sets():
        t = time.time()
        m = n = 0
        for rawf, js in groups:
            r = run_jobs(js, raw(rawf), nproc=nproc, timeout=14400)
            m += sum(1 for x in r.values() if x is None)
            n += len(js)
        T[(kind, z)] = (time.time() - t, n)
        miss[(kind, z)] = m
        print('%s timing set %s %s: %d runs, %.0f s' % (time.strftime('%H:%M:%S'), kind, z, n, T[(kind, z)][0]), flush=True)
    per = {k: v[0] / v[1] for k, v in T.items()}
    H = {p: part_hours(p, per) for p in ORDER}
    d = []
    for name in DROP_ORDER:
        if sum(H[p][0] for p in ORDER if p not in d) <= LIMIT_H:
            break
        d.append(name)
    tot, kept = sum(h for h, _ in H.values()), sum(H[p][0] for p in ORDER if p not in d)
    json.dump(dict(dropped=d, restored=[], nproc=nproc, limit_hours=LIMIT_H, timing={'%s_%s' % k: dict(seconds=v[0], runs=v[1], per_run=per[k]) for k, v in T.items()},
                   estimate_hours=tot, estimate_hours_after_drops=kept, parts={p: dict(hours=H[p][0], runs=H[p][1]) for p in ORDER}), open(DROPS, 'w'), indent=1)
    L = ['# Run-time estimate v30, Parts B to F (experiments_v30.py t_timing)', '',
         'Timing runs (runs of the designs, kept; nothing of their results was looked at), %d processes, one set after the other, no other job of this round next to a' % nproc,
         'set; what else ran on the PC at that time is in `DECISIONS.md`. The estimate is taken as measured (`PREREGISTRATION.md`, "Time rule"). A part is estimated with',
         'the seconds per run of the set of its kind and size: Parts B, F1, F2 and F3 with the set of Part B, Part C and Part D with their own, E1, E2 and E3 with the set of E1.', '',
         '| set | size | timing runs | wall | per run |', '|---|---|---|---|---|']
    for kind, z, _ in timing_sets():
        L.append('| %s | %s | %d (%d missing) | %.0f s | %.2f s |' % (KIND_TEXT[kind], z, T[(kind, z)][1], miss[(kind, z)], T[(kind, z)][0], per[(kind, z)]))
    L += ['', '| part (in the order of work) | runs | estimate | kept |', '|---|---|---|---|']
    for p in ORDER:
        L.append('| %s | %d | %.1f h | %s |' % (PARTS[p][5], H[p][1], H[p][0], 'dropped' if p in d else 'yes'))
    L += ['', 'Together **%.1f h** for %d runs. Rule (pre-registered): above %.0f h drop from the end of the order of work (E3, F3, F2, F1, E2), then the rates 2/16 and 8/16' % (
        tot, sum(n for _, n in H.values()), LIMIT_H), 'of E1; Parts B, C and D and the rates 1/16 and 4/16 of E1 are never dropped.', '',
          '**Dropped: %s.** Estimate of what is run: %.1f h. What is dropped is taken back in the reverse order if the measured speed allows it (`time_rule.md`).' % (
              ', '.join(PARTS[x][5] for x in d) if d else 'nothing', kept)]
    wmd('runtime_estimate.md', L)
    for kind, z, groups in timing_sets():                  # timing runs of dropped parts are removed
        for rawf, js in groups:
            part = [p for p in ORDER if PARTS[p][0] == rawf][0]
            if part in d:
                shutil.rmtree(raw(rawf), ignore_errors=True)
    return not any(miss.values())


def rule(label, at=None):
    """The rule of restore_v29.py: at the end of a part, what was dropped is taken back, in the reverse of the drop order, if the time since
    the start of the timing runs plus the estimate of what is still to run plus the item, at the speed measured until then, is at most 80 h.
    It reads the clock and counts finished runs; it opens no result."""
    D = json.load(open(DROPS))
    per = {tuple(k.split('_')): v['per_run'] for k, v in D['timing'].items()}
    at = time.time() if at is None else at
    v = open(T0).read().split()
    t0, stopped = float(v[0]), (float(v[1]) if len(v) > 1 else 0.0)
    spent = at - t0 - stopped
    dropped = list(D['dropped'])
    done = rem = 0.0
    lines = []
    for p in ORDER:
        rawf, fn, jobs, _, kind, text = PARTS[p]
        js = [n for n, _ in jobs()]
        have = {os.path.basename(f)[:-5] for f in glob.glob(os.path.join(raw(rawf), '*.json')) if os.path.getmtime(f) <= at}
        keys = csv_keys(os.path.join(RES, fn)) if os.path.exists(os.path.join(RES, fn)) and os.path.getmtime(os.path.join(RES, fn)) <= at + 5 else set()
        fin = [n for n in js if n in have or jkey(n) in keys]
        finset = set(fin)
        cf, cr = count_by_size([(n, 0) for n in fin]), count_by_size([(n, 0) for n in js if n not in finset])
        done += sum(cf[z] * per[(kind, z)] for z in SIZES)
        if p not in dropped:
            rem += sum(cr[z] * per[(kind, z)] for z in SIZES)
        lines.append('%s %d of %d%s' % (p.upper(), len(fin), len(js), ' (dropped)' if p in dropped else ''))
    scale = spent / done if done else 1.0
    rem_h = rem * scale / 3600.0
    L = ['## %s: %s' % (time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(at)), label), '',
         'Time since the start of the timing runs: %.2f h%s. Runs finished in it: %s; by the seconds per run of the timing sets they are %.2f h, so the speed is' % (
             spent / 3600.0, (' (%.2f h are not counted, `DECISIONS.md`)' % (stopped / 3600.0)) if stopped else '', '; '.join(lines), done / 3600.0),
         '%.3f times the estimate. Still to run of the kept parts: %.2f h at this speed. Dropped at this moment: %s.' % (
             scale, rem_h, ', '.join(PARTS[x][5] for x in dropped) if dropped else 'nothing'), '']
    restored, rec = [], []
    for item in [x for x in reversed(DROP_ORDER) if x in dropped]:
        est = part_hours(item, per)[0] * scale
        total = spent / 3600.0 + rem_h + est
        fits = total <= LIMIT_H
        L.append('* %s: about %.2f h; %.2f + %.2f + %.2f = %.2f h, %s %.0f h: **%s**.' % (
            PARTS[item][5], est, spent / 3600.0, rem_h, est, total, 'within' if fits else 'above', LIMIT_H, 'taken back' if fits else 'stays dropped'))
        rec.append(dict(item=item, estimate_hours=est, spent_hours=spent / 3600.0, remaining_hours=rem_h, scale=scale, fits=fits))
        if not fits:
            break
        dropped.remove(item)
        restored.append(item)
        rem_h += est
    if not rec:
        L.append('Nothing to decide: nothing is dropped.')
    L.append('')
    log = os.path.join(RES, 'time_rule.md')
    head = [] if os.path.exists(log) else [
        '# v30: the time rule after the timing runs (experiments_v30.py rule)', '',
        'The rule of `PREREGISTRATION.md` (that of `restore_v29.py`): what the 80 h rule dropped is taken back, in the reverse of the drop order, if at the end of a part',
        'the time since the start of the timing runs plus the estimate of what is still to run plus the item, at the speed measured until then, is at most 80 h. Each',
        'entry below is one such moment; it reads the clock and counts finished runs, and opens no result.', '']
    open(log, 'a', newline=NL).write(NL.join(head + L) + NL)
    print(NL.join(L))
    D['dropped'] = dropped
    D['restored'] = D.get('restored', []) + restored
    D['time_rule'] = D.get('time_rule', []) + [dict(at=at, label=label, decisions=rec)]
    json.dump(D, open(DROPS + '.tmp', 'w'), indent=1)
    os.replace(DROPS + '.tmp', DROPS)


if __name__ == '__main__':
    stage = sys.argv[1]
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 12
    extra = sys.argv[3] if len(sys.argv) > 3 else None
    os.makedirs(RES, exist_ok=True)
    os.makedirs(RAW, exist_ok=True)
    if stage == 'regress':
        sys.exit(0 if regress(nproc) else 1)
    elif stage == 'a1_reuse':
        sys.exit(0 if reuse(nproc) else 1)
    elif stage == 'a2_loads':
        sys.exit(0 if loads() else 1)
    elif stage == 'a3_drain':
        sys.exit(0 if drain(nproc) else 1)
    elif stage == 't_timing':
        sys.exit(0 if timing(nproc) else 1)
    elif stage == 'rule':
        try:
            rule(sys.argv[2] if len(sys.argv) > 2 else '')
        except Exception as e:                 # a chain goes on with what the rule had kept
            print('rule: ERROR %s: %s (drops.json is unchanged)' % (type(e).__name__, e))
        sys.exit(0)
    elif '_' in stage and stage.rsplit('_', 1)[0] in PARTS and stage.rsplit('_', 1)[1] in ('eval', 'check', 'csv'):
        part, what = stage.rsplit('_', 1)
        fn = {'eval': lambda: part_eval(part, nproc), 'check': lambda: part_check(part), 'csv': lambda: part_csv(part)}[what]
        sys.exit(0 if fn() else 1)
    else:
        raise SystemExit(__doc__)
