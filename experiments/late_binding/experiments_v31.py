"""v31 (results_v31_review/): DeFT and DeFT-B with tables for the traffic under test. No simulator option is added and no source file of
the simulator is touched; no existing row is changed and nothing is tuned. The two new rows are DeFT_P and DeFT_B of round 25 with another
table file.

Stages (python3 experiments_v31.py STAGE [nproc] [extra]):
  regress    A0: the 84-configuration set, bin/noxim with every option absent and explicitly off, against the 1bc919f build
             (~/lbbin/noxim_1bc919f, made by build_ref.sh) and the e7569b1 build -> regression.md
  a1_reuse   A1: runs of rounds 25 and 29 made again with the tables of round 23 and compared with the rows of their per-run files
             -> reuse_check.md
  a2_tables  A2: the table for the traffic of every scenario (nine scenarios fault-free, and the north mask for uniform and hotspot,
             three sizes) -> luts_v31/ (not in the repository), lut_diff.md, tables_v31.json; the check against the numbers of PROMPT.md
  a3_drain   A3: all-pairs drain tests of DeFT_P_T and DeFT_B_T with every table that the round runs -> drain_v31.csv
  t_timing   timing runs (runs of the designs, kept) and the 8 h rule -> runtime_estimate.md, drops.json
  rule LABEL the time rule at the end of a part -> time_rule.md, drops.json
  <part>_eval, <part>_check, <part>_csv   the runs of a part, the integrity of its raw folder, its per-run CSV (raw outputs deleted); the
  parts in the order of work, which is the order of priority:
      b1a  DeFT_P_T under hotspot, fault-free and with the north VL of every chiplet faulty     -> tm_eval_runs.csv
      b1b  DeFT_P_T under tornado and randperm, where its table differs                         -> tm_heldout_runs.csv
      b2a  DeFT_B_T under chipperm and chiptrans                                               -> tm_eval_runs.csv
      b2e  DeFT_B_T under the other scenarios of round 25 where its table differs (fault-free) -> tm_eval_runs.csv
      b2b, b2c, b2d  DeFT_B_T under tornado, neighbour, randperm, where its table differs      -> tm_heldout_runs.csv
A row is run in a cell only if the part of the table that it reads differs, in a key with demand, from the table of round 23
(tables_v31.json); elsewhere its _T row is the existing row. Raw outputs under ~/lbraw/v31/<stage> until the stage that writes the CSV.
"""
import csv
import glob
import json
import os
import shutil
import subprocess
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
import experiments_v29 as X29  # noqa: E402
import experiments_v29_rows as R  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'results_v31_review')
RAW = os.path.join(os.path.expanduser('~'), 'lbraw', 'v31')
REF_COMMIT = '1bc919f'
REF_BIN = os.path.join(os.path.expanduser('~'), 'lbbin', 'noxim_1bc919f')     # the last commit of round 29; rounds 30 and 31 change no source file
OLD_BIN = os.path.join(os.path.expanduser('~'), 'lbbin', 'noxim_e7569b1')     # the reference of the v29 regression
SIZES = ['2x2', '3x3', '4x4']
NL = chr(10)
MAIN = X25.MAIN
PAT25 = ('uniform', 'localized', 'hotspot', 'chipperm', 'chiptrans', 'movinghot')
PAT29 = tuple(R.NEW_PATTERNS)                  # tornado, neighbour, randperm
SEEDS_25 = tuple(range(121, 131))
SEEDS_29 = tuple(range(181, 191))
T_ROWS = {'DeFT_P_T': 'DeFT_P', 'DeFT_B_T': 'DeFT_B'}
GEN = X23.GEN
LUTD = os.path.join(RES, 'luts_v31')
TABLES = os.path.join(RES, 'tables_v31.json')
DROPS = os.path.join(RES, 'drops.json')
T0 = os.path.join(RAW, 't_start.txt')
LIMIT_H = 8.0
COLS25 = list(R.V25_COLS)                      # the columns of eval_runs.csv (round 25) and heldout_runs.csv (round 29)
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
    """run_jobs in segments, each with the number of processes that ~/lbraw/v31/width.txt gives at that moment."""
    res = {}
    for k in range(0, len(js), seg):
        w = width(nproc)
        print('%s runs %d-%d of %d with %d processes' % (time.strftime('%H:%M:%S'), k + 1, min(k + seg, len(js)), len(js), w), flush=True)
        res.update(run_jobs(js[k:k + seg], out, nproc=w, timeout=timeout))
    return res


# =====================================================================================================================
# Cells, ladders, rows
# =====================================================================================================================
_LP = {}


def ladder(z, p, m):
    """The stored cell of a scenario: load_points_v25.json, or load_points_v29.json for tornado, neighbour and randperm."""
    src = 'v29' if p in PAT29 else 'v25'
    if src not in _LP:
        _LP[src] = R.lp() if src == 'v29' else X25.lp()
    return _LP[src][lkey(z, p, m)]


def seeds_of(p):
    return SEEDS_29 if p in PAT29 else SEEDS_25


def cells(z):
    """[(pattern, mask)]: the nine scenarios fault-free, and the north VL of every chiplet faulty for uniform and hotspot."""
    f, n = E5.FREE[z], E5.NORTH[z]
    return [(p, f) for p in PAT25 + PAT29] + [('uniform', n), ('hotspot', n)]


def sname(z, p, m):
    return X25.sname(z, p, m)


_RA = {}


def row_args(size, row):
    """Noxim arguments of a row, without the pipe depth and -traffic_rng (job() adds both): a _T row has the arguments of its base row.
    Kept per (size, row): experiments_v25.row_args reads files, and a job list calls this once per run."""
    if (size, row) not in _RA:
        _RA[(size, row)] = list(X25.row_args(size, T_ROWS.get(row, row)))
    return list(_RA[(size, row)])


def lut31(z, p, m):
    return os.path.join(LUTD, 'lut_%s_%s_%s.yaml' % (z, p, m))


def job_t(stage, z, row, p, m, rate, seed):
    """A run of a _T row: the run of its base row as rounds 25 and 29 built it (experiments_v24.job: pipe_all 2, the VN options,
    -traffic_rng 1), with the table of the cell in place of the table of round 23. Nothing else differs."""
    name, args = job(stage, z, row, row_args(z, row), 2, p, m, rate, seed)
    return name, R.set_arg(args, '-deft_vl_lut', lut31(z, p, m))


