"""v32, stages added after experiments_v32.py was in use (a driver file is not edited while a chain that imports it runs).

  python3 experiments_v32_more.py a5b [nproc]
      An addition to gate A5 (results_v32_tables/DECISIONS.md): LaBFAR_N without faults at the two loads beyond the ladder, 3.0 and
      4.0 x Lsat, against the stored main row of results_v30_grid/beyond_runs.csv. Three sizes, uniform, hotspot and chipperm traffic,
      seeds 121 and 122: 36 runs, compared in every column except the row name. -> a5b_beyond.md, a5b.json, tm_nolut_runs.csv (the 36 runs)
"""
import csv
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from runner import run_jobs  # noqa: E402
import experiments_v5 as E5  # noqa: E402
import experiments_v30 as X30  # noqa: E402
import experiments_v32 as X  # noqa: E402


def a5b_jobs():
    js = []
    for z in X.SIZES:
        m = E5.FREE[z]
        for p in ('uniform', 'hotspot', 'chipperm'):
            for rate in X.beyond_of(z, p, m):
                E5.gen_tables(z, p, [rate])
                js += [X.job_new('nffb', z, 'LaBFAR_N', p, m, rate, s, X.lut_near(z, m)) for s in (121, 122)]
    return js


def a5b(nproc):
    js = a5b_jobs()
    out = X.raw('nffb')
    have = X.csv_keys(os.path.join(X.RES, 'tm_nolut_runs.csv'))
    want = {X.jkey(n) for n, _ in js}
    if want <= have:
        new = [r for r in csv.DictReader(open(os.path.join(X.RES, 'tm_nolut_runs.csv'))) if X.rkey(r) in want]
    else:
        run_jobs(js, out, nproc=X.width(nproc), timeout=14400)
        new = X.to_rows(out, [n for n, _ in js], 'a5b')
    old = {X.rkey(r): r for r in csv.DictReader(open(os.path.join(X30.RES, 'beyond_runs.csv'))) if r['variant'] == X.MAIN + '-p2'}
    same, diffs = 0, []
    for r in sorted(new, key=X.sort_key):
        o = old.get((X.MAIN + '-p2',) + X.rkey(r)[1:])
        if o is None:
            diffs.append('%s %s %s s%s: the stored main row has no such run' % (r['pattern'], r['mask'], r['rate'], r['seed']))
            continue
        d = [c for c in X.COLS25 if c != 'variant' and o[c] != r[c]]
        if d:
            diffs.append('%s %s %s s%s: %s' % (r['pattern'], r['mask'], r['rate'], r['seed'], '; '.join('%s %s -> %s' % (c, o[c], r[c]) for c in d[:8])))
        else:
            same += 1
    dead = sum(int(r['dead_ends']) for r in new)
    identical = len(new) == len(js) and same == len(js)
    L = ['# A5, an addition: `LaBFAR_N` without faults at 3.0 and 4.0 x Lsat (experiments_v32_more.py a5b)', '',
         'Gate A5 compares `LaBFAR_N` with the stored main row at 1.0 and 2.4 x Lsat (`a5_nolut.md`). Part D and answer 7 use the two loads beyond the ladder, so the',
         'same comparison was made there: three sizes, uniform, hotspot and chipperm traffic, 3.0 and 4.0 x Lsat, seeds 121 and 122, %d runs, each compared with the row' % len(js),
         '`%s-p2` of `results_v30_grid/beyond_runs.csv` of the same scenario, load and seed in every column of the file except the row name, as text.' % X.MAIN, '',
         '**%d / %d runs identical in every column.** Dead-end events: %d.' % (same, len(js), dead), '']
    if identical:
        L += ['So at the eleven loads, too, the stored runs of the main row without faults are the runs of `LaBFAR_N`.']
    else:
        L += ['Not identical; the first differences:', ''] + ['* ' + d for d in diffs[:20]]
    X.wmd('a5b_beyond.md', L)
    json.dump(dict(identical=identical, runs=len(js), same=same, first_difference=diffs[0] if diffs else None), open(os.path.join(X.RES, 'a5b.json'), 'w'), indent=1)
    ok = len(new) == len(js) and dead == 0
    if ok and not want <= have:
        ok = X.merge_rows('tm_nolut_runs.csv', new)
    if ok:
        shutil.rmtree(out, ignore_errors=True)
    return ok                      # a difference is reported and does not stop the round (as A5)


if __name__ == '__main__':
    stage = sys.argv[1]
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 12
    if stage == 'a5b':
        sys.exit(0 if a5b(nproc) else 1)
    raise SystemExit(__doc__)
