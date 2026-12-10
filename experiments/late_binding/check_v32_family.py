#!/usr/bin/env python3
"""v32: the test of the design rule and Family 32 computed a second time, without the report's code.

Reads the per-run CSVs and computes, as results_v32_tables/PREREGISTRATION.md defines them:
  the design rule   per size, LaBFAR_N against the main row (CI_heurLA_X_LF) on the 64 fault patterns of the size (four shares), uniform
                    and hotspot together: the value of a pattern is the mean over the two traffic models and the two seeds of the log
                    ratio; THR and LAT. LaBFAR_N passes if on every size THR is not lower by more than 1.0 % and LAT not higher by more
                    than 2.0 % (point estimates). The design is LaBFAR_N if it passes; otherwise LaBFAR_T where that row was run and the
                    main row elsewhere.
  Family 32, 1-24   per size and share of faulty VLs (16 patterns), the design against the best DeFT variant of six (DeFT_P, DeFT_B,
                    DeFT_Dis, DeFT_Ran, DeFT_P_T, DeFT_B_T), chosen per pattern, traffic model and metric by the mean over the two seeds;
                    a _T row is the row itself where it was run (tables_v32.json: under hotspot, its table differs in a key with demand)
                    and the stored row elsewhere (under uniform traffic everywhere); THR and LAT; one-sample t test over the patterns.
  Family 32, 25-27  per size, the design against the best of six references with 7-flit interposer buffers (DeFT_P_i7, DeFT_B_i7,
                    MTR_i7, RC_i7, DeFT_P_T_i7, DeFT_B_T_i7; chosen per scenario by the mean over the ten seeds; a _T_i7 row is the row
                    itself where it was run, results_v31_review/tables_v31.json) over the six fault-free scenarios of round 25: per seed
                    the mean over the six scenarios of the log ratio of THR; one-sample t test over the ten seeds. Without faults the
                    runs of LaBFAR_N are those of the main row if a5.json says that gate A5 found them identical.
  Holm over the 27, two-sided.
THR is the largest accepted throughput over the nine loads of a cell; LAT is the mean latency at the fourth of the nine loads in
increasing order of the rate (1.0 x Lsat). The result is compared with report/design_rule.csv and report/primary.csv (written by
report_v32.py): effect, interval, p, Holm-adjusted p, verdict and the design. Nothing of report_v32.py or of the report scripts of
earlier rounds is imported.

usage: python3 check_v32_family.py      (V32_RES overrides the results directory)
Writes report/family_check.md; exit status 1 if a test differs or is missing.
"""
import csv
import json
import math
import os
import sys
from collections import defaultdict

from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get('V32_RES', os.path.join(HERE, 'results_v32_tables'))
TOL = 0.006       # percentage points (the report rounds to 0.01)
RTOL = 2e-3       # relative, p values (the report writes four significant digits)
MAIN, LN, LT = 'CI_heurLA_X_LF', 'LaBFAR_N', 'LaBFAR_T'
SIX = ['uniform', 'localized', 'hotspot', 'chipperm', 'chiptrans', 'movinghot']
SEEDS10, SEEDS2 = list(range(121, 131)), [151, 152]
SIZES = ['2x2', '3x3', '4x4']
SHARES = ['1/16', '2/16', '4/16', '8/16']
TRAFFIC = ['uniform', 'hotspot']
THR_LIMIT, LAT_LIMIT = -1.0, 2.0
NL = chr(10)


def tstat(per):
    n = len(per)
    m = sum(per) / n
    se = math.sqrt(sum((x - m) ** 2 for x in per) / (n - 1)) / math.sqrt(n)
    h = stats.t.ppf(0.975, n - 1) * se
    p = (1.0 if m == 0 else 0.0) if se == 0 else 2 * stats.t.sf(abs(m / se), n - 1)
    return [100 * (math.exp(m) - 1), 100 * (math.exp(m - h) - 1), 100 * (math.exp(m + h) - 1), p, n]


def holm(mine):
    keys = sorted(mine)
    order = sorted(range(len(keys)), key=lambda i: mine[keys[i]][3])
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(keys) - rank) * mine[keys[i]][3]))
        k = keys[i]
        mine[k] += [run, 'n.s.' if run >= 0.05 else ('supported' if (mine[k][0] > 0) == (k[-1] == 'THR') else 'against')]


