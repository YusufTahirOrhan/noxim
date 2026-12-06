"""v30 report, following results_v30_grid/PREREGISTRATION.md.

Usage: python3 report_v30.py [b] [c] [d] [e] [f] | all      (V30_RES overrides the results directory)
  b  fault_grid_runs.csv with results_v26_faults/fault_rate_runs.csv  -> report/summary_B.md, primary_B.csv, secondary_B.csv,
                                                                          paper_data/fault_rate_effects_9.csv, fault_rate_per_mask_9.csv
  c  ipos7_grid_runs.csv with results_v29_review/ipos7_runs.csv and results_v25_confirm/eval_runs.csv -> report/summary_C.md,
                                                                          paper_data/equal_area_i7_9.csv
  d  beyond_runs.csv with eval_runs.csv (round 25) and heldout_runs.csv (round 29) -> report/summary_D.md, paper_data/beyond_ladder.csv,
                                                                          beyond_effects.csv
  e  ipos7_fault_runs.csv with the files of Part B                    -> report/summary_E.md, primary_E.csv, paper_data/equal_area_faults_i7.csv
  f  the rows of F1, F2 and F3 with the files of rounds 26 and 28     -> report/summary_F.md, paper_data/grid_more.csv
report/summary.md is the concatenation of what exists. No file of an earlier round is written.

Under faults (Parts B, E, F) the code of report_v26.py is used with another ladder: unit = mask; THR = the largest accepted throughput over
the nine loads of the cell (or over its loads 2, 4, 6, 8: the four-load value of the earlier rounds); LAT and P99 at 1.0 x Lsat (the fourth
of the nine loads), LAT05 at 0.5 x Lsat (the second). Without faults (Parts C, D) the code of report_v29.py (Design) is used: unit = seed.
"""
import csv
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import report_v26 as V26  # noqa: E402
import report_v25 as R25  # noqa: E402
import report_v29 as RV  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get('V30_RES', os.path.join(HERE, 'results_v30_grid'))
OUT = os.path.join(RES, 'report')
PD = os.path.join(RES, 'paper_data')
R26 = os.path.join(HERE, 'results_v26_faults')
R28 = os.path.join(HERE, 'results_v28_anchor')
R29 = os.path.join(HERE, 'results_v29_review')
R25D = os.path.join(HERE, 'results_v25_confirm')
SIZES, RATES, PATTERNS, SEEDS = V26.SIZES, V26.RATES, V26.PATTERNS, V26.SEEDS
MAIN, SECOND, REFS = V26.MAIN, V26.SECOND, V26.REFS
I7_PB = ['DeFT_P_i7', 'DeFT_B_i7']
I7_DR = ['DeFT_Dis_i7', 'DeFT_Ran_i7']
I7_ALL = I7_PB + I7_DR
D6 = ['DeFT_P_d6', 'DeFT_B_d6']
NINE, FOUR = tuple(range(9)), (1, 3, 5, 7)
MULTS9 = (0.2, 0.5, 0.8, 1.0, 1.2, 1.4, 1.6, 2.0, 2.4)
NL = chr(10)
NAN = float('nan')
isnan, mean, pct, tci, holm, eff, pv, write = V26.isnan, V26.mean, V26.pct, V26.tci, V26.holm, V26.eff, V26.pv, V26.write
HIGHER = V26.HIGHER


def wmd(name, L):
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name), 'w', encoding='utf-8', newline=NL).write(NL.join(L) + NL)
    print('wrote report/%s (%d lines)' % (name, len(L)))


def lp():
    return json.load(open(os.path.join(RES, 'load_points_v30.json')))


def load_fault(*paths):
    """{(row, size, pattern, mask, rate, seed): run} of several per-run CSVs; (runs, keys that are in two files or twice in one)."""
    R, twice = {}, []
    for path in paths:
        if not os.path.exists(path):
            continue
        for r in csv.DictReader(open(path)):
            size, pat = r['pattern'].split('-', 1)
            k = (r['variant'].rsplit('-p', 1)[0], size, pat, r['mask'], float(r['rate']), int(r['seed']))
            if k in R:
                twice.append(k)
            R[k] = dict(accepted=float(r['accepted']), latency=float(r['latency']), p99=float(r['p99']), dead=int(r['dead_ends']), injected=int(r['injected']),
                        received=int(r['received']))
    return R, twice


class FD(V26.Data):
    """report_v26.Data on the nine-load ladder of a cell: THR over the loads idx of the ladder, LAT and P99 at its fourth load, LAT05 at
    its second."""

    def __init__(self, runs, P, entries, refs, idx=NINE):
        V26.Data.__init__(self, runs, lambda e, p: P['%s__%s__%s' % (e['size'], p, e['mask'])]['eval'], entries, PATTERNS, SEEDS, refs)
        self.idx = tuple(idx)

    def val(self, row, e, p, s, name):
        lad = self.lad(e, p)
        if name == 'THR':
            v = [self.R.get((row, e['size'], p, e['mask'], lad[i], s)) for i in self.idx]
            if any(x is None for x in v):
                return None
            return max(x['accepted'] for x in v)
        r = self.R.get((row, e['size'], p, e['mask'], lad[1 if name == 'LAT05' else 3], s))
        if r is None:
            return None
        x = r['p99' if name == 'P99' else 'latency']
        return x if x > 0 else None

    def argmax(self, row, e, p, s):
        """The index in the ladder of the load with the largest accepted throughput (the first of equal ones), or None."""
        lad = self.lad(e, p)
        v = [self.R.get((row, e['size'], p, e['mask'], lad[i], s)) for i in self.idx]
        if any(x is None for x in v):
            return None
        return self.idx[max(range(len(v)), key=lambda i: v[i]['accepted'])]


def cellm(E, z, rate):
    return [e for e in E if e['size'] == z and e['rate'] == rate]


def family(D, row, ref, E, cells):
    """The 2 x len(cells) tests of a primary family: row against ref (THR and LAT) per (size, rate), adjusted by Holm."""
    prim = []
    for z, rate in cells:
        for n in ('THR', 'LAT'):
            m, lo, hi, p, k = D.group(row, ref, cellm(E, z, rate), n)
            prim.append(dict(size=z, rate=rate, row=row, metric=n, n_masks=k, effect_pct=round(pct(m), 2), ci_low=round(pct(lo), 2), ci_high=round(pct(hi), 2),
                             p=float('%.4g' % p), _m=m, _t=(m, lo, hi, p, k)))
    for x, q in zip(prim, holm([1.0 if isnan(x['p']) else x['p'] for x in prim])):
        x['p_holm'] = float('%.4g' % q)
        x['verdict'] = 'n.s.' if q >= 0.05 else ('supported' if (x['_m'] > 0) == HIGHER[x['metric']] else 'against')
    return prim


def d3(a, b):
    """'+1.2 | +1.6 | -0.4' of two tci tuples: the nine-load effect, the four-load effect, the difference in points."""
    if a[4] == 0 or b[4] == 0:
        return 'n/a | n/a | n/a'
    return '%s | %s | %+.1f' % (eff(a), eff(b), pct(a[0]) - pct(b[0]))


def masks():
    return json.load(open(os.path.join(R26, 'masks_v26.json')))['part_b']


