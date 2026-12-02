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


PARTS = {'b': ('fault_grid_runs.csv', part_b)}


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PD, exist_ok=True)
    args = [a for a in sys.argv[1:] if a != 'all']
    todo = args or [k for k in sorted(PARTS) if os.path.exists(os.path.join(RES, PARTS[k][0]))]
    for k in todo:
        PARTS[k][1]()
        print('part', k, 'written')


if __name__ == '__main__':
    main()