def read(paths, keep, masks=None, scenarios=None):
    """{(size, traffic, mask, row, seed): {rate: (accepted, latency)}} of the named rows of the named files."""
    cell = defaultdict(dict)
    for path in paths:
        if not os.path.exists(path):
            continue
        for r in csv.DictReader(open(path)):
            row = r['variant'].rsplit('-p', 1)[0]
            size, tr = r['pattern'].split('-', 1)
            if row not in keep or (masks is not None and (size, r['mask']) not in masks) or (scenarios is not None and tr not in scenarios):
                continue
            cell[(size, tr, r['mask'], row, int(r['seed']))][float(r['rate'])] = (float(r['accepted']), float(r['latency']))
    return cell


def metric(cell, size, tr, mask, row, seed, what):
    c = cell.get((size, tr, mask, row, seed), {})
    assert len(c) == 9, 'a cell does not have nine loads: %s %s %s %s %d (%d)' % (size, tr, mask, row, seed, len(c))
    if what == 'THR':
        return max(x[0] for x in c.values())
    lat = c[sorted(c)[3]][1]
    assert lat > 0
    return lat


def better(a, b, what):
    return a > b if what == 'THR' else a < b


def main():
    L = ['# v32: the design rule and Family 32 computed a second time (generated by check_v32_family.py)', '',
         'The test of the design rule and the 27 tests of `PREREGISTRATION.md` computed from the per-run CSVs by a script that shares no code with `report_v32.py`, and',
         'compared with `report/design_rule.csv` and `report/primary.csv` (effect, 95 % interval, p, Holm-adjusted p, verdict).', '']
    p = lambda *a: os.path.join(HERE, *a)  # noqa: E731
    pats = json.load(open(p('results_v26_faults', 'masks_v26.json')))['part_b']
    assert len(pats) == 192
    flags = {(c['size'], c['mask']): c for c in json.load(open(os.path.join(RES, 'tables_v32.json')))['patterns']}
    fc = read([p('results_v26_faults', 'fault_rate_runs.csv'), p('results_v30_grid', 'fault_grid_runs.csv'), os.path.join(RES, 'tm_nolut_runs.csv'), os.path.join(RES, 'tm_fault_runs.csv')],
              {MAIN, LN, LT, 'DeFT_P', 'DeFT_B', 'DeFT_Dis', 'DeFT_Ran', 'DeFT_P_T', 'DeFT_B_T'}, masks={(e['size'], e['mask']) for e in pats})

    def src(row, e, tr):
        """The row whose runs stand for a row with its own table on a pattern and traffic model."""
        base, flag = {'DeFT_P_T': ('DeFT_P', 'run_P'), 'DeFT_B_T': ('DeFT_B', 'run_B'), LT: (MAIN, 'run_L')}.get(row, (row, None))
        return row if flag is None or (tr == 'hotspot' and flags[(e['size'], e['mask'])][flag]) else base

    def fval(row, e, tr, seed, what):
        return metric(fc, e['size'], tr, e['mask'], src(row, e, tr), seed, what)

    # ---- the design rule ----
    rule, ok = {}, True
    for z in SIZES:
        es = [e for e in pats if e['size'] == z]
        assert len(es) == 64
        for what in ('THR', 'LAT'):
            vm = []
            for e in es:
                v = [math.log(fval(LN, e, tr, s, what) / fval(MAIN, e, tr, s, what)) for tr in TRAFFIC for s in SEEDS2]
                vm.append(sum(v) / len(v))
            rule[(z, what)] = tstat(vm)
        ok = ok and rule[(z, 'THR')][0] >= THR_LIMIT and rule[(z, 'LAT')][0] <= LAT_LIMIT
    design = LN if ok else LT
    L.append('* The design rule: `LaBFAR_N` %s; the design is %s.' % ('passes on every size' if ok else 'does not pass', '`LaBFAR_N`' if ok else '`LaBFAR_T` where it was run, the main row elsewhere'))

    # ---- Family 32, the 24 tests under faults ----
    six = ['DeFT_P', 'DeFT_B', 'DeFT_Dis', 'DeFT_Ran', 'DeFT_P_T', 'DeFT_B_T']
    mine, left_out = {}, set()
    for z in SIZES:
        for share in SHARES:
            es = [e for e in pats if e['size'] == z and e['rate'] == share]
            assert len(es) == 16
            for what in ('THR', 'LAT'):
                vm = []
                for e in es:
                    v = []
                    for tr in TRAFFIC:
                        best = None
                        for r in six:
                            if r.endswith('_T') and src(r, e, tr) == r and not all(len(fc.get((z, tr, e['mask'], r, s), {})) == 9 for s in SEEDS2):
                                left_out.add((r, z, e['mask'], tr))      # a _T row that was not run where its table differs (a part that was cut)
                                continue
                            m = sum(fval(r, e, tr, s, what) for s in SEEDS2) / len(SEEDS2)
                            if best is None or better(m, best[0], what):
                                best = (m, r)
                        v += [math.log(fval(design, e, tr, s, what) / fval(best[1], e, tr, s, what)) for s in SEEDS2]
                    vm.append(sum(v) / len(v))
                mine[('faults', z, share, what)] = tstat(vm)
    if left_out:
        L.append('* A `_T` row without runs where its table differs is left out of the six on that pattern: %d pairs of pattern and traffic model (%s).' % (
            len(left_out), ', '.join('%s %d' % (r, sum(1 for x in left_out if x[0] == r)) for r in sorted({x[0] for x in left_out}))))

    # ---- Family 32, the 3 tests at equal router area ----
    t31 = {(c['size'], c['pattern']): c for c in json.load(open(p('results_v31_review', 'tables_v31.json')))['cells'] if c['kind'] == 'free'}
    a5 = json.load(open(os.path.join(RES, 'a5.json')))['identical']
    ic = read([p('results_v25_confirm', 'eval_runs.csv'), p('results_v29_review', 'ipos7_runs.csv'), p('results_v30_grid', 'ipos7_grid_runs.csv'), os.path.join(RES, 'tm_ipos7_runs.csv'),
               os.path.join(RES, 'tm_main_runs.csv'), os.path.join(RES, 'tm_nolut_runs.csv')],
              {MAIN, LN, LT, 'DeFT_P_i7', 'DeFT_B_i7', 'MTR_i7', 'RC_i7', 'DeFT_P_T_i7', 'DeFT_B_T_i7'}, scenarios=set(SIX))
    free = {'2x2': '0x0000', '3x3': '0x0', '4x4': '0x0'}

    def isrc(row, z, sc):
        c = t31[(z, sc)]
        if row == 'DeFT_P_T_i7':
            return row if c['run_P'] else 'DeFT_P_i7'
        if row == 'DeFT_B_T_i7':
            return row if c['run_B'] else 'DeFT_B_i7'
        if row == LT:
            return row if (c['exits_diff'] or (z == '2x2' and c['ebd_diff'])) else MAIN
        if row == LN:
            return MAIN if a5 else LN
        return row

    def ival(row, z, sc, seed, what):
        return metric(ic, z, sc, free[z], isrc(row, z, sc), seed, what)

    i6 = ['DeFT_P_i7', 'DeFT_B_i7', 'MTR_i7', 'RC_i7', 'DeFT_P_T_i7', 'DeFT_B_T_i7']
    for z in SIZES:
        best = {}
        for sc in SIX:
            for r in i6:
                m = sum(ival(r, z, sc, s, 'THR') for s in SEEDS10) / len(SEEDS10)
                if sc not in best or m > best[sc][0]:
                    best[sc] = (m, r)
        per = []
        for s in SEEDS10:
            v = [math.log(ival(design, z, sc, s, 'THR') / ival(best[sc][1], z, sc, s, 'THR')) for sc in SIX]
            per.append(sum(v) / len(v))
        mine[('equal router area', z, '', 'THR')] = tstat(per)
    holm(mine)

    # ---- the comparison with the report ----
    bad, worst = 0, 0.0
    f1, f2 = os.path.join(RES, 'report', 'design_rule.csv'), os.path.join(RES, 'report', 'primary.csv')
    if not (os.path.exists(f1) and os.path.exists(f2)):
        L.append('* `report/design_rule.csv` or `report/primary.csv` not found.')
        bad = 1
    else:
        rep = {(r['size'], r['metric']): r for r in csv.DictReader(open(f1))}
        for k in sorted(rule):
            e, lo, hi, pv, n = rule[k]
            b = rep.get(k)
            if b is None:
                bad += 1
                L.append('* MISSING in `design_rule.csv`: %s' % ' '.join(k))
                continue
            d = max(abs(e - float(b['effect_pct'])), abs(lo - float(b['ci_low'])), abs(hi - float(b['ci_high'])))
            worst = max(worst, d)
            within = e >= THR_LIMIT if k[1] == 'THR' else e <= LAT_LIMIT
            same = d < TOL and n == int(b['n']) and str(within) == b['within'] and abs(pv - float(b['p'])) <= RTOL * max(float(b['p']), 1e-300)
            bad += not same
            if not same:
                L.append('* DIFFERENT, the design rule %s: second computation %.2f [%.2f, %.2f] (n %d, within the limit: %s); report %s [%s, %s] (n %s, %s)' % (
                    ' '.join(k), e, lo, hi, n, within, b['effect_pct'], b['ci_low'], b['ci_high'], b['n'], b['within']))
        rows = list(csv.DictReader(open(f2)))
        rep = {(r['part'], r['size'], r['share'], r['metric']): r for r in rows}
        want = {LN: 'design', LT: 'design'}[design]
        names = {r['row'] for r in rows}
        if names != {want}:
            bad += 1
            L.append('* the rows of `primary.csv` are %s' % ', '.join(sorted(names)))
        for k in sorted(mine):
            e, lo, hi, pv, n, ph, v = mine[k]
            b = rep.get(k)
            if b is None:
                bad += 1
                L.append('* MISSING in the report: %s' % ' '.join(k))
                continue
            d = max(abs(e - float(b['effect_pct'])), abs(lo - float(b['ci_low'])), abs(hi - float(b['ci_high'])))
            worst = max(worst, d)
            same = (d < TOL and abs(pv - float(b['p'])) <= RTOL * max(float(b['p']), 1e-300) and abs(ph - float(b['p_holm'])) <= RTOL * max(float(b['p_holm']), 1e-300)
                    and v == b['verdict'] and n == int(b['n']))
            bad += not same
            if not same:
                L.append('* DIFFERENT %s: second computation %.2f [%.2f, %.2f] p %.4g Holm %.4g %s (n %d); report %s [%s, %s] p %s Holm %s %s (n %s)' % (
                    ' '.join(k), e, lo, hi, pv, ph, v, n, b['effect_pct'], b['ci_low'], b['ci_high'], b['p'], b['p_holm'], b['verdict'], b['n']))
        if len(rep) != len(mine):
            bad += 1
            L.append('* the report has %d tests, the second computation %d' % (len(rep), len(mine)))
        dfile = os.path.join(RES, 'report', 'summary.md')
        said = open(dfile, encoding='utf-8').read() if os.path.exists(dfile) else ''
        if ('the design is `LaBFAR_N` in every comparison' in said) != ok:
            bad += 1
            L.append('* `report/summary.md` names another design than the second computation')
        L.append('* **The design rule: 6 values; Family 32: %d tests; %d different.** Largest difference of an effect or of an interval end: %.4f percentage points (the report' % (len(mine), bad, worst))
        L.append('  rounds to 0.01); verdicts: %s.' % ', '.join('%d %s' % (sum(1 for x in mine.values() if x[6] == v), v) for v in ('supported', 'against', 'n.s.')))
    L += ['', '| the design rule | size | metric | `LaBFAR_N` against the main row [95 % CI] | limit | within |', '|---|---|---|---|---|---|']
    for z in SIZES:
        for what in ('THR', 'LAT'):
            e, lo, hi, pv, n = rule[(z, what)]
            L.append('| 64 patterns, both traffic models | %s | %s | %+.2f [%+.2f, %+.2f] | %s | %s |' % (
                z, what, e, lo, hi, 'not below %+.1f' % THR_LIMIT if what == 'THR' else 'not above %+.1f' % LAT_LIMIT, 'yes' if (e >= THR_LIMIT if what == 'THR' else e <= LAT_LIMIT) else 'no'))
    L += ['', '| test | size | share | metric | effect [95 % CI] | p | p Holm | verdict |', '|---|---|---|---|---|---|---|---|']
    for k in sorted(mine, key=lambda k: (k[0] != 'faults', k[1], k[2], k[3] != 'THR')):
        e, lo, hi, pv, n, ph, v = mine[k]
        L.append('| %s | %s | %s | %s | %+.2f [%+.2f, %+.2f] | %.3g | %.3g | %s |' % (k[0], k[1], k[2] or '-', k[3], e, lo, hi, pv, ph, v))
    os.makedirs(os.path.join(RES, 'report'), exist_ok=True)
    open(os.path.join(RES, 'report', 'family_check.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(L) + NL)
    print(NL.join(L))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