# =====================================================================================================================
# Part B
# =====================================================================================================================
def part_b():
    P = lp()['fault']
    E = masks()
    f26, f30 = os.path.join(R26, 'fault_rate_runs.csv'), os.path.join(RES, 'fault_grid_runs.csv')
    R, twice = load_fault(f26, f30)
    rows5 = REFS + [MAIN]
    D9, D4 = FD(R, P, E, REFS, NINE), FD(R, P, E, REFS, FOUR)
    cells = [(z, rate) for z in SIZES for rate in RATES]
    design = [(row, e['size'], p, e['mask'], r, s) for e in E for p in PATTERNS for row in rows5 for r in P['%s__%s__%s' % (e['size'], p, e['mask'])]['eval'] for s in SEEDS]
    missing = [k for k in design if k not in R]
    new = [k for k in R if k[0] in rows5 and k in set(design)]
    n30 = sum(1 for r in csv.DictReader(open(f30)) if r['variant'].rsplit('-p', 1)[0] in rows5)
    dead = sum(R[k]['dead'] for k in design if k in R)
    nine_ok = sum(1 for e in E for p in PATTERNS if len(set(P['%s__%s__%s' % (e['size'], p, e['mask'])]['eval'])) == 9)
    complete = sum(1 for e in E for p in PATTERNS for row in rows5 for s in SEEDS
                   if all((row, e['size'], p, e['mask'], r, s) in R for r in P['%s__%s__%s' % (e['size'], p, e['mask'])]['eval']))
    L = ['# v30 Part B: the rows of round 26 on the nine loads (seeds 151, 152; generated by report_v30.py)', '',
         'Runs of the five rows (DeFT_P, DeFT_B, DeFT_Dis, DeFT_Ran, the main row) on the nine loads: %d of %d (round 26: four loads, 15,360 runs of these rows; this round: the' % (len(new), len(design)),
         'five other loads, %d runs in `fault_grid_runs.csv`); missing: %d; a (row, cell, load, seed) that is in both files or twice in one: %d; dead-end events: %d.' % (n30, len(missing), len(twice), dead),
         'Cells (mask, traffic) with nine distinct loads: %d of %d; (row, cell, seed) with all nine loads: %d of %d.' % (nine_ok, 2 * len(E), complete, 2 * len(E) * len(rows5) * len(SEEDS)), '',
         '**THR** = the largest accepted throughput over the nine loads (0.2 to 2.4 x Lsat of DeFT_P on the mask); the *four-load* value is the one of round 26 (the loads 0.5, 1.0,',
         '1.4 and 2.0 x Lsat), computed here from the same files. **LAT**, **P99** at 1.0 x Lsat and LAT at 0.5 x Lsat are runs of round 26 and do not change. Best reference per',
         '(mask, traffic, metric): the one of DeFT_P, DeFT_B, DeFT_Dis, DeFT_Ran with the best mean over the two seeds (for THR chosen with the loads that THR is taken over).',
         'Unit = mask; effect of a (size, rate) = the mean over its 16 masks, in per cent, with the 95 % t interval and the t test over the masks. Only B.1 is adjusted (Holm).',
         'Columns "nine | four | difference": the effect with THR over nine loads, over four loads, and the first minus the second in points.', '']
    # ---- the four-load values against the files of round 26 ----
    old = list(csv.DictReader(open(os.path.join(R26, 'report', 'primary.csv'))))
    p4 = family(D4, MAIN, 'best', E, cells)
    same4 = sum(1 for o in old for x in p4 if (o['size'], o['rate'], o['metric']) == (x['size'], x['rate'], x['metric'])
                and (float(o['effect_pct']), float(o['ci_low']), float(o['ci_high']), o['verdict']) == (x['effect_pct'], x['ci_low'], x['ci_high'], x['verdict']))
    L += ['Check of the four-load values: the primary family of round 26 computed by this report from `fault_rate_runs.csv` against `results_v26_faults/report/primary.csv`',
          '(effect, interval and verdict): **%d of %d tests identical.**' % (same4, len(old)), '']
    # ---- family 26' ----
    prim = family(D9, MAIN, 'best', E, cells)
    for x in prim:
        o = [y for y in p4 if (y['size'], y['rate'], y['metric']) == (x['size'], x['rate'], x['metric'])][0]
        x['reference'] = 'best reference'
        x['effect_pct_four_loads'], x['verdict_four_loads'], x['p_holm_four_loads'], x['_o'] = o['effect_pct'], o['verdict'], o['p_holm'], o
    write(os.path.join(OUT, 'primary_B.csv'), prim, ['size', 'rate', 'row', 'reference', 'metric', 'n_masks', 'effect_pct', 'ci_low', 'ci_high', 'p', 'p_holm', 'verdict',
                                                     'effect_pct_four_loads', 'p_holm_four_loads', 'verdict_four_loads'])
    cnt = lambda v, k='verdict': sum(1 for x in prim if x[k] == v)  # noqa: E731
    L += ['## B.1 Family 26\' (Holm over %d): the main row against the best reference, per size and rate, THR over the nine loads' % len(prim), '',
          '| size | rate | THR: effect [95 % CI] | p (Holm) | verdict | four loads (round 26): effect, verdict | LAT at 1.0 x Lsat: effect [95 % CI] | p (Holm) | verdict | round 26: verdict |',
          '|---|---|---|---|---|---|---|---|---|---|']
    for z, rate in cells:
        a = [x for x in prim if (x['size'], x['rate'], x['metric']) == (z, rate, 'THR')][0]
        b = [x for x in prim if (x['size'], x['rate'], x['metric']) == (z, rate, 'LAT')][0]
        L.append('| %s | %s | %s | %s | **%s** | %s, %s | %s | %s | **%s** | %s |' % (z, rate, eff(a['_t']), pv(a['p_holm']), a['verdict'], eff(a['_o']['_t']), a['verdict_four_loads'],
                                                                                 eff(b['_t']), pv(b['p_holm']), b['verdict'], b['verdict_four_loads']))
    changed = [x for x in prim if x['verdict'] != x['verdict_four_loads']]
    L += ['', '**Supported %d of %d; against %d; not significant %d.** With four loads (round 26): supported %d, against %d, not significant %d. Tests whose verdict changed: %s.' % (
        cnt('supported'), len(prim), cnt('against'), cnt('n.s.'), cnt('supported', 'verdict_four_loads'), cnt('against', 'verdict_four_loads'), cnt('n.s.', 'verdict_four_loads'),
        '; '.join('%s %s %s (%s -> %s)' % (x['size'], x['rate'], x['metric'], x['verdict_four_loads'], x['verdict']) for x in changed) if changed else 'none'), '']
    # ---- secondary ----
    sec = []

    def both(row, ref, es, n, pats=None):
        a, b = D9.group(row, ref, es, n, pats), D4.group(row, ref, es, n, pats)
        return a, b
    for z, rate in cells:
        es = cellm(E, z, rate)
        for ref in ['best'] + REFS:
            for n in ('THR', 'LAT', 'P99', 'LAT05'):
                for pats, pname in ((None, 'both'), (['uniform'], 'uniform'), (['hotspot'], 'hotspot')):
                    a, b = both(MAIN, ref, es, n, pats)
                    v9 = [D9.vm(MAIN, ref, e, n, pats) for e in es]
                    v4 = [D4.vm(MAIN, ref, e, n, pats) for e in es]
                    sec.append(dict(size=z, rate=rate, row=MAIN, reference='best reference' if ref == 'best' else ref, metric=n, traffic=pname, n_masks=a[4],
                                    effect_pct=round(pct(a[0]), 2), ci_low=round(pct(a[1]), 2), ci_high=round(pct(a[2]), 2), p=float('%.4g' % a[3]),
                                    masks_behind=sum(1 for v in v9 if D9.wrong(v, n)),
                                    effect_pct_four_loads=round(pct(b[0]), 2), ci_low_four_loads=round(pct(b[1]), 2), ci_high_four_loads=round(pct(b[2]), 2),
                                    masks_behind_four_loads=sum(1 for v in v4 if D4.wrong(v, n)), difference_points=round(pct(a[0]) - pct(b[0]), 2), _a=a, _b=b))
    write(os.path.join(OUT, 'secondary_B.csv'), sec, [c for c in sec[0] if c not in ('_a', '_b')])

    def find(z, rate, ref, n, traffic='both'):
        ref = 'best reference' if ref == 'best' else ref
        return [x for x in sec if (x['size'], x['rate'], x['reference'], x['metric'], x['traffic']) == (z, rate, ref, n, traffic)][0]
    L += ['## B.2 THR of the main row against the best reference and against DeFT_P: both traffic patterns and each (nine | four | difference)', '',
          '| size | rate | against | both patterns: nine | four | difference | uniform: nine | four | difference | hotspot: nine | four | difference |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for z, rate in cells:
        for ref in ('best', 'DeFT_P'):
            L.append('| %s | %s | %s | %s |' % (z, rate, 'best reference' if ref == 'best' else ref,
                                             ' | '.join(d3(find(z, rate, ref, 'THR', t)['_a'], find(z, rate, ref, 'THR', t)['_b']) for t in ('both', 'uniform', 'hotspot'))))
    dd = [(abs(x['difference_points']), x) for x in sec if x['metric'] == 'THR' and x['reference'] == 'best reference']
    for t in ('both', 'uniform', 'hotspot'):
        m = max((d for d in dd if d[1]['traffic'] == t), key=lambda d: d[0])[1]
        ds = [x['difference_points'] for _, x in dd if x['traffic'] == t]
        L.append('')
        L.append('Against the best reference, %s: the difference (nine minus four loads) is between %+.2f and %+.2f points, mean %+.2f; lower with nine loads in %d of the %d (size, rate); the largest change: %s %s, %+.2f points.' % (
            'both patterns' if t == 'both' else t + ' traffic', min(ds), max(ds), mean(ds), sum(1 for d in ds if d < 0), len(ds), m['size'], m['rate'], m['difference_points']))
    L += ['', '## B.3 THR of the main row against each reference row (both traffic patterns; nine-load effect [95 % CI], and the difference to four loads in points)', '',
          '| size | rate | DeFT_P | DeFT_B | DeFT_Dis | DeFT_Ran | best reference |', '|---|---|---|---|---|---|---|']
    for z, rate in cells:
        L.append('| %s | %s | %s |' % (z, rate, ' | '.join('%s (%+.1f)' % (eff(find(z, rate, r, 'THR')['_a']), find(z, rate, r, 'THR')['difference_points']) for r in REFS + ['best'])))
    L += ['', '## B.4 LAT and P99 at 1.0 x Lsat and LAT at 0.5 x Lsat against the best reference (runs of round 26; the same with nine and with four loads)', '',
          '| size | rate | LAT | P99 | LAT at 0.5 x Lsat | LAT against DeFT_P |', '|---|---|---|---|---|---|']
    for z, rate in cells:
        L.append('| %s | %s | %s | %s | %s | %s |' % (z, rate, eff(find(z, rate, 'best', 'LAT')['_a']), eff(find(z, rate, 'best', 'P99')['_a']), eff(find(z, rate, 'best', 'LAT05')['_a']),
                                                 eff(find(z, rate, 'DeFT_P', 'LAT')['_a'])))
    same_lat = all(x['effect_pct'] == x['effect_pct_four_loads'] for x in sec if x['metric'] != 'THR')
    L += ['', 'Every effect in LAT, P99 and LAT at 0.5 x Lsat equals its four-load value: %s.' % ('yes' if same_lat else '**no**'), '']
    # ---- behind ----
    L += ['## B.5 Where the main row is behind: masks (value of the mask on the wrong side of 0) and (mask, traffic) cells (mean over the two seeds on the wrong side)', '',
          '| size | rate | THR behind the best reference, nine loads: masks / cells | four loads: masks / cells | THR behind DeFT_P, nine: masks / cells | four: masks / cells | LAT behind the best reference: masks / cells |',
          '|---|---|---|---|---|---|---|']
    tot = {}

    def behind(D, ref, es, n):
        return (sum(1 for e in es if D.wrong(D.vm(MAIN, ref, e, n), n)), sum(1 for e in es for p in PATTERNS if D.wrong(D.cell(MAIN, ref, e, p, n), n)))
    for z, rate in cells:
        es = cellm(E, z, rate)
        c = [behind(D9, 'best', es, 'THR'), behind(D4, 'best', es, 'THR'), behind(D9, 'DeFT_P', es, 'THR'), behind(D4, 'DeFT_P', es, 'THR'), behind(D9, 'best', es, 'LAT')]
        for i, x in enumerate(c):
            tot[i] = (tot.get(i, (0, 0))[0] + x[0], tot.get(i, (0, 0))[1] + x[1])
        L.append('| %s | %s | %s |' % (z, rate, ' | '.join('%d / %d' % x for x in c)))
    L.append('| all | all (192 masks, 384 cells) | %s |' % ' | '.join('%d / %d' % tot[i] for i in range(5)))
    L.append('')
    # ---- by the structure of the mask ----
    L += ['## B.6 The THR effect against the best reference by the number of chiplets with one functional VL (all rates of the size; nine | four | difference)', '',
          '| size | chiplets with one functional VL | masks | rates in the group | THR: nine | four | difference | LAT |', '|---|---|---|---|---|---|---|---|']
    for z in SIZES:
        for v in sorted({e['chiplets_with_one_functional_vl'] for e in E if e['size'] == z}):
            es = [e for e in E if e['size'] == z and e['chiplets_with_one_functional_vl'] == v]
            a, b = both(MAIN, 'best', es, 'THR')
            L.append('| %s | %d | %d | %s | %s | %s |' % (z, v, len(es), ', '.join(r for r in RATES if any(e['rate'] == r for e in es)), d3(a, b), eff(D9.group(MAIN, 'best', es, 'LAT'))))
    L += ['', '## B.7 The best reference: the (mask, traffic) cells in which each DeFT variant is the best (DeFT_P / DeFT_B / DeFT_Dis / DeFT_Ran; 32 cells per size and rate)', '',
          '| size | rate | THR, nine loads | THR, four loads | LAT |', '|---|---|---|---|---|']
    tb = {}
    for z, rate in cells:
        c = []
        for D, n in ((D9, 'THR'), (D4, 'THR'), (D9, 'LAT')):
            who = [D.best(e, p, n) for e in cellm(E, z, rate) for p in PATTERNS]
            k = [sum(1 for w in who if w == r) for r in REFS]
            tb[(D is D9, n)] = [x + y for x, y in zip(tb.get((D is D9, n), [0] * 4), k)]
            c.append(' / '.join(str(x) for x in k))
        L.append('| %s | %s | %s |' % (z, rate, ' | '.join(c)))
    L.append('| all | all (384 cells) | %s |' % ' | '.join(' / '.join('%d (%.0f %%)' % (x, 100.0 * x / (2 * len(E))) for x in tb[k]) for k in ((True, 'THR'), (False, 'THR'), (True, 'LAT'))))
    # ---- the load of the largest accepted throughput ----
    L += ['', '## B.8 The load at which the accepted throughput of a row is the largest', '',
          'Per (row, cell): the mean over the two seeds of the accepted throughput at each load; counted is the load with the largest mean (384 cells per row; 32 per size and rate).',
          'A largest value at the ninth load (2.4 x Lsat) means that THR is a lower bound for that row in that cell.', '',
          '| size | rate | at the ninth load: ' + ' | '.join(rows5) + ' | at the eighth load (2.0 x Lsat, the last of round 26): ' + ' | '.join(rows5) + ' |', '|---|---|' + '---|' * (2 * len(rows5))]
    tot9, tot8, seedc = {r: 0 for r in rows5}, {r: 0 for r in rows5}, {r: 0 for r in rows5}
    for z, rate in cells:
        c9, c8 = [], []
        for row in rows5:
            k9 = k8 = 0
            for e in cellm(E, z, rate):
                for p in PATTERNS:
                    lad = D9.lad(e, p)
                    m = [mean(R[(row, z, p, e['mask'], r, s)]['accepted'] for s in SEEDS) for r in lad]
                    i = max(range(9), key=lambda j: m[j])
                    k9 += i == 8
                    k8 += i == 7
                    seedc[row] += sum(1 for s in SEEDS if D9.argmax(row, e, p, s) == 8)
            tot9[row] += k9
            tot8[row] += k8
            c9.append(str(k9))
            c8.append(str(k8))
        L.append('| %s | %s | %s | %s |' % (z, rate, ' | '.join(c9), ' | '.join(c8)))
    L.append('| all | all | %s | %s |' % (' | '.join('%d' % tot9[r] for r in rows5), ' | '.join('%d' % tot8[r] for r in rows5)))
    L += ['', '(Row, cell) pairs whose largest accepted throughput is at the ninth load: **%d of %d**; per (row, cell, seed): %d of %d.' % (
        sum(tot9.values()), len(rows5) * 2 * len(E), sum(seedc.values()), len(rows5) * 2 * len(E) * len(SEEDS)), '']
    # ---- what nine loads do to THR itself ----
    L += ['## B.9 THR of a row over nine loads against its THR over four loads (per cent; mean over the masks, the two traffic patterns and the two seeds)', '',
          '| size | rate | traffic | ' + ' | '.join(rows5) + ' |', '|---|---|---|' + '---|' * len(rows5)]
    for z, rate in cells:
        for p in PATTERNS:
            c = []
            for row in rows5:
                v = [math.log(D9.val(row, e, p, s, 'THR') / D4.val(row, e, p, s, 'THR')) for e in cellm(E, z, rate) for s in SEEDS]
                c.append('%+.2f' % pct(mean(v)))
            L.append('| %s | %s | %s | %s |' % (z, rate, p, ' | '.join(c)))
    L.append('')
    # ---- absolute values ----
    L += ['## B.10 Absolute values (mean over the masks, the two traffic patterns and the two seeds): THR over nine and over four loads in flits/node/cycle', '',
          '| size | rate | row | THR, nine loads | THR, four loads | LAT at 1.0 x Lsat (cycles) |', '|---|---|---|---|---|---|']
    for z, rate in cells:
        for row in rows5:
            es = cellm(E, z, rate)
            L.append('| %s | %s | %s | %.4f | %.4f | %.1f |' % (z, rate, row, mean(D9.smean(row, e, p, 'THR') for e in es for p in PATTERNS), mean(D4.smean(row, e, p, 'THR') for e in es for p in PATTERNS),
                                                           mean(D9.smean(row, e, p, 'LAT') for e in es for p in PATTERNS)))
    L.append('')
    wmd('summary_B.md', L)
    # ---- paper data ----
    os.makedirs(PD, exist_ok=True)
    pe = []
    for x in sec:
        if x['traffic'] != 'both' or x['metric'] == 'LAT05':
            continue
        y = {k: v for k, v in x.items() if k not in ('_a', '_b', 'traffic')}
        pr = [q for q in prim if (q['size'], q['rate'], q['metric']) == (x['size'], x['rate'], x['metric'])] if x['reference'] == 'best reference' else []
        y['primary_p_holm'] = pr[0]['p_holm'] if pr else ''
        y['primary_verdict'] = pr[0]['verdict'] if pr else ''
        y['primary_verdict_four_loads'] = pr[0]['verdict_four_loads'] if pr else ''
        pe.append(y)
    write(os.path.join(PD, 'fault_rate_effects_9.csv'), pe)
    pm = []
    for e in E:
        for p in PATTERNS:
            k = '%s__%s__%s' % (e['size'], p, e['mask'])
            row = dict(size=e['size'], rate=e['rate'], faulty_vls=e['n_faulty'], mask_index=e['index'], mask=e['mask'], faults_per_chiplet=' '.join(str(x) for x in e['faults_per_chiplet']),
                       max_faults_in_a_chiplet=e['max_faults_in_a_chiplet'], chiplets_with_one_functional_vl=e['chiplets_with_one_functional_vl'], traffic=p, lsat=P[k]['lsat'],
                       best_reference_THR=D9.best(e, p, 'THR'), best_reference_THR_four_loads=D4.best(e, p, 'THR'), best_reference_LAT=D9.best(e, p, 'LAT'))
            for r in rows5:
                row['THR_%s' % r] = round(D9.smean(r, e, p, 'THR'), 6)
            for r in rows5:
                row['THR_four_loads_%s' % r] = round(D4.smean(r, e, p, 'THR'), 6)
            for n in ('LAT', 'P99'):
                for r in rows5:
                    row['%s_%s' % (n, r)] = round(D9.smean(r, e, p, n), 3)
            pm.append(row)
    write(os.path.join(PD, 'fault_rate_per_mask_9.csv'), pm)
    return L


# =====================================================================================================================
# Part C: X_i7 without faults on the nine loads
# =====================================================================================================================
C_ROWS = ['DeFT_P_i7', 'DeFT_B_i7', 'MTR_i7', 'RC_i7']
GROUPS = [('all six', RV.SIX), ('the four tuning scenarios', RV.TUNE4), ('localized and movinghot', RV.OTHER2)] + [(p, (p,)) for p in RV.SIX]


def tri(ts, fmt='%+.1f'):
    return ' / '.join(fmt % t['effect_pct'] if not isnan(t['effect_pct']) else 'n/a' for t in ts)


def tri_ci(ts):
    return ' / '.join(RV.eci(t) for t in ts)


def tri_diff(a, b):
    return ' / '.join('%+.1f' % (x['effect_pct'] - y['effect_pct']) for x, y in zip(a, b))


def part_c():
    P = json.load(open(os.path.join(R25D, 'load_points_v25.json')))
    f25, f29, f30 = os.path.join(R25D, 'eval_runs.csv'), os.path.join(R29, 'ipos7_runs.csv'), os.path.join(RES, 'ipos7_grid_runs.csv')
    R = RV.load(f25, f29, f30)
    seeds = range(121, 131)
    D9, D4 = RV.Design(R, P, seeds, loads=NINE), RV.Design(R, P, seeds, loads=FOUR)
    six = lambda z: RV.scen(z, RV.SIX)  # noqa: E731
    miss = D9.missing(C_ROWS, SIZES, six)
    n30 = sum(1 for _ in open(f30)) - 1
    dead = sum(x['dead'] for k, x in R.items() if k[0] in C_ROWS)
    L = ['# v30 Part C: the references with 7-flit interposer buffers, without faults, on the nine loads (generated by report_v30.py)', '',
         'Runs of `DeFT_P_i7`, `DeFT_B_i7`, `MTR_i7`, `RC_i7` on the six fault-free scenarios of round 25, three sizes, seeds 121-130: C2 of round 29 has the loads 0.5, 1.0, 1.4',
         'and 2.0 x Lsat (2,880 runs), this round the loads 0.2, 0.8, 1.2, 1.6 and 2.4 x Lsat (%d runs in `ipos7_grid_runs.csv`). Missing of the nine-load design: %d; dead-end' % (n30, len(miss)),
         'events: %d. The main row and the references with 4-flit buffers are the runs of round 25. **THR** = the largest accepted throughput over the nine loads, for both rows;' % dead,
         'the *four-load* value is that of C2 of round 29 (THR over the loads 0.5, 1.0, 1.4, 2.0 x Lsat for both rows), computed here from the same files. LAT and P99 at',
         '1.0 x Lsat are runs of round 29 and round 25. Effects in per cent, 2x2 / 3x3 / 4x4, with the unadjusted 95 % interval over the ten seeds; the best of a set per (size,',
         'scenario, metric). Descriptive, no family.', '']
    out = []
    sets = [('the best of the four `X_i7`', tuple(C_ROWS)), ('the best of `DeFT_P_i7` and `DeFT_B_i7`', ('DeFT_P_i7', 'DeFT_B_i7')), ('the best of `MTR_i7` and `RC_i7`', ('MTR_i7', 'RC_i7'))]
    for title, ref in sets:
        L += ['## C.%d The main row (4-flit buffers) against %s' % (sets.index((title, ref)) + 1, title), '',
              '| scenarios | THR, nine loads [95 % CI] | THR, four loads (round 29) | difference (points) | LAT at 1.0 x Lsat | P99 |', '|---|---|---|---|---|---|']
        for g, pats in GROUPS:
            so = lambda z, pats=pats: RV.scen(z, pats)  # noqa: E731
            t9 = [D9.test(MAIN, ref, z, so(z), 'THR', g) for z in SIZES]
            t4 = [D4.test(MAIN, ref, z, so(z), 'THR', g) for z in SIZES]
            tl = [D9.test(MAIN, ref, z, so(z), 'LAT', g) for z in SIZES]
            tp = [D9.test(MAIN, ref, z, so(z), 'P99', g) for z in SIZES]
            L.append('| %s | %s | %s | %s | %s | %s |' % (g, tri_ci(t9), tri_ci(t4), tri_diff(t9, t4), tri_ci(tl), tri_ci(tp)))
            for z, a, b, c, d in zip(SIZES, t9, t4, tl, tp):
                out.append(dict(size=z, scenarios=g, references=title.replace('`', ''), metric='THR', effect_pct=a['effect_pct'], ci_low=a['ci_low'], ci_high=a['ci_high'], p=a['p'],
                                effect_pct_four_loads=b['effect_pct'], ci_low_four_loads=b['ci_low'], ci_high_four_loads=b['ci_high'], difference_points=round(a['effect_pct'] - b['effect_pct'], 2)))
                for n, t in (('LAT', c), ('P99', d)):
                    out.append(dict(size=z, scenarios=g, references=title.replace('`', ''), metric=n, effect_pct=t['effect_pct'], ci_low=t['ci_low'], ci_high=t['ci_high'], p=t['p'],
                                    effect_pct_four_loads=t['effect_pct'], ci_low_four_loads=t['ci_low'], ci_high_four_loads=t['ci_high'], difference_points=0.0))
        L.append('')
    # against each row, the best reference, and what nine loads do to THR
    L += ['## C.4 Against each `X_i7` row over the six scenarios, and each row against itself with 4-flit buffers (THR: nine loads, four loads in brackets)', '',
          '| row | the main row against it: THR | LAT | the row against itself with 4-flit buffers: THR | LAT |', '|---|---|---|---|---|']
    for r in C_ROWS:
        a9 = [D9.test(MAIN, r, z, six(z), 'THR') for z in SIZES]
        a4 = [D4.test(MAIN, r, z, six(z), 'THR') for z in SIZES]
        s9 = [D9.test(r, r[:-3], z, six(z), 'THR') for z in SIZES]
        s4 = [D4.test(r, r[:-3], z, six(z), 'THR') for z in SIZES]
        L.append('| `%s` | %s (%s) | %s | %s (%s) | %s |' % (r, tri(a9), tri(a4), tri([D9.test(MAIN, r, z, six(z), 'LAT') for z in SIZES]), tri(s9), tri(s4),
                                                        tri([D9.test(r, r[:-3], z, six(z), 'LAT') for z in SIZES])))
    L += ['', '## C.5 Which `X_i7` is the best in THR (cells of size and scenario, 18), and the load of the largest accepted throughput', '',
          '| | ' + ' | '.join('`%s`' % r for r in C_ROWS) + ' | the main row |', '|---|' + '---|' * (len(C_ROWS) + 1)]
    for D, lab in ((D9, 'best of the four in THR, nine loads'), (D4, 'best of the four in THR, four loads')):
        who = [D.best(tuple(C_ROWS), z, sc, 'THR') for z in SIZES for sc in six(z)]
        L.append('| %s | %s | |' % (lab, ' | '.join(str(sum(1 for w in who if w == r)) for r in C_ROWS)))
    top = []
    for r in C_ROWS + [MAIN]:
        t, n = 0, 0
        for z in SIZES:
            a, b = D9.top_count(r, z, six(z))
            t, n = t + a, n + b
        top.append('%d of %d' % (t, n))
    L.append('| (scenario, seed) cells whose largest accepted throughput is at the ninth load | %s |' % ' | '.join(top))
    c = []
    for r in C_ROWS + [MAIN]:
        v = [math.log(D9.val(r, z, sc, s, 'THR') / D4.val(r, z, sc, s, 'THR')) for z in SIZES for sc in six(z) for s in seeds]
        c.append('%+.2f %%' % pct(mean(v)))
    L.append('| THR over nine loads against THR over four loads (mean over sizes, scenarios, seeds) | %s |' % ' | '.join(c))
    L.append('')
    write(os.path.join(PD, 'equal_area_i7_9.csv'), out)
    wmd('summary_C.md', L)
    return L


# =====================================================================================================================
# Part D: two loads beyond the ladder
# =====================================================================================================================
MULTS11 = MULTS9 + (3.0, 4.0)
D_FF = ['DeFT_P', 'DeFT_B', 'MTR', 'RC', 'XY_SP', MAIN]
D_FAULT = [MAIN, 'DeFT_P', 'DeFT_B', 'DeFT_Dis', 'DeFT_Ran']
NORTH = {'2x2': '0x1111', '3x3': '0x111111111', '4x4': '0x1111111111111111'}
HIGHEST = ((9, '2.4'), (10, '3.0'), (11, '4.0'))


def part_d():
    B = lp()['beyond']
    P11 = {k: dict(eval=list(v['eval']) + list(v['beyond']), lsat=v['lsat']) for k, v in B.items()}
    fb = os.path.join(RES, 'beyond_runs.csv')
    Ra = RV.load(os.path.join(R25D, 'eval_runs.csv'), fb)
    Rb = RV.load(os.path.join(R29, 'heldout_runs.csv'), fb)
    S25, S29 = range(121, 131), range(181, 191)
    DA = {h: RV.Design(Ra, P11, S25, loads=range(h)) for h, _ in HIGHEST}
    DB = {h: RV.Design(Rb, P11, S29, loads=range(h)) for h, _ in HIGHEST}
    six = lambda z: RV.scen(z, RV.SIX)  # noqa: E731
    newp = lambda z: RV.scen(z, RV.NEWP)  # noqa: E731
    flt = lambda z: [('uniform', NORTH[z]), ('hotspot', NORTH[z])]  # noqa: E731
    groups = [('round 25, fault-free', DA, six, D_FF), ('round 25, the north VL of every chiplet faulty', DA, flt, D_FAULT), ('round 29', DB, newp, D_FF)]
    miss = sum(len(D[11].missing(rows, SIZES, so, loads=(9, 10))) for _, D, so, rows in groups)
    nb = sum(1 for _ in open(fb)) - 1
    dead = sum(int(r['dead_ends']) for r in csv.DictReader(open(fb)))
    L = ['# v30 Part D: two loads beyond the ladder (descriptive, no test; generated by report_v30.py)', '',
         'Loads at 3.0 and 4.0 x Lsat of DeFT_P, next to the nine loads of the ladder (0.2 to 2.4 x Lsat) of rounds 25 and 29: the six fault-free scenarios of round 25 and its two',
         'scenarios with the north VL of every chiplet faulty (seeds 121-130), and tornado, neighbour and randperm of round 29 (seeds 181-190). Runs in `beyond_runs.csv`: %d;' % nb,
         'missing: %d; dead-end events: %d. The paper defines THR over the nine loads; here THR is also taken over ten and over eleven loads ("highest load 3.0", "4.0").' % (miss, dead),
         'Effects in per cent, 2x2 / 3x3 / 4x4, with the unadjusted 95 % interval over the ten seeds. The best reference is chosen again for each highest load, per (size, scenario).', '']

    def sname(sc, z):
        return sc[0] + ('+f' if int(sc[1], 16) else '')

    def acc(D, row, z, sc, i):
        return mean([D.run(row, z, sc, i, s)['accepted'] for s in D.seeds])

    def latm(D, row, z, sc, i):
        return mean([D.run(row, z, sc, i, s)['latency'] for s in D.seeds])
    # ---- D.1 effects by the highest load ----
    eff_rows = []

    def eline(label, D, so, ref, refname, pats_label):
        ts = {h: [D[h].test(MAIN, ref, z, so(z), 'THR') for z in SIZES] for h, _ in HIGHEST}
        far = []
        for h, hn in HIGHEST:
            for z, t in zip(SIZES, ts[h]):
                eff_rows.append(dict(size=z, scenarios=pats_label, reference=refname, highest_load_x_lsat=hn, effect_pct=t['effect_pct'], ci_low=t['ci_low'], ci_high=t['ci_high'], p=t['p'],
                                     difference_to_2_4_points=round(t['effect_pct'] - ts[9][SIZES.index(z)]['effect_pct'], 2)))
        for z, a, b, c in zip(SIZES, ts[9], ts[10], ts[11]):
            if abs(b['effect_pct'] - a['effect_pct']) > 1 or abs(c['effect_pct'] - a['effect_pct']) > 1:
                far.append('%s (%+.1f, %+.1f)' % (z, b['effect_pct'] - a['effect_pct'], c['effect_pct'] - a['effect_pct']))
        L.append('| %s | %s | %s | %s | %s | %s |' % (label, refname, tri_ci(ts[9]), tri_ci(ts[10]), tri_ci(ts[11]), '; '.join(far) if far else '-'))
        return far
    L += ['## D.1 THR of the main row against DeFT_P and against the best reference, with the highest load at 2.4 (the paper), 3.0 and 4.0 x Lsat', '',
          'Last column: the sizes at which the effect differs by more than 1 point from that at 2.4 x Lsat (in brackets: the difference at 3.0 and at 4.0, in points).', '',
          '| scenarios | against | highest load 2.4 x Lsat | 3.0 x Lsat | 4.0 x Lsat | differs by more than 1 point |', '|---|---|---|---|---|---|']
    nfar = 0
    for label, D, so, refs in (('the six scenarios of round 25 together', DA, six, tuple(RV.REFS5)), ('tornado, neighbour, randperm together', DB, newp, tuple(RV.REFS5)),
                               ('uniform+f and hotspot+f together', DA, flt, tuple(V26.REFS))):
        eline(label, D, so, 'DeFT_P', 'DeFT_P', label)
        eline(label, D, so, refs, 'the best of the five references' if refs == tuple(RV.REFS5) else 'the best of the four DeFT variants', label)
    for D, pats, mk, refs, rn in ((DA, RV.SIX, None, tuple(RV.REFS5), 'the best of the five references'), (DB, RV.NEWP, None, tuple(RV.REFS5), 'the best of the five references'),
                                  (DA, ('uniform', 'hotspot'), NORTH, tuple(V26.REFS), 'the best of the four DeFT variants')):
        for p in pats:
            so = (lambda z, p=p: [(p, NORTH[z])]) if mk else (lambda z, p=p: RV.scen(z, [p]))
            lab = p + ('+f' if mk else '')
            nfar += len(eline(lab, D, so, 'DeFT_P', 'DeFT_P', lab))
            nfar += len(eline(lab, D, so, refs, rn, lab))
    L += ['', 'Cells (scenario, size, reference) of the single scenarios in which the effect differs by more than 1 point from that at 2.4 x Lsat: %d of %d.' % (nfar, 11 * 3 * 2), '']
    # ---- D.2 the accepted throughput beyond the ladder ----
    L += ['## D.2 Beyond 2.4 x Lsat: the change of the accepted throughput and the share of the offered load that is delivered', '',
          'Mean over the ten seeds. *Change*: accepted throughput at the higher load against the lower, in per cent. *Delivered*: accepted / offered (flits per node and cycle).', '',
          '| scenario | size | row | accepted at 2.4 x Lsat | change 2.4 -> 3.0 | change 3.0 -> 4.0 | delivered at 2.4 | at 3.0 | at 4.0 | load of the largest accepted throughput (x Lsat) |',
          '|---|---|---|---|---|---|---|---|---|---|']
    lad = []
    rising = {}
    for gname, D, so, rows in groups:
        D11 = D[11]
        for z in SIZES:
            for sc in so(z):
                rates = P11['%s__%s__%s__p2' % (z, sc[0], sc[1])]['eval']
                for row in rows:
                    a = [acc(D11, row, z, sc, i) for i in range(11)]
                    lt = [latm(D11, row, z, sc, i) for i in range(11)]
                    c1, c2 = 100 * (a[9] / a[8] - 1), 100 * (a[10] / a[9] - 1)
                    k = max(range(11), key=lambda i: a[i])
                    L.append('| %s | %s | %s | %.4f | %+.1f %% | %+.1f %% | %.0f %% | %.0f %% | %.0f %% | %s |' % (
                        sname(sc, z), z, row, a[8], c1, c2, 100 * a[8] / (8 * rates[8]), 100 * a[9] / (8 * rates[9]), 100 * a[10] / (8 * rates[10]), MULTS11[k]))
                    rising.setdefault((sname(sc, z), z), []).append((row, 100 * (a[10] / a[8] - 1), 100 * (max(a) / max(a[:9]) - 1)))
                    for i in range(11):
                        lad.append(dict(scenario=sname(sc, z), size=z, row=row, load_index=i + 1, load_x_lsat=MULTS11[i], rate=rates[i], offered_flits_per_node_cycle=round(8 * rates[i], 6),
                                        accepted_mean=round(a[i], 6), latency_mean=round(lt[i], 3), delivered_share=round(a[i] / (8 * rates[i]), 4)))
    L += ['', '## D.3 Per scenario and size: the change of the accepted throughput from 2.4 to 4.0 x Lsat over the rows (lowest to highest), and the gain of the largest accepted',
          'throughput when the two loads are added (max over eleven loads against max over nine)', '',
          '| scenario | 2x2: change 2.4 -> 4.0 | THR gain | 3x3: change | THR gain | 4x4: change | THR gain |', '|---|---|---|---|---|---|---|']
    for s in [p for p in RV.SIX] + ['uniform+f', 'hotspot+f'] + list(RV.NEWP):
        c = []
        for z in SIZES:
            v = rising[(s, z)]
            c.append('%+.1f to %+.1f %%' % (min(x[1] for x in v), max(x[1] for x in v)))
            c.append('%+.1f to %+.1f %%' % (min(x[2] for x in v), max(x[2] for x in v)))
        L.append('| %s | %s |' % (s, ' | '.join(c)))
    # ---- D.4 hotspot on 3x3 and 4x4 ----
    L += ['', '## D.4 Hotspot traffic on 3x3 and 4x4: the accepted throughput of every row at the eleven loads (mean over the ten seeds, flits/node/cycle)', '']
    for z in ('3x3', '4x4'):
        sc = ('hotspot', RV.FREE[z])
        L += ['### %s' % z, '', '| row | ' + ' | '.join('%s' % m for m in MULTS11) + ' |', '|---|' + '---|' * 11]
        for row in D_FF:
            L.append('| %s | %s |' % (row, ' | '.join('%.4f' % acc(DA[11], row, z, sc, i) for i in range(11))))
        L += ['', '| THR of the main row against DeFT_P, highest load at | ' + ' | '.join('%s' % MULTS11[h - 1] for h in range(6, 12)) + ' |', '|---|' + '---|' * 6]
        ts = [RV.Design(Ra, P11, S25, loads=range(h)).test(MAIN, 'DeFT_P', z, [sc], 'THR') for h in range(6, 12)]
        L.append('| effect [95 % CI] | ' + ' | '.join(RV.eci(t) for t in ts) + ' |')
        tb = [RV.Design(Ra, P11, S25, loads=range(h)).test(MAIN, tuple(RV.REFS5), z, [sc], 'THR') for h in range(6, 12)]
        L.append('| against the best of the five references | ' + ' | '.join(RV.eci(t) for t in tb) + ' |')
        L.append('')
    write(os.path.join(PD, 'beyond_ladder.csv'), lad)
    write(os.path.join(PD, 'beyond_effects.csv'), eff_rows)
    wmd('summary_D.md', L)
    return L


# =====================================================================================================================
# Part E: the DeFT variants with 7-flit interposer buffers under faults
# =====================================================================================================================
def part_e():
    P = lp()['fault']
    E = masks()
    fi = os.path.join(RES, 'ipos7_fault_runs.csv')
    R, twice = load_fault(os.path.join(R26, 'fault_rate_runs.csv'), os.path.join(RES, 'fault_grid_runs.csv'), fi, os.path.join(R29, 'depth_fault_runs.csv'))

    def has(rows, e):
        return all((r, e['size'], p, e['mask'], x, s) in R for r in rows for p in PATTERNS for x in P['%s__%s__%s' % (e['size'], p, e['mask'])]['eval'] for s in SEEDS)
    E2 = [e for e in E if has(I7_PB, e)]
    E4 = [e for e in E2 if has(I7_ALL, e)]
    cells = [(z, rate) for z in SIZES for rate in RATES if len(cellm(E2, z, rate)) == 16]
    cells4 = [(z, rate) for z, rate in cells if len(cellm(E4, z, rate)) == 16]
    ni = sum(1 for _ in open(fi)) - 1
    dead = sum(int(r['dead_ends']) for r in csv.DictReader(open(fi)))
    D2, D4r = FD(R, P, E2, I7_PB, NINE), FD(R, P, E4, I7_ALL, NINE)
    D2f = FD(R, P, E2, I7_PB, FOUR)
    D0 = FD(R, P, E, REFS, NINE)
    L = ['# v30 Part E: the DeFT variants with 7-flit interposer buffers under faults (seeds 151, 152; generated by report_v30.py)', '',
         'Runs in `ipos7_fault_runs.csv`: %d; a run that is in two files or twice in one: %d; dead-end events: %d. Masks with all runs of `DeFT_P_i7` and `DeFT_B_i7`: %d of 192; with' % (ni, len(twice), dead, len(E2)),
         'all runs of the four variants: %d. The nine loads of a cell are those of DeFT_P with 4-flit buffers on the mask; the main row (4-flit buffers) and the variants with' % len(E4),
         '4-flit buffers are the runs of round 26 and of Part B. THR over the nine loads; LAT, P99 at 1.0 x Lsat; unit = mask; effect [95 % CI] over the 16 masks of a (size, rate).',
         'A variant with these buffers has 1.24 times the router area of DeFT with 4-flit buffers when the hierarchy is kept, the main row 1.22 to 1.25 (round 29, answer 6).', '']
    prim = family(D2, MAIN, 'best', E2, cells)
    for x in prim:
        x['reference'] = 'best of DeFT_P_i7, DeFT_B_i7'
    write(os.path.join(OUT, 'primary_E.csv'), prim, ['size', 'rate', 'row', 'reference', 'metric', 'n_masks', 'effect_pct', 'ci_low', 'ci_high', 'p', 'p_holm', 'verdict'])
    cnt = lambda v: sum(1 for x in prim if x['verdict'] == v)  # noqa: E731
    L += ['## E.1 Family 30 (Holm over %d): the main row (4-flit buffers) against the best of `DeFT_P_i7` and `DeFT_B_i7`, per size and rate' % len(prim), '',
          '| size | rate | THR: effect [95 % CI] | p (Holm) | verdict | LAT at 1.0 x Lsat: effect [95 % CI] | p (Holm) | verdict |', '|---|---|---|---|---|---|---|---|']
    for z, rate in cells:
        a = [x for x in prim if (x['size'], x['rate'], x['metric']) == (z, rate, 'THR')][0]
        b = [x for x in prim if (x['size'], x['rate'], x['metric']) == (z, rate, 'LAT')][0]
        L.append('| %s | %s | %s | %s | **%s** | %s | %s | **%s** |' % (z, rate, eff(a['_t']), pv(a['p_holm']), a['verdict'], eff(b['_t']), pv(b['p_holm']), b['verdict']))
    L += ['', '**Supported %d of %d; against %d; not significant %d.**%s' % (cnt('supported'), len(prim), cnt('against'), cnt('n.s.'),
                                                                         '' if len(cells) == 12 else ' The family is over the (size, rate) that were run: %s.' % ', '.join('%s %s' % c for c in cells)), '']
    out = []

    def rec(z, rate, row, ref, traffic, n, t, behind=''):
        out.append(dict(size=z, rate=rate, row=row, references=ref, traffic=traffic, metric=n, n_masks=t[4], effect_pct=round(pct(t[0]), 2), ci_low=round(pct(t[1]), 2),
                        ci_high=round(pct(t[2]), 2), p=float('%.4g' % t[3]) if t[4] > 1 else '', masks_behind=behind))
    # ---- E.2 next to the references with 4-flit buffers and with 6-flit buffers ----
    L += ['## E.2 The same comparison next to the references with 4-flit buffers (Part B) and with 6-flit buffers (C3 of round 29: the rates 1/16 and 4/16, four loads)', '',
          'Against the best of the two DeFT variants with 6-flit buffers THR is over four loads for both rows (C3 ran four loads); the column before it gives the comparison',
          'with the 7-flit interposer buffers over the same four loads.', '',
          '| size | rate | metric | best of the four variants, 4-flit buffers (Part B) | best of `DeFT_P_i7`, `DeFT_B_i7`, nine loads | the same, four loads | best of `DeFT_P_d6`, `DeFT_B_d6`, four loads |',
          '|---|---|---|---|---|---|---|']
    E6 = [e for e in E if all((r, e['size'], p, e['mask'], P['%s__%s__%s' % (e['size'], p, e['mask'])]['eval'][i], s) in R for r in D6 for p in PATTERNS for i in FOUR for s in SEEDS)]
    D6f = FD(R, P, E6, D6, FOUR)
    for z, rate in cells:
        es = cellm(E2, z, rate)
        for n in ('THR', 'LAT', 'P99'):
            t0, t2, t2f = D0.group(MAIN, 'best', es, n), D2.group(MAIN, 'best', es, n), D2f.group(MAIN, 'best', es, n)
            e6 = cellm(E6, z, rate)
            t6 = D6f.group(MAIN, 'best', e6, n) if len(e6) == 16 else None
            L.append('| %s | %s | %s | %s | %s | %s | %s |' % (z, rate, n, eff(t0), eff(t2), eff(t2f), eff(t6) if t6 else 'not run'))
            rec(z, rate, MAIN, 'best of the four DeFT variants with 4-flit buffers', 'both', n, t0)
            rec(z, rate, MAIN, 'best of DeFT_P_i7 and DeFT_B_i7', 'both', n, t2, sum(1 for e in es if D2.wrong(D2.vm(MAIN, 'best', e, n), n)))
            rec(z, rate, MAIN, 'best of DeFT_P_i7 and DeFT_B_i7, THR over four loads', 'both', n, t2f)
            if t6:
                rec(z, rate, MAIN, 'best of DeFT_P_d6 and DeFT_B_d6, THR over four loads', 'both', n, t6)
    # ---- E.3 the four variants ----
    L += ['', '## E.3 With `DeFT_Dis_i7` and `DeFT_Ran_i7` (E2, E3): the main row against the best of the four variants with these buffers, and the change against the best of two', '']
    if cells4:
        L += ['| size | rate | THR: best of four | best of two | difference (points) | LAT: best of four | best of two | difference | cells in which `DeFT_Dis_i7` or `DeFT_Ran_i7` is the best: THR / LAT (of 32) |',
              '|---|---|---|---|---|---|---|---|---|']
        for z, rate in cells4:
            es = cellm(E4, z, rate)
            c = []
            for n in ('THR', 'LAT'):
                a, b = D4r.group(MAIN, 'best', es, n), D2.group(MAIN, 'best', es, n)
                c += [eff(a), eff(b), '%+.2f' % (pct(a[0]) - pct(b[0]))]
                rec(z, rate, MAIN, 'best of the four DeFT variants with 7-flit interposer buffers', 'both', n, a, sum(1 for e in es if D4r.wrong(D4r.vm(MAIN, 'best', e, n), n)))
            who = [[D4r.best(e, p, n) for e in es for p in PATTERNS] for n in ('THR', 'LAT')]
            L.append('| %s | %s | %s | %s |' % (z, rate, ' | '.join(c), ' / '.join(str(sum(1 for w in ws if w in I7_DR)) for ws in who)))
        miss4 = [c for c in cells if c not in cells4]
        L += ['', '(Size, rate) without the two further variants: %s.' % (', '.join('%s %s' % c for c in miss4) if miss4 else 'none'), '']
    else:
        L += ['Not run (dropped by the time rule, or not finished when this report was written).', '']
    # ---- E.4 each traffic pattern, each row, P99, LAT05 ----
    L += ['## E.4 Each traffic pattern, P99 and LAT at 0.5 x Lsat: the main row against the best of `DeFT_P_i7` and `DeFT_B_i7`', '',
          '| size | rate | THR, uniform | THR, hotspot | LAT, uniform | LAT, hotspot | P99 | LAT at 0.5 x Lsat |', '|---|---|---|---|---|---|---|---|']
    for z, rate in cells:
        es = cellm(E2, z, rate)
        c = []
        for n, pats, tn in (('THR', ['uniform'], 'uniform'), ('THR', ['hotspot'], 'hotspot'), ('LAT', ['uniform'], 'uniform'), ('LAT', ['hotspot'], 'hotspot'), ('P99', None, 'both'), ('LAT05', None, 'both')):
            t = D2.group(MAIN, 'best', es, n, pats)
            c.append(eff(t))
            if not (n == 'P99'):
                rec(z, rate, MAIN, 'best of DeFT_P_i7 and DeFT_B_i7', tn, n, t)
        L.append('| %s | %s | %s |' % (z, rate, ' | '.join(c)))
    L += ['', '## E.5 Against each row, and each `X_i7` against itself with 4-flit buffers (what the area buys a DeFT variant under faults)', '',
          '| size | rate | row | the main row against it: THR | LAT | the row against itself with 4-flit buffers: THR | LAT | P99 |', '|---|---|---|---|---|---|---|---|']
    for z, rate in cells:
        for r in I7_ALL:
            es = [e for e in cellm(E2, z, rate) if has([r], e)]
            if len(es) != 16:
                continue
            a, b = D2.group(MAIN, r, es, 'THR'), D2.group(MAIN, r, es, 'LAT')
            s = [D2.group(r, r[:-3], es, n) for n in ('THR', 'LAT', 'P99')]
            L.append('| %s | %s | `%s` | %s | %s | %s |' % (z, rate, r, eff(a), eff(b), ' | '.join(eff(x) for x in s)))
            rec(z, rate, MAIN, r, 'both', 'THR', a)
            rec(z, rate, MAIN, r, 'both', 'LAT', b)
            for n, x in zip(('THR', 'LAT', 'P99'), s):
                rec(z, rate, r, r[:-3] + ' (itself with 4-flit buffers)', 'both', n, x)
    L += ['', '## E.6 Where the main row is behind the best of `DeFT_P_i7` and `DeFT_B_i7`: masks (of 16) and (mask, traffic) cells (of 32)', '',
          '| size | rate | THR: masks / cells | LAT: masks / cells | the best of the two is `DeFT_B_i7` (cells of 32): THR / LAT |', '|---|---|---|---|---|']
    tot = [0, 0, 0, 0]
    for z, rate in cells:
        es = cellm(E2, z, rate)
        c = []
        for i, n in enumerate(('THR', 'LAT')):
            nm = sum(1 for e in es if D2.wrong(D2.vm(MAIN, 'best', e, n), n))
            nc = sum(1 for e in es for p in PATTERNS if D2.wrong(D2.cell(MAIN, 'best', e, p, n), n))
            tot[2 * i] += nm
            tot[2 * i + 1] += nc
            c.append('%d / %d' % (nm, nc))
        who = [sum(1 for e in es for p in PATTERNS if D2.best(e, p, n) == 'DeFT_B_i7') for n in ('THR', 'LAT')]
        L.append('| %s | %s | %s | %d / %d |' % (z, rate, ' | '.join(c), who[0], who[1]))
    L.append('| all | all (%d masks, %d cells) | %d / %d | %d / %d | |' % (len(E2), 2 * len(E2), tot[0], tot[1], tot[2], tot[3]))
    L.append('')
    write(os.path.join(PD, 'equal_area_faults_i7.csv'), out)
    wmd('summary_E.md', L)
    return L


# =====================================================================================================================
# Part F: three more rows on the nine loads
# =====================================================================================================================
def part_f():
    P = lp()['fault']
    E = masks()
    R, twice = load_fault(os.path.join(R26, 'fault_rate_runs.csv'), os.path.join(RES, 'fault_grid_runs.csv'), os.path.join(R28, 'fault_runs.csv'),
                          os.path.join(RES, 'early_fault_grid_runs.csv'), os.path.join(R28, 'novlrep_runs.csv'), os.path.join(RES, 'novlrep_grid_runs.csv'))
    D9, D4 = FD(R, P, E, REFS, NINE), FD(R, P, E, REFS, FOUR)

    def has(row, e):
        return all((row, e['size'], p, e['mask'], x, s) in R for p in PATTERNS for x in P['%s__%s__%s' % (e['size'], p, e['mask'])]['eval'] for s in SEEDS)

    def cells_of(row):
        return [(z, rate) for z in SIZES for rate in RATES if sum(1 for e in cellm(E, z, rate) if has(row, e)) == 16]
    out = []

    def rec(part, z, rate, row, ref, n, a, b, extra=None):
        d = dict(part=part, size=z, rate=rate, row=row, reference=ref, metric=n, effect_pct=round(pct(a[0]), 2), ci_low=round(pct(a[1]), 2), ci_high=round(pct(a[2]), 2),
                 effect_pct_four_loads=round(pct(b[0]), 2), ci_low_four_loads=round(pct(b[1]), 2), ci_high_four_loads=round(pct(b[2]), 2), share_of_main_gain_pct='', share_four_loads_pct='')
        d.update(extra or {})
        out.append(d)
    L = ['# v30 Part F: three more rows of earlier rounds on the nine loads (descriptive; seeds 151, 152; generated by report_v30.py)', '',
         'Each row has the four loads of its round and, from this round, the five other loads of the ladder. THR over the nine loads next to THR over the four loads; LAT at',
         '1.0 x Lsat is a run of the earlier round. Unit = mask; effect [95 %% CI] over the 16 masks of a (size, rate). A (row, cell, load, seed) in two files or twice: %d.' % len(twice), '']
    # ---- F1 ----
    c1 = cells_of(SECOND)
    L += ['## F.1 `CI_heurLA_O_LF` (round 26) against the main row and against the best reference', '']
    if c1:
        L += ['| size | rate | THR against the main row: nine | four | difference | LAT against the main row | THR against the best reference: nine | four | difference | LAT against the best reference |',
              '|---|---|---|---|---|---|---|---|---|---|']
        for z, rate in c1:
            es = cellm(E, z, rate)
            a, b = D9.group(SECOND, MAIN, es, 'THR'), D4.group(SECOND, MAIN, es, 'THR')
            c, d = D9.group(SECOND, 'best', es, 'THR'), D4.group(SECOND, 'best', es, 'THR')
            la, lb_ = D9.group(SECOND, MAIN, es, 'LAT'), D9.group(SECOND, 'best', es, 'LAT')
            L.append('| %s | %s | %s | %s | %s | %s |' % (z, rate, d3(a, b), eff(la), d3(c, d), eff(lb_)))
            rec('F1', z, rate, SECOND, MAIN, 'THR', a, b)
            rec('F1', z, rate, SECOND, MAIN, 'LAT', la, la)
            rec('F1', z, rate, SECOND, 'best reference', 'THR', c, d)
            rec('F1', z, rate, SECOND, 'best reference', 'LAT', lb_, lb_)
    else:
        L.append('Not run (dropped by the time rule, or not finished when this report was written).')
    # ---- F2 ----
    c2 = cells_of('EB_best')
    L += ['', '## F.2 `EB_best` (round 28): against the main row, and the share of the main row\'s gain over DeFT_P that it reaches', '',
          'Share = (mean over the 16 masks of the log ratio of `EB_best` against DeFT_P) / (the same of the main row), as round 28 (D.3).', '']
    if c2:
        L += ['| size | rate | traffic | share of the THR gain: nine loads | four loads | share of the LAT gain | the main row against `EB_best`, THR: nine | four | difference | LAT |',
              '|---|---|---|---|---|---|---|---|---|---|']
        for z, rate in c2:
            es = cellm(E, z, rate)
            for traffic, pats in (('both', None), ('uniform', ['uniform']), ('hotspot', ['hotspot'])):
                sh = []
                for D in (D9, D4):
                    x, y = D.group('EB_best', 'DeFT_P', es, 'THR', pats)[0], D.group(MAIN, 'DeFT_P', es, 'THR', pats)[0]
                    sh.append(100 * x / y if y else NAN)
                xl, yl = D9.group('EB_best', 'DeFT_P', es, 'LAT', pats)[0], D9.group(MAIN, 'DeFT_P', es, 'LAT', pats)[0]
                a, b = D9.group(MAIN, 'EB_best', es, 'THR', pats), D4.group(MAIN, 'EB_best', es, 'THR', pats)
                la = D9.group(MAIN, 'EB_best', es, 'LAT', pats)
                L.append('| %s | %s | %s | %.0f %% | %.0f %% | %.0f %% | %s | %s |' % (z, rate, traffic, sh[0], sh[1], 100 * xl / yl if yl else NAN, d3(a, b), eff(la)))
                if traffic == 'both':
                    rec('F2', z, rate, MAIN, 'EB_best', 'THR', a, b, dict(share_of_main_gain_pct=round(sh[0], 1), share_four_loads_pct=round(sh[1], 1)))
                    rec('F2', z, rate, MAIN, 'EB_best', 'LAT', la, la, dict(share_of_main_gain_pct=round(100 * xl / yl, 1), share_four_loads_pct=round(100 * xl / yl, 1)))
    else:
        L.append('Not run (dropped by the time rule, or not finished when this report was written).')
    # ---- F3 ----
    c3 = cells_of('LB_noVLrep')
    L += ['', '## F.3 `LB_noVLrep` (round 28) against the main row', '',
          'The criterion of round 28: the reports across the VLs are called unnecessary if, for every size and rate, the 95 % interval lies within +-1 % in THR and +-3 % in LAT.', '']
    if c3:
        L += ['| size | rate | THR: nine | four | difference | THR within +-1 % (nine loads) | with four loads | LAT at 1.0 x Lsat | LAT within +-3 % |', '|---|---|---|---|---|---|---|---|---|']
        ok = ok4 = okl = True
        for z, rate in c3:
            es = cellm(E, z, rate)
            a, b = D9.group('LB_noVLrep', MAIN, es, 'THR'), D4.group('LB_noVLrep', MAIN, es, 'THR')
            la = D9.group('LB_noVLrep', MAIN, es, 'LAT')
            w = pct(a[1]) >= -1.0 and pct(a[2]) <= 1.0
            w4 = pct(b[1]) >= -1.0 and pct(b[2]) <= 1.0
            wl = pct(la[1]) >= -3.0 and pct(la[2]) <= 3.0
            ok, ok4, okl = ok and w, ok4 and w4, okl and wl
            L.append('| %s | %s | %s | %s | %s | %s | %s |' % (z, rate, d3(a, b), 'yes' if w else '**no**', 'yes' if w4 else '**no**', eff(la), 'yes' if wl else '**no**'))
            rec('F3', z, rate, 'LB_noVLrep', MAIN, 'THR', a, b)
            rec('F3', z, rate, 'LB_noVLrep', MAIN, 'LAT', la, la)
        L += ['', '**Every THR interval within +-1 %% with nine loads: %s** (with four loads: %s); every LAT interval within +-3 %%: %s (%d of 12 (size, rate) were run).' % (
            'yes' if ok else 'no', 'yes' if ok4 else 'no', 'yes' if okl else 'no', len(c3))]
    else:
        L.append('Not run (dropped by the time rule, or not finished when this report was written).')
    L.append('')
    if out:
        write(os.path.join(PD, 'grid_more.csv'), out)
    wmd('summary_F.md', L)
    return L


def has_rows(fn, names):
    f = os.path.join(RES, fn)
    if not os.path.exists(f):
        return False
    return any(r['variant'].rsplit('-p', 1)[0] in names for r in csv.DictReader(open(f)))


def paper_readme():
    T = [('fault_rate_effects_9.csv', 'Part B: `fault_rate_effects.csv` of round 26 with THR over the nine loads: the main row against the best reference and against each DeFT variant, '
          'per size and fault rate, with the four-load value of round 26 and the difference; the verdicts of family 26\' and of round 26', 'size x rate x reference x metric'),
         ('fault_rate_per_mask_9.csv', 'Part B: `fault_rate_per_mask.csv` of round 26 with THR over the nine loads (and over the four loads in further columns): per mask and traffic '
          'pattern, the best reference and THR, LAT and P99 of the five rows (mean over the two seeds)', 'size x rate x mask x traffic'),
         ('equal_area_i7_9.csv', 'Part C: the main row against the best of the four references with 7-flit interposer buffers, the best of the two DeFT variants and the best of MTR and '
          'RC with these buffers, without faults, THR over the nine loads on both sides, with the four-load value of round 29', 'size x scenario group x set of references x metric'),
         ('equal_area_faults_i7.csv', 'Part E: under random VL faults the main row (4-flit buffers) against the DeFT variants with 7-flit interposer buffers (the best of two, the best of '
          'four where run, each row), next to the comparisons with 4-flit and with 6-flit buffers; each variant against itself with 4-flit buffers', 'size x rate x row x references x traffic x metric'),
         ('beyond_ladder.csv', 'Part D: mean accepted throughput, mean latency and delivered share of every row at the eleven loads (0.2 to 4.0 x Lsat)', 'scenario x size x row x load'),
         ('beyond_effects.csv', 'Part D: the THR effect of the main row against DeFT_P and against the best reference with the highest load at 2.4, 3.0 and 4.0 x Lsat', 'scenarios x size x reference x highest load'),
         ('grid_more.csv', 'Part F: `CI_heurLA_O_LF`, `EB_best` and `LB_noVLrep` under faults with THR over the nine loads, next to the four-load values; the share of the main row\'s gain '
          'that `EB_best` reaches', 'part x size x rate x row x reference x metric')]
    L = ['# paper_data (round 30)', '',
         'One CSV per table. Written by `report_v30.py` from the per-run CSVs of `results_v30_grid/` together with those of the rounds that they extend',
         '(`results_v26_faults/fault_rate_runs.csv`, `results_v25_confirm/eval_runs.csv`, `results_v29_review/ipos7_runs.csv`, `heldout_runs.csv`, `depth_fault_runs.csv`,',
         '`results_v28_anchor/fault_runs.csv`, `novlrep_runs.csv`); nothing here is edited by hand. Definitions: `../PREREGISTRATION.md`.', '',
         '**THR** = the largest accepted throughput over the nine loads of the ladder (0.2 to 2.4 x Lsat of DeFT_P); columns named `four_loads` hold the value with THR over the',
         'loads 0.5, 1.0, 1.4 and 2.0 x Lsat, as the earlier rounds reported it. LAT, P99 = mean and 99th-percentile latency at 1.0 x Lsat. Under faults the unit is the mask',
         '(effects, intervals and tests over the 16 masks of a size and rate); without faults the unit is the seed (ten seeds).', '', '| file | table | rows |', '|---|---|---|']
    L += ['| `%s` | %s | %s |' % t for t in T if os.path.exists(os.path.join(PD, t[0]))]
    open(os.path.join(PD, 'README.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(L) + NL)


PARTS = {'b': (lambda: has_rows('fault_grid_runs.csv', [MAIN]), part_b), 'c': (lambda: os.path.exists(os.path.join(RES, 'ipos7_grid_runs.csv')), part_c),
         'd': (lambda: os.path.exists(os.path.join(RES, 'beyond_runs.csv')), part_d), 'e': (lambda: os.path.exists(os.path.join(RES, 'ipos7_fault_runs.csv')), part_e),
         'f': (lambda: has_rows('fault_grid_runs.csv', [SECOND]) or os.path.exists(os.path.join(RES, 'early_fault_grid_runs.csv')) or os.path.exists(os.path.join(RES, 'novlrep_grid_runs.csv')), part_f)}


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PD, exist_ok=True)
    args = [a for a in sys.argv[1:] if a != 'all']
    todo = args or [k for k in sorted(PARTS) if PARTS[k][0]()]
    for k in todo:
        PARTS[k][1]()
        print('part', k, 'written')
    L = ['# v30 report: all tables (generated by report_v30.py; the answers in words are in `../FINDINGS.md`)', '']
    f = os.path.join(RES, 'drops.json')
    if os.path.exists(f):
        D = json.load(open(f))
        names = {'e3': 'E3', 'f3': 'F3', 'f2': 'F2', 'f1': 'F1', 'e2': 'E2', 'e1b': 'the rates 2/16 and 8/16 of E1'}
        L += ['**Time rule** (`runtime_estimate.md`, `time_rule.md`): the timing runs estimated Parts B to F at %.1f h against the budget of %.0f h. Dropped at first: %s. Taken back by the' % (
            D['estimate_hours'], D.get('limit_hours', 80.0), ', '.join(names[x] for x in D.get('restored', []) + D['dropped']) or 'nothing'),
              'restore rule and run: %s. Not run: %s.' % (', '.join(names[x] for x in D.get('restored', [])) or 'nothing', ', '.join(names[x] for x in D['dropped']) or 'nothing'), '']
    for name in ['summary_%s.md' % k.upper() for k in 'bcdef']:
        f = os.path.join(OUT, name)
        if os.path.exists(f):
            L += open(f, encoding='utf-8').read().rstrip(NL).split(NL) + ['', '---', '']
    open(os.path.join(OUT, 'summary.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(L) + NL)
    paper_readme()


if __name__ == '__main__':
    main()
