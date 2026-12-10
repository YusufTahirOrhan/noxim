"""v32: what results_v32_tables/PREREGISTRATION.md stated in advance ("What I expect"), next to the measured values.

Usage: python3 report_v32_expect.py        (V32_RES overrides the results directory, as for report_v32.py)
-> report/expect.md

Written on 10 December while part n2 was running: after the 540 runs with the north VLs faulty (part n1) had been looked at, and before
any run on the fault patterns or of Parts E, C, D and B existed or had been looked at. The statements are those of PREREGISTRATION.md,
which was committed before any run of a part; none is changed here. Where a statement has no number ("close to", "near zero", "a gain",
"most on 2x2") the reading is written into the table and into DECISIONS.md. A measured value is compared with its range after rounding
to one decimal, as in round 31. Everything here is descriptive; the comparisons are computed by the code of report_v32.py.

The value that is rounded to one decimal is the effect to two decimals, as report_v32.py writes it into its CSV files and prints it in
summary.md, so that a value here and the same value there are the same number (changed on 10 December after part n2: until then the
unrounded effect was rounded, which gave +12.5 % where summary.md has +12.6 %; DECISIONS.md). A difference of two effects is taken
between these two-decimal values.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import report_v32 as R  # noqa: E402

V26, R29, R30 = R.V26, R.R29, R.R30
NL = R.NL
SIZES, RATES = R.SIZES, R.RATES
ITEMS = []


def r1(x):
    return None if x is None or R.isnan(x) else round(x + 0.0, 1)


def f1(x):
    v = r1(x)
    return 'n/a' if v is None else '%+.1f' % (v + 0.0)


def within(x, lo, hi):
    v = r1(x)
    return None if v is None else lo <= v <= hi


def item(part, stated, measured, met, note=''):
    """met: a list of True / False / None (None = no value: the runs do not exist)."""
    ITEMS.append(dict(part=part, stated=stated, measured=measured, met=list(met), note=note))


def sraw(Dx, a, ref, z, scs, name):
    """The effect in per cent of a comparison over seeds (report_v29.Design), to two decimals as report_v25.stat gives it, or nan."""
    v = Dx.lr(a, ref, z, scs, name)
    return round(100.0 * (math.exp(sum(v) / len(v)) - 1.0), 2) if v else R.NAN


def diff(a, b):
    """a - b of two effects (two decimals each), without the noise of the binary subtraction; nan if one is missing."""
    return R.NAN if R.isnan(a) or R.isnan(b) else round(a - b, 2)


def count(met):
    k = [m for m in met if m is not None]
    return sum(1 for m in k if m), len(k)


def verdict(met):
    y, n = count(met)
    if n == 0:
        return 'n/a'
    if len(met) == 1:
        return '**yes**' if y else '**no**'
    return '**%d of %d**' % (y, n)


def main():
    os.makedirs(R.OUT, exist_ok=True)
    F, G = R.build_fault(), R.build_ff()
    E = F['E']
    rule, rule_ok, passes, complete = R.design_rule(F)
    design = R.LN if passes else R.LO
    R.set_design(F, G, design)
    F4, F6 = R30.FD(F['R'], F['P'], E, R.V4, R.NINE), R30.FD(F['R'], F['P'], E, R.V6, R.NINE)
    Do = {h: R29.Design(G['R'], G['P'], R.S25, loads=range(h)) for h in (9, 10, 11)}
    Dn = {h: R29.Design(G['R'], G['P'], R.S29, loads=range(h)) for h in (9, 10, 11)}

    def D(p, h=9):
        return (Dn if p in R.NEWP else Do)[h]

    def zes(z):
        return [e for e in E if e['size'] == z]

    def fr(DD, row, ref, es, n, pats=None):
        t = R.ft(DD, row, ref, es, n, pats)
        return t['effect_pct'] if t['n'] else R.NAN

    lim = {(x['size'], x['metric']): x['within'] for x in rule}

    # -----------------------------------------------------------------------------------------------------------------
    # LaBFAR_N against LaBFAR on the fault patterns
    # -----------------------------------------------------------------------------------------------------------------
    part = '`LaBFAR_N` against `LaBFAR`, the 192 fault patterns'
    u = [fr(F4, R.LN, R.MAIN, zes(z), 'THR', ['uniform']) for z in SIZES]
    h = [fr(F4, R.LN, R.MAIN, zes(z), 'THR', ['hotspot']) for z in SIZES]
    b = [fr(F4, R.LN, R.MAIN, zes(z), 'THR') for z in SIZES]
    la = [fr(F4, R.LN, R.MAIN, zes(z), 'LAT') for z in SIZES]
    item(part, 'THR between -0.3 and -2.5 % under uniform traffic (per size, the 64 patterns)', ' / '.join(map(f1, u)) + ' %', [within(x, -2.5, -0.3) for x in u])
    item(part, 'THR within 1 % under hotspot traffic', ' / '.join(map(f1, h)) + ' %', [within(x, -1.0, 1.0) for x in h])
    ok = None if any(r1(x) is None for x in u + b) else (min(u) == u[0] and min(b) == b[0])
    item(part, 'the larger losses on 2x2 (reading: the THR effect is lowest on 2x2, under uniform traffic and with both traffic models together)',
         'uniform %s %%; both %s %%' % (' / '.join(map(f1, u)), ' / '.join(map(f1, b))), [ok])
    item(part, 'pooled as in the rule, 4x4 is inside both limits', 'THR %s %%, LAT %s %%' % (f1(b[2]), f1(la[2])), [None if r1(b[2]) is None else bool(rule_ok['4x4'])])
    item(part, 'pooled as in the rule, 2x2 and 3x3 are close to the 1.0 % limit, the side not known (reading: THR between -1.5 and -0.5 %)',
         ' / '.join(map(f1, b[:2])) + ' %', [within(x, -1.5, -0.5) for x in b[:2]])
    item(part, 'LAT at the Lsat load, pooled as in the rule: +1 to +5 %', ' / '.join(map(f1, la)) + ' %', [within(x, 1.0, 5.0) for x in la],
         'the limit that decides, per size: ' + ' / '.join(
             'n/a' if r1(x) is None else ('none' if rule_ok[z] else ' and '.join(n for n in ('THR', 'LAT') if not lim[(z, n)])) for z, x in zip(SIZES, b)))

    # -----------------------------------------------------------------------------------------------------------------
    # LaBFAR_T against LaBFAR, Part E
    # -----------------------------------------------------------------------------------------------------------------
    part = '`LaBFAR_T` against `LaBFAR`, Part E'
    ecells = [c for c in G['cells'] if G['state'][(R.LO, c['size'], c['pattern'], c['kind'])] != 'identical']
    val = {}
    for c in ecells:
        z, s = c['size'], R.sc(c['size'], c['pattern'], c['kind'])
        val[(c['scenario'], z)] = sraw(D(c['pattern']), R.LO, R.MAIN, z, [s], 'THR')
    tor = [v for (sn, z), v in val.items() if sn == 'tornado' and z == '2x2']
    oth = [(k, v) for k, v in val.items() if not (k[0] == 'tornado' and k[1] == '2x2')]
    item(part, 'a gain under tornado on 2x2 (reading: THR above zero after rounding)', (f1(tor[0]) + ' %') if tor else 'n/a',
         [None if not tor or r1(tor[0]) is None else r1(tor[0]) > 0])
    item(part, 'within 1 % in the other seven cells (THR)', '; '.join('%s %s %s' % (k[0], k[1], f1(v)) for k, v in oth) or 'n/a', [within(v, -1.0, 1.0) for k, v in oth])

    # -----------------------------------------------------------------------------------------------------------------
    # equal router area
    # -----------------------------------------------------------------------------------------------------------------
    part = 'Equal router area'
    prim = R.family32(F6, Do[9], E)
    area = [x for x in prim if x['part'] != 'faults']
    bi = [(p, z, Do[9].best(R.I7_6, z, R.sc(z, p), 'THR')) for p in ('chipperm', 'chiptrans') for z in SIZES]
    has_i7 = any(v == 'run' for k, v in G['state'].items() if k[0] in (R.POI, R.BOI))
    item(part, '`DeFT_B_T_i7` becomes the best of the six references under chipperm and chiptrans on every size (THR)',
         '; '.join('%s %s: %s' % (p, z, R.cname(R.OWNED.get(b_, b_)) if b_ else 'n/a') for p, z, b_ in bi), [(b_ == R.BOI) if has_i7 else None for p, z, b_ in bi])
    item(part, 'the three tests of the family come out against the design or not significant', ' / '.join(x['verdict'] for x in area),
         [(x['verdict'] in ('against', 'n.s.')) if has_i7 and x['n'] else None for x in area])
    av = [x['effect_pct'] if has_i7 and x['n'] else R.NAN for x in area]
    item(part, '2x2 below the -3.5 % of round 30; 3x3 negative (it was +3.2 %); 4x4 near zero (it was +1.3 %; reading: within 1.0 of zero)', ' / '.join(map(f1, av)) + ' %',
         [None if r1(av[0]) is None else r1(av[0]) < -3.5, None if r1(av[1]) is None else r1(av[1]) < 0, within(av[2], -1.0, 1.0)])

    # -----------------------------------------------------------------------------------------------------------------
    # fault patterns under hotspot
    # -----------------------------------------------------------------------------------------------------------------
    part = 'The 192 fault patterns under hotspot traffic'
    for own, base, lo, hi, text in ((R.PO, 'DeFT_P', 10.0, 30.0, '`DeFT_P_T` gains 10 to 30 % over `DeFT_P` (THR, per size)'),
                                    (R.BO, 'DeFT_B', -1.9, 1.9, '`DeFT_B_T` changes by less than 2 % against `DeFT_B` (THR, per size)'),
                                    (R.LO, R.MAIN, -1.0, 1.0, '`LaBFAR_T` within 1 % of `LaBFAR` (THR, per size)')):
        v = [fr(F6, own, base, zes(z), 'THR', ['hotspot']) for z in SIZES]
        runs = [sum(1 for e in zes(z) if F['state'][(own, z, e['mask'], 'hotspot')] == 'run') for z in SIZES]
        need = [sum(1 for e in zes(z) if F['state'][(own, z, e['mask'], 'hotspot')] != 'identical') for z in SIZES]
        cells = [fr(F6, own, base, R30.cellm(E, z, rate), 'THR', ['hotspot']) for z in SIZES for rate in RATES]
        okc = [within(x, lo, hi) for x in cells]
        item(part, text, ' / '.join(map(f1, v)) + ' %', [within(x, lo, hi) if a == n_ else None for x, a, n_ in zip(v, runs, need)],
             'per share and size: %d of %d inside the range (%s to %s %%)' % (sum(1 for x in okc if x), sum(1 for x in okc if x is not None), f1(min(cells)), f1(max(cells)))
             if all(a == n_ for a, n_ in zip(runs, need)) else 'the row was not run on every pattern in which its table differs')
    full6 = all(v != 'not run' and v != 'partly run' for k, v in F['state'].items() if k[0] in (R.PO, R.BO))
    shr = {}
    for z in SIZES:
        for rate in RATES:
            es = R30.cellm(E, z, rate)
            for n in ('THR', 'LAT'):
                a4, a6 = fr(F4, R.DES, 'best', es, n), fr(F6, R.DES, 'best', es, n)
                shr[(z, rate, n)] = diff(a4, a6) if n == 'THR' else diff(a6, a4)
    vals = [shr[(z, rate, n)] for z in SIZES for rate in RATES for n in ('THR', 'LAT')]
    item(part, 'with `DeFT_P_T` and `DeFT_B_T` among the six the lead of the design shrinks by up to 2 points in the 24 comparisons (reading: the effect against the best of four '
         'minus the effect against the best of six, same row; between 0 and 2.0 points)',
         'THR %s; LAT %s points (per size: the four shares)' % (' / '.join(', '.join(f1(shr[(z, rate, 'THR')]) for rate in RATES) for z in SIZES),
                                                              ' / '.join(', '.join(f1(shr[(z, rate, 'LAT')]) for rate in RATES) for z in SIZES)),
         [within(x, 0.0, 2.0) if full6 else None for x in vals], '' if full6 else 'a `_T` reference was not run on every pattern in which its table differs')
    for n in ('THR', 'LAT'):
        ms = [R.mean([shr[(z, rate, n)] for rate in RATES]) for z in SIZES]
        item(part, 'it shrinks most on 2x2 (reading: the mean over the four shares, %s)' % n, ' / '.join(map(f1, ms)) + ' points',
             [None if (not full6 or any(r1(x) is None for x in ms)) else max(ms) == ms[0]])
    half = [x for x in prim if x['part'] == 'faults' and x['size'] == '2x2' and x['share'] == '8/16']
    item(part, 'the two tests at 1/2 of the VLs faulty on 2x2 are not significant or against the design', '; '.join('%s %s %% (%s)' % (x['metric'], f1(x['effect_pct']), x['verdict']) for x in half),
         [(x['verdict'] in ('against', 'n.s.')) if x['n'] and full6 else None for x in half])

    # -----------------------------------------------------------------------------------------------------------------
    # loads up to 4 x Lsat
    # -----------------------------------------------------------------------------------------------------------------
    part = 'Loads up to 4 x Lsat'
    full_b = all(v not in ('partly run', 'not run') for k, v in G['beyond'].items() if k[3] == 'free')
    moves, text = [], []
    for title, pats in (('six', R.SIX), ('three further', R.NEWP)):
        for ref, rn in ((R.PO, '`DeFT_P_T`'), (tuple(R.REFS7), 'best of seven')):
            for hh in (10, 11):
                d = []
                for z in SIZES:
                    scs = [R.sc(z, p) for p in pats]
                    a, c = sraw(D(pats[0], 9), R.DES, ref, z, scs, 'THR'), sraw(D(pats[0], hh), R.DES, ref, z, scs, 'THR')
                    d.append(diff(c, a))
                moves += d
                text.append('%s, %s, %s x Lsat: %s' % (title, rn, '3.0' if hh == 10 else '4.0', ' / '.join(map(f1, d))))
    item(part, 'the comparisons of the design (THR against `DeFT_P_T` and against the best of seven; the six traffic models and the three further ones) move by less than 1.5 points '
         'against the nine-load values', '; '.join(text) + ' points', [within(x, -1.4, 1.4) if full_b else None for x in moves],
         '' if full_b else 'a `_T` row has no runs at 3.0 and 4.0 x Lsat in a cell in which it was run')

    # -----------------------------------------------------------------------------------------------------------------
    L = ['# v32: what was stated in advance, next to the measured values (generated by report_v32_expect.py)', '',
         'The statements are those of `PREREGISTRATION.md`, section "What I expect", committed before any run of a part. The script was written on 10 December while part n2',
         'was running: after the runs with the north VLs faulty (part n1) had been looked at and before any other run of a part existed. A measured value is compared',
         'with its range after rounding to one decimal; what is rounded is the effect to two decimals, the value of `paper_data/` and of `summary.md`, and a difference of',
         'two effects is taken between such values. Values are 2x2 / 3x3 / 4x4. Where a statement has no number, the reading is given in brackets; it was fixed when',
         'the script was written (`DECISIONS.md`). The design is %s.%s' % (R.show(design), '' if complete else ' **PROVISIONAL: the runs of `LaBFAR_N` on the fault patterns are not complete.**'), '',
         '| no. | part | stated in advance | measured | met | note |', '|---|---|---|---|---|---|']
    ty = tn = 0
    for i, it in enumerate(ITEMS):
        y, n = count(it['met'])
        ty, tn = ty + y, tn + n
        L.append('| %d | %s | %s | %s | %s | %s |' % (i + 1, it['part'], it['stated'], it['measured'], verdict(it['met']), it['note']))
    skipped = sum(1 for it in ITEMS for m in it['met'] if m is None)
    L += ['', '**Of %d ranges and yes-or-no statements, %d are met and %d are not%s.**' % (tn, ty, tn - ty, '' if not skipped else '; %d could not be evaluated (no runs)' % skipped), '',
          'Not scored: "the latency limit may be the one that decides" (the note of the LAT line says which limit decided), and the sentence on the best variant of four under',
          'hotspot, which describes stored runs.', '']
    open(os.path.join(R.OUT, 'expect.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(L) + NL)
    print(NL.join(L))
    return 0


if __name__ == '__main__':
    sys.exit(main())
