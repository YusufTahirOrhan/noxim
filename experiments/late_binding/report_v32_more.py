"""v32: two additions to the report. Both were announced in results_v32_tables/DECISIONS.md before the runs that they read existed.

Usage: python3 report_v32_more.py        (V32_RES overrides the results directory, as for report_v32.py)
-> report/more.md, paper_data/more_v32.csv

1. The table of one fault pattern. For 4x4 with 1/4 of the VLs faulty, mask 0x0330100471A81014, the table for hotspot traffic carries, in
   the `entries` of one destination chiplet, the best assignment that the generator's solver held at its time limit, not its proven
   optimum (DECISIONS.md, gate A2). Only DeFT_B_T reads that selection. The two tests of Family 32 that contain the pattern (4x4 at 1/4,
   THR and LAT) are given again without it, with the Holm adjustment over the 27 tests repeated, and the rows are shown on the pattern
   itself.
2. LaBFAR_N against LaBFAR, pattern by pattern, set against the number of routers whose nearest functional VL is not the exit VL of the
   table for uniform traffic (near_tables_v32.json): the rank correlation per size, and the effect in the patterns up to and above the
   median number.

Everything here is descriptive and unadjusted. The code of the comparisons is that of report_v32.py.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import report_v32 as R  # noqa: E402

V26, R29, R30 = R.V26, R.R29, R.R30
NL = R.NL
LIMIT = ('4x4', '4/16', '0x0330100471A81014')
ROWS = []


def eff(t):
    """report_v26.eff with the rounding of summary.md: the effect and its interval are rounded to two decimals (the values of the CSV
    files) and printed with one, so that a value here and the same value in summary.md are the same number."""
    m, lo, hi, p, n = t
    if n == 0:
        return 'n/a'
    if R.isnan(lo):
        return '%+.1f (one mask)' % round(R.pct(m), 2)
    return '%+.1f [%+.1f, %+.1f]' % tuple(round(R.pct(x), 2) for x in (m, lo, hi))


def rec(section, size, group, traffic, row, ref, metric, t, extra=''):
    """A line of paper_data/more_v32.csv from a tuple (mean log ratio, low, high, p, n)."""
    m, lo, hi, p, k = t
    f = lambda x: '' if x is None or R.isnan(x) else '%.2f' % R.pct(x)  # noqa: E731
    ROWS.append(dict(section=section, size=size, group=group, traffic=traffic, row=row, reference=ref, metric=metric, n=k, effect_pct=f(m) if k else '', ci_low=f(lo), ci_high=f(hi),
                     p='' if R.isnan(p) else '%.4g' % p, note=extra))


def ranks(v):
    """Ranks from 1, equal values get the mean of their ranks."""
    o = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2.0 + 1
        i = j + 1
    return r


def spearman(x, y):
    """The rank correlation of two lists (None if one of them is constant)."""
    a, b = ranks(x), ranks(y)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    sa, sb = sum((u - ma) ** 2 for u in a), sum((u - mb) ** 2 for u in b)
    if sa == 0 or sb == 0:
        return None
    return sum((u - ma) * (w - mb) for u, w in zip(a, b)) / math.sqrt(sa * sb)


def median(v):
    s = sorted(v)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


def sec_limit(F, G, design, L):
    E = F['E']
    z, rate, mask = LIMIT
    F6 = R30.FD(F['R'], F['P'], E, R.V6, R.NINE)
    F4 = R30.FD(F['R'], F['P'], E, R.V4, R.NINE)
    Do9 = R29.Design(G['R'], G['P'], R.S25, loads=range(9))
    prim = R.family32(F6, Do9, E)
    es = R30.cellm(E, z, rate)
    wo = [e for e in es if e['mask'] != mask]
    the = [e for e in es if e['mask'] == mask]
    assert len(es) == 16 and len(wo) == 15 and len(the) == 1, (len(es), len(wo))
    e0 = the[0]
    lim = os.path.join(R.RES, 'tables_limit_v32.json')
    gap = None
    if os.path.exists(lim):
        c = [x for x in json.load(open(lim))['%s__hotspot__%s' % (z, mask)]['calls'] if x['kept_at_limit']]
        gap = max(x['gap'] for x in c) if c else None
    state = F['state'][(R.BO, z, mask, 'hotspot')]
    L += ['## 1. The fault pattern whose table for hotspot traffic is not the proven optimum of the generator', '',
          'For %s with 1/4 of the VLs faulty, mask `%s`, the generator stopped at its own time limit in the `entries` selection of one destination chiplet; the table' % (z, mask),
          'of this pattern carries the best assignment found at that limit%s (`DECISIONS.md`, gate A2;' % (' (%.3f %% above the bound of the solver)' % (100 * gap) if gap is not None else ''),
          '`tables_limit_v32.json`). Only `DeFT_B_T` reads the selection. The two tests of Family 32 that contain the pattern, with it and without it; the Holm adjustment',
          'over the 27 tests is repeated with the two tests replaced. `DeFT_B_T` on this pattern under hotspot: %s.' % (
              {'run': 'run', 'partly run': 'partly run', 'not run': 'not run (part b2b was left out)', 'identical': 'the stored row'}[state]), '',
          '| metric | patterns | the design against the best of six, all 16 patterns [95 % CI] | p (Holm) | verdict | without the pattern, 15 patterns [95 % CI] | p (Holm) | verdict |',
          '|---|---|---|---|---|---|---|---|']
    old = {n: [x for x in prim if x['part'] == 'faults' and x['size'] == z and x['share'] == rate and x['metric'] == n][0] for n in ('THR', 'LAT')}
    new = {n: F6.group(R.DES, 'best', wo, n) for n in ('THR', 'LAT')}
    ps = []
    for x in prim:
        hit = [n for n in ('THR', 'LAT') if x is old[n]]
        p = new[hit[0]][3] if hit else x['p']
        ps.append(1.0 if R.isnan(p) else p)
    qs = V26.holm(ps)
    changed = 0
    for x, q in zip(prim, qs):
        hit = [n for n in ('THR', 'LAT') if x is old[n]]
        raw = R.pct(new[hit[0]][0]) if hit else x['raw']
        good = raw > 0 if x['metric'] == 'THR' else raw < 0
        v = 'n.s.' if q >= 0.05 else ('supported' if good else 'against')
        changed += v != x['verdict']
        if hit:
            n = hit[0]
            L.append('| %s | 16 / 15 | %s | %s | **%s** | %s | %s | **%s** |' % (n, R.eci(x), V26.pv(x['p_holm']), x['verdict'], eff(new[n]), V26.pv(q), v))
            rec('1 limit table', z, rate, 'uniform+hotspot', 'design', R.BEST6, n, F6.group(R.DES, 'best', es, n), 'p_holm %.4g; verdict %s' % (x['p_holm'], x['verdict']))
            rec('1 limit table', z, rate + ' without the pattern', 'uniform+hotspot', 'design', R.BEST6, n, new[n], 'p_holm %.4g; verdict %s' % (q, v))
    L += ['', 'Verdicts of the 27 tests that change when the pattern is left out: **%d**.' % changed, '',
          'The pattern itself under hotspot traffic, mean over the two seeds (THR in flits per node and cycle over the nine loads, LAT in cycles at 1.0 x Lsat):', '',
          '| row | THR | LAT | best variant of six in THR | in LAT |', '|---|---|---|---|---|']
    bt, bl = F6.best(e0, 'hotspot', 'THR'), F6.best(e0, 'hotspot', 'LAT')
    for row in ('DeFT_P', 'DeFT_B', 'DeFT_Dis', 'DeFT_Ran', R.PO, R.BO, R.MAIN, R.LO, R.LN):
        a, b = F6.smean(row, e0, 'hotspot', 'THR'), F6.smean(row, e0, 'hotspot', 'LAT')
        L.append('| %s%s | %s | %s | %s | %s |' % (R.show(row), ' (the design)' if row == design else '', '-' if a is None else '%.5f' % a, '-' if b is None else '%.1f' % b,
                                                 'yes' if row == bt else '', 'yes' if row == bl else ''))
    t = [F4.group(R.BO, 'DeFT_B', g, n, ['hotspot']) for n in ('THR', 'LAT') for g in (es, wo)]
    L += ['', '`DeFT_B_T` against `DeFT_B` under hotspot on %s at 1/4, with and without the pattern: THR %s and %s, LAT %s and %s.' % ((z,) + tuple(eff(x) for x in t)), '']
    for (n, g), x in zip([(n, g) for n in ('THR', 'LAT') for g in ('4/16', '4/16 without the pattern')], t):
        rec('1 limit table', z, g, 'hotspot', 'DeFT_B_T', 'DeFT_B', n, x)


def sec_near(F, L):
    E = F['E']
    near = {}
    for t in json.load(open(os.path.join(R.RES, 'near_tables_v32.json')))['tables']:
        near.setdefault((t['size'], t['mask']), t)
    D = R30.FD(F['R'], F['P'], E, R.V4, R.NINE)
    L += ['## 2. `LaBFAR_N` against `LaBFAR` and the number of routers that the rule moves', '',
          '`LaBFAR_N` differs from `LaBFAR` in the routers whose nearest functional VL is not the exit VL that the table for uniform traffic gives them (`near_diff.md`,',
          '`near_tables_v32.json`). Per size, over the 64 fault patterns: the rank correlation between that number of routers and the value of the pattern (the mean over',
          'the two traffic models and the two seeds of the log ratio `LaBFAR_N` / `LaBFAR`), and the effect in the patterns with at most the median number of such',
          'routers and in those with more. A negative correlation in THR, or a positive one in LAT, says that `LaBFAR_N` loses more where the rule moves more routers.', '',
          '| size | routers that differ, median (range) | traffic | rank correlation, THR | LAT | THR, at most the median [95 % CI] | THR, above [95 % CI] | LAT, at most the median | LAT, above |',
          '|---|---|---|---|---|---|---|---|---|']
    for z in R.SIZES:
        es = [e for e in E if e['size'] == z]
        x = [near[(z, e['mask'])]['exit_differs'] for e in es]
        md = median(x)
        lo, hi = [e for e, v in zip(es, x) if v <= md], [e for e, v in zip(es, x) if v > md]
        for pats, name in ((None, 'uniform+hotspot'), (['uniform'], 'uniform'), (['hotspot'], 'hotspot')):
            cells = []
            for n in ('THR', 'LAT'):
                y = [D.vm(R.LN, R.MAIN, e, n, pats) for e in es]
                ok = [(a, b) for a, b in zip(x, y) if b is not None]
                rho = spearman([a for a, b in ok], [b for a, b in ok]) if len(ok) > 2 else None
                cells.append('-' if rho is None else '%+.2f (%d)' % (rho, len(ok)))
                ROWS.append(dict(section='2 routers moved', size=z, group='all shares', traffic=name, row='LaBFAR_N', reference='LaBFAR', metric=n, n=len(ok), effect_pct='', ci_low='',
                                 ci_high='', p='', note='rank correlation with the number of routers whose exit VL differs: %s' % ('' if rho is None else '%.3f' % rho)))
            for n in ('THR', 'LAT'):
                for g, label in ((lo, 'at most the median (%s)' % md), (hi, 'above the median (%s)' % md)):
                    t = D.group(R.LN, R.MAIN, g, n, pats) if g else (R.NAN, R.NAN, R.NAN, R.NAN, 0)
                    cells.append('%s (n = %d)' % (eff(t), t[4]) if t[4] else '-')
                    rec('2 routers moved', z, label, name, 'LaBFAR_N', 'LaBFAR', n, t)
            L.append('| %s | %s (%d-%d) | %s | %s |' % (z, ('%g' % md), min(x), max(x), name, ' | '.join(cells)))
    L.append('')


def main():
    os.makedirs(R.OUT, exist_ok=True)
    os.makedirs(R.PD, exist_ok=True)
    F, G = R.build_fault(), R.build_ff()
    rule, rule_ok, passes, complete = R.design_rule(F)
    design = R.LN if passes else R.LO
    R.set_design(F, G, design)
    L = ['# v32: additions to the report (generated by report_v32_more.py)', '',
         'Two additions that `DECISIONS.md` announced before the runs they read existed. Descriptive and unadjusted; the comparisons are computed by the code of',
         '`report_v32.py` (effects in per cent with the 95 %% interval over the patterns; THR over the nine loads, LAT at 1.0 x Lsat). The design is %s.' % R.show(design), '']
    sec_limit(F, G, design, L)
    sec_near(F, L)
    open(os.path.join(R.OUT, 'more.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(L) + NL)
    R.wcsv(os.path.join(R.PD, 'more_v32.csv'), ROWS, ['section', 'size', 'group', 'traffic', 'row', 'reference', 'metric', 'n', 'effect_pct', 'ci_low', 'ci_high', 'p', 'note'])
    print(NL.join(L))
    return 0


if __name__ == '__main__':
    sys.exit(main())
