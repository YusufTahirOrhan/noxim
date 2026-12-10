"""v32 report, following results_v32_tables/PREREGISTRATION.md.

Usage: python3 report_v32.py        (V32_RES overrides the results directory, for a dry run on a stand-in)
Reads the per-run files of rounds 25, 26, 29, 30 and 31, those of this round (tm_nolut_runs.csv, tm_main_runs.csv, tm_ipos7_runs.csv,
tm_beyond_runs.csv, tm_fault_runs.csv), tables_v32.json and results_v31_review/tables_v31.json (where a _T row is run and where it is the
existing row) and a5.json (whether LaBFAR_N without faults is the main row)
-> report/summary.md, report/design_rule.csv (the test of the design rule), report/primary.csv (Family 32),
   paper_data/effects_v32.csv, paper_data/fault_per_mask_v32.csv, paper_data/per_cell_v32.csv, paper_data/README.md.

Rows. `LaBFAR` is the main row of the paper (CI_heurLA_X_LF with the configuration of its size and the table for uniform traffic).
A row "with its own table" (DeFT_P_own, DeFT_B_own, LaBFAR_own, DeFT_P_own_i7, DeFT_B_own_i7 in this file; printed as DeFT_P_T, DeFT_B_T,
LaBFAR_T, DeFT_P_T_i7, DeFT_B_T_i7) is the _T row in the cells in which that row was run, and the existing row in the cells in which the
table for the traffic selects the same VL in every key with demand that the row reads: there the _T row is the existing row. LaBFAR_N
without faults is the main row if gate A5 found its runs identical (a5.json). `design` is the row that the design rule gives.

Statistics. Under the 192 fault patterns the code of rounds 26 and 30 (report_v30.FD): unit = pattern (mask); V_m = the mean over the
traffic models and the two seeds of ln(metric_row / metric_reference); effect of a group of patterns = 100 x (exp(mean of V_m) - 1) % with
the 95 % t interval and the two-sided one-sample t test over the patterns; the best reference of a set per (pattern, traffic model,
metric) by the mean over the two seeds. In the scenarios of rounds 25 and 29 (without faults, and with the north VL of every chiplet
faulty) the code of rounds 29 and 31 (report_v29.Design): unit = seed; per seed the mean over the scenarios of the log ratio; the best
reference of a set per (size, scenario, metric) by the mean over the ten seeds. THR = the largest accepted throughput over the nine loads
of the cell; LAT and P99 at its fourth load (1.0 x Lsat of DeFT_P with the table for uniform traffic). check_v32_family.py computes the
test of the design rule and Family 32 again without this code.
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import report_v26 as V26  # noqa: E402
import report_v29 as R29  # noqa: E402
import report_v30 as R30  # noqa: E402

RES = os.environ.get('V32_RES', os.path.join(HERE, 'results_v32_tables'))
OUT, PD = os.path.join(RES, 'report'), os.path.join(RES, 'paper_data')
D25, D26, D29, D30, D31 = [os.path.join(HERE, d) for d in ('results_v25_confirm', 'results_v26_faults', 'results_v29_review', 'results_v30_grid', 'results_v31_review')]
SIZES, RATES, PATTERNS, SEEDS_F = V26.SIZES, V26.RATES, V26.PATTERNS, V26.SEEDS
S25, S29 = list(range(121, 131)), list(range(181, 191))
SIX, NEWP = tuple(R29.SIX), tuple(R29.NEWP)
FREE, NORTH = R29.FREE, R30.NORTH
MAIN = R29.MAIN
LN, LT, LO, DES = 'LaBFAR_N', 'LaBFAR_T', 'LaBFAR_own', 'design'
PT, BT, PO, BO = 'DeFT_P_T', 'DeFT_B_T', 'DeFT_P_own', 'DeFT_B_own'
PTI, BTI, POI, BOI = 'DeFT_P_T_i7', 'DeFT_B_T_i7', 'DeFT_P_own_i7', 'DeFT_B_own_i7'
V4 = ['DeFT_P', 'DeFT_B', 'DeFT_Dis', 'DeFT_Ran']
V6 = V4 + [PO, BO]                           # the base rows first: where an own row is the base row, the base row is named as the best
REFS5 = list(R29.REFS5)
REFS7 = REFS5 + [PO, BO]
I7_4 = ['DeFT_P_i7', 'DeFT_B_i7', 'MTR_i7', 'RC_i7']
I7_6 = I7_4 + [POI, BOI]
THR_MAX_LOSS, LAT_MAX_RISE = 1.0, 2.0        # the two thresholds of the design rule, in per cent (PREREGISTRATION.md)
NINE = tuple(range(9))
METRICS = ('THR', 'LAT', 'P99')
NL = chr(10)
NAN = float('nan')
isnan, mean, pct, eci = V26.isnan, V26.mean, V26.pct, R29.eci
OWNED = {PO: PT, BO: BT, LO: LT, POI: PTI, BOI: BTI}
SHOW = {MAIN: '`LaBFAR`', LO: '`LaBFAR_T`', LN: '`LaBFAR_N`', DES: 'the design', PO: '`DeFT_P_T`', BO: '`DeFT_B_T`', POI: '`DeFT_P_T_i7`', BOI: '`DeFT_B_T_i7`'}
CSVNAME = {MAIN: 'LaBFAR', LO: 'LaBFAR_T', LN: 'LaBFAR_N', DES: 'design', PO: 'DeFT_P_T', BO: 'DeFT_B_T', POI: 'DeFT_P_T_i7', BOI: 'DeFT_B_T_i7'}
BEST4, BEST6, BEST5, BEST7 = 'best of four DeFT variants', 'best of six DeFT variants', 'best of five references', 'best of seven references'
BESTI4, BESTI6 = 'best of four references with 7-flit interposer buffers', 'best of six references with 7-flit interposer buffers'
LABEL = {tuple(V4): BEST4, tuple(V6): BEST6, tuple(REFS5): BEST5, tuple(REFS7): BEST7, tuple(I7_4): BESTI4, tuple(I7_6): BESTI6}
# values of earlier rounds that PROMPT.md quotes; the report computes them again from the stored files and says if one does not come out
QUOTED = {'six31_own': (4.9, 12.6, 11.2), 'six31_best7': (-0.7, -1.1, 3.9), 'i7_30': (-3.5, 3.2, 1.3)}
ALL = []


def show(r):
    return SHOW.get(r, '`%s`' % r)


def cname(r):
    if isinstance(r, tuple):
        return LABEL.get(r, 'best of ' + ', '.join(CSVNAME.get(x, x) for x in r))
    return CSVNAME.get(r, r)


def sname(s):
    return s[0] + ('+f' if int(s[1], 16) else '')


def sc(z, p, kind='free'):
    return (p, FREE[z] if kind == 'free' else NORTH[z])


def tri(ts):
    return ' / '.join(eci(t) for t in ts)


def copy_rows(R, key, own, src, loads, seeds):
    """The runs of src under the name own; returns how many exist."""
    n = 0
    for r in loads:
        for s in seeds:
            k = key(src, r, s)
            if k in R:
                R[key(own, r, s)] = R[k]
                n += 1
    return n


def st_of(differs, n, total):
    if not differs:
        return 'identical'
    return 'run' if n == total else ('partly run' if n else 'not run')


# =====================================================================================================================
# Data
# =====================================================================================================================
def build_fault():
    """The 192 fault patterns: runs, ladders, and per (row with its own table, size, mask, traffic) whether the _T row was run there."""
    E = R30.masks()
    P = R30.lp()['fault']
    R, twice = R30.load_fault(os.path.join(D26, 'fault_rate_runs.csv'), os.path.join(D30, 'fault_grid_runs.csv'), os.path.join(RES, 'tm_nolut_runs.csv'),
                              os.path.join(RES, 'tm_fault_runs.csv'))
    tab = {(c['size'], c['mask']): c for c in json.load(open(os.path.join(RES, 'tables_v32.json')))['patterns']}
    state = {}
    for e in E:
        z, m = e['size'], e['mask']
        for p in PATTERNS:
            lad = P['%s__%s__%s' % (z, p, m)]['eval']

            def key(row, r, s):
                return (row, z, p, m, r, s)
            for own, t, base, flag in ((PO, PT, 'DeFT_P', 'run_P'), (BO, BT, 'DeFT_B', 'run_B'), (LO, LT, MAIN, 'run_L')):
                differs = p == 'hotspot' and bool(tab[(z, m)][flag])
                state[(own, z, m, p)] = st_of(differs, copy_rows(R, key, own, t if differs else base, lad, SEEDS_F), 18)
            state[(LN, z, m, p)] = st_of(True, sum(1 for r in lad for s in SEEDS_F if key(LN, r, s) in R), 18)
    return dict(E=E, P=P, R=R, twice=twice, tab=tab, state=state)


def build_ff():
    """The 33 cells of rounds 25 and 29 (27 without faults, 6 with the north VL of every chiplet faulty), on eleven loads."""
    Bq = R30.lp()['beyond']
    P = {k: dict(eval=list(v['eval']) + list(v['beyond'])) for k, v in Bq.items()}
    R = R29.load(*[os.path.join(d, f) for d, f in ((D25, 'eval_runs.csv'), (D29, 'heldout_runs.csv'), (D31, 'tm_eval_runs.csv'), (D31, 'tm_heldout_runs.csv'),
                                                    (D29, 'ipos7_runs.csv'), (D30, 'ipos7_grid_runs.csv'), (D30, 'beyond_runs.csv'), (RES, 'tm_main_runs.csv'),
                                                    (RES, 'tm_nolut_runs.csv'), (RES, 'tm_ipos7_runs.csv'), (RES, 'tm_beyond_runs.csv'))])
    cells = json.load(open(os.path.join(D31, 'tables_v31.json')))['cells']
    a5 = json.load(open(os.path.join(RES, 'a5.json')))
    a5b = os.path.join(RES, 'a5b.json')                       # the same comparison at 3.0 and 4.0 x Lsat (experiments_v32_more.py a5b)
    a5['beyond'] = json.load(open(a5b))['identical'] if os.path.exists(a5b) else None
    if a5['identical'] and a5['beyond'] is False:
        raise SystemExit('a5b.json: LaBFAR_N differs from the main row at 3.0 or 4.0 x Lsat; its runs at these loads have to be made before this report')
    state, beyond = {}, {}
    for c in cells:
        z, p, m, kind = c['size'], c['pattern'], c['mask'], c['kind']
        c['run_L'] = bool(c['exits_diff'] or (z == '2x2' and c['ebd_diff']))
        zp, seeds = '%s-%s' % (z, p), (S29 if p in NEWP else S25)
        lad = P['%s__%s__%s__p2' % (z, p, m)]['eval']

        def key(row, r, s):
            return (row, zp, m, r, s)
        for own, t, base, differs in ((PO, PT, 'DeFT_P', c['run_P']), (BO, BT, 'DeFT_B', c['run_B']), (LO, LT, MAIN, c['run_L'])):
            src = t if differs else base
            state[(own, z, p, kind)] = st_of(differs, copy_rows(R, key, own, src, lad[:9], seeds), 90)
            beyond[(own, z, p, kind)] = st_of(differs, copy_rows(R, key, own, src, lad[9:], seeds), 20)
        if kind == 'free' and a5['identical']:
            copy_rows(R, key, LN, MAIN, lad, seeds)               # gate A5: without faults the runs of the main row are the runs of LaBFAR_N
            state[(LN, z, p, kind)] = 'the main row (A5)'
        else:
            state[(LN, z, p, kind)] = st_of(True, sum(1 for r in lad[:9] for s in seeds if key(LN, r, s) in R), 90)
        if kind == 'free' and p in SIX:
            for own, t, base, differs in ((POI, PTI, 'DeFT_P_i7', c['run_P']), (BOI, BTI, 'DeFT_B_i7', c['run_B'])):
                state[(own, z, p, kind)] = st_of(differs, copy_rows(R, key, own, t if differs else base, lad[:9], seeds), 90)
    return dict(P=P, R=R, cells=cells, state=state, beyond=beyond, a5=a5)


def set_design(F, G, design):
    """The runs of the design under the name `design`, in both sets of runs."""
    for e in F['E']:
        z, m = e['size'], e['mask']
        for p in PATTERNS:
            copy_rows(F['R'], lambda row, r, s: (row, z, p, m, r, s), DES, design, F['P']['%s__%s__%s' % (z, p, m)]['eval'], SEEDS_F)
    for c in G['cells']:
        z, p, m = c['size'], c['pattern'], c['mask']
        zp = '%s-%s' % (z, p)
        copy_rows(G['R'], lambda row, r, s: (row, zp, m, r, s), DES, design, G['P']['%s__%s__%s__p2' % (z, p, m)]['eval'], S29 if p in NEWP else S25)


# =====================================================================================================================
# Comparisons
# =====================================================================================================================
def ft(D, row, ref, es, name, pats=None, size='', group=''):
    """A comparison on fault patterns (unit = pattern). ref: a row, or 'best' (the best of D.refs per pattern, traffic model and metric)."""
    m, lo, hi, p, k = D.group(row, ref, es, name, pats)

    def f(x):
        return NAN if isnan(x) else round(pct(x), 2)
    t = dict(domain='fault patterns', size=size, group=group, traffic='+'.join(pats) if pats else 'uniform+hotspot', row=cname(row),
             reference=LABEL[tuple(D.refs)] if ref == 'best' else cname(ref), metric=name, loads=len(D.idx), unit='pattern', n=k, effect_pct=f(m) if k else NAN, ci_low=f(lo),
             ci_high=f(hi), p=p, raw=pct(m) if k else NAN, behind=sum(1 for e in es if D.wrong(D.vm(row, ref, e, name, pats), name)), of=len(es))
    ALL.append(t)
    return t


def st(Dx, a, ref, z, scs, name, group=''):
    """A comparison in scenarios of rounds 25 and 29 (unit = seed). ref: a row, or a tuple of rows (the best per size, scenario and metric)."""
    t = Dx.test(a, ref, z, scs, name)
    t = dict(domain='scenarios', size=z, group=group, traffic='+'.join(sname(s) for s in scs), row=cname(a), reference=cname(ref), metric=name, loads=len(Dx.loads), unit='seed',
             n=t['n_seeds'], effect_pct=t['effect_pct'], ci_low=t['ci_low'], ci_high=t['ci_high'], p=t['p'], raw=t['effect_pct'], behind='', of='')
    ALL.append(t)
    return t


def bh(t):
    return '%d of %d' % (t['behind'], t['of'])


def wcsv(path, rows, cols=None):
    cols = cols or [k for k in rows[0] if not k.startswith('_')]
    with open(path, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator=NL, extrasaction='ignore')
        w.writeheader()
        for x in rows:
            w.writerow({k: ('%.4g' % v if k in ('p', 'p_holm') and isinstance(v, float) else v) for k, v in x.items()})


def design_rule(F):
    """The test of the design rule: LaBFAR_N against LaBFAR on the 192 fault patterns, both traffic models and the four shares together,
    per size. Returns (records, passes per size, passes, complete)."""
    D = R30.FD(F['R'], F['P'], F['E'], V4, NINE)
    rec, ok = [], {}
    for z in SIZES:
        es = [e for e in F['E'] if e['size'] == z]
        a, b = ft(D, LN, MAIN, es, 'THR', size=z, group='all shares'), ft(D, LN, MAIN, es, 'LAT', size=z, group='all shares')
        ok[z] = bool(a['n'] and b['n'] and a['raw'] >= -THR_MAX_LOSS and b['raw'] <= LAT_MAX_RISE)
        a.update(limit='not lower by more than %.1f %%' % THR_MAX_LOSS, within=bool(a['n'] and a['raw'] >= -THR_MAX_LOSS))
        b.update(limit='not higher by more than %.1f %%' % LAT_MAX_RISE, within=bool(b['n'] and b['raw'] <= LAT_MAX_RISE))
        rec += [a, b]
    complete = all(v == 'run' for k, v in F['state'].items() if k[0] == LN)
    return rec, ok, all(ok.values()), complete


def family32(F6, Do9, E):
    """Family 32: 24 tests under the fault patterns and 3 at equal router area, Holm over the 27."""
    prim = []
    for z in SIZES:
        for rate in RATES:
            for n in ('THR', 'LAT'):
                t = dict(ft(F6, DES, 'best', R30.cellm(E, z, rate), n, size=z, group=rate))
                t.update(part='faults', share=rate)
                prim.append(t)
    for z in SIZES:
        t = dict(st(Do9, DES, tuple(I7_6), z, [sc(z, p) for p in SIX], 'THR', 'equal router area'))
        t.update(part='equal router area', share='')
        prim.append(t)
    for i, (x, q) in enumerate(zip(prim, V26.holm([1.0 if isnan(x['p']) else x['p'] for x in prim]))):
        good = x['raw'] > 0 if x['metric'] == 'THR' else x['raw'] < 0
        x.update(test=i + 1, p_holm=q, verdict='n.s.' if isnan(x['p']) or q >= 0.05 else ('supported' if good else 'against'))
    return prim


# =====================================================================================================================
# The report
# =====================================================================================================================
def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PD, exist_ok=True)
    F, G = build_fault(), build_ff()
    E = F['E']
    rule, rule_ok, passes, complete = design_rule(F)
    design = LN if passes else LO
    set_design(F, G, design)
    F4, F6 = R30.FD(F['R'], F['P'], E, V4, NINE), R30.FD(F['R'], F['P'], E, V6, NINE)
    Do = {h: R29.Design(G['R'], G['P'], S25, loads=range(h)) for h in (9, 10, 11)}
    Dn = {h: R29.Design(G['R'], G['P'], S29, loads=range(h)) for h in (9, 10, 11)}
    a5 = G['a5']['identical']

    def D(p, h=9):
        return (Dn if p in NEWP else Do)[h]

    def T(a, ref, z, scs, name, group='', h=9):
        return st(D(scs[0][0], h), a, ref, z, scs, name, group)

    def e3(a, ref, pats, name, group='', kind='free', h=9):
        return [T(a, ref, z, [sc(z, p, kind) for p in pats], name, group, h) for z in SIZES]

    def bestname(refs, z, s, name, h=9):
        b = D(s[0], h).best(refs, z, s, name)
        return OWNED.get(b, b)

    def zes(z):
        return [e for e in E if e['size'] == z]

    def mark(row):
        return show(row) + (' (the design)' if row == design else '')

    # ---------------------------------------------------------------------------------------------------------------
    # the runs of the round
    # ---------------------------------------------------------------------------------------------------------------
    files = {}
    for fn in ('tm_nolut_runs.csv', 'tm_main_runs.csv', 'tm_ipos7_runs.csv', 'tm_beyond_runs.csv', 'tm_fault_runs.csv'):
        path = os.path.join(RES, fn)
        rows = list(csv.DictReader(open(path))) if os.path.exists(path) else []
        by = {}
        for r in rows:
            by[r['variant']] = by.get(r['variant'], 0) + 1
        files[fn] = (len(rows), sum(int(r['dead_ends']) for r in rows), by)
    short = sorted('%s %s' % (cname(k[0]), ' '.join(map(str, k[1:]))) for k, v in list(F['state'].items()) + list(G['state'].items()) if v in ('partly run', 'not run'))
    short += sorted('%s %s %s at 3.0 and 4.0 x Lsat' % (cname(k[0]), k[1], k[2]) for k, v in G['beyond'].items() if v in ('partly run', 'not run') and k[3] == 'free')
    L = ['# v32: tables for the traffic where round 31 left them out, and LaBFAR without a table (generated by report_v32.py)', '',
         'New runs: ' + '; '.join('`%s` %d (%s)' % (fn, n, ', '.join('%s %d' % (k[:-3], by[k]) for k in sorted(by)) or 'none') for fn, (n, dead, by) in files.items()) + '.',
         'Dead-end events in the new runs: %d. A (row, cell, load, seed) that is in two files of the fault patterns or twice in one: %d.' % (sum(v[1] for v in files.values()), len(F['twice'])),
         'Cells in which a row should have been run and was not, or not completely: %d%s.' % (len(short), (' (%s)' % '; '.join(short[:8])) if short else ''), '',
         '`LaBFAR` is the main row of the paper (`CI_heurLA_X_LF` with the configuration of its size and the table for uniform traffic). `LaBFAR_N` is the main row',
         'without the table: the exit VL is the nearest functional VL. A `_T` row is the row with the table that the generator makes for the traffic of the cell; it is',
         'run in the cells in which that table selects another VL than the table for uniform traffic in at least one key with demand that the row reads, and it **is**',
         'the existing row in every other cell, so `DeFT_P_T`, `DeFT_B_T`, `LaBFAR_T`, `DeFT_P_T_i7` and `DeFT_B_T_i7` below stand for the row with its own table: the',
         'runs of the `_T` row where it was run, the stored runs of the existing row elsewhere (under uniform traffic everywhere). Without faults `LaBFAR_N` %s.' % (
             ('is the main row: gate A5 found its runs identical, statistic for statistic (`a5_nolut.md`%s)' % (
                 '; at 3.0 and 4.0 x Lsat `a5b_beyond.md`' if G['a5']['beyond'] else '')) if a5 else 'has its own runs (gate A5 found a difference, `a5_nolut.md`)'), '',
         '**THR** = the largest accepted throughput over the nine loads of the cell (0.2 to 2.4 x Lsat); **LAT** and **P99** = mean and 99th-percentile latency at',
         '1.0 x Lsat, the Lsat of `DeFT_P` with the table for uniform traffic (it is not recomputed for a new row). Effects in per cent (THR positive = the first row is',
         'higher; LAT and P99 negative = the first row is lower) with the 95 % interval: over the patterns under the 192 fault patterns of round 26 (unit = pattern, the',
         'value of a pattern is the mean over the traffic models and the two seeds of the log ratio), over the ten seeds in the scenarios of rounds 25 and 29. The best',
         'of a set of references is taken per (pattern or scenario, traffic model, metric) by the mean over the seeds. Values are 2x2 / 3x3 / 4x4 unless a table has a',
         'size column. The shares of faulty VLs 1/16, 2/16, 4/16, 8/16 are 1/16, 1/8, 1/4, 1/2. Only Family 32 is adjusted (Holm); every other interval is unadjusted',
         'and descriptive.', '']

    # ---------------------------------------------------------------------------------------------------------------
    # 1. the design rule
    # ---------------------------------------------------------------------------------------------------------------
    L += ['## 1. The design rule: `LaBFAR_N` against `LaBFAR` on the 192 fault patterns', '',
          'Per size, the 64 patterns of the four shares together, uniform and hotspot traffic together. `LaBFAR_N` passes if on every size its THR is not lower by more',
          'than %.1f %% and its LAT at Lsat is not higher by more than %.1f %% (point estimates).' % (THR_MAX_LOSS, LAT_MAX_RISE), '',
          '| size | patterns | THR [95 % CI] | patterns in which it is lower | LAT at Lsat [95 % CI] | patterns in which it is higher | within both limits |', '|---|---|---|---|---|---|---|']
    for z in SIZES:
        a, b = [x for x in rule if x['size'] == z]
        L.append('| %s | %d | %s | %s | %s | %s | **%s** |' % (z, a['n'], eci(a), bh(a), eci(b), bh(b), 'yes' if rule_ok[z] else 'no'))
    wcsv(os.path.join(OUT, 'design_rule.csv'), rule, ['size', 'row', 'reference', 'metric', 'unit', 'n', 'effect_pct', 'ci_low', 'ci_high', 'p', 'behind', 'limit', 'within'])
    L += ['', ('**`LaBFAR_N` passes on every size: the design is `LaBFAR_N` in every comparison**%s.' % (
        ' (without faults its runs are those of the main row)' if a5 else '')) if passes else
          '**`LaBFAR_N` does not pass (%s): the design is `LaBFAR_T` where that row exists and `LaBFAR` elsewhere; `LaBFAR_N` is an ablation.**' % ', '.join(
              z for z in SIZES if not rule_ok[z])]
    if not complete:
        L += ['', '**PROVISIONAL: the runs of `LaBFAR_N` on the fault patterns are not complete (%d of %d cells of pattern and traffic model).**' % (
            sum(1 for k, v in F['state'].items() if k[0] == LN and v == 'run'), 2 * len(E))]
    L += ['', 'The same per traffic model, and the 99th percentile (descriptive):', '', '| size | THR: uniform | hotspot | LAT: uniform | hotspot | P99, both | uniform | hotspot |',
          '|---|---|---|---|---|---|---|---|']
    for z in SIZES:
        c = [eci(ft(F4, LN, MAIN, zes(z), n, pats, size=z, group='all shares')) for n, pats in (('THR', ['uniform']), ('THR', ['hotspot']), ('LAT', ['uniform']), ('LAT', ['hotspot']),
                                                                                             ('P99', None), ('P99', ['uniform']), ('P99', ['hotspot']))]
        L.append('| %s | %s |' % (z, ' | '.join(c)))
    L.append('')

    # ---------------------------------------------------------------------------------------------------------------
    # 2. Family 32
    # ---------------------------------------------------------------------------------------------------------------
    prim = family32(F6, Do[9], E)
    wcsv(os.path.join(OUT, 'primary.csv'), prim, ['test', 'part', 'size', 'share', 'metric', 'row', 'reference', 'traffic', 'unit', 'n', 'effect_pct', 'ci_low', 'ci_high', 'p', 'p_holm',
                                                   'verdict', 'behind'])
    cnt = lambda v, xs=prim: sum(1 for x in xs if x['verdict'] == v)  # noqa: E731
    fam_f, fam_a = [x for x in prim if x['part'] == 'faults'], [x for x in prim if x['part'] != 'faults']
    L += ['## 2. Family 32 (Holm over 27 two-sided tests)', '',
          'The design (%s) against (1) the best DeFT variant of six (`DeFT_P`, `DeFT_B`, `DeFT_Dis`, `DeFT_Ran`, `DeFT_P_T`, `DeFT_B_T`; chosen per pattern, traffic model' % show(design),
          'and metric), uniform and hotspot together, per share of faulty VLs and size, 16 patterns each; (2) the best of the six references with 7-flit interposer',
          'buffers (`DeFT_P_i7`, `DeFT_B_i7`, `MTR_i7`, `RC_i7`, `DeFT_P_T_i7`, `DeFT_B_T_i7`; chosen per scenario) over the six fault-free scenarios of round 25, ten seeds.', '',
          '| no. | comparison | size | share | metric | n | effect [95 % CI] | p | p (Holm) | verdict | patterns in which the design is behind |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for x in prim:
        L.append('| %d | %s | %s | %s | %s | %d | %s | %s | %s | **%s** | %s |' % (
            x['test'], 'faults, best of six variants' if x['part'] == 'faults' else 'equal router area, best of six', x['size'], x['share'] or '-', x['metric'], x['n'], eci(x), V26.pv(x['p']),
            V26.pv(x['p_holm']), x['verdict'], bh(x) if x['part'] == 'faults' else '-'))
    L += ['', '**Supported %d of %d; against %d; not significant %d.** The 24 fault comparisons: supported %d, against %d, not significant %d; the design is ahead by the point' % (
        cnt('supported'), len(prim), cnt('against'), cnt('n.s.'), cnt('supported', fam_f), cnt('against', fam_f), cnt('n.s.', fam_f)),
          'estimate in %d of the 24 (THR %d of 12, LAT %d of 12). Equal router area: supported %d, against %d, not significant %d of 3.' % (
              sum(1 for x in fam_f if (x['raw'] > 0) == (x['metric'] == 'THR')), sum(1 for x in fam_f if x['metric'] == 'THR' and x['raw'] > 0),
              sum(1 for x in fam_f if x['metric'] == 'LAT' and x['raw'] < 0), cnt('supported', fam_a), cnt('against', fam_a), cnt('n.s.', fam_a)), '']
    L += ['Pairs of pattern and traffic model (384) in which the design is behind the best variant of six (mean over the two seeds of the log ratio):', '',
          '| metric | pairs behind | uniform | hotspot | 2x2 | 3x3 | 4x4 | largest deficit |', '|---|---|---|---|---|---|---|---|']
    for n in ('THR', 'LAT'):
        pairs = [(F6.cell(DES, 'best', e, p, n), e, p) for e in E for p in PATTERNS]
        pairs = [x for x in pairs if x[0] is not None]
        bad = [x for x in pairs if F6.wrong(x[0], n)]
        w = (min if n == 'THR' else max)(bad, key=lambda x: x[0]) if bad else None
        L.append('| %s | %d of %d | %d | %d | %s | %s |' % (
            n, len(bad), len(pairs), sum(1 for x in bad if x[2] == 'uniform'), sum(1 for x in bad if x[2] == 'hotspot'), ' | '.join(str(sum(1 for x in bad if x[1]['size'] == z)) for z in SIZES),
            '%+.1f %% (%s, share %s, pattern %d `%s`, %s; best variant %s)' % (pct(w[0]), w[1]['size'], w[1]['rate'], w[1]['index'], w[1]['mask'], w[2], show(F6.best(w[1], w[2], n)))
            if w else 'none'))
    L.append('')

    # ---------------------------------------------------------------------------------------------------------------
    # 3. LaBFAR_N under faults
    # ---------------------------------------------------------------------------------------------------------------
    L += ['## 3. `LaBFAR_N` against `LaBFAR` under faults', '', '### 3.1 The 192 fault patterns, per share and size (16 patterns each; uniform and hotspot together unless named)', '',
          '| size | share | THR [95 % CI] | patterns lower | LAT at Lsat [95 % CI] | patterns higher | P99 | THR: uniform | hotspot | LAT: uniform | hotspot |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for z in SIZES:
        for rate in RATES:
            es = R30.cellm(E, z, rate)
            a, b, c = [ft(F4, LN, MAIN, es, n, size=z, group=rate) for n in METRICS]
            d = [eci(ft(F4, LN, MAIN, es, n, [p], size=z, group=rate)) for n in ('THR', 'LAT') for p in PATTERNS]
            L.append('| %s | %s | %s | %s | %s | %s | %s | %s |' % (z, rate, eci(a), bh(a), eci(b), bh(b), eci(c), ' | '.join(d)))
    L += ['', '### 3.2 The north VL of every chiplet faulty (ten seeds)', '',
          '| traffic | size | metric | `LaBFAR_N` against `LaBFAR` | `LaBFAR_N` against the best DeFT variant of six | `LaBFAR` against it | `LaBFAR_T` against it | the best variant |', '|---|---|---|---|---|---|---|---|']
    for label, pats in (('uniform+f', ['uniform']), ('hotspot+f', ['hotspot']), ('both', ['uniform', 'hotspot'])):
        for z in SIZES:
            scs = [sc(z, p, 'north') for p in pats]
            for n in METRICS:
                L.append('| %s | %s | %s | %s | %s | %s | %s | %s |' % (label, z, n, eci(T(LN, MAIN, z, scs, n, 'north')), eci(T(LN, tuple(V6), z, scs, n, 'north')),
                                                                  eci(T(MAIN, tuple(V6), z, scs, n, 'north')), eci(T(LO, tuple(V6), z, scs, n, 'north')),
                                                                  ', '.join(str(bestname(V6, z, s, n)) for s in scs)))
    L += ['', '### 3.3 Against the best DeFT variant of six on the 192 fault patterns (per pattern, traffic model and metric)', '',
          '| size | share | metric | `LaBFAR_N`: both traffic models | uniform | hotspot | patterns behind | `LaBFAR`: both | `LaBFAR_T`: both |', '|---|---|---|---|---|---|---|---|---|']
    for z in SIZES:
        for rate in RATES + ['all shares']:
            es = zes(z) if rate == 'all shares' else R30.cellm(E, z, rate)
            for n in METRICS:
                a = ft(F6, LN, 'best', es, n, size=z, group=rate)
                L.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (z, rate, n, eci(a), eci(ft(F6, LN, 'best', es, n, ['uniform'], size=z, group=rate)),
                                                                     eci(ft(F6, LN, 'best', es, n, ['hotspot'], size=z, group=rate)), bh(a),
                                                                     eci(ft(F6, MAIN, 'best', es, n, size=z, group=rate)), eci(ft(F6, LO, 'best', es, n, size=z, group=rate))))
    L.append('')

    # ---------------------------------------------------------------------------------------------------------------
    # 4. LaBFAR_T in the cells of Part E
    # ---------------------------------------------------------------------------------------------------------------
    ecells = [c for c in G['cells'] if G['state'][(LO, c['size'], c['pattern'], c['kind'])] != 'identical']
    L += ['## 4. `LaBFAR_T` against `LaBFAR` in the cells of Part E, and the design in these cells', '',
          'The cells of round 31 in which a selection that the main row reads differs in a key with demand: %s. In the cells with the north VLs faulty the references' % (
              ', '.join('%s %s' % (c['size'], c['scenario']) for c in ecells) or 'none'),
          'are the six DeFT variants (`MTR`, `RC` and `XY_SP` have no runs with faults); without faults they are the seven (`DeFT_P`, `DeFT_B`, `MTR`, `RC`, `XY_SP`,',
          '`DeFT_P_T`, `DeFT_B_T`).', '',
          '| cell | size | metric | `LaBFAR_T` against `LaBFAR` | `LaBFAR_N` against `LaBFAR` | the design against `DeFT_P_T` | against `DeFT_B_T` | against the best reference | the best reference |',
          '|---|---|---|---|---|---|---|---|---|']
    for c in ecells:
        z, s = c['size'], sc(c['size'], c['pattern'], c['kind'])
        refs = tuple(REFS7 if c['kind'] == 'free' else V6)
        for n in METRICS:
            L.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (c['scenario'], z, n, eci(T(LO, MAIN, z, [s], n, 'part E')), eci(T(LN, MAIN, z, [s], n, 'part E')),
                                                                   eci(T(DES, PO, z, [s], n, 'part E')), eci(T(DES, BO, z, [s], n, 'part E')), eci(T(DES, refs, z, [s], n, 'part E')),
                                                                   bestname(refs, z, s, n)))
    L.append('')

    # ---------------------------------------------------------------------------------------------------------------
    # 5. six traffic models and three further models
    # ---------------------------------------------------------------------------------------------------------------
    groups = (('the six of round 25', SIX), ('tornado, neighbour, randperm', NEWP))
    L += ['## 5. Six traffic models and three further models, without faults', '',
          'Against `DeFT_P` with its own tables (`DeFT_P_T`) and against the best reference of seven. `LaBFAR_T` is another row than `LaBFAR` in: %s.' % (
              ', '.join('%s %s' % (c['size'], c['pattern']) for c in ecells if c['kind'] == 'free') or 'no cell'), '',
          '| traffic models | row | THR: against `DeFT_P_T` | against the best of seven | LAT: against `DeFT_P_T` | against the best of seven |', '|---|---|---|---|---|---|']
    got = {}
    for title, pats in groups:
        for row in (MAIN, LO, LN):
            a, b = e3(row, PO, pats, 'THR', title), e3(row, tuple(REFS7), pats, 'THR', title)
            if pats == SIX and row == MAIN:
                got['six31_own'], got['six31_best7'] = [t['effect_pct'] for t in a], [t['effect_pct'] for t in b]
            L.append('| %s | %s | %s | %s | %s | %s |' % (title, mark(row), tri(a), tri(b), tri(e3(row, PO, pats, 'LAT', title)), tri(e3(row, tuple(REFS7), pats, 'LAT', title))))
    L += ['', 'Per traffic model, the design:', '', '| traffic model | THR: against `DeFT_P_T` | against `DeFT_B_T` | against the best of seven | LAT: against `DeFT_P_T` | against the best of seven | the best of seven in THR |',
          '|---|---|---|---|---|---|---|']
    for p in SIX + NEWP:
        L.append('| %s | %s | %s | %s | %s | %s | %s |' % (p, tri(e3(DES, PO, [p], 'THR', 'per model')), tri(e3(DES, BO, [p], 'THR', 'per model')), tri(e3(DES, tuple(REFS7), [p], 'THR', 'per model')),
                                                       tri(e3(DES, PO, [p], 'LAT', 'per model')), tri(e3(DES, tuple(REFS7), [p], 'LAT', 'per model')),
                                                       ', '.join(str(bestname(REFS7, z, sc(z, p), 'THR')) for z in SIZES)))
    L.append('')

    # ---------------------------------------------------------------------------------------------------------------
    # 6. equal router area
    # ---------------------------------------------------------------------------------------------------------------
    L += ['## 6. Equal router area: against the references with 7-flit interposer buffers, without faults', '',
          'The six references: `DeFT_P_i7`, `DeFT_B_i7`, `MTR_i7`, `RC_i7` (rounds 29 and 30) and `DeFT_P_T_i7`, `DeFT_B_T_i7` (this round; run in: %s). The four are those' % (
              ', '.join('%s %s %s' % (OWNED[o], z, p) for (o, z, p, k), v in sorted(G['state'].items()) if o in (POI, BOI) and v != 'identical') or 'no cell'),
          'of round 30.', '',
          '| traffic models | row | THR: against the best of six | against the best of four | LAT: against the best of six | against the best of four |', '|---|---|---|---|---|---|']
    for row in (MAIN, LO, LN):
        a, b = e3(row, tuple(I7_6), SIX, 'THR', 'six, i7'), e3(row, tuple(I7_4), SIX, 'THR', 'six, i7')
        if row == MAIN:
            got['i7_30'] = [t['effect_pct'] for t in b]
        L.append('| the six of round 25 | %s | %s | %s | %s | %s |' % (mark(row), tri(a), tri(b), tri(e3(row, tuple(I7_6), SIX, 'LAT', 'six, i7')), tri(e3(row, tuple(I7_4), SIX, 'LAT', 'six, i7'))))
    L += ['', 'Per traffic model, the design:', '', '| traffic model | THR: against the best of six | against the best of four | LAT: against the best of six | the best of six in THR |', '|---|---|---|---|---|']
    for p in SIX:
        L.append('| %s | %s | %s | %s | %s |' % (p, tri(e3(DES, tuple(I7_6), [p], 'THR', 'per model, i7')), tri(e3(DES, tuple(I7_4), [p], 'THR', 'per model, i7')),
                                             tri(e3(DES, tuple(I7_6), [p], 'LAT', 'per model, i7')), ', '.join(str(bestname(I7_6, z, sc(z, p), 'THR')) for z in SIZES)))
    L += ['', 'What the table for the traffic gives a reference with 7-flit buffers, per cell in which it was run:', '',
          '| row | traffic model | size | THR against the row with the table for uniform traffic | LAT | P99 | the design against it: THR | LAT |', '|---|---|---|---|---|---|---|---|']
    for own, base in ((POI, 'DeFT_P_i7'), (BOI, 'DeFT_B_i7')):
        for p in SIX:
            for z in SIZES:
                if G['state'].get((own, z, p, 'free')) in (None, 'identical'):
                    continue
                s = [sc(z, p)]
                L.append('| `%s` | %s | %s | %s | %s | %s | %s | %s |' % (OWNED[own], p, z, eci(T(own, base, z, s, 'THR', 'i7 cell')), eci(T(own, base, z, s, 'LAT', 'i7 cell')),
                                                                    eci(T(own, base, z, s, 'P99', 'i7 cell')), eci(T(DES, own, z, s, 'THR', 'i7 cell')), eci(T(DES, own, z, s, 'LAT', 'i7 cell'))))
    L.append('')

    # ---------------------------------------------------------------------------------------------------------------
    # 7. loads up to 4 x Lsat
    # ---------------------------------------------------------------------------------------------------------------
    bshort = sorted(k for k, v in G['beyond'].items() if v in ('partly run', 'not run') and k[3] == 'free')
    L += ['## 7. Loads up to 4 x Lsat: THR over nine, ten and eleven loads, without faults', '',
          'The loads 3.0 and 4.0 x Lsat of round 30 (`beyond_runs.csv`) with those of the `_T` rows of this round (`tm_beyond_runs.csv`). The best reference is chosen',
          'again for each highest load. Cells of a `_T` row without its two loads: %d%s.' % (len(bshort), (' (%s)' % '; '.join(' '.join(k[:3]) for k in bshort[:8])) if bshort else ''), '',
          '| traffic models | row | against | highest load 2.4 x Lsat | 3.0 x Lsat | 4.0 x Lsat |', '|---|---|---|---|---|---|']
    for title, pats in groups:
        for row in (MAIN, LO, LN):
            for ref, rn in ((PO, '`DeFT_P_T`'), (tuple(REFS7), 'the best of seven')):
                L.append('| %s | %s | %s | %s |' % (title, mark(row), rn, ' | '.join(tri(e3(row, ref, pats, 'THR', title, h=h)) for h in (9, 10, 11))))
    L += ['', 'Per traffic model, the design against the best of seven:', '', '| traffic model | highest load 2.4 x Lsat | 3.0 x Lsat | 4.0 x Lsat |', '|---|---|---|---|']
    for p in SIX + NEWP:
        L.append('| %s | %s |' % (p, ' | '.join(tri(e3(DES, tuple(REFS7), [p], 'THR', 'per model', h=h)) for h in (9, 10, 11))))
    L.append('')

    # ---------------------------------------------------------------------------------------------------------------
    # 8. faults, hotspot traffic
    # ---------------------------------------------------------------------------------------------------------------
    L += ['## 8. The 192 fault patterns under hotspot traffic: what the table for the traffic gives each row', '',
          'Per share and size, 16 patterns, hotspot only. "run in": the patterns in which the table for hotspot traffic differs in a key with demand that the row reads;',
          'in the others the `_T` row is the stored row and its log ratio is 0.', '',
          '| size | share | `DeFT_P_T` run in | THR against `DeFT_P` | LAT | `DeFT_B_T` run in | THR against `DeFT_B` | LAT | `LaBFAR_T` run in | THR against `LaBFAR` | LAT |',
          '|---|---|---|---|---|---|---|---|---|---|---|']
    for z in SIZES:
        for rate in RATES + ['all shares']:
            es = zes(z) if rate == 'all shares' else R30.cellm(E, z, rate)
            c = []
            for own, base in ((PO, 'DeFT_P'), (BO, 'DeFT_B'), (LO, MAIN)):
                k = sum(1 for e in es if F['state'][(own, z, e['mask'], 'hotspot')] != 'identical')
                kk = sum(1 for e in es if F['state'][(own, z, e['mask'], 'hotspot')] == 'run')
                c += ['%d of %d%s' % (k, len(es), '' if kk == k else ' (%d with runs)' % kk), eci(ft(F6, own, base, es, 'THR', ['hotspot'], size=z, group=rate)),
                      eci(ft(F6, own, base, es, 'LAT', ['hotspot'], size=z, group=rate))]
            L.append('| %s | %s | %s |' % (z, rate, ' | '.join(c)))
    L += ['', 'The design under hotspot traffic:', '',
          '| size | share | THR: against `DeFT_P_T` | against the best variant of six | against the best of four (round 30) | LAT: against `DeFT_P_T` | against the best of six | against the best of four |',
          '|---|---|---|---|---|---|---|---|']
    for z in SIZES:
        for rate in RATES + ['all shares']:
            es = zes(z) if rate == 'all shares' else R30.cellm(E, z, rate)
            c = [eci(ft(DD, DES, ref, es, n, ['hotspot'], size=z, group=rate)) for n in ('THR', 'LAT') for DD, ref in ((F6, PO), (F6, 'best'), (F4, 'best'))]
            L.append('| %s | %s | %s |' % (z, rate, ' | '.join(c)))
    L += ['', 'Uniform and hotspot together, the three rows against the best variant of six and of four:', '',
          '| size | share | metric | `LaBFAR`: best of six | best of four | `LaBFAR_T`: best of six | `LaBFAR_N`: best of six | best of four |', '|---|---|---|---|---|---|---|---|']
    for z in SIZES:
        for rate in RATES:
            es = R30.cellm(E, z, rate)
            for n in ('THR', 'LAT'):
                L.append('| %s | %s | %s | %s | %s | %s | %s | %s |' % (z, rate, n, eci(ft(F6, MAIN, 'best', es, n, size=z, group=rate)), eci(ft(F4, MAIN, 'best', es, n, size=z, group=rate)),
                                                                  eci(ft(F6, LO, 'best', es, n, size=z, group=rate)), eci(ft(F6, LN, 'best', es, n, size=z, group=rate)),
                                                                  eci(ft(F4, LN, 'best', es, n, size=z, group=rate))))
    L.append('')

    # ---------------------------------------------------------------------------------------------------------------
    # 9. values of earlier rounds
    # ---------------------------------------------------------------------------------------------------------------
    names = {'six31_own': 'round 31: `LaBFAR` against `DeFT_P` with its own tables, six traffic models, THR', 'six31_best7': 'round 31: `LaBFAR` against the best of seven, six traffic models, THR',
             'i7_30': 'round 30: `LaBFAR` against the best of the four references with 7-flit buffers, six traffic models, THR'}
    bad = [k for k in QUOTED if any(abs(round(g, 1) - w) > 0.051 for g, w in zip(got[k], QUOTED[k]))]
    L += ['## 9. Values of earlier rounds that `PROMPT.md` quotes, computed again from the stored runs', '', '| value | `PROMPT.md` | this report |', '|---|---|---|']
    for k in QUOTED:
        L.append('| %s | %s | %s%s |' % (names[k], ' / '.join('%+.1f' % v for v in QUOTED[k]), ' / '.join('%+.1f' % v for v in got[k]), ' **differs**' if k in bad else ''))
    L += ['', '**All three come out.**' if not bad else '**%d of the three do not come out.**' % len(bad), '']
    old = list(csv.DictReader(open(os.path.join(D30, 'report', 'primary_B.csv'))))
    same30 = 0
    for o in old:
        t = ft(F4, MAIN, 'best', R30.cellm(E, o['size'], o['rate']), o['metric'], size=o['size'], group=o['rate'])
        same30 += (float(o['effect_pct']), float(o['ci_low']), float(o['ci_high'])) == (t['effect_pct'], t['ci_low'], t['ci_high'])
    L += ['The family of round 30 under the fault patterns (`LaBFAR` against the best of the four DeFT variants with the tables for uniform traffic, per share and size, THR over',
          'nine loads and LAT), computed by this report against `results_v30_grid/report/primary_B.csv` (effect and interval): **%d of %d tests identical.**' % (same30, len(old)), '']
    bad += [] if same30 == len(old) else ['family 30']
    open(os.path.join(OUT, 'summary.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(L) + NL)

    # ---------------------------------------------------------------------------------------------------------------
    # paper_data
    # ---------------------------------------------------------------------------------------------------------------
    fam = {(x['domain'], x['size'], x['group'], x['traffic'], x['row'], x['reference'], x['metric'], x['loads']): x for x in prim}
    seen, eff = set(), []
    for t in ALL:
        k = (t['domain'], t['size'], t['group'], t['traffic'], t['row'], t['reference'], t['metric'], t['loads'])
        if (k, t['row']) in seen:
            continue
        seen.add((k, t['row']))
        f = fam.get(k) if t['row'] == 'design' else None
        eff.append(dict(domain=t['domain'], size=t['size'], group=t['group'], traffic=t['traffic'], row=t['row'], reference=t['reference'], metric=t['metric'], loads=t['loads'],
                        unit=t['unit'], n=t['n'], effect_pct=t['effect_pct'], ci_low=t['ci_low'], ci_high=t['ci_high'], p=t['p'], units_behind=t['behind'],
                        family='32' if f else '', p_holm=f['p_holm'] if f else '', verdict=f['verdict'] if f else '', design_is=CSVNAME[design] if t['row'] == 'design' else ''))
    wcsv(os.path.join(PD, 'effects_v32.csv'), eff)
    per = []
    for e in E:
        z, m = e['size'], e['mask']
        for p in PATTERNS:
            best = {n: F6.best(e, p, n) for n in METRICS}
            for row in V4 + [PO, BO, MAIN, LO, LN]:
                v = {n: [F6.val(row, e, p, s, n) for s in SEEDS_F] for n in METRICS}
                rec = dict(size=z, share=e['rate'], pattern_no=e['index'], mask=m, traffic=p, row=CSVNAME.get(row, row),
                           table={PO: F['state'][(PO, z, m, p)], BO: F['state'][(BO, z, m, p)], LO: F['state'][(LO, z, m, p)]}.get(row, ''))
                for n in METRICS:
                    x = [y for y in v[n] if y is not None]
                    rec.update({n + '_mean': '%.6g' % mean(x) if len(x) == len(SEEDS_F) else '', 'best_variant_of_six_' + n: int(best[n] == row) if row in V6 else ''})
                per.append(rec)
    wcsv(os.path.join(PD, 'fault_per_mask_v32.csv'), per)
    cell = []
    for c in G['cells']:
        z, p, kind = c['size'], c['pattern'], c['kind']
        s, DD = sc(z, p, kind), D(p)
        for row in REFS5 + ['DeFT_Dis', 'DeFT_Ran', PO, BO, MAIN, LO, LN] + (I7_6 if kind == 'free' and p in SIX else []):
            rec = dict(size=z, scenario=sname(s), row=CSVNAME.get(row, row), table=G['state'].get((row, z, p, kind), ''))
            for n in METRICS:
                v = [DD.val(row, z, s, sd, n) for sd in DD.seeds if DD.has(row, z, s, sd, n)]
                mm, lo, hi = R29.mci(v)
                rec.update({'n_seeds' if n == 'THR' else 'n_seeds_' + n: len(v), n + '_mean': '' if isnan(mm) else '%.6g' % mm, n + '_ci_low': '' if isnan(lo) else '%.6g' % lo,
                            n + '_ci_high': '' if isnan(hi) else '%.6g' % hi})
            if rec['n_seeds']:
                cell.append(rec)
    wcsv(os.path.join(PD, 'per_cell_v32.csv'), cell)
    open(os.path.join(PD, 'README.md'), 'w', encoding='utf-8', newline=NL).write(NL.join([
        '# v32: data for the paper (generated by report_v32.py)', '',
        'Row names: `LaBFAR` = the main row `CI_heurLA_X_LF` with the table for uniform traffic; `LaBFAR_N` = the main row with `-deft_lb exit near` (no table);',
        '`LaBFAR_T`, `DeFT_P_T`, `DeFT_B_T`, `DeFT_P_T_i7`, `DeFT_B_T_i7` = the row with the table for the traffic of the cell: the runs of the `_T` row where it was',
        'run, the stored runs of the existing row where the table selects the same VL in every key with demand that the row reads; `design` = the row that the design',
        'rule of `PREREGISTRATION.md` gives (column `design_is`).', '',
        '* `effects_v32.csv`: one line per comparison. `domain` = `fault patterns` (the 192 patterns of round 26; `unit` = pattern; `group` = the share of faulty VLs',
        '  or `all shares`; `traffic` = the traffic models of the comparison; `effect_pct` = 100 x (exp(mean over the patterns of V_m) - 1), V_m = the mean over the',
        '  traffic models and the two seeds of ln(row / reference)) or `scenarios` (the cells of rounds 25 and 29; `unit` = seed; `traffic` = the scenarios, `+f` = the',
        '  north VL of every chiplet faulty; `effect_pct` = 100 x (exp(mean over the ten seeds of the mean over the scenarios of ln(row / reference)) - 1)). `ci_low`,',
        '  `ci_high`: the 95 % t interval; `p`: two-sided. `metric`: THR = the largest accepted throughput over the first `loads` loads of the cell (9 = up to 2.4 x',
        '  Lsat, 10 = 3.0, 11 = 4.0); LAT, P99 at 1.0 x Lsat. A reference "best of ..." is taken per (pattern or scenario, traffic model, metric) by the mean over the',
        '  seeds. `units_behind`: patterns in which the row is behind the reference. `family`, `p_holm`, `verdict`: only for the 27 tests of Family 32.',
        '* `fault_per_mask_v32.csv`: per (pattern, traffic model, row) the mean over the two seeds of THR (flits per node and cycle), LAT and P99 (cycles); `table` says',
        '  for a `_T` row whether it was run on the pattern (`run`) or is the stored row (`identical`); `best_variant_of_six_*`: 1 for the DeFT variant that is the best',
        '  reference of the pattern and traffic model in that metric.',
        '* `per_cell_v32.csv`: per (size, scenario, row) the mean over the ten seeds of THR, LAT and P99 with the 95 % t interval; `table` as above (`the main row',
        '  (A5)`: the runs of `LaBFAR_N` without faults are those of the main row).']) + NL)
    print(NL.join(L))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