# =====================================================================================================================
# A0: regression
# =====================================================================================================================
def regress(nproc):
    import check_stats_regression as CSR
    from multiprocessing import Pool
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
    L = ['# A0: regression before round 31 (experiments_v31.py regress)', '',
         'Reference: the %s build (the last commit of round 29; rounds 30 and 31 change no source file of the simulator), exported with `git archive` and built in a' % REF_COMMIT,
         'separate tree by `build_ref.sh`, md5 %s.' % md['ref'],
         'Binary under test `bin/noxim`: md5 %s (%s the reference build). The e7569b1 build (round 28, the reference of the v29 regression): md5 %s.' % (
             md['new'], 'the same file as' if md['new'] == md['ref'] else '**not the same file as**', md['old']),
         'Configurations: %d = the 84-configuration set of v14-v30. Comparison: the whole stats JSON file, byte by byte, against the %s build.' % (len(cf), REF_COMMIT), '',
         '* e7569b1 build: **%d / %d byte-identical**.' % (ok['old'], len(cf)),
         '* `bin/noxim`, options absent: **%d / %d byte-identical**.' % (ok['new'], len(cf)),
         '* `bin/noxim`, `%s` given: **%d / %d byte-identical**.' % (' '.join(EXPLICIT_OFF), ok['explicit'], len(cf)), ''] + (diffs or ['No differences.'])
    L += ['', 'Simulator sources against %s when this file was written (`git diff --name-only %s -- src bin/Makefile`): %s. This round adds no option and' % (
        REF_COMMIT, REF_COMMIT, 'no difference' if not changed else 'changed: ' + ', '.join(changed)), 'changes no source file of the simulator.']
    wmd('regression.md', L)
    if not diffs:
        shutil.rmtree(out)
    return not diffs and not changed


# =====================================================================================================================
# A1: reuse check
# =====================================================================================================================
def reuse(nproc):
    out = raw('reuse')
    parts = []
    js = []
    for z in SIZES:
        m = E5.FREE[z]
        for p in ('hotspot', 'chipperm'):
            lad = ladder(z, p, m)['eval']
            E5.gen_tables(z, p, [lad[3], lad[8]])
            for row in (MAIN, 'DeFT_P', 'DeFT_B', 'MTR'):
                js += [job('r25', z, row, X25.row_args(z, row), 2, p, m, lad[i], s) for i in (3, 8) for s in (121, 122)]
    parts.append(('r25', js, os.path.join(X25.RES, 'eval_runs.csv'), EV25.to_csv,
                  'round 25, `eval_runs.csv`: the main row, DeFT_P, DeFT_B and MTR on hotspot and chipperm, three sizes, at 1.0 and 2.4 x Lsat, seeds 121 and 122'))
    js = []
    for z in SIZES:
        m = E5.NORTH[z]
        r = ladder(z, 'hotspot', m)['eval'][3]
        E5.gen_tables(z, 'hotspot', [r])
        for row in (MAIN, 'DeFT_P'):
            js += [job('r25n', z, row, X25.row_args(z, row), 2, 'hotspot', m, r, s) for s in (121, 122)]
    parts.append(('r25n', js, os.path.join(X25.RES, 'eval_runs.csv'), EV25.to_csv,
                  'round 25, `eval_runs.csv`: the main row and DeFT_P on hotspot with the north VL of every chiplet faulty, three sizes, at 1.0 x Lsat, seeds 121 and 122'))
    v25cols = lambda d, o: R.to_csv(d, o, cols=R.V25_COLS)  # noqa: E731
    js = []
    for z in SIZES:
        m = E5.FREE[z]
        for p in ('tornado', 'randperm'):
            r = ladder(z, p, m)['eval'][3]
            E5.gen_tables(z, p, [r])
            for row in (MAIN, 'DeFT_P'):
                js.append(job('r29', z, row, R.row_args(z, row), 2, p, m, r, 181))
    parts.append(('r29', js, os.path.join(X29.RES, 'heldout_runs.csv'), v25cols,
                  'round 29, `heldout_runs.csv`: the main row and DeFT_P on tornado and randperm, three sizes, at 1.0 x Lsat, seed 181'))
    alljobs = [j for _, js, _, _, _ in parts for j in js]
    luts = sorted({a[a.index('-deft_vl_lut') + 1] for _, a in alljobs})
    print('reuse jobs: %d' % len(alljobs), flush=True)
    run_jobs(alljobs, out, nproc=width(nproc), timeout=14400)
    L = ['# A1: the runs of rounds 25 and 29 are reproduced with the tables of round 23 (experiments_v31.py a1_reuse)', '',
         'Every new run of this round is paired with existing runs of the same seed. So runs of rounds 25 and 29 are made again with `bin/noxim` as it is now',
         '(md5 %s), the row definitions of their round and the tables for uniform traffic of round 23 as they are on disk, and compared with the rows of the' % E19.md5(os.path.join(BIN, 'noxim')),
         'per-run file: every column of that file, as text (accepted throughput, mean latency, P99, injected and received packets, dead-end events, the VL counters',
         'and the counters of the selection). Identity shows that the files in `luts/v23/` are the tables the old runs used.', '',
         '| per-run file | runs made again | found in the file | identical in every column |', '|---|---|---|---|']
    ok, total, same_all, diffs = True, 0, 0, []
    for stage, js, path, tocsv, what in parts:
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
    L += ['', '**%d / %d runs identical in every column.**' % (same_all, total), '',
          'The first group is the full product of what `PROMPT.md` lists (4 rows x 2 scenarios x 3 sizes x 2 loads x 2 seeds = 96 runs; the prompt counts 48, see',
          '`DECISIONS.md`), so the 72 runs of the prompt are among the %d.' % total, '',
          'Tables of round 23 that these runs read (md5 of the file on disk):', '']
    L += ['* `%s`: %s' % (os.path.relpath(f, HERE), E19.md5(f)) for f in luts]
    if diffs:
        L += ['', 'Different:', ''] + ['* ' + d for d in diffs[:80]]
    wmd('reuse_check.md', L)
    if ok:
        shutil.rmtree(out)
    return ok


# =====================================================================================================================
# A2: the tables for the traffic of each scenario
# =====================================================================================================================
# PROMPT.md, "Where we are": keys with demand of DeFT_P whose VL changes, (exits, entries_by_destination); zero everywhere else.
PROMPT_P = {('hotspot', 'free'): {'2x2': (0, 12), '3x3': (0, 9), '4x4': (0, 9)},
            ('hotspot', 'north'): {'2x2': (6, 18), '3x3': (6, 18), '4x4': (6, 18)},
            ('tornado', 'free'): {'2x2': (12, 8), '3x3': (0, 0), '4x4': (0, 0)},
            ('randperm', 'free'): {'2x2': (4, 3), '3x3': (3, 3), '4x4': (1, 2)}}
PROMPT_HOT = {'2x2': (49.0, 36.2), '3x3': (65.7, 57.1), '4x4': (76.5, 70.6)}      # the VL of the hot router: % of the demand into its chiplet


def kind(z, m):
    return 'north' if X25.faulty(m) else 'free'


