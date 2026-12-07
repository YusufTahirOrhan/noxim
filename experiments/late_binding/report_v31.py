"""v31 report, following results_v31_review/PREREGISTRATION.md.

Usage: python3 report_v31.py        (V31_RES overrides the results directory, for a dry run on a stand-in)
Reads the rows of rounds 25 and 29 (results_v25_confirm/eval_runs.csv, results_v29_review/heldout_runs.csv), the two new rows
(tm_eval_runs.csv, tm_heldout_runs.csv) and tables_v31.json (where a _T row is run and where it is the existing row)
-> report/summary.md, report/primary.csv (Family 31), paper_data/tables_effects.csv, paper_data/tables_per_cell.csv.

"DeFT with its own tables": the row DeFT_P_own (DeFT_B_own) is DeFT_P_T (DeFT_B_T) in the cells in which that row was run, and DeFT_P
(DeFT_B) in the cells in which the table for the traffic selects the same VL in every key with demand (tables_v31.json): there the _T row
is the existing row. The seven references are the five of the paper (DeFT_P, DeFT_B, MTR, RC, XY_SP) and these two.

Statistics as rounds 25 and 29 (report_v29.Design; report_v25.stat, holm, verdict): per seed R_s = the mean over the scenarios of a group
of ln(metric_row / metric_reference); effect = 100 x (exp(mean of R_s) - 1) % with the 95 % t interval and the two-sided one-sample t test
over the ten seeds. THR = the largest accepted throughput over the nine loads of the stored ladder; LAT and P99 at its fourth load
(1.0 x Lsat of DeFT_P with the tables for uniform traffic). The best of a set of references per (size, scenario, metric): the one with the
best mean over the seeds. check_v31_family.py computes Family 31 again without this code.
"""
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import report_v29 as R29  # noqa: E402

RES = os.environ.get('V31_RES', os.path.join(HERE, 'results_v31_review'))
V25, V29 = R29.V25, R29.RES
OUT, PD = os.path.join(RES, 'report'), os.path.join(RES, 'paper_data')
SIZES, MAIN, REFS5, SIX, NEWP, OTHER2 = R29.SIZES, R29.MAIN, R29.REFS5, R29.SIX, R29.NEWP, R29.OTHER2
FREE, NORTH = R29.FREE, R29.R25.NORTH
PT, BT, PO, BO = 'DeFT_P_T', 'DeFT_B_T', 'DeFT_P_own', 'DeFT_B_own'
REFS7 = REFS5 + [PO, BO]                     # the base rows first: where an own row is the base row, the base row is named as the best
NINE = SIX + NEWP
METRICS = ('THR', 'LAT', 'P99')
NL = chr(10)
eci, mean, isnan = R29.eci, R29.mean, R29.isnan
sname = R29.R25.sname
# PROMPT.md: the values of the paper (draft v13) that this round sets its own next to; the report computes them again from the files of
# rounds 25 and 29 and says if one does not come out
PAPER = {('six', 'DeFT_P', 'THR'): (7.3, 14.1, 12.0), ('six', 'DeFT_P', 'LAT'): (-33.0, -34.3, -33.9), ('hotspot', 'DeFT_P', 'THR'): (21.3, 21.5, 24.4),
         ('six', 'best5', 'THR'): (0.0, 6.7, 6.0), ('five', 'DeFT_P', 'THR'): (4.9, 9.0, 9.6)}


def tick(row):
    return {PO: '`DeFT_P` with its own tables', BO: '`DeFT_B` with its own tables', MAIN: 'the main row'}.get(row, '`%s`' % row)


