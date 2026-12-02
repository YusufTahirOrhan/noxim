"""v30: the two tested families computed a second time, without the code of report_v30.py / report_v26.py.

  python3 check_v30_family.py      -> results_v30_grid/report/families_check.md

Family 26': the main row against the best of DeFT_P, DeFT_B, DeFT_Dis, DeFT_Ran (4-flit buffers), THR over the nine loads and LAT at
1.0 x Lsat, per size and rate. Family 30: the main row against the best of DeFT_P_i7 and DeFT_B_i7. Read: the per-run CSVs, the masks
of round 26 and load_points_v30.json. Compared with report/primary_B.csv and report/primary_E.csv: effect, interval ends, adjusted p
(relative tolerance) and verdict.
"""
import csv
import json
import math
import os
from collections import defaultdict

from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get('V30_RES', os.path.join(HERE, 'results_v30_grid'))
V26 = os.path.join(HERE, 'results_v26_faults')
MAIN = 'CI_heurLA_X_LF'
NL = chr(10)


def runs(*paths):
    acc, lat = {}, {}
    for path in paths:
        if not os.path.exists(path):
            continue
        with open(path) as fh:
            for r in csv.DictReader(fh):
                name = r['variant']
                assert name.endswith('-p2'), name
                size, pattern = r['pattern'].split('-', 1)
                k = (name[:-3], size, pattern, r['mask'], '%.4f' % float(r['rate']), r['seed'])
                assert k not in acc, k
                acc[k] = float(r['accepted'])
                lat[k] = float(r['latency'])
    return acc, lat


def family(acc, lat, refs, masks, lp):
    """[(size, rate, metric, effect %, low, high, p)] for the (size, rate) in which every mask has every run."""
    by = defaultdict(list)
    for e in masks:
        by[(e['size'], e['rate'])].append(e)
    out = []
    for (size, rate), es in by.items():
        for metric in ('THR', 'LAT'):
            vals, complete = [], True
            for e in es:
                logs = []
                for pattern in ('uniform', 'hotspot'):
                    ladder = ['%.4f' % x for x in lp['%s__%s__%s' % (size, pattern, e['mask'])]['eval']]

                    def value(row, seed):
                        if metric == 'THR':
                            xs = [acc.get((row, size, pattern, e['mask'], x, seed)) for x in ladder]
                            return None if None in xs else max(xs)
                        return lat.get((row, size, pattern, e['mask'], ladder[3], seed))
                    means = {}
                    for ref in refs:
                        xs = [value(ref, s) for s in ('151', '152')]
                        if None in xs:
                            complete = False
                        else:
                            means[ref] = sum(xs) / 2.0
                    if not complete:
                        break
                    pick = None
                    for ref in refs:                       # the first of equal means, in the order of the list
                        if pick is None or (means[ref] > means[pick] if metric == 'THR' else means[ref] < means[pick]):
                            pick = ref
                    for s in ('151', '152'):
                        a, b = value(MAIN, s), value(pick, s)
                        if a is None or b is None:
                            complete = False
                            break
                        logs.append(math.log(a / b))
                if not complete:
                    break
                vals.append(sum(logs) / len(logs))
            if not complete or len(vals) != 16:
                continue
            n = len(vals)
            m = sum(vals) / n
            sd = math.sqrt(sum((v - m) ** 2 for v in vals) / (n - 1))
            se = sd / math.sqrt(n)
            h = stats.t.ppf(0.975, n - 1) * se
            p = 2 * stats.t.sf(abs(m / se), n - 1)
            out.append([size, rate, metric, 100 * (math.exp(m) - 1), 100 * (math.exp(m - h) - 1), 100 * (math.exp(m + h) - 1), p, m])
    order = sorted(range(len(out)), key=lambda i: out[i][6])
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(out) - rank) * out[i][6]))
        m, metric = out[i][7], out[i][2]
        out[i] += [run, 'n.s.' if run >= 0.05 else ('supported' if (m > 0) == (metric == 'THR') else 'against')]
    return out


def compare(mine, path):
    """(tests compared, tests that agree, largest difference of an effect or an interval end in points, lines of differences)."""
    rep = {(r['size'], r['rate'], r['metric']): r for r in csv.DictReader(open(path))}
    same, worst, diff = 0, 0.0, []
    for size, rate, metric, e, lo, hi, p, m, q, verdict in mine:
        r = rep.get((size, rate, metric))
        if r is None:
            diff.append('%s %s %s: not in the report' % (size, rate, metric))
            continue
        d = max(abs(e - float(r['effect_pct'])), abs(lo - float(r['ci_low'])), abs(hi - float(r['ci_high'])))
        worst = max(worst, d)
        pq = float(r['p_holm'])
        okp = abs(q - pq) <= 1e-3 * max(q, pq) + 1e-12
        if d <= 0.0051 and okp and verdict == r['verdict']:
            same += 1
        else:
            diff.append('%s %s %s: here %+.3f [%+.3f, %+.3f] p %.4g %s; report %s [%s, %s] p %s %s' % (size, rate, metric, e, lo, hi, q, verdict, r['effect_pct'], r['ci_low'],
                                                                                                    r['ci_high'], r['p_holm'], r['verdict']))
    if len(rep) != len(mine):
        diff.append('tests here %d, in the report %d' % (len(mine), len(rep)))
    return len(mine), same, worst, diff


def main():
    masks = json.load(open(os.path.join(V26, 'masks_v26.json')))['part_b']
    lp = json.load(open(os.path.join(RES, 'load_points_v30.json')))['fault']
    acc, lat = runs(os.path.join(V26, 'fault_rate_runs.csv'), os.path.join(RES, 'fault_grid_runs.csv'), os.path.join(RES, 'ipos7_fault_runs.csv'))
    L = ['# v30: the two tested families computed a second time (check_v30_family.py)', '',
         'A script that shares no code with `report_v30.py` or `report_v26.py` reads the per-run CSVs, the masks of round 26 and `load_points_v30.json`, and computes each',
         'test again: per mask the mean over the two traffic patterns and the two seeds of ln(main row / best reference), the reference chosen per (mask, traffic, metric) by',
         'its mean over the two seeds; the t interval and the two-sided t test over the 16 masks; Holm over the family. Compared with the report: effect and interval ends',
         '(the report rounds to 0.01), adjusted p and verdict.', '']
    ok = True
    for name, refs, fn in (("Family 26' (Part B)", ['DeFT_P', 'DeFT_B', 'DeFT_Dis', 'DeFT_Ran'], 'primary_B.csv'), ('Family 30 (Part E)', ['DeFT_P_i7', 'DeFT_B_i7'], 'primary_E.csv')):
        path = os.path.join(RES, 'report', fn)
        if not os.path.exists(path):
            L.append('* **%s:** the report has no `%s` yet.' % (name, fn))
            continue
        mine = family(acc, lat, refs, masks, lp)
        n, same, worst, diff = compare(mine, path)
        c = lambda v: sum(1 for x in mine if x[9] == v)  # noqa: E731
        L.append('* **%s: %d tests, %d different.** Largest difference of an effect or of an interval end: %.4f percentage points; verdicts here: %d supported, %d against, %d n.s.' % (
            name, n, n - same, worst, c('supported'), c('against'), c('n.s.')))
        L += ['  * ' + d for d in diff]
        ok = ok and not diff
    L += ['', '**All compared tests agree: %s.**' % ('yes' if ok else 'no')]
    os.makedirs(os.path.join(RES, 'report'), exist_ok=True)
    open(os.path.join(RES, 'report', 'families_check.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(L) + NL)
    print(NL.join(L))


if __name__ == '__main__':
    main()