def demand_table(z, p, m):
    """(path, rate): the traffic table of the cell at its Lsat load."""
    r = ladder(z, p, m)['eval'][3]
    return os.path.join(HERE, E5.tdir(z), '%s_%.4f.txt' % (p, r)), r


def gen_cmd(z, p, m, out):
    """The generator call of experiments_v23._gen (same rho, same mask, --entry-model both) plus --demand-table; the profile id is a name
    written into the file (as rounds 2 to 8 did, experiments_v5._gen) and is read by nothing."""
    cx, cy = E5.SIZES[z]
    return [sys.executable, GEN, '--chiplets-x', str(cx), '--chiplets-y', str(cy), '--rho', E10.CH5[z]['DeFT'], '--fault-mask', m, '--entry-model', 'both',
            '--demand-table', demand_table(z, p, m)[0], '--traffic-profile-id', 'table-%s-time-averaged' % p, '--output', out]


def _gen31(arg):
    z, p, m = arg
    out = lut31(z, p, m)
    if os.path.exists(out):
        return arg, None
    tmp = out + '.tmp'
    t = time.time()
    subprocess.run(gen_cmd(z, p, m, tmp), check=True)
    os.replace(tmp, out)
    return arg, time.time() - t


def read_lut(path):
    """(exit, entry, ebd) of a table with one fault mask: exit[(s, c)] and entry[(s, c)] = the selected VLs of the `entries` item of source
    router s and destination chiplet c (source_exit, destination_entry); ebd[d] = the selected VL of the `entries_by_destination` item of
    destination router d. The simulator reads nothing else of an item for a route (src/DeftVerticalLinkLut.cpp checks the other fields)."""
    ex, en, ebd = {}, {}, {}
    sec = sub = None
    key = {}
    for line in open(path, encoding='utf-8'):
        t = line.strip()
        if not line.startswith(' '):
            sec = t[:-1] if t.endswith(':') else None
            continue
        if sec not in ('entries', 'entries_by_destination'):
            continue
        if t == '- key:':
            key, sub = {}, None
        elif t in ('source_exit:', 'destination_entry:'):
            sub = t[:-1]
        elif ':' in t:
            k, v = t.split(':', 1)
            if k in ('source_router_id', 'destination_chiplet_id', 'destination_router_id', 'source_chiplet_id'):
                key[k] = int(v)
            elif k == 'selected_vl_id':
                if sec == 'entries':
                    (ex if sub == 'source_exit' else en)[(key['source_router_id'], key['destination_chiplet_id'])] = int(v)
                else:
                    ebd[key['destination_router_id']] = int(v)
    return ex, en, ebd


def read_lut_yaml(path):
    """The same by a YAML parser (the cross-check of read_lut)."""
    import yaml
    d = yaml.load(open(path, encoding='utf-8'), Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader))
    ex = {(e['key']['source_router_id'], e['key']['destination_chiplet_id']): e['value']['source_exit']['selected_vl_id'] for e in d['entries']}
    en = {(e['key']['source_router_id'], e['key']['destination_chiplet_id']): e['value']['destination_entry']['selected_vl_id'] for e in d['entries']}
    ebd = {e['key']['destination_router_id']: e['value']['selected_vl_id'] for e in d['entries_by_destination']}
    return ex, en, ebd


def _G(z):
    """The generator as a module, set to the size (its own reading of a demand table and its own chiplet numbering)."""
    d = os.path.dirname(os.path.abspath(GEN))
    if d not in sys.path:
        sys.path.insert(0, d)
    import deft_vl_lut_generator as G
    cx, cy = E5.SIZES[z]
    G.set_size(cx, cy, 4, 4)
    return G


def demand_of(z, p, m):
    """(out_w, in_w, pair_w): the inter-chiplet demand leaving each router, entering each router, and from each router into each other
    chiplet: the weights of the generator's three selections (source_weights, destination_router_weights, destination_weights)."""
    from pathlib import Path
    G = _G(z)
    chip = G.chiplet_id_for_router
    out_w, in_w, pair_w = {}, {}, {}
    for (s, d), r in G.read_demand_table(Path(demand_table(z, p, m)[0])).items():
        if r > 0 and chip(s) != chip(d):
            out_w[s] = out_w.get(s, 0) + r
            in_w[d] = in_w.get(d, 0) + r
            pair_w[(s, chip(d))] = pair_w.get((s, chip(d)), 0) + r
    return out_w, in_w, pair_w, chip