def build():
    """Runs, ladders, designs and, per (own row, size, pattern, kind), whether the _T row was run there."""
    P = R29.ladders()
    cells = json.load(open(os.path.join(RES, 'tables_v31.json')))['cells']
    Ro = R29.load(os.path.join(V25, 'eval_runs.csv'), os.path.join(RES, 'tm_eval_runs.csv'))
    Rn = R29.load(os.path.join(V29, 'heldout_runs.csv'), os.path.join(RES, 'tm_heldout_runs.csv'))
    state, want = {}, []
    for c in cells:
        z, p, m = c['size'], c['pattern'], c['mask']
        R, seeds = (Rn, range(181, 191)) if p in NEWP else (Ro, range(121, 131))
        lad = P['%s__%s__%s__p2' % (z, p, m)]['eval']
        for own, t, base, differs in ((PO, PT, 'DeFT_P', c['run_P']), (BO, BT, 'DeFT_B', c['run_B'])):
            if differs and (t == PT or c['kind'] == 'free'):
                src, st = t, 'run'
                want += [(t, z, p, m, r, s) for r in lad for s in seeds]
            elif differs:
                src, st = None, 'not in the round'                 # DeFT_B_T with the north mask: B2 is without faults
            else:
                src, st = base, 'identical'
            n = 0
            if src:
                for r in lad:
                    for s in seeds:
                        k = (src, '%s-%s' % (z, p), m, r, s)
                        if k in R:
                            R[(own, '%s-%s' % (z, p), m, r, s)] = R[k]
                            n += 1
            if st == 'run' and n == 0:
                st = 'not run'                                     # dropped by the time rule
            state[(own, z, p, c['kind'])] = st
    miss = [w for w in want if (w[0], '%s-%s' % (w[1], w[2]), w[3], w[4], w[5]) not in (Rn if w[2] in NEWP else Ro)]
    Do, Dn = R29.Design(Ro, P, range(121, 131)), R29.Design(Rn, P, range(181, 191))
    return dict(P=P, cells=cells, Ro=Ro, Rn=Rn, Do=Do, Dn=Dn, state=state, want=want, miss=miss)


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PD, exist_ok=True)
    B = build()
    Do, Dn, state = B['Do'], B['Dn'], B['state']
    ALL = []

    def D(p):
        return Dn if p in NEWP else Do

    def sc(z, p, kind='free'):
        return (p, FREE[z] if kind == 'free' else NORTH[z])

    def T(a, ref, z, scs, name, group=''):
        """One comparison; all scenarios of a comparison are on the same seeds."""
        t = D(scs[0][0]).test(a, ref, z, scs, name, group)
        t['scenarios'] = '+'.join(sname(s) for s in scs)
        ALL.append(t)
        return t

    def e3(a, ref, pats, name, group='', kind='free'):
        return ' / '.join(eci(T(a, ref, z, [sc(z, p, kind) for p in pats], name, group)) for z in SIZES)

    def bestname(refs, z, s, name):
        b = D(s[0]).best(refs, z, s, name)
        return {PO: PT, BO: BT}.get(b, b)

    def ran(row, z, p, kind='free'):
        return state.get(({PT: PO, BT: BO}[row], z, p, kind)) == 'run'

    newrows = {k: v for R in (B['Ro'], B['Rn']) for k, v in R.items() if k[0] in (PT, BT)}
    dead = sum(x['dead'] for x in newrows.values())
    nP, nB = sum(1 for k in newrows if k[0] == PT), sum(1 for k in newrows if k[0] == BT)
    notrun = sorted({(o, z, p, k) for (o, z, p, k), st in state.items() if st == 'not run'})
    L = ['# v31: DeFT and DeFT-B with tables for the traffic under test (generated by report_v31.py)', '',
         'New runs: `DeFT_P_T` %d, `DeFT_B_T` %d (`tm_eval_runs.csv`, `tm_heldout_runs.csv`); runs of the design that are missing: %d; dead-end events in the new runs: %d.' % (
             nP, nB, len(B['miss']), dead),
         'A `_T` row is `DeFT_P` or `DeFT_B` of round 25 with the table that the generator makes for the traffic of the scenario under test; it is run in the cells in',
         'which that table selects another VL than the table for uniform traffic in at least one key with demand (`lut_diff.md`), and it **is** the existing row in',
         'every other cell. "With its own tables" below means: the `_T` row where it was run, the existing row elsewhere. Every existing row is read from the per-run',
         'files of rounds 25 and 29; nothing of them was run again except in the reuse check.', '',
         '**THR** = the largest accepted throughput over the nine loads of the stored ladder; **LAT** and **P99** = mean and 99th-percentile latency at 1.0 x Lsat, the',
         'Lsat of `DeFT_P` with the tables for uniform traffic (it is not recomputed for a new row). Effects in per cent with the 95 % interval over the ten seeds (THR',
         'positive = the first row is higher; LAT and P99 negative = the first row is lower). Values are 2x2 / 3x3 / 4x4 unless a table has a size column. Only',
         'Family 31 is adjusted (Holm); every other interval is unadjusted and descriptive.', '']
    if B['miss']:
        L += ['Missing runs (a seed with a missing run is left out of a comparison): %d, first %s.' % (len(B['miss']), '; '.join('%s %s %s %s %.4f s%d' % w for w in B['miss'][:6])), '']
    if notrun:
        L += ['Not run (dropped by the time rule, `time_rule.md`): ' + '; '.join('%s %s %s' % ({PO: PT, BO: BT}[o], z, p) for o, z, p, k in notrun) + '.', '']

    # ---------------------------------------------------------------------------------------------------------------
    # the values of the paper, computed again
    # ---------------------------------------------------------------------------------------------------------------
    def five_untuned(ref, name):
        """The mean of the five per-scenario mean log ratios, as a percentage, each scenario on its own seeds (B.5 of round 29); no test."""
        out = []
        for z in SIZES:
            ms = [mean(D(p).lr(MAIN, ref, z, [sc(z, p)], name)) for p in NEWP + OTHER2]
            out.append(100.0 * (math.exp(mean(ms)) - 1.0))
        return out

    got = {('six', 'DeFT_P', 'THR'): [T(MAIN, 'DeFT_P', z, [sc(z, p) for p in SIX], 'THR', 'paper')['effect_pct'] for z in SIZES],
           ('six', 'DeFT_P', 'LAT'): [T(MAIN, 'DeFT_P', z, [sc(z, p) for p in SIX], 'LAT', 'paper')['effect_pct'] for z in SIZES],
           ('hotspot', 'DeFT_P', 'THR'): [T(MAIN, 'DeFT_P', z, [sc(z, 'hotspot')], 'THR', 'paper')['effect_pct'] for z in SIZES],
           ('six', 'best5', 'THR'): [T(MAIN, tuple(REFS5), z, [sc(z, p) for p in SIX], 'THR', 'paper')['effect_pct'] for z in SIZES],
           ('five', 'DeFT_P', 'THR'): five_untuned('DeFT_P', 'THR')}
    paper_bad = [k for k in PAPER if any(abs(round(g, 1) - w) > 0.051 for g, w in zip(got[k], PAPER[k]))]

    # ---------------------------------------------------------------------------------------------------------------
    # 1. Family 31
    # ---------------------------------------------------------------------------------------------------------------
    prim = []
    for z in SIZES:
        for n in ('THR', 'LAT'):
            prim.append(T(MAIN, PT, z, [sc(z, 'hotspot')], n, 'a'))
    for z in SIZES:
        for n in ('THR', 'LAT'):
            prim.append(T(MAIN, PO, z, [sc(z, p) for p in SIX], n, 'b'))
    R29.holm_family(prim)
    R29.write(os.path.join(OUT, 'primary.csv'), prim)
    L += ['## 1. Family 31 (Holm over 12 two-sided tests)', '',
          '(a) the main row against `DeFT_P_T` under hotspot; (b) the main row against `DeFT_P` with its own tables over the six scenarios of round 25 (`DeFT_P_T` under',
          'hotspot, `DeFT_P` under the other five, where its table for the traffic is its table for uniform traffic). The last column is the same comparison against',
          '`DeFT_P` with the tables for uniform traffic, from the runs of round 25 (the value of the paper).', '',
          '| test | size | metric | effect [95 % CI] (p Holm) | verdict | against `DeFT_P`, tables for uniform traffic |', '|---|---|---|---|---|---|']
    for x in prim:
        pats = ['hotspot'] if x['group'] == 'a' else list(SIX)
        old = T(MAIN, 'DeFT_P', x['size'], [sc(x['size'], p) for p in pats], x['metric'], 'paper')
        L.append('| (%s) %s | %s | %s | %s | **%s** | %s |' % (x['group'], 'hotspot' if x['group'] == 'a' else 'six scenarios', x['size'], x['metric'], R29.fmt(x, 'p_holm'), x['verdict'], eci(old)))
    L += ['', R29.count_line(prim), '']

    # ---------------------------------------------------------------------------------------------------------------
    # 2. Hotspot
    # ---------------------------------------------------------------------------------------------------------------
    L += ['## 2. Hotspot: what the table for the traffic gives `DeFT_P`, and the main row against it', '',
          '| mask | size | metric | `DeFT_P_T` against `DeFT_P` | the main row against `DeFT_P_T` | the main row against `DeFT_P` (paper) | the main row against `DeFT_B` |', '|---|---|---|---|---|---|---|']
    for kind, title in (('free', 'fault-free'), ('north', 'north VLs faulty')):
        for z in SIZES:
            s = [sc(z, 'hotspot', kind)]
            for n in METRICS:
                L.append('| %s | %s | %s | %s | %s | %s | %s |' % (title, z, n, eci(T(PT, 'DeFT_P', z, s, n, 'hotspot')), eci(T(MAIN, PT, z, s, n, 'hotspot')),
                                                              eci(T(MAIN, 'DeFT_P', z, s, n, 'hotspot')), eci(T(MAIN, 'DeFT_B', z, s, n, 'hotspot'))))
    L += ['', 'Mean accepted throughput per load (flits per node and cycle, mean over the seeds), hotspot, fault-free:', '']
    L += curve_table(Do, [('DeFT_P', 'DeFT_P'), (PT, PT), ('DeFT_B', 'DeFT_B'), (MAIN, 'main row')], [(z, sc(z, 'hotspot')) for z in SIZES])
    L += ['', 'The same with the north VL of every chiplet faulty:', '']
    L += curve_table(Do, [('DeFT_P', 'DeFT_P'), (PT, PT), (MAIN, 'main row')], [(z, sc(z, 'hotspot', 'north')) for z in SIZES])
    L.append('')

    # ---------------------------------------------------------------------------------------------------------------
    # 3. The six scenarios and the five untuned scenarios with DeFT's own tables
    # ---------------------------------------------------------------------------------------------------------------
    L += ['## 3. The six scenarios of round 25, and the five scenarios not used for tuning, with DeFT\'s own tables', '',
          'The main row against `DeFT_P` (the value of the paper) and against `DeFT_P` with its own tables; the last column is the difference of the two effects in',
          'percentage points.', '',
          '| scenarios | metric | against `DeFT_P` (2x2 / 3x3 / 4x4) | against `DeFT_P` with its own tables | difference in points |', '|---|---|---|---|---|']
    for n in METRICS:
        a = [T(MAIN, 'DeFT_P', z, [sc(z, p) for p in SIX], n, 'six') for z in SIZES]
        b = [T(MAIN, PO, z, [sc(z, p) for p in SIX], n, 'six') for z in SIZES]
        L.append('| the six of round 25 | %s | %s | %s | %s |' % (n, ' / '.join(eci(t) for t in a), ' / '.join(eci(t) for t in b),
                                                               ' / '.join('%+.1f' % (y['effect_pct'] - x['effect_pct']) for x, y in zip(a, b))))
    for n in METRICS:
        a, b = five_untuned('DeFT_P', n), five_untuned(PO, n)
        for z, x, y in zip(SIZES, a, b):
            for ref, v in (('DeFT_P', x), (PO, y)):
                ALL.append(dict(size=z, row=MAIN, reference=ref, metric=n, scenarios='+'.join(NEWP + OTHER2), group='five untuned', n_seeds='', effect_pct=round(v, 2),
                                ci_low='', ci_high='', p=''))
        L.append('| the five not used for tuning (mean of the five per-scenario effects, no test) | %s | %s | %s | %s |' % (
            n, ' / '.join('%+.1f' % v for v in a), ' / '.join('%+.1f' % v for v in b), ' / '.join('%+.1f' % (y - x) for x, y in zip(a, b))))
    L += ['', 'The five scenarios not used for tuning are localized and movinghot (seeds 121 to 130) and tornado, neighbour and randperm (seeds 181 to 190), each on its',
          'own seeds; `DeFT_P` with its own tables is `DeFT_P_T` there in: ' + (', '.join('%s %s' % (z, p) for p in NEWP + OTHER2 for z in SIZES if ran(PT, z, p)) or 'no cell') + '.', '',
          'Per scenario, the main row against `DeFT_P` with its own tables (the scenarios in which `DeFT_P_T` was run on at least one size; elsewhere the value of the',
          'paper stands):', '', '| scenario | metric | against `DeFT_P` | against `DeFT_P` with its own tables | `DeFT_P_T` run on |', '|---|---|---|---|---|']
    for p in NINE:
        on = [z for z in SIZES if ran(PT, z, p)]
        if not on:
            continue
        for n in METRICS:
            L.append('| %s | %s | %s | %s | %s |' % (p, n, e3(MAIN, 'DeFT_P', [p], n, 'per scenario'), e3(MAIN, PO, [p], n, 'per scenario'), ', '.join(on)))
    L += ['', 'The same for `DeFT_B` (descriptive): the main row against `DeFT_B` and against `DeFT_B` with its own tables.', '',
          '| scenarios | metric | against `DeFT_B` | against `DeFT_B` with its own tables |', '|---|---|---|---|']
    for n in METRICS:
        L.append('| the six of round 25 | %s | %s | %s |' % (n, e3(MAIN, 'DeFT_B', SIX, n, 'six'), e3(MAIN, BO, SIX, n, 'six')))
    for n in METRICS:
        L.append('| tornado, neighbour, randperm | %s | %s | %s |' % (n, e3(MAIN, 'DeFT_B', NEWP, n, 'three'), e3(MAIN, BO, NEWP, n, 'three')))
    L.append('')

    # ---------------------------------------------------------------------------------------------------------------
    # 4. DeFT_B_T and DeFT_P_T per cell
    # ---------------------------------------------------------------------------------------------------------------
    L += ['## 4. What the table for the traffic gives each row, per cell', '',
          '`DeFT_P_T` against `DeFT_P`, and the main row against each of the two (fault-free; the cells with the north mask are in section 2):', '',
          '| scenario | size | metric | `DeFT_P_T` against `DeFT_P` | the main row against `DeFT_P_T` | the main row against `DeFT_P` (paper) |', '|---|---|---|---|---|---|']
    anyp = False
    for p in NINE:
        for z in SIZES:
            if ran(PT, z, p):
                anyp = True
                s = [sc(z, p)]
                for n in METRICS:
                    L.append('| %s | %s | %s | %s | %s | %s |' % (p, z, n, eci(T(PT, 'DeFT_P', z, s, n, 'per cell')), eci(T(MAIN, PT, z, s, n, 'per cell')),
                                                             eci(T(MAIN, 'DeFT_P', z, s, n, 'per cell'))))
    if not anyp:
        L.append('| (no cell) | | | | | |')
    L += ['', '`DeFT_B_T` against `DeFT_B`, against `DeFT_P` with its own tables and against the best of `MTR` and `RC`, and the main row against `DeFT_B_T`:', '',
          '| scenario | size | metric | `DeFT_B_T` against `DeFT_B` | against `DeFT_P` (own tables) | against the best of `MTR`, `RC` | the main row against `DeFT_B_T` | the main row against `DeFT_B` |',
          '|---|---|---|---|---|---|---|---|']
    anyb = False
    for p in NINE:
        for z in SIZES:
            if not ran(BT, z, p):
                continue
            anyb = True
            s = [sc(z, p)]
            for n in METRICS:
                L.append('| %s | %s | %s | %s | %s | %s | %s | %s |' % (p, z, n, eci(T(BT, 'DeFT_B', z, s, n, 'per cell')), eci(T(BT, PO, z, s, n, 'per cell')),
                                                                  eci(T(BT, ('MTR', 'RC'), z, s, n, 'per cell')), eci(T(MAIN, BT, z, s, n, 'per cell')), eci(T(MAIN, 'DeFT_B', z, s, n, 'per cell'))))
    if not anyb:
        L.append('| (no cell) | | | | | | | |')
    L.append('')
    for p in ('chipperm', 'chiptrans'):
        cs = [(z, sc(z, p)) for z in SIZES if ran(BT, z, p)]
        if cs:
            L += ['Mean accepted throughput per load, %s:' % p, '']
            L += curve_table(Do, [('DeFT_P', 'DeFT_P'), ('DeFT_B', 'DeFT_B'), (BT, BT), ('MTR', 'MTR'), ('RC', 'RC'), (MAIN, 'main row')], cs)
            L.append('')

    # ---------------------------------------------------------------------------------------------------------------
    # 5. The best reference: five and seven
    # ---------------------------------------------------------------------------------------------------------------
    L += ['## 5. The main row against the best reference: the five of the paper, and the seven with the two `_T` rows', '',
          'The best reference is taken per (size, scenario, metric) by the mean over the seeds. A `_T` row is named as the best only where it was run and its mean is',
          'strictly better than that of every other reference.', '',
          '| scenario | metric | against the best of five | against the best of seven | the best of five (2x2, 3x3, 4x4) | the best of seven |', '|---|---|---|---|---|---|']
    became = []
    for p in NINE:
        for n in METRICS:
            b5 = [bestname(REFS5, z, sc(z, p), n) for z in SIZES]
            b7 = [bestname(REFS7, z, sc(z, p), n) for z in SIZES]
            became += [(p, z, n, y) for z, x, y in zip(SIZES, b5, b7) if y in (PT, BT)]
            L.append('| %s | %s | %s | %s | %s | %s |' % (p, n, e3(MAIN, tuple(REFS5), [p], n, 'best'), e3(MAIN, tuple(REFS7), [p], n, 'best'), ', '.join(map(str, b5)), ', '.join(map(str, b7))))
    for pats, title in ((SIX, 'the six of round 25'), (NEWP, 'tornado, neighbour, randperm')):
        for n in METRICS:
            L.append('| **%s** | %s | %s | %s | | |' % (title, n, e3(MAIN, tuple(REFS5), pats, n, 'best'), e3(MAIN, tuple(REFS7), pats, n, 'best')))
    L += ['', 'A `_T` row is the best reference in: ' + ('; '.join('%s %s %s (%s)' % b for b in became) if became else 'no (scenario, size, metric)') + '.', '']
    for n in METRICS:
        a, b = five_untuned(tuple(REFS5), n), five_untuned(tuple(REFS7), n)
        L.append('The five scenarios not used for tuning, %s, mean of the five per-scenario effects: against the best of five %s; against the best of seven %s.' % (
            n, ' / '.join('%+.1f' % v for v in a), ' / '.join('%+.1f' % v for v in b)))
        for z, x, y in zip(SIZES, a, b):
            for ref, v in ((tuple(REFS5), x), (tuple(REFS7), y)):
                ALL.append(dict(size=z, row=MAIN, reference=R29.label(ref), metric=n, scenarios='+'.join(NEWP + OTHER2), group='five untuned', n_seeds='', effect_pct=round(v, 2),
                                ci_low='', ci_high='', p=''))
    L.append('')

    # ---------------------------------------------------------------------------------------------------------------
    # 6. The largest accepted throughput at the last load
    # ---------------------------------------------------------------------------------------------------------------
    L += ['## 6. Cells in which the largest accepted throughput is at the last load (2.4 x Lsat)', '',
          'The ladder of a cell is that of `DeFT_P` with the tables for uniform traffic. Where a row has its largest accepted throughput at the last load, its THR is a',
          'lower bound. Cells are (scenario, seed) pairs of the cells in which the `_T` row was run.', '',
          '| row | size | cells with the largest accepted throughput at the last load | the base row in the same cells | the main row in the same cells |', '|---|---|---|---|---|']
    for row, base in ((PT, 'DeFT_P'), (BT, 'DeFT_B')):
        for z in SIZES:
            for DD, pats in ((Do, SIX), (Dn, NEWP)):
                scs = [sc(z, p) for p in pats if ran(row, z, p)]
                if not scs:
                    continue
                a, b, c = DD.top_count(row, z, scs), DD.top_count(base, z, scs), DD.top_count(MAIN, z, scs)
                L.append('| `%s` | %s (%s) | %d of %d | %d of %d | %d of %d |' % (row, z, ', '.join(s[0] for s in scs), a[0], a[1], b[0], b[1], c[0], c[1]))
    L.append('')

    # ---------------------------------------------------------------------------------------------------------------
    # 7. The values of the paper
    # ---------------------------------------------------------------------------------------------------------------
    L += ['## 7. The values of the paper, computed again from the runs of rounds 25 and 29', '',
          '| value | `PROMPT.md` | this report |', '|---|---|---|']
    names = {('six', 'DeFT_P', 'THR'): 'six scenarios, the main row against `DeFT_P`, THR', ('six', 'DeFT_P', 'LAT'): 'six scenarios, against `DeFT_P`, LAT',
             ('hotspot', 'DeFT_P', 'THR'): 'hotspot, against `DeFT_P`, THR', ('six', 'best5', 'THR'): 'six scenarios, against the best of five, THR',
             ('five', 'DeFT_P', 'THR'): 'five scenarios not used for tuning, against `DeFT_P`, THR'}
    for k in PAPER:
        L.append('| %s | %s | %s%s |' % (names[k], ' / '.join('%+.1f' % v for v in PAPER[k]), ' / '.join('%+.1f' % v for v in got[k]), ' **differs**' if k in paper_bad else ''))
    L += ['', '**All five come out.**' if not paper_bad else '**%d of the five do not come out.**' % len(paper_bad), '']

    open(os.path.join(OUT, 'summary.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(L) + NL)

    # ---------------------------------------------------------------------------------------------------------------
    # paper_data
    # ---------------------------------------------------------------------------------------------------------------
    fam = {(x['size'], x['row'], x['reference'], x['metric'], x['scenarios']): x for x in prim}
    seen, eff = set(), []
    for t in ALL:
        untuned = t['group'] == 'five untuned'
        k = (t['size'], t['row'], t['reference'], t['metric'], t['scenarios'], untuned)
        if k in seen:
            continue
        seen.add(k)
        f = None if untuned else fam.get(k[:5])
        eff.append(dict(size=t['size'], scenarios=t['scenarios'], row=t['row'], reference=t['reference'], metric=t['metric'],
                        statistic='mean of the per-scenario effects, each scenario on its own seeds; no test' if untuned else 'mean over the seeds of the mean log ratio over the scenarios',
                        n_seeds=t['n_seeds'], effect_pct=t['effect_pct'], ci_low=t['ci_low'], ci_high=t['ci_high'], p=t['p'],
                        family='31 (%s)' % f['group'] if f else '', p_holm=f['p_holm'] if f else '', verdict=f['verdict'] if f else ''))
    R29.write(os.path.join(PD, 'tables_effects.csv'), eff)
    open(os.path.join(PD, 'README.md'), 'w', encoding='utf-8', newline=NL).write(NL.join([
        '# v31: data for the paper (generated by report_v31.py)', '',
        '* `tables_effects.csv`: one line per (size, scenario or group of scenarios, row, reference, metric). `effect_pct` = 100 x (exp(mean over the ten seeds of the',
        '  mean over the scenarios of ln(row / reference)) - 1), with the 95 % t interval (`ci_low`, `ci_high`) and the two-sided p. THR = the largest accepted',
        '  throughput over the nine loads; LAT and P99 at 1.0 x Lsat. `family`, `p_holm`, `verdict`: only for the 12 tests of Family 31. `DeFT_P_own` (`DeFT_B_own`) =',
        '  `DeFT_P` (`DeFT_B`) with the table for the traffic of the scenario: `DeFT_P_T` (`DeFT_B_T`) where that row was run, the existing row where the table for the',
        '  traffic is the table for uniform traffic in every key with demand. A reference "best of ..." is taken per (size, scenario, metric) by the mean over the seeds.',
        '  A scenario name with `+f` has the north VL of every chiplet faulty.',
        '* `tables_per_cell.csv`: per (size, scenario, row) the mean over the seeds of THR (flits per node and cycle), LAT and P99 (cycles) with the 95 % t interval;',
        '  `table` says for a `_T` row whether it was run in the cell or is the existing row.']) + NL)
    per = []
    for c in B['cells']:
        z, p, kind = c['size'], c['pattern'], c['kind']
        DD, s = D(p), sc(c['size'], c['pattern'], c['kind'])
        for row in REFS5 + [PT, BT, MAIN]:
            if row in (PT, BT):
                st = state[({PT: PO, BT: BO}[row], z, p, kind)]
                src = {PT: PO, BT: BO}[row] if st in ('run', 'identical') else None
            else:
                st, src = '', row
            rec = dict(size=z, scenario=sname(s), row=row, table='' if row not in (PT, BT) else {'run': 'for the traffic, run', 'identical': 'identical to the table for uniform traffic: the existing row',
                                                                                                'not run': 'differs, not run (time rule)', 'not in the round': 'differs, not in the round'}[st])
            for n in METRICS:
                v = [DD.val(src, z, s, sd, n) for sd in DD.seeds if src and DD.has(src, z, s, sd, n)]
                m, lo, hi = R29.mci(v)
                rec.update({'n_seeds' if n == 'THR' else 'n_seeds_' + n: len(v), n + '_mean': '' if isnan(m) else '%.6g' % m, n + '_ci_low': '' if isnan(lo) else '%.6g' % lo,
                            n + '_ci_high': '' if isnan(hi) else '%.6g' % hi})
            per.append(rec)
    R29.write(os.path.join(PD, 'tables_per_cell.csv'), per)
    print(NL.join(L))
    return 0 if not paper_bad else 1


def curve_table(DD, rows, cells):
    """Mean accepted throughput per load of the rows in the cells [(size, scenario)]."""
    L = ['| size | row | ' + ' | '.join('%.1f' % m for m in R29.MULTS) + ' |', '|---|---|' + '---|' * 9]
    for z, s in cells:
        for row, title in rows:
            v = []
            for i in range(9):
                a = [DD.run(row, z, s, i, sd)['accepted'] for sd in DD.seeds if (row, '%s-%s' % (z, s[0]), s[1], DD.lad(z, s)[i], sd) in DD.R]
                v.append('%.4f' % mean(a) if a else 'n/a')
            if any(x != 'n/a' for x in v):
                L.append('| %s | %s | %s |' % (z, title, ' | '.join(v)))
    return L


if __name__ == '__main__':
    sys.exit(main())