def max_share(load):
    """(largest share of one VL in the demand of its chiplet over the chiplets, that chiplet, its VL) from {vl: demand}; a VL belongs to chiplet vl // 4."""
    tot = {}
    for v, w in load.items():
        tot[v // 4] = tot.get(v // 4, 0) + w
    best = (0.0, -1, -1)
    for v, w in sorted(load.items()):
        if tot[v // 4] > 0 and float(w / tot[v // 4]) > best[0] + 1e-12:
            best = (float(w / tot[v // 4]), v // 4, v)
    return best


def shares(table, dem):
    """Largest share of one VL: outgoing (exits), incoming with DeFT_P (entries_by_destination), incoming with DeFT_B (entries)."""
    ex, en, ebd = table
    out_w, in_w, pair_w, chip = dem
    lo, lp_, lb_ = {}, {}, {}
    for (s, c), w in pair_w.items():
        lo[ex[(s, c)]] = lo.get(ex[(s, c)], 0) + w
        lb_[en[(s, c)]] = lb_.get(en[(s, c)], 0) + w
    for d, w in in_w.items():
        lp_[ebd[d]] = lp_.get(ebd[d], 0) + w
    return max_share(lo), max_share(lp_), max_share(lb_)


def hot_share(z, table, dem):
    """Under hotspot: the share of the VL that a hot router's packets enter by (DeFT_P) in the inter-chiplet demand into its chiplet; the
    three hot chiplets, largest value."""
    import gen_traffic as GT
    cx, cy = E5.SIZES[z]
    GT.set_size(cx, cy, 4, 4)
    _, _, ebd = table
    _, in_w, _, chip = dem
    best = 0.0
    for h in GT.HOTSPOTS:
        tot = sum(w for d, w in in_w.items() if chip(d) == chip(h))
        on = sum(w for d, w in in_w.items() if chip(d) == chip(h) and ebd[d] == ebd[h])
        best = max(best, float(on / tot))
    return best


def solver_info():
    import numpy
    import scipy
    s = 'scipy %s (`scipy.optimize.milp`, which calls the HiGHS solver built into scipy), numpy %s, Python %s' % (scipy.__version__, numpy.__version__, sys.version.split()[0])
    return s


def tables(nproc):
    os.makedirs(LUTD, exist_ok=True)
    gi = os.path.join(LUTD, '.gitignore')
    if not os.path.exists(gi):
        open(gi, 'w', newline=NL).write('# the tables are made by `python3 experiments_v31.py a2_tables` and checked against ../tables_v31.json' + NL + '*.yaml' + NL + '*.tmp' + NL + 'gen_seconds.json' + NL)
    from multiprocessing import Pool
    todo = [(z, p, m) for z in SIZES for p, m in cells(z)]
    for z, p, m in todo:
        E5.gen_tables(z, p, [demand_table(z, p, m)[1]])
    # the slow ones first: the weighted problems of 4x4 and 3x3 (MILP), then hotspot on 2x2 (weighted DP)
    order = sorted(todo, key=lambda c: (-SIZES.index(c[0]), c[1] != 'hotspot'))
    tf = os.path.join(LUTD, 'gen_seconds.json')
    secs = json.load(open(tf)) if os.path.exists(tf) else {}
    t = time.time()
    with Pool(min(nproc, len(order))) as pool:
        for (z, p, m), s in pool.imap_unordered(_gen31, order, chunksize=1):
            if s is not None:
                secs['%s__%s__%s' % (z, p, m)] = s
                json.dump(secs, open(tf, 'w'), indent=1)
                print('%s table %s %s %s: %.0f s' % (time.strftime('%H:%M:%S'), z, p, m, s), flush=True)
    print('tables: %d, %.0f s wall' % (len(todo), time.time() - t), flush=True)

    rec, bad, checked_yaml = [], [], 0
    for z in SIZES:
        G = _G(z)
        ncp = G.CHIPLET_COUNT
        for p, m in cells(z):
            U = read_lut(X23.lut23(z, m))
            T = read_lut(lut31(z, p, m))
            if z == '2x2' or p in ('hotspot', 'randperm'):         # the line parser against a YAML parser
                assert T == read_lut_yaml(lut31(z, p, m)), ('parser', z, p, m)
                checked_yaml += 1
            dem = demand_of(z, p, m)
            out_w, in_w, pair_w, chip = dem
            n = G.CHIPLET_ROUTER_COUNT
            for tab in (U, T):
                assert len(tab[0]) == len(tab[1]) == n * (ncp - 1) and len(tab[2]) == n, (z, p, m)
                for s in range(n):                                   # the exit VL depends on the source router only
                    assert len({tab[0][(s, c)] for c in range(ncp) if c != chip(s)}) == 1, (z, p, m, s)
            exit_u = {s: U[0][(s, (chip(s) + 1) % ncp)] for s in range(n)}
            exit_t = {s: T[0][(s, (chip(s) + 1) % ncp)] for s in range(n)}
            d_exit = [s for s in sorted(out_w) if exit_u[s] != exit_t[s]]
            d_ebd = [d for d in sorted(in_w) if U[2][d] != T[2][d]]
            d_ent = [k for k in sorted(pair_w) if U[1][k] != T[1][k]]
            su, st = shares(U, dem), shares(T, dem)
            e = dict(size=z, pattern=p, mask=m, kind=kind(z, m), scenario=sname(z, p, m), demand_table=os.path.relpath(demand_table(z, p, m)[0], HERE),
                     rho=E10.CH5[z]['DeFT'], seconds=secs.get('%s__%s__%s' % (z, p, m)), md5=E19.md5(lut31(z, p, m)),
                     exits_keys=len(out_w), exits_diff=len(d_exit), ebd_keys=len(in_w), ebd_diff=len(d_ebd), entries_keys=len(pair_w), entries_diff=len(d_ent),
                     exits_diff_all=sum(1 for s in range(n) if exit_u[s] != exit_t[s]), ebd_diff_all=sum(1 for d in range(n) if U[2][d] != T[2][d]),
                     entries_diff_all=sum(1 for k in U[1] if U[1][k] != T[1][k]),
                     share_out=[su[0][0], st[0][0]], share_in_P=[su[1][0], st[1][0]], share_in_B=[su[2][0], st[2][0]],
                     hot_share=[hot_share(z, U, dem), hot_share(z, T, dem)] if p == 'hotspot' else None,
                     selected=dict(exits=''.join(str(exit_t[s] % 4) for s in range(n)), entries_by_destination=''.join(str(T[2][d] % 4) for d in range(n)),
                                   entries=''.join(str(T[1][k] % 4) for k in sorted(T[1]))))
            e['run_P'] = bool(e['exits_diff'] or e['ebd_diff'])
            e['run_B'] = bool(e['exits_diff'] or e['entries_diff'])
            want = PROMPT_P.get((p, e['kind']), {}).get(z, (0, 0))
            e['prompt_P'] = list(want)
            if (e['exits_diff'], e['ebd_diff']) != tuple(want):
                bad.append('%s %s: exits %d, entries_by_destination %d; PROMPT.md: %d, %d' % (z, e['scenario'], e['exits_diff'], e['ebd_diff'], want[0], want[1]))
            rec.append(e)
            print('%s %-12s exits %d/%d  ebd %d/%d  entries %d/%d  %s' % (z, e['scenario'], e['exits_diff'], e['exits_keys'], e['ebd_diff'], e['ebd_keys'],
                                                                         e['entries_diff'], e['entries_keys'], '' if (e['exits_diff'], e['ebd_diff']) == tuple(want) else '<-- not the prompt'), flush=True)
    old = json.load(open(TABLES)) if os.path.exists(TABLES) else None
    regen = []
    if old:                                    # a regeneration: are the tables the ones of the record?
        byk = {(c['size'], c['pattern'], c['mask']): c for c in old['cells']}
        for e in rec:
            o = byk.get((e['size'], e['pattern'], e['mask']))
            if o and o['selected'] != e['selected']:
                regen.append('%s %s' % (e['size'], e['scenario']))
            if o and e['seconds'] is None:
                e['seconds'] = o.get('seconds')
    json.dump(dict(note='One entry per table of luts_v31/. *_keys: keys with demand; *_diff: keys with demand whose selected VL differs from the table of round 23 '
                        '(luts/v23/lut_<size>_<mask>.yaml); *_diff_all: the same over all keys. share_*: largest share of one VL in the inter-chiplet demand '
                        'of its chiplet [table for uniform traffic, table for the traffic]. selected: the slot (VL id mod 4) per key, in the order of the '
                        'router id (exits: source router; entries_by_destination: destination router; entries: source router, then destination chiplet). '
                        'run_P / run_B: the part of the table that DeFT_P / DeFT_B reads differs in a key with demand.',
                   solver=solver_info(), check_against_prompt=dict(mismatches=bad), cells=rec), open(TABLES, 'w'), indent=1)
    write_lut_diff(rec, bad, regen, checked_yaml)
    return not bad and not regen


def write_lut_diff(rec, bad, regen, checked_yaml):
    def pc(x):
        return '%.1f' % (100 * x)
    by = {(e['size'], e['pattern'], e['kind']): e for e in rec}
    L = ['# A2: the tables for the traffic of each scenario against the tables for uniform traffic (experiments_v31.py a2_tables)', '',
         'One table per (size, scenario, mask): the generator call of round 23 (`experiments_v23._gen`: `--rho` %s, `--fault-mask` of the cell, `--entry-model both`)' % (
             ' / '.join('%s on %s' % (E10.CH5[z]['DeFT'], z) for z in SIZES)),
         'plus `--demand-table` = the traffic table of the cell at its Lsat load (the fourth load of the stored ladder), and a profile name that nothing reads. Nine',
         'scenarios fault-free, and uniform and hotspot with the north VL of every chiplet faulty; three sizes: %d tables in `luts_v31/` (not in the repository; made' % len(rec),
         'again by `python3 experiments_v31.py a2_tables`, and checked against `tables_v31.json`, which has the selected VL of every key of every table and the md5 of',
         'each file). The table for uniform traffic is the file of round 23 that the old runs read (`luts/v23/lut_<size>_<mask>.yaml`, `reuse_check.md`).', '',
         'A table has three selections. `exits`: the exit VL of a source router (`source_exit` of the `entries` items; it does not depend on the destination chiplet).',
         '`entries_by_destination`: the entry VL of a destination router; `DeFT_P` reads `exits` and this. `entries`: the entry VL of a (source router, destination',
         'chiplet) (`destination_entry` of the `entries` items); `DeFT_B` reads `exits` and this. A **key with demand** is a source router that sends to another',
         'chiplet (`exits`), a destination router that receives from another chiplet (`entries_by_destination`), or a (source router, destination chiplet) with',
         'demand between them (`entries`). Only these keys are looked up in a run of the scenario: the simulator looks a table up per packet, by the source and the',
         'destination of the packet, and reads the selected VL of the item and nothing else of it for the route (`src/DeftVerticalLinkLut.cpp`,',
         '`src/routingAlgorithms/Routing_DEFT.cpp`). So a row whose selected VLs are the same in every key with demand makes the same run, statistic for statistic.', '']
    L += ['## The check against the numbers of `PROMPT.md` (`DeFT_P`)', '',
          'Keys with demand whose VL differs, `exits` / `entries_by_destination`; in brackets the number of `PROMPT.md` ("Where we are"), which is zero for every',
          'scenario that its table does not list.', '',
          '| scenario | 2x2 | 3x3 | 4x4 |', '|---|---|---|---|']
    order = [(p, 'free') for p in PAT25 + PAT29] + [('uniform', 'north'), ('hotspot', 'north')]
    for p, k in order:
        cs = []
        for z in SIZES:
            e = by[(z, p, k)]
            same = [e['exits_diff'], e['ebd_diff']] == e['prompt_P']
            cs.append('%d / %d (%d / %d)%s' % (e['exits_diff'], e['ebd_diff'], e['prompt_P'][0], e['prompt_P'][1], '' if same else ' **differs**'))
        L.append('| %s | %s |' % (by[('2x2', p, k)]['scenario'], ' | '.join(cs)))
    L += ['', '**Cells that agree with `PROMPT.md`: %d of %d.**' % (len(rec) - len(bad), len(rec))]
    if bad:
        L += ['', 'Not as in `PROMPT.md` (the round stops here):', ''] + ['* ' + b for b in bad]
    L += ['', 'The VL of the hot router under hotspot, fault-free (`DeFT_P`): its share of the inter-chiplet demand into its chiplet with the table for uniform traffic ->',
          'with the table for the traffic. ' + '; '.join('%s: %s -> %s %% (`PROMPT.md`: %.1f -> %.1f %%)' % (
              z, pc(by[(z, 'hotspot', 'free')]['hot_share'][0]), pc(by[(z, 'hotspot', 'free')]['hot_share'][1]), PROMPT_HOT[z][0], PROMPT_HOT[z][1]) for z in SIZES) + '.']
    L += ['', '## Per cell: keys with demand whose selected VL differs, and what is run', '',
          '`differ / keys with demand`. `DeFT_P_T` is run where `exits` or `entries_by_destination` differ, `DeFT_B_T` where `exits` or `entries` differ; elsewhere the',
          '`_T` row **is** the existing row (the same selected VL in every key that a run of the scenario looks up) and is not run.', '',
          '| size | scenario | `exits` | `entries_by_destination` | `entries` | `DeFT_P_T` | `DeFT_B_T` |', '|---|---|---|---|---|---|---|']
    for e in rec:
        tp = '**run** (B1)' if e['run_P'] else '= `DeFT_P`, not run'
        if e['run_B']:
            tb = '**run** (B2)' if e['kind'] == 'free' else 'differs from `DeFT_B`; not in this round (B2 is without faults)'
        else:
            tb = '= `DeFT_B`, not run'
        L.append('| %s | %s | %d / %d | %d / %d | %d / %d | %s | %s |' % (e['size'], e['scenario'], e['exits_diff'], e['exits_keys'], e['ebd_diff'], e['ebd_keys'],
                                                                     e['entries_diff'], e['entries_keys'], tp, tb))
    nP = [e for e in rec if e['run_P']]
    nB = [e for e in rec if e['run_B'] and e['kind'] == 'free']
    L += ['', '`DeFT_P_T` is run in %d cells (%s).' % (len(nP), '; '.join('%s %s' % (e['size'], e['scenario']) for e in nP)),
          '`DeFT_B_T` is run in %d fault-free cells (%s).' % (len(nB), '; '.join('%s %s' % (e['size'], e['scenario']) for e in nB)), '',
          '`PROMPT.md` on `DeFT_B` on 2x2: its tables differ under chipperm (44 of 64 entries with demand), chiptrans (24 of 32), tornado, neighbour and randperm, and',
          'not under uniform, localized, hotspot and movinghot. This file, 2x2, `entries`: ' + '; '.join(
              '%s %d of %d' % (p, by[('2x2', p, 'free')]['entries_diff'], by[('2x2', p, 'free')]['entries_keys']) for p in PAT25 + PAT29) + '.', '',
          'Keys without demand: a table for the traffic can differ from the table for uniform traffic in keys that the scenario never uses (a router without demand',
          'has weight zero, and its VL is then chosen by distance and by the order of the search). They change no run. Counts over all keys are in `tables_v31.json`',
          '(`*_diff_all`).', '']
    L += ['## How uneven the tables are: the largest share of one VL', '',
          'For each chiplet, the inter-chiplet demand of the scenario that leaves it (or enters it) is split over its VLs by the table; the cell shows the largest',
          'share of one VL over all chiplets, in per cent, with the table for uniform traffic -> with the table for the traffic. With four VLs and an even split the',
          'share is 25.0 (33.3 with one VL faulty).', '',
          '| size | scenario | outgoing (`exits`) | incoming, `DeFT_P` (`entries_by_destination`) | incoming, `DeFT_B` (`entries`) |', '|---|---|---|---|---|']
    for e in rec:
        L.append('| %s | %s | %s -> %s | %s -> %s | %s -> %s |' % (e['size'], e['scenario'], pc(e['share_out'][0]), pc(e['share_out'][1]), pc(e['share_in_P'][0]), pc(e['share_in_P'][1]),
                                                                pc(e['share_in_B'][0]), pc(e['share_in_B'][1])))
    L += ['', '## Solver and time', '',
          'The `exits` and `entries_by_destination` problems have 16 points and are solved by the exact dynamic programme of the generator, on every size. The `entries`',
          'problems (one per destination chiplet) have 48 points on 2x2 (dynamic programme), 128 on 3x3 and 240 on 4x4; above 64 points the generator solves them as a',
          'mixed-integer programme of the same objective, as in round 5: %s; options `mip_rel_gap` 0 and a time limit of 3600 s per problem. The generator' % solver_info(),
          'stops with an error if a problem is not solved to optimality; none did.', '',
          '| size | ' + ' | '.join(by[('2x2', p, k)]['scenario'] for p, k in order) + ' |', '|---|' + '---|' * len(order)]
    for z in SIZES:
        L.append('| %s | %s |' % (z, ' | '.join(('%.0f s' % by[(z, p, k)]['seconds']) if by[(z, p, k)]['seconds'] is not None else 'n/a' for p, k in order)))
    L += ['', 'Seconds of one generator call (one table, all its problems), several calls at a time on the PC. The line parser that reads the tables for this file was',
          'checked against a YAML parser on %d tables (every 2x2 table and every hotspot and randperm table): the same selected VLs.' % checked_yaml]
    if regen:
        L += ['', '**Made again, these tables do not have the selected VLs of the record `tables_v31.json` that was there before:** ' + ', '.join(regen) + '.']
    wmd('lut_diff.md', L)


_TC = {}


def tcells():
    """The cells of tables_v31.json (read once per version of the file)."""
    m = os.path.getmtime(TABLES)
    if _TC.get('mtime') != m:
        _TC['mtime'], _TC['cells'] = m, json.load(open(TABLES))['cells']
    return _TC['cells']


def run_cells(row, patterns=None, kinds=('free',), sizes=SIZES):
    """[(size, pattern, mask)] in which a _T row is run: the part of the table that its base row reads differs in a key with demand."""
    f = 'run_P' if row == 'DeFT_P_T' else 'run_B'
    return [(c['size'], c['pattern'], c['mask']) for c in tcells()
            if c[f] and c['kind'] in kinds and c['size'] in sizes and (patterns is None or c['pattern'] in patterns)]


# =====================================================================================================================
# A3: drain tests
# =====================================================================================================================
def drain_jobs():
    """All pairs, the protocol of round 26 (experiments_v26_eval.drain_jobs): seed 1, pipe_all 2, -traffic_rng 1. Every (row, table) of Part B."""
    js = []
    for row, kinds in (('DeFT_P_T', ('free', 'north')), ('DeFT_B_T', ('free',))):
        for z, p, m in run_cells(row, kinds=kinds):
            a = common_args(1, m, hardcoded=E5.REL + '%s/allpairs_burst.txt' % E5.tdir(z), lut=lut31(z, p, m)) + E5.size_args(z) + \
                row_args(z, row) + X23.pipe(2) + X24.TRNG + (E10.DRAIN_ALLPAIRS_2X2 if z == '2x2' else E10.DRAIN_ALLPAIRS)
            js.append(('allpairs__%s-p2__%s-%s-%s__s1' % (row, z, p, m), a))
    return js


def drain(nproc):
    js = drain_jobs()
    print('drain jobs: %d' % len(js), flush=True)
    res = run_jobs(js, raw('drain'), nproc=width(nproc), timeout=14400)
    fails = E19.drain_report(res, os.path.join(RES, 'drain_v31.csv'))
    print('drain tests: %d, failures %d' % (len(js), fails), flush=True)
    if not fails:
        shutil.rmtree(raw('drain'))
    return not fails


# =====================================================================================================================
# Part B
# =====================================================================================================================
def t_jobs(stage, row, patterns, kinds=('free',)):
    def f(seeds=None, idx=range(9), sizes=SIZES):
        js = []
        for z, p, m in run_cells(row, patterns, kinds, sizes):
            lad = ladder(z, p, m)['eval']
            for i in idx:
                js += [job_t(stage, z, row, p, m, lad[i], s) for s in (seeds_of(p) if seeds is None else seeds[p in PAT29])]
        return js
    return f


B2E_PATTERNS = tuple(p for p in PAT25 if p not in ('chipperm', 'chiptrans'))
ORDER = ['b1a', 'b1b', 'b2a', 'b2e', 'b2b', 'b2c', 'b2d']                    # the order of work = the order of priority
PARTS = {      # part: (raw folder, per-run CSV, jobs, text)
    'b1a': ('p_eval', 'tm_eval_runs.csv', t_jobs('p_eval', 'DeFT_P_T', PAT25, ('free', 'north')), 'B1, `DeFT_P_T` under hotspot (fault-free and north VLs faulty)'),
    'b1b': ('p_held', 'tm_heldout_runs.csv', t_jobs('p_held', 'DeFT_P_T', PAT29), 'B1, `DeFT_P_T` under tornado and randperm'),
    'b2a': ('b_chip', 'tm_eval_runs.csv', t_jobs('b_chip', 'DeFT_B_T', ('chipperm', 'chiptrans')), 'B2, `DeFT_B_T` under chipperm and chiptrans'),
    'b2b': ('b_tornado', 'tm_heldout_runs.csv', t_jobs('b_tornado', 'DeFT_B_T', ('tornado',)), 'B2, `DeFT_B_T` under tornado'),
    'b2c': ('b_neighbour', 'tm_heldout_runs.csv', t_jobs('b_neighbour', 'DeFT_B_T', ('neighbour',)), 'B2, `DeFT_B_T` under neighbour'),
    'b2d': ('b_randperm', 'tm_heldout_runs.csv', t_jobs('b_randperm', 'DeFT_B_T', ('randperm',)), 'B2, `DeFT_B_T` under randperm'),
    'b2e': ('b_other', 'tm_eval_runs.csv', t_jobs('b_other', 'DeFT_B_T', B2E_PATTERNS), 'B2, `DeFT_B_T` under the other scenarios of round 25 where its table differs'),
}
DROP_ORDER = ['b2d', 'b2c', 'b2b', 'b2e']                                    # from the end of the order of work
NEVER = ('b1a', 'b1b', 'b2a')                                                # B1 and the two chiplet patterns of B2 are never dropped
TIMING_SEEDS = ((121,), (181,))                                              # (scenarios of round 25, scenarios of round 29)
TIMING_IDX = (0, 4, 8)                                                       # 0.2, 1.2 and 2.4 x Lsat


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
    rawf, fn, jobs, _ = PARTS[part]
    if os.path.isdir(raw(rawf)):
        return False
    have = csv_keys(os.path.join(RES, fn))
    return all(jkey(n) in have for n, _ in jobs())


def part_eval(part, nproc):
    rawf, fn, jobs, _ = PARTS[part]
    if part in drops():
        print('%s: dropped by the time rule' % part)
        return True
    js = jobs()
    if not js:
        print('%s: no cell (the table of the row differs nowhere here)' % part)
        return True
    if part_done(part):
        print('%s: done' % part)
        return True
    miss = [a[a.index('-deft_vl_lut') + 1] for _, a in js if not os.path.exists(a[a.index('-deft_vl_lut') + 1])]
    if miss:
        print('%s: tables missing: %s' % (part, sorted(set(miss))[:5]))
        return False
    print('%s jobs: %d' % (part, len(js)), flush=True)
    t = time.time()
    res = run_seg(js, raw(rawf), nproc, 14400)
    miss = sum(1 for v in res.values() if v is None)
    print('done in %.0f s; missing outputs: %d' % (time.time() - t, miss), flush=True)
    return miss == 0


def part_check(part):
    rawf, fn, jobs, _ = PARTS[part]
    if part in drops() or not jobs() or part_done(part):
        return True
    return E19.check_raw(raw(rawf), jobs(), 'eval')


def sort_key(r):
    return (r['variant'], r['pattern'], r['mask'], '%.4f' % float(r['rate']), int(r['seed']))


def part_csv(part):
    rawf, fn, jobs, _ = PARTS[part]
    if part in drops() or not jobs() or part_done(part):
        return True
    js = jobs()
    out = os.path.join(RES, fn)
    full = os.path.join(RAW, '%s.%s.full' % (fn, part))
    n = R.to_csv(raw(rawf), full, cols=COLS25)
    rows = list(csv.DictReader(open(full)))
    dead = sum(int(r['dead_ends']) for r in rows)
    want = {jkey(nm) for nm, _ in js}
    have = {(r['variant'], r['pattern'], r['mask'], r['rate'], r['seed']) for r in rows}
    print('%s: %d rows of %d; not in the job list %d; dead-end events %d' % (part, len(want & have), len(js), len(have - want), dead), flush=True)
    ok = have == want and n == len(js) and dead == 0
    if ok:
        old = list(csv.DictReader(open(out))) if os.path.exists(out) else []
        if old and list(old[0]) != COLS25:
            print('the columns of %s are not those of the part' % fn)
            return False
        merged = {(r['variant'], r['pattern'], r['mask'], r['rate'], r['seed']): r for r in old}
        before = len(merged)
        for r in rows:
            merged[(r['variant'], r['pattern'], r['mask'], r['rate'], r['seed'])] = {c: r[c] for c in COLS25}
        if len(merged) != before + len(rows):
            print('%s: %d rows of the part are in %s already' % (part, before + len(rows) - len(merged), fn))
            return False
        tmp = out + '.tmp'
        with open(tmp, 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=COLS25, lineterminator=NL)
            w.writeheader()
            w.writerows(sorted(merged.values(), key=sort_key))
        os.replace(tmp, out)
        print('%s: %d rows (%d of this part)' % (fn, len(merged), len(rows)), flush=True)
        os.remove(full)
        shutil.rmtree(raw(rawf), ignore_errors=True)
    return ok


# =====================================================================================================================
# Timing runs and the 8 h rule
# =====================================================================================================================
def size_of(name):
    return name.split('__')[2].split('-')[0]


def count_by_size(names):
    c = {z: 0 for z in SIZES}
    for n in names:
        c[size_of(n)] += 1
    return c


def start_clock():
    os.makedirs(RAW, exist_ok=True)
    if not os.path.exists(T0):
        open(T0, 'w').write('%f' % time.time() + NL)


def timing(nproc):
    """One timing set per (part, size): the runs of the part on that size at the loads 0.2, 1.2 and 2.4 x Lsat with the first seeds, as many
    seeds as make the set at least as large as the number of processes (so that a set runs at the width of the part). One set after the
    other. The runs are runs of the design and are kept. Nothing of their results is read here."""
    nproc = width(nproc)
    start_clock()
    T, miss = {}, {}
    for p in ORDER:
        rawf, fn, jobs, _ = PARTS[p]
        for z in SIZES:
            ncell = len(jobs(seeds=TIMING_SEEDS, idx=TIMING_IDX[:1], sizes=[z]))
            if not ncell:
                continue
            k = min(10, -(-nproc // (len(TIMING_IDX) * ncell)))
            js = jobs(seeds=(SEEDS_25[:k], SEEDS_29[:k]), idx=TIMING_IDX, sizes=[z])
            t = time.time()
            r = run_jobs(js, raw(rawf), nproc=nproc, timeout=14400)
            T[(p, z)] = (time.time() - t, len(js))
            miss[(p, z)] = sum(1 for x in r.values() if x is None)
            print('%s timing set %s %s: %d runs, %.0f s' % (time.strftime('%H:%M:%S'), p, z, len(js), T[(p, z)][0]), flush=True)
    per = {k: v[0] / v[1] for k, v in T.items()}
    H = {}
    for p in ORDER:
        c = count_by_size([n for n, _ in PARTS[p][2]()])
        H[p] = (sum(c[z] * per.get((p, z), 0.0) for z in SIZES) / 3600.0, sum(c.values()))
    json.dump(dict(dropped=[], restored=[], nproc=nproc, limit_hours=LIMIT_H, timing={'%s_%s' % k: dict(seconds=v[0], runs=v[1], per_run=per[k]) for k, v in T.items()},
                   estimate_hours=sum(h for h, _ in H.values()), parts={p: dict(hours=H[p][0], runs=H[p][1]) for p in ORDER}), open(DROPS, 'w'), indent=1)
    L = ['# Run-time estimate v31, Part B (experiments_v31.py t_timing)', '',
         'Timing runs (runs of the designs, kept; nothing of their results was looked at), %d processes, one set after the other, no other job of this round next to a' % nproc,
         'set. One set per part and size: the runs of the part on that size at the loads 0.2, 1.2 and 2.4 x Lsat with the first seeds (from 121, or from 181 for',
         'tornado, neighbour and randperm), as many seeds as make the set at least as large as the number of processes. A part is estimated with the seconds per run',
         'of its own sets.', '',
         '| part (in the order of work) | size | timing runs | wall | per run |', '|---|---|---|---|---|']
    for p in ORDER:
        for z in SIZES:
            if (p, z) in T:
                L.append('| %s | %s | %d (%d missing) | %.0f s | %.2f s |' % (PARTS[p][3], z, T[(p, z)][1], miss[(p, z)], T[(p, z)][0], per[(p, z)]))
    L += ['', '| part (in the order of work) | runs | estimate |', '|---|---|---|']
    for p in ORDER:
        L.append('| %s | %d | %s |' % (PARTS[p][3], H[p][1], ('%.2f h' % H[p][0]) if H[p][1] else 'no cell'))
    L += ['', 'Together **%.2f h** for %d runs (the timing runs are among them). Rule (`PREREGISTRATION.md`, "Time rule"): the budget is %.0f h from the start of the timing' % (
        sum(h for h, _ in H.values()), sum(n for _, n in H.values()), LIMIT_H),
          'runs; above it, parts are dropped from the end of the order of work; B1 and the two chiplet patterns of B2 are never dropped. The decisions are in `time_rule.md`.']
    wmd('runtime_estimate.md', L)
    rule('after the timing runs')
    return not any(miss.values())


def rule(label, at=None):
    """At the end of the timing runs and of every part: the time since the start of the timing runs plus the estimate of what is still to run of
    the kept parts, at the speed measured until then. Above the budget, parts are dropped from the end of the order of work (never B1 and the
    chiplet patterns of B2); below it, what was dropped is taken back, in the reverse order, if it fits. It reads the clock and counts
    finished runs; it opens no result."""
    D = json.load(open(DROPS))
    per = {tuple(k.rsplit('_', 1)): v['per_run'] for k, v in D['timing'].items()}
    at = time.time() if at is None else at
    spent = at - float(open(T0).read().split()[0])
    dropped = list(D['dropped'])
    done, rem, lines = 0.0, {}, []
    for p in ORDER:
        rawf, fn, jobs, text = PARTS[p]
        js = [n for n, _ in jobs()]
        have = {os.path.basename(f)[:-5] for f in glob.glob(os.path.join(raw(rawf), '*.json')) if os.path.getmtime(f) <= at}
        keys = csv_keys(os.path.join(RES, fn))
        fin = {n for n in js if n in have or jkey(n) in keys}
        cf, cr = count_by_size(fin), count_by_size([n for n in js if n not in fin])
        done += sum(cf[z] * per.get((p, z), 0.0) for z in SIZES)
        rem[p] = sum(cr[z] * per.get((p, z), 0.0) for z in SIZES)
        if js:
            lines.append('%s %d of %d%s' % (p, len(fin), len(js), ' (dropped)' if p in dropped else ''))
    scale = spent / done if done else 1.0
    rem_h = sum(rem[p] for p in ORDER if p not in dropped) * scale / 3600.0
    L = ['## %s: %s' % (time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(at)), label), '',
         'Time since the start of the timing runs: %.2f h. Runs finished in it: %s; by the seconds per run of the timing sets they are %.2f h, so the speed is' % (
             spent / 3600.0, '; '.join(lines), done / 3600.0),
         '%.3f times the estimate. Still to run of the kept parts: %.2f h at this speed; together %.2f h of %.0f h. Dropped at this moment: %s.' % (
             scale, rem_h, spent / 3600.0 + rem_h, LIMIT_H, ', '.join(PARTS[x][3] for x in dropped) if dropped else 'nothing'), '']
    rec, now_dropped, restored = [], [], []
    for item in DROP_ORDER:                                # above the budget: drop from the end
        if spent / 3600.0 + rem_h <= LIMIT_H:
            break
        if item in dropped or rem[item] == 0:
            continue
        est = rem[item] * scale / 3600.0
        dropped.append(item)
        now_dropped.append(item)
        rem_h -= est
        L.append('* above %.0f h: **%s is dropped** (about %.2f h still to run of it).' % (LIMIT_H, PARTS[item][3], est))
        rec.append(dict(item=item, action='dropped', estimate_hours=est, spent_hours=spent / 3600.0, scale=scale))
    if spent / 3600.0 + rem_h > LIMIT_H:
        L.append('* above %.0f h with everything dropped that may be dropped: B1 and the chiplet patterns of B2 are run to the end.' % LIMIT_H)
    if not now_dropped:
        for item in [x for x in reversed(DROP_ORDER) if x in dropped]:
            est = rem[item] * scale / 3600.0
            total = spent / 3600.0 + rem_h + est
            fits = total <= LIMIT_H
            L.append('* %s: about %.2f h; %.2f + %.2f + %.2f = %.2f h, %s %.0f h: **%s**.' % (
                PARTS[item][3], est, spent / 3600.0, rem_h, est, total, 'within' if fits else 'above', LIMIT_H, 'taken back' if fits else 'stays dropped'))
            rec.append(dict(item=item, action='restored' if fits else 'stays dropped', estimate_hours=est, spent_hours=spent / 3600.0, scale=scale))
            if not fits:
                break
            dropped.remove(item)
            restored.append(item)
            rem_h += est
    if not rec:
        L.append('Nothing to decide: within the budget and nothing is dropped.')
    L.append('')
    log = os.path.join(RES, 'time_rule.md')
    head = [] if os.path.exists(log) else [
        '# v31: the time rule (experiments_v31.py rule)', '',
        'The rule of `PREREGISTRATION.md`: the budget is %.0f h from the start of the timing runs. At the end of the timing runs and of every part: the time since the' % LIMIT_H,
        'start plus the estimate of what is still to run of the kept parts, at the speed measured until then. Above the budget, parts are dropped from the end of the',
        'order of work (randperm, neighbour, tornado of `DeFT_B_T`, then its other scenarios of round 25); B1 and the two chiplet patterns of B2 are never dropped.',
        'What was dropped is taken back, in the reverse order, if it fits again. Each entry reads the clock and counts finished runs, and opens no result.', '']
    open(log, 'a', encoding='utf-8', newline=NL).write(NL.join(head + L) + NL)
    print(NL.join(L))
    for item in now_dropped:                               # the runs of a dropped part are removed (it is taken back as a whole or not at all)
        shutil.rmtree(raw(PARTS[item][0]), ignore_errors=True)
    D['dropped'] = dropped
    D['restored'] = D.get('restored', []) + restored
    D['time_rule'] = D.get('time_rule', []) + [dict(at=at, label=label, decisions=rec)]
    json.dump(D, open(DROPS + '.tmp', 'w'), indent=1)
    os.replace(DROPS + '.tmp', DROPS)


if __name__ == '__main__':
    stage = sys.argv[1]
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 12
    os.makedirs(RES, exist_ok=True)
    os.makedirs(RAW, exist_ok=True)
    if stage == 'regress':
        sys.exit(0 if regress(nproc) else 1)
    elif stage == 'a1_reuse':
        sys.exit(0 if reuse(nproc) else 1)
    elif stage == 'a2_tables':
        sys.exit(0 if tables(nproc) else 1)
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
