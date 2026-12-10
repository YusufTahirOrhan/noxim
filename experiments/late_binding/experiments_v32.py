"""v32 (results_v32_tables/): tables for the traffic for every row that reads a table, and the main row without a table. No simulator
option is added and no source file of the simulator is touched; no existing row is changed and nothing is tuned. Six new rows, each an
existing row with another table file (LaBFAR_N: with `-deft_lb exit near` and a table file written from the rule "nearest functional VL"):
  DeFT_P_T, DeFT_B_T   DeFT_P and DeFT_B of round 25 with the table for the traffic of the cell (round 31)
  LaBFAR_T             the main row (CI_heurLA_X_LF) with the table for the traffic of the cell
  LaBFAR_N             the main row with `-deft_lb exit near`; its table file selects the nearest functional VL in every key
  DeFT_P_T_i7, DeFT_B_T_i7   DeFT_P_i7 and DeFT_B_i7 of round 29 with the table for the traffic of the cell

Stages (python3 experiments_v32.py STAGE [nproc]):
  a0            A0: no source file differs from 1bc919f; bin/noxim is the binary of round 31 -> regression.md
  near_tables   the rule-built table files of LaBFAR_N for every fault mask of the round, checked key by key by a second implementation
                -> luts_v32/near_*.yaml (not in the repository), near_tables_v32.json, near_diff.md
  a5            A5: LaBFAR_N without faults against the stored main row (36 runs), and the control of the rule-built file on 3x3 and 4x4
                -> a5_nolut.md, a5.json, tm_nolut_runs.csv (the 36 runs)
  a1            A1: 12 stored runs of each of six per-run files made again -> reuse_check.md
  a2            A2: the table for hotspot traffic of each of the 192 fault patterns of round 26, and the control with uniform traffic on 12
                -> luts_v32/lut_*.yaml, luts_v32/ctl_*.yaml (not in the repository), tables_v32.json, lut_diff.md
  a3            A3: drain tests of every new row on a sample of 24 cells -> drain_v32.csv
  timing        A4: timing runs (runs of the designs, kept) -> runtime_estimate.md, runtime_estimate.json
  order         prints the parts in the order of work
  status        finished runs per part (counts only; no result is opened)
  <part>_eval, <part>_check, <part>_csv   the runs of a part, the integrity of its raw folder, its per-run CSV (raw outputs deleted):
      n0   LaBFAR_N on the 27 fault-free cells (only if A5 finds a difference)              -> tm_nolut_runs.csv
      n1   LaBFAR_N with the north VL of every chiplet faulty, uniform and hotspot          -> tm_nolut_runs.csv
      n2   LaBFAR_N on the 192 fault patterns, uniform and hotspot                          -> tm_nolut_runs.csv
      e    LaBFAR_T in the cells of round 31 in which a selection that it reads differs     -> tm_main_runs.csv
      c    DeFT_P_T_i7 and DeFT_B_T_i7 in the fault-free cells of round 25 in which their table differs -> tm_ipos7_runs.csv
      d    3.0 and 4.0 x Lsat: DeFT_P_T, DeFT_B_T and LaBFAR_T in their fault-free cells    -> tm_beyond_runs.csv
      b1   DeFT_P_T and LaBFAR_T on the 192 fault patterns under hotspot, where their table differs -> tm_fault_runs.csv
      b2a  DeFT_B_T with the north VL of every chiplet faulty, where its table differs      -> tm_main_runs.csv
      b2b  DeFT_B_T on the 192 fault patterns under hotspot, where its table differs        -> tm_fault_runs.csv
A _T row is run in a cell only if a selection of the table that it reads differs, in a key with demand, from the table of round 23;
elsewhere the existing row is the row. Raw outputs under ~/lbraw/v32/<stage> until the stage that writes the CSV.
"""
import csv
import glob
import json
import os
import random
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
import experiments_v26 as X26  # noqa: E402
import experiments_v26_eval as EV26  # noqa: E402
import experiments_v29 as X29  # noqa: E402
import experiments_v29_rows as R  # noqa: E402
import experiments_v30 as X30  # noqa: E402
import experiments_v31 as X31  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'results_v32_tables')
RAW = os.path.join(os.path.expanduser('~'), 'lbraw', 'v32')
REF_COMMIT = '1bc919f'
MD5_V31 = 'cceaf1100ea42de89b88709ad4657253'       # bin/noxim in results_v31_review/regression.md
SIZES = ['2x2', '3x3', '4x4']
NL = chr(10)
MAIN = X25.MAIN
PAT25, PAT29 = X31.PAT25, X31.PAT29
SEEDS_25, SEEDS_29, SEEDS_26 = X31.SEEDS_25, X31.SEEDS_29, X30.SEEDS_26
BASE = {'DeFT_P_T': 'DeFT_P', 'DeFT_B_T': 'DeFT_B', 'LaBFAR_T': MAIN, 'LaBFAR_N': MAIN, 'DeFT_P_T_i7': 'DeFT_P_i7', 'DeFT_B_T_i7': 'DeFT_B_i7'}
NEW_ROWS = list(BASE)
READS = {'DeFT_P_T': 'run_P', 'DeFT_B_T': 'run_B', 'LaBFAR_T': 'run_L', 'DeFT_P_T_i7': 'run_P', 'DeFT_B_T_i7': 'run_B'}
LUTD = os.path.join(RES, 'luts_v32')
TABLES = os.path.join(RES, 'tables_v32.json')
NEAR = os.path.join(RES, 'near_tables_v32.json')
A5_FILE = os.path.join(RES, 'a5.json')
EST = os.path.join(RES, 'runtime_estimate.json')
COLS25 = list(R.V25_COLS)                      # the columns of results_v31_review/tm_eval_runs.csv
job, lkey = X24.job, X24.lkey
REUSE_SEED = 3201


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
    """run_jobs in segments, each with the number of processes that ~/lbraw/v32/width.txt gives at that moment. Returns the names of the
    runs without a readable output."""
    miss = []
    for k in range(0, len(js), seg):
        w = width(nproc)
        print('%s runs %d-%d of %d with %d processes' % (time.strftime('%H:%M:%S'), k + 1, min(k + seg, len(js)), len(js), w), flush=True)
        res = run_jobs(js[k:k + seg], out, nproc=w, timeout=timeout)
        miss += [n for n, v in res.items() if v is None]
    return miss


# =====================================================================================================================
# Cells, ladders, rows, tables
# =====================================================================================================================
_C = {}


def lp30():
    if 'lp30' not in _C:
        _C['lp30'] = X30.lp()
    return _C['lp30']


def fcells(sizes=SIZES, index=None):
    """The 192 fault patterns of round 26 (masks_v26.json), in the order of the file."""
    if 'pb' not in _C:
        _C['pb'] = X26.part_b()
    return [e for e in _C['pb'] if e['size'] in sizes and (index is None or e['index'] <= index)]


def flad(z, p, m):
    """The nine loads of a fault cell (results_v30_grid/load_points_v30.json): the fourth is the Lsat of DeFT_P with the table of round 23."""
    return lp30()['fault'][EV26.key(z, p, m)]['eval']


def seeds_of(p):
    return X31.seeds_of(p)


def row_args(size, row):
    """Noxim arguments of a row, without the pipe depth and -traffic_rng (job() adds both). A new row has the arguments of its base row;
    LaBFAR_N has `-deft_lb exit near` in place of `-deft_lb exit lut`."""
    if ('ra', size, row) not in _C:
        a = list(X30.row_args(size, BASE.get(row, row)))
        if row == 'LaBFAR_N':
            at = [k for k in range(len(a) - 2) if a[k:k + 3] == ['-deft_lb', 'exit', 'lut']]
            assert len(at) == 1, a
            a[at[0] + 2] = 'near'
        _C[('ra', size, row)] = a
    return list(_C[('ra', size, row)])


def lut_hot(z, m):
    """The table for hotspot traffic under a fault pattern (A2)."""
    return os.path.join(LUTD, 'lut_%s_hotspot_%s.yaml' % (z, m))


def lut_ctl(z, m):
    """The control of A2: the table generated from the traffic table of uniform traffic."""
    return os.path.join(LUTD, 'ctl_%s_uniform_%s.yaml' % (z, m))


def lut_near(z, m):
    """The rule-built table file of LaBFAR_N."""
    return os.path.join(LUTD, 'near_%s_%s.yaml' % (z, m))


def job_new(stage, z, row, p, m, rate, seed, lut):
    """A run of a new row: the run of its base row as the earlier rounds built it (experiments_v24.job: pipe_all 2, the VN options,
    -traffic_rng 1), with another table file. Nothing else differs (LaBFAR_N: and `exit near`, see row_args)."""
    name, args = job(stage, z, row, row_args(z, row), 2, p, m, rate, seed)
    return name, R.set_arg(args, '-deft_vl_lut', lut)


def t31():
    """The cells of results_v31_review/tables_v31.json, with run_L: a selection that the main row reads differs in a key with demand
    (`exits` on every size; `entries_by_destination` on 2x2, where lut_bias is 2)."""
    if 't31' not in _C:
        cs = json.load(open(X31.TABLES))['cells']
        for c in cs:
            c['run_L'] = bool(c['exits_diff'] or (c['size'] == '2x2' and c['ebd_diff']))
        _C['t31'] = cs
    return _C['t31']


def v31_cells(flag, kinds=('free',), patterns=None, sizes=SIZES):
    """[(size, pattern, mask)] of round 31 in which the selections behind flag (run_P, run_B, run_L) differ in a key with demand."""
    return [(c['size'], c['pattern'], c['mask']) for c in t31()
            if c[flag] and c['kind'] in kinds and c['size'] in sizes and (patterns is None or c['pattern'] in patterns)]


def check_t31():
    """The 33 tables of round 31 on disk against the md5 of tables_v31.json. Returns the list of what is wrong."""
    bad = []
    for c in t31():
        f = X31.lut31(c['size'], c['pattern'], c['mask'])
        if not os.path.exists(f):
            bad.append('missing: %s' % os.path.relpath(f, HERE))
        elif E19.md5(f) != c['md5']:
            bad.append('md5 differs: %s' % os.path.relpath(f, HERE))
    return bad


def pcell(z, m):
    """The record of the table for hotspot traffic of a fault pattern (tables_v32.json)."""
    mt = os.path.getmtime(TABLES)
    if _C.get('t32m') != mt:
        _C['t32m'], _C['t32'] = mt, {(c['size'], c['mask']): c for c in json.load(open(TABLES))['patterns']}
    return _C['t32'][(z, m)]


# =====================================================================================================================
# A0
# =====================================================================================================================
def a0():
    root = os.path.join(HERE, '..', '..')
    r = subprocess.run(['git', '-C', root, 'diff', '--name-only', REF_COMMIT, '--', 'src', 'bin/Makefile'], capture_output=True, text=True)
    changed = r.stdout.split()
    head = subprocess.run(['git', '-C', root, 'log', '-1', '--format=%h'], capture_output=True, text=True).stdout.strip()
    md = E19.md5(os.path.join(BIN, 'noxim'))
    ref = E19.md5(X31.REF_BIN) if os.path.exists(X31.REF_BIN) else None
    ok = r.returncode == 0 and not changed and md == MD5_V31
    L = ['# A0: the simulator is the one of round 31 (experiments_v32.py a0)', '',
         '`git diff --name-only %s -- src bin/Makefile` at %s: %s.' % (REF_COMMIT, head, ('no difference' if not changed else 'changed: ' + ', '.join(changed)) if r.returncode == 0 else 'git failed: ' + r.stderr.strip()),
         'md5 of `bin/noxim`: %s; in `results_v31_review/regression.md`: %s (%s).' % (md, MD5_V31, 'the same' if md == MD5_V31 else '**not the same**'),
         'The reference build of %s (`~/lbbin/noxim_%s`, made by `build_ref.sh` in round 30): %s.' % (
             REF_COMMIT, REF_COMMIT, 'not on this machine' if ref is None else 'md5 %s (%s)' % (ref, 'the same file' if ref == md else '**another file**')), '',
         'This round adds no option and changes no source file of the simulator. The 84-configuration regression of rounds 14 to 31 is not',
         'repeated: it compares `bin/noxim` with the %s build, and the two are the same file.' % REF_COMMIT, '',
         '**A0: %s.**' % ('passed' if ok else 'FAILED')]
    wmd('regression.md', L)
    return ok


# =====================================================================================================================
# The rule-built table files of LaBFAR_N
# =====================================================================================================================
def round_masks(z):
    """[(kind, entry or None, mask)]: every fault mask of the round on a size."""
    return [('free', None, E5.FREE[z]), ('north', None, E5.NORTH[z])] + [('pattern', e, e['mask']) for e in fcells([z])]


def near_text(z, m):
    """The table file of LaBFAR_N for a mask, in the layout of the generator without the optional cost fields. Every selection is the
    functional VL of the chiplet in question nearest to the router of the key (footprint Manhattan distance to the chiplet-side endpoint of
    the VL, ties to the lowest VL id): entries_by_destination by the destination router; source_exit by the source router;
    destination_entry (which no row of this round reads from this file) the VL of the destination chiplet nearest to the source router.
    ranked_vl_ids: the functional VLs of that chiplet by (distance, id)."""
    G = X31._G(z)
    mask = G.parse_fault_mask(m)
    fun = G.functional_vl_ids(mask)
    fm = G.format_fault_mask(mask)
    W, nc = G.FOOTPRINT_WIDTH, G.CHIPLET_COUNT
    links = {c: G.links_for_chiplet(c, fun) for c in range(nc)}

    def sel(r, c):
        x, y = r % W, r // W
        d = sorted((abs(x - l.footprint_x) + abs(y - l.footprint_y), l.vl_id) for l in links[c])
        return G.LINK_BY_ID[d[0][1]], [v for _, v in d]

    def block(ind, l, rank):
        return [ind + 'selected_vl_id: %d' % l.vl_id, ind + 'boundary_router_id: %d' % l.chiplet_endpoint_router_id,
                ind + 'interposer_endpoint_router_id: %d' % l.interposer_endpoint_router_id, ind + 'ranked_vl_ids: %s' % G.inline_int_list(rank)]

    L = ['schema: %s' % G.SCHEMA, 'topology: %s' % G.TOPOLOGY, 'topology_signature:', '  chiplet_count: %d' % nc,
         '  chiplet_router_count: %d' % G.CHIPLET_ROUTER_COUNT, '  interposer_router_count: %d' % G.INTERPOSER_ROUTER_COUNT,
         '  physical_vertical_link_count: %d' % G.VERTICAL_LINK_COUNT, '  vertical_links_per_chiplet: %d' % G.VERTICAL_LINKS_PER_CHIPLET,
         'generation:', '  generator: experiments_v32.py near_tables', '  generator_version: 1',
         '  objective: nearest_functional_vl_footprint_manhattan_ties_to_lowest_vl_id', '  traffic_profile_id: none',
         'fault_scenarios:', '  - fault_mask_id: "%s"' % fm, '    faulty_vl_ids: %s' % G.inline_int_list(G.faulty_vl_ids(mask)),
         '    functional_vl_ids: %s' % G.inline_int_list(fun), 'entries:']
    for sc in range(nc):
        for s in G.chiplet_routers(sc):
            ex, exr = sel(s, sc)
            for dc in range(nc):
                if dc == sc:
                    continue
                en, enr = sel(s, dc)
                L += ['  - key:', '      fault_mask_id: "%s"' % fm, '      source_chiplet_id: %d' % sc, '      source_router_id: %d' % s,
                      '      destination_chiplet_id: %d' % dc, '    value:', '      source_exit:'] + block('        ', ex, exr) + \
                     ['      destination_entry:'] + block('        ', en, enr)
    L.append('entries_by_destination:')
    for c in range(nc):
        for r in G.chiplet_routers(c):
            l, rank = sel(r, c)
            L += ['  - key:', '      fault_mask_id: "%s"' % fm, '      destination_chiplet_id: %d' % c, '      destination_router_id: %d' % r,
                  '    value:'] + block('      ', l, rank)
    L.append('')
    return NL.join(L)


SLOT_XY = ((1, 0), (3, 1), (2, 3), (0, 2))     # north, east, south, west in a 4x4 chiplet (src/DeftTopology.cpp slotLocalX / slotLocalY)


def rule_vl(z, m, r, c):
    """The second implementation of the rule, with no code of near_text and none of the generator: the functional VL of chiplet c nearest
    to chiplet router r, ties to the lowest id (src/DeftLateBinding.cpp nearestMember)."""
    cx = E5.SIZES[z][0]
    W, bits = 4 * cx, int(m, 16)
    x, y = r % W, r // W
    best, best_d = -1, 1 << 20
    for v in range(4 * c, 4 * c + 4):
        if bits >> v & 1:
            continue
        vx, vy = 4 * (c % cx) + SLOT_XY[v % 4][0], 4 * (c // cx) + SLOT_XY[v % 4][1]
        d = abs(x - vx) + abs(y - vy)
        if d < best_d:
            best, best_d = v, d
    return best


def chip_of(z, r):
    cx = E5.SIZES[z][0]
    return (r // (4 * cx) // 4) * cx + (r % (4 * cx)) // 4


def near_check(z, m):
    """The file by a YAML parser against rule_vl, key by key. Returns (keys checked, keys that differ)."""
    import yaml
    d = yaml.load(open(lut_near(z, m), encoding='utf-8'), Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader))
    cx, cy = E5.SIZES[z]
    n, nc = 16 * cx * cy, cx * cy
    assert d['fault_scenarios'][0]['faulty_vl_ids'] == [v for v in range(4 * nc) if int(m, 16) >> v & 1], (z, m)
    ebd = {e['key']['destination_router_id']: e['value']['selected_vl_id'] for e in d['entries_by_destination']}
    assert sorted(ebd) == list(range(n)) and len(d['entries_by_destination']) == n, (z, m)
    keys = bad = 0
    for r in range(n):
        keys += 1
        bad += ebd[r] != rule_vl(z, m, r, chip_of(z, r))
    seen = set()
    for e in d['entries']:
        s, c = e['key']['source_router_id'], e['key']['destination_chiplet_id']
        assert e['key']['source_chiplet_id'] == chip_of(z, s) and c != chip_of(z, s) and (s, c) not in seen, (z, m, s, c)
        seen.add((s, c))
        keys += 2
        bad += e['value']['source_exit']['selected_vl_id'] != rule_vl(z, m, s, chip_of(z, s))
        bad += e['value']['destination_entry']['selected_vl_id'] != rule_vl(z, m, s, c)
    assert len(seen) == n * (nc - 1), (z, m)
    return keys, bad


def _near(arg):
    z, m = arg
    out = lut_near(z, m)
    if not os.path.exists(out):
        tmp = out + '.tmp'
        open(tmp, 'w', encoding='utf-8', newline=NL).write(near_text(z, m))
        os.replace(tmp, out)
    keys, bad = near_check(z, m)
    return arg, keys, bad, E19.md5(out)


def gitignore():
    os.makedirs(LUTD, exist_ok=True)
    gi = os.path.join(LUTD, '.gitignore')
    if not os.path.exists(gi):
        open(gi, 'w', newline=NL).write('# the tables are made by `python3 experiments_v32.py near_tables` and `a2` and checked against ../near_tables_v32.json and ../tables_v32.json' + NL +
                                        '*.yaml' + NL + '*.tmp' + NL + 'gen_seconds.json' + NL)


def exit_of(tab, z):
    """{source router: exit VL} of a table read by experiments_v31.read_lut; the exit VL must not depend on the destination chiplet."""
    cx, cy = E5.SIZES[z]
    n, nc = 16 * cx * cy, cx * cy
    out = {}
    for s in range(n):
        vs = {tab[0][(s, c)] for c in range(nc) if c != chip_of(z, s)}
        assert len(vs) == 1, (z, s, vs)
        out[s] = vs.pop()
    return out


def near_tables(nproc):
    from multiprocessing import Pool
    gitignore()
    todo = [(z, m) for z in SIZES for _, _, m in round_masks(z)]
    t = time.time()
    res = {}
    with Pool(min(nproc, len(todo))) as pool:
        for arg, keys, bad, md in pool.imap_unordered(_near, sorted(todo, key=lambda c: -SIZES.index(c[0])), chunksize=1):
            res[arg] = (keys, bad, md)
    print('rule-built tables: %d, %.0f s' % (len(todo), time.time() - t), flush=True)
    rec, wrong, regen = [], 0, []
    old = {(c['size'], c['mask']): c for c in json.load(open(NEAR))['tables']} if os.path.exists(NEAR) else {}
    for z in SIZES:
        cx, cy = E5.SIZES[z]
        n = 16 * cx * cy
        for kind, e, m in round_masks(z):
            keys, bad, md = res[(z, m)]
            wrong += bad
            N = X31.read_lut(lut_near(z, m))
            U = X31.read_lut(X23.lut23(z, m))
            en, eu = exit_of(N, z), exit_of(U, z)
            assert len(N[2]) == len(U[2]) == n and len(N[0]) == len(U[0]), (z, m)
            # the line parser of this file against the rule as well (the YAML parser did it in near_check)
            assert all(en[s] == rule_vl(z, m, s, chip_of(z, s)) and N[2][s] == en[s] for s in range(n)), (z, m)
            c = dict(size=z, kind=kind, mask=m, rate=e['rate'] if e else None, index=e['index'] if e else None, md5=md, keys_checked=keys, keys_wrong=bad,
                     routers=n, exit_differs=sum(1 for s in range(n) if en[s] != eu[s]), ebd_differs=sum(1 for s in range(n) if N[2][s] != U[2][s]),
                     ties=sum(1 for s in range(n) if tie(z, m, s)),
                     selected=dict(nearest=''.join(str(en[s] % 4) for s in range(n)), uniform_exits=''.join(str(eu[s] % 4) for s in range(n)),
                                   uniform_entries_by_destination=''.join(str(U[2][s] % 4) for s in range(n))))
            o = old.get((z, m))
            if o and o['selected'] != c['selected']:
                regen.append('%s %s' % (z, m))
            rec.append(c)
    json.dump(dict(note='One entry per fault mask of the round: the rule-built table file of LaBFAR_N (luts_v32/near_<size>_<mask>.yaml). selected.nearest: the '
                        'slot (VL id mod 4) of the nearest functional VL of every chiplet router, in the order of the router id; it is the entries_by_destination '
                        'VL of the router as a destination, the source_exit VL of the router as a source, and what `-deft_lb exit near` chooses. uniform_*: the '
                        'same for the table of round 23 (luts/v23). exit_differs / ebd_differs: routers whose nearest functional VL is not the exit / '
                        'entries_by_destination VL of the table of round 23. ties: routers with two functional VLs at the smallest distance. keys_checked / '
                        'keys_wrong: the key-by-key check of the file against the rule by the second implementation (near_check).',
                   tables=rec), open(NEAR, 'w'), indent=1)
    write_near_diff(rec, wrong, regen)
    return not wrong and not regen


def tie(z, m, r):
    """A router with more than one functional VL of its chiplet at the smallest distance."""
    cx = E5.SIZES[z][0]
    W, bits, c = 4 * cx, int(m, 16), chip_of(z, r)
    x, y = r % W, r // W
    d = sorted(abs(x - (4 * (c % cx) + SLOT_XY[v % 4][0])) + abs(y - (4 * (c // cx) + SLOT_XY[v % 4][1])) for v in range(4 * c, 4 * c + 4) if not bits >> v & 1)
    return len(d) > 1 and d[0] == d[1]


def write_near_diff(rec, wrong, regen):
    def rng(xs):
        return '%.1f (%d-%d)' % (sum(xs) / len(xs), min(xs), max(xs))
    L = ['# The nearest functional VL against the table for uniform traffic, per fault mask (experiments_v32.py near_tables)', '',
         '`LaBFAR_N` is the main row with `-deft_lb exit near`: a packet leaves its chiplet by the functional VL nearest to its source router (footprint Manhattan',
         'distance to the chiplet-side endpoint of the VL, ties to the lowest VL id; `src/DeftLateBinding.cpp`, `nearestMember`). On 2x2 the bias term of the',
         'selection (`lut_bias` 2) needs a default entry VL per destination router; `LaBFAR_N` reads it from a table file that is written from the same rule',
         '(`luts_v32/near_<size>_<mask>.yaml`; `DECISIONS.md`, (c)). One file per fault mask of the round: %d files.' % len(rec), '',
         '**The key-by-key check.** Every file was read back with a YAML parser and every selected VL compared with the rule computed by a second implementation',
         '(`rule_vl`: the positions from the slot coordinates, no code of the writer or of the generator): `entries_by_destination` of every destination router,',
         'and `source_exit` and `destination_entry` of every `entries` item. Keys checked: %d; keys that differ from the rule: **%d**.' % (
             sum(c['keys_checked'] for c in rec), wrong), '']
    if regen:
        L += ['**Made again, these files do not have the selected VLs of the record `near_tables_v32.json` that was there before:** ' + ', '.join(regen) + '.', '']
    L += ['## Routers whose nearest functional VL is not the VL of the table for uniform traffic', '',
          'Per mask: the number of chiplet routers (of 64 / 144 / 256) whose nearest functional VL differs from (i) the exit VL that the table of round 23 gives',
          'them as a source (what the main row and `DeFT_P` / `DeFT_B` use), and (ii) the `entries_by_destination` VL that it gives them as a destination (the',
          'default VL of `lut_bias` on 2x2). "ties": routers with two functional VLs at the smallest distance, which `near` gives to the lower id. Mean (range)',
          'over the 16 masks of a (size, share).', '',
          '| size | faulty share | masks | exit VL differs | entry VL differs | routers with a tie |', '|---|---|---|---|---|---|']
    for z in SIZES:
        for kind in ('free', 'north'):
            c = [x for x in rec if x['size'] == z and x['kind'] == kind][0]
            L.append('| %s | %s | 1 | %d of %d | %d of %d | %d |' % (z, 'none (fault-free)' if kind == 'free' else 'north VL of every chiplet', c['exit_differs'], c['routers'],
                                                                 c['ebd_differs'], c['routers'], c['ties']))
        for r in X26.RATES:
            cs = [x for x in rec if x['size'] == z and x['kind'] == 'pattern' and x['rate'] == X26.rate_name(r)]
            L.append('| %s | %s | %d | %s | %s | %s |' % (z, X26.rate_name(r), len(cs), rng([c['exit_differs'] for c in cs]), rng([c['ebd_differs'] for c in cs]),
                                                      rng([c['ties'] for c in cs])))
    L += ['', '## Per mask', '', '| size | share | no. | mask | routers | exit VL differs | entry VL differs | ties |', '|---|---|---|---|---|---|---|---|']
    for c in rec:
        L.append('| %s | %s | %s | `%s` | %d | %d | %d | %d |' % (c['size'], c['rate'] or ('-' if c['kind'] == 'free' else 'north'), c['index'] or '-', c['mask'], c['routers'],
                                                              c['exit_differs'], c['ebd_differs'], c['ties']))
    L += ['', 'The selected VL of every router (nearest, and the two selections of the table of round 23) and the md5 of every file are in `near_tables_v32.json`.']
    wmd('near_diff.md', L)


# =====================================================================================================================
# Per-run CSVs
# =====================================================================================================================
def jkey(name):
    """The key of a run in a per-run CSV, from its name."""
    _, v, p, m, rate, seed = name.split('__')
    return (v, p, m, repr(float(rate)), seed[1:])


def rkey(r):
    return (r['variant'], r['pattern'], r['mask'], r['rate'], r['seed'])


def csv_keys(path):
    if not os.path.exists(path):
        return set()
    return {rkey(r) for r in csv.DictReader(open(path))}


def sort_key(r):
    return (r['variant'], r['pattern'], r['mask'], '%.4f' % float(r['rate']), int(r['seed']))


def merge_rows(fn, rows):
    """Add rows to a per-run CSV of the round (sorted). A row that is in the file already must be the same row."""
    out = os.path.join(RES, fn)
    old = list(csv.DictReader(open(out))) if os.path.exists(out) else []
    if old and list(old[0]) != COLS25:
        print('the columns of %s are not those of the round' % fn)
        return False
    merged = {rkey(r): r for r in old}
    for r in rows:
        r = {c: r[c] for c in COLS25}
        if rkey(r) in merged and merged[rkey(r)] != r:
            print('%s: a row of %s is in the file with other values: %s' % (fn, r['variant'], rkey(r)))
            return False
        merged[rkey(r)] = r
    tmp = out + '.tmp'
    with open(tmp, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLS25, lineterminator=NL)
        w.writeheader()
        w.writerows(sorted(merged.values(), key=sort_key))
    os.replace(tmp, out)
    print('%s: %d rows (%d before)' % (fn, len(merged), len(old)), flush=True)
    return True


def to_rows(folder, names, tag):
    """The per-run rows of the named runs of a raw folder (the writer of rounds 29 to 31, the columns of round 25)."""
    sub = os.path.join(RAW, 'csv_' + tag)
    shutil.rmtree(sub, ignore_errors=True)
    os.makedirs(sub)
    for n in names:
        src = os.path.join(folder, n + '.json')
        if os.path.exists(src):
            shutil.copy(src, os.path.join(sub, n + '.json'))
    tmp = os.path.join(RAW, 'csv_%s.csv' % tag)
    R.to_csv(sub, tmp, cols=COLS25)
    rows = list(csv.DictReader(open(tmp)))
    os.remove(tmp)
    shutil.rmtree(sub)
    return rows


# =====================================================================================================================
# A5: LaBFAR_N without faults
# =====================================================================================================================
def a5_jobs():
    js = []
    for z in SIZES:
        m = E5.FREE[z]
        for p in ('uniform', 'hotspot', 'chipperm'):
            lad = X31.ladder(z, p, m)['eval']
            E5.gen_tables(z, p, [lad[3], lad[8]])
            js += [job_new('nff', z, 'LaBFAR_N', p, m, lad[i], s, lut_near(z, m)) for i in (3, 8) for s in (121, 122)]
    return js


def a5_control():
    """LaBFAR_N on 3x3 and 4x4 with the rule-built file (a5c) and with the table of round 23 (a5u): hotspot, mask 1 of each share, at 1.0 and
    2.4 x Lsat, seed 151."""
    a, b = [], []
    for e in fcells(['3x3', '4x4'], index=1):
        z, m = e['size'], e['mask']
        lad = flad(z, 'hotspot', m)
        for i in (3, 8):
            a.append(job_new('a5c', z, 'LaBFAR_N', 'hotspot', m, lad[i], 151, lut_near(z, m)))
            b.append(job_new('a5u', z, 'LaBFAR_N', 'hotspot', m, lad[i], 151, X23.lut23(z, m)))
    return a, b


def a5(nproc):
    js = a5_jobs()
    ca, cb = a5_control()
    miss = [f for f in sorted({a[a.index('-deft_vl_lut') + 1] for _, a in js + ca + cb}) if not os.path.exists(f)]
    if miss:
        print('tables missing (stage near_tables): %s' % miss[:5])
        return False
    out = raw('nff')
    have = csv_keys(os.path.join(RES, 'tm_nolut_runs.csv'))
    if all(jkey(n) in have for n, _ in js):
        new = [r for r in csv.DictReader(open(os.path.join(RES, 'tm_nolut_runs.csv'))) if rkey(r) in {jkey(n) for n, _ in js}]
    else:
        run_jobs(js, out, nproc=width(nproc), timeout=14400)
        new = to_rows(out, [n for n, _ in js], 'a5')
    run_jobs(ca + cb, raw('a5ctl'), nproc=width(nproc), timeout=14400)
    old = {rkey(r): r for r in csv.DictReader(open(os.path.join(X25.RES, 'eval_runs.csv'))) if r['variant'] == MAIN + '-p2'}
    same, diffs = 0, []
    for r in sorted(new, key=sort_key):
        o = old.get((MAIN + '-p2',) + rkey(r)[1:])
        if o is None:
            diffs.append('%s %s %s s%s: the stored main row has no such run' % (r['pattern'], r['mask'], r['rate'], r['seed']))
            continue
        d = [c for c in COLS25 if c != 'variant' and o[c] != r[c]]
        if d:
            diffs.append('%s %s %s s%s: %s' % (r['pattern'], r['mask'], r['rate'], r['seed'], '; '.join('%s %s -> %s' % (c, o[c], r[c]) for c in d[:8])))
        else:
            same += 1
    identical = len(new) == len(js) and same == len(js)
    ra = {rkey(r): r for r in to_rows(raw('a5ctl'), [n for n, _ in ca], 'a5c')}
    rb = {rkey(r): r for r in to_rows(raw('a5ctl'), [n for n, _ in cb], 'a5u')}
    csame, cdiffs = 0, []
    for k in sorted(ra):
        if k in rb and ra[k] == rb[k]:
            csame += 1
        else:
            cdiffs.append('%s %s %s: %s' % (k[1], k[2], k[3], 'no run with the table of round 23' if k not in rb else
                                            '; '.join('%s %s -> %s' % (c, rb[k][c], ra[k][c]) for c in COLS25 if rb[k][c] != ra[k][c])))
    control = len(ra) == len(ca) and len(rb) == len(cb) and csame == len(ca)
    dead = sum(int(r['dead_ends']) for r in new) + sum(int(r['dead_ends']) for r in ra.values()) + sum(int(r['dead_ends']) for r in rb.values())
    L = ['# A5: `LaBFAR_N` without faults, and the control of its table file (experiments_v32.py a5)', '',
         '`LaBFAR_N` is the main row with `-deft_lb exit near` and the rule-built table file (`near_diff.md`). Without faults every router has one nearest VL, and',
         'the table for uniform traffic selects that VL for every router, as an exit and as an entry (`near_diff.md`: 0 routers differ on the fault-free masks). So',
         'the row should make the runs of the main row. Checked on three sizes, uniform, hotspot and chipperm traffic, at 1.0 and 2.4 x Lsat, seeds 121 and 122:',
         '%d runs, each compared with the row `%s-p2` of `results_v25_confirm/eval_runs.csv` of the same scenario, load and seed in every column of the file except' % (len(js), MAIN),
         'the row name, as text (accepted throughput, mean latency, P99, injected and received packets, dead-end events, the VL counters and the counters of the',
         'selection).', '',
         '**%d / %d runs identical in every column.**' % (same, len(js)), '']
    if identical:
        L += ['So `LaBFAR_N` is not run without faults: in every fault-free cell the stored runs of the main row are its runs.', '']
    else:
        L += ['Not identical; the first differences:', ''] + ['* ' + d for d in diffs[:20]] + [
            '', 'So `LaBFAR_N` is run on the 27 fault-free cells (part n0, 2,430 runs) before Part N.', '']
    L += ['## The control of the table file on 3x3 and 4x4', '',
          'On 3x3 and 4x4 `lut_bias` is 0, the exit VL comes from `near` and the entry is late, so no selection of a table is read for a route (`DECISIONS.md`, (a) and',
          '(c)). The check: `LaBFAR_N` under hotspot on mask 1 of each of the four shares, on 3x3 and 4x4, at 1.0 and 2.4 x Lsat, seed 151, once with the rule-built',
          'file and once with the table of round 23 (`luts/v23`), compared in every column.', '',
          '**%d / %d pairs identical in every column.**' % (csame, len(ca)), '']
    if cdiffs:
        L += ['Different:', ''] + ['* ' + d for d in cdiffs[:20]] + ['']
    L += ['Dead-end events in the %d runs of this stage: %d.' % (len(js) + len(ca) + len(cb), dead)]
    wmd('a5_nolut.md', L)
    json.dump(dict(identical=identical, runs=len(js), same=same, first_difference=diffs[0] if diffs else None, control_pairs=len(ca), control_same=csame),
              open(A5_FILE, 'w'), indent=1)
    ok = len(new) == len(js) and dead == 0 and control
    if ok and not all(jkey(n) in have for n, _ in js):
        ok = merge_rows('tm_nolut_runs.csv', new)
    if ok:
        shutil.rmtree(out, ignore_errors=True)
        shutil.rmtree(raw('a5ctl'), ignore_errors=True)
    return ok                                     # a difference from the main row does not stop the round; a failed control or a dead end does


def a5_identical():
    return bool(json.load(open(A5_FILE))['identical'])


# =====================================================================================================================
# A1: reuse check
# =====================================================================================================================
REUSE_FILES = [      # (tag, per-run file, round)
    ('fgrid', os.path.join(X30.RES, 'fault_grid_runs.csv'), 30),
    ('frate', os.path.join(X26.RES, 'fault_rate_runs.csv'), 26),
    ('i7grid', os.path.join(X30.RES, 'ipos7_grid_runs.csv'), 30),
    ('i7', os.path.join(X29.RES, 'ipos7_runs.csv'), 29),
    ('beyond', os.path.join(X30.RES, 'beyond_runs.csv'), 30),
    ('tm', os.path.join(X31.RES, 'tm_eval_runs.csv'), 31),
]


def reuse_pick(path, rnd):
    """12 stored runs of a per-run file: four per size, the rows of the file in a shuffled list repeated to twelve entries."""
    rows = list(csv.DictReader(open(path)))
    by = {}
    for r in rows:
        by.setdefault((r['pattern'].split('-', 1)[0], r['variant']), []).append(r)
    variants = sorted({r['variant'] for r in rows})
    rnd.shuffle(variants)
    cyc = [variants[i % len(variants)] for i in range(12)]
    pick = []
    for k, z in enumerate(SIZES):
        for v in cyc[4 * k:4 * k + 4]:
            pick.append(rnd.choice(by[(z, v)]))
    return pick


def reuse_job(tag, r):
    z, p = r['pattern'].split('-', 1)
    assert r['variant'].endswith('-p2'), r['variant']
    row, m, rate, seed = r['variant'][:-3], r['mask'], float(r['rate']), int(r['seed'])
    E5.gen_tables(z, p, [rate])
    if tag == 'tm':
        return X31.job_t('u' + tag, z, row, p, m, rate, seed)
    return job('u' + tag, z, row, X30.row_args(z, row), 2, p, m, rate, seed)


def a1(nproc):
    bad31 = check_t31()
    if bad31:
        print('tables of round 31: %s' % bad31[:5])
        return False
    rnd = random.Random(REUSE_SEED)
    out = raw('reuse')
    parts = []
    for tag, path, rd in REUSE_FILES:
        pick = reuse_pick(path, rnd)
        parts.append((tag, path, rd, pick, [reuse_job(tag, r) for r in pick]))
    alljobs = [j for _, _, _, _, js in parts for j in js]
    assert len({n for n, _ in alljobs}) == len(alljobs)
    print('reuse jobs: %d' % len(alljobs), flush=True)
    run_jobs(alljobs, out, nproc=width(nproc), timeout=14400)
    L = ['# A1: stored runs of rounds 26 to 31 are reproduced (experiments_v32.py a1)', '',
         'Every new run of this round is put next to stored runs of the same cell, load and seed. So 12 stored runs of each of six per-run files are made again',
         'with `bin/noxim` as it is now (md5 %s), the row definitions of their round, the tables of round 23 as they are on disk (for `tm_eval_runs.csv`: the tables' % E19.md5(os.path.join(BIN, 'noxim')),
         'of round 31, whose md5 was compared with `tables_v31.json` first), and compared with the row of the file in every column, as text (accepted throughput,',
         'mean latency, P99, injected and received packets, dead-end events, the VL counters and the counters of the selection). The 12 runs of a file: four per',
         'size; the rows of the file in a list shuffled by `random.Random(%d)` and repeated to twelve entries, and within a (size, row) one stored run drawn by the' % REUSE_SEED,
         'same generator.', '',
         '| per-run file | runs made again | found in the file | identical in every column | rows | sizes |', '|---|---|---|---|---|---|']
    ok, total, same_all, diffs, listing = True, 0, 0, [], []
    for tag, path, rd, pick, js in parts:
        new = to_rows(out, [n for n, _ in js], 'reuse_' + tag)
        old = {rkey(r): r for r in pick}
        found = same = 0
        for r in new:
            o = old.get(rkey(r))
            if o is None:
                diffs.append('%s: %s %s %s %s s%s: not the run that was drawn' % ((os.path.basename(path),) + rkey(r)))
                continue
            found += 1
            d = [c for c in o if o[c] != r.get(c)]
            if d:
                diffs.append('%s: %s %s %s %s s%s: %s' % ((os.path.basename(path),) + rkey(r) + ('; '.join('%s %s -> %s' % (c, o[c], r.get(c)) for c in d[:8]),)))
            else:
                same += 1
        cnt = {}
        for r in pick:
            cnt[r['variant'][:-3]] = cnt.get(r['variant'][:-3], 0) + 1
        L.append('| round %d, `%s` | %d | %d | %d | %s | 4 per size |' % (rd, os.path.relpath(path, HERE).replace(os.sep, '/'), len(js), found, same,
                                                                     ', '.join('%s %d' % (k, cnt[k]) for k in sorted(cnt))))
        listing += ['* `%s`: ' % os.path.basename(path) + '; '.join('%s %s %s %s s%s' % (r['variant'][:-3], r['pattern'], r['mask'], r['rate'], r['seed']) for r in pick)]
        total += len(js)
        same_all += same
        ok = ok and len(new) == len(js) and same == len(js)
    L += ['', '**%d / %d runs identical in every column.**' % (same_all, total), '', 'The runs:', ''] + listing
    if diffs:
        L += ['', 'Different:', ''] + ['* ' + d for d in diffs[:80]]
    wmd('reuse_check.md', L)
    if ok:
        shutil.rmtree(out)
    return ok


# =====================================================================================================================
# A2: the tables for hotspot traffic of the 192 fault patterns
# =====================================================================================================================
def demand_path(z, p, m):
    """(path, rate): the traffic table of a fault cell at its Lsat load."""
    r = flad(z, p, m)[3]
    return os.path.join(HERE, E5.tdir(z), '%s_%.4f.txt' % (p, r)), r


def gen_cmd(z, p, m, out):
    """The generator call of round 31 (experiments_v31.gen_cmd), with the traffic table of the fault cell at its Lsat load."""
    cx, cy = E5.SIZES[z]
    return [sys.executable, X31.GEN, '--chiplets-x', str(cx), '--chiplets-y', str(cy), '--rho', E10.CH5[z]['DeFT'], '--fault-mask', m, '--entry-model', 'both',
            '--demand-table', demand_path(z, p, m)[0], '--traffic-profile-id', 'table-%s-time-averaged' % p, '--output', out]


def _gen32(arg):
    z, p, m = arg
    out = lut_hot(z, m) if p == 'hotspot' else lut_ctl(z, m)
    if os.path.exists(out):
        return arg, None
    tmp = out + '.tmp'
    t = time.time()
    subprocess.run(gen_cmd(z, p, m, tmp), check=True)
    os.replace(tmp, out)
    return arg, time.time() - t


def demand_of(z, path):
    """(out_w, in_w, pair_w, chip): the inter-chiplet demand of a traffic table, as experiments_v31.demand_of."""
    from pathlib import Path
    G = X31._G(z)
    chip = G.chiplet_id_for_router
    out_w, in_w, pair_w = {}, {}, {}
    for (s, d), r in G.read_demand_table(Path(path)).items():
        if r > 0 and chip(s) != chip(d):
            out_w[s] = out_w.get(s, 0) + r
            in_w[d] = in_w.get(d, 0) + r
            pair_w[(s, chip(d))] = pair_w.get((s, chip(d)), 0) + r
    return out_w, in_w, pair_w, chip


def diff_keys(z, U, T, dem):
    """Keys with demand whose selected VL differs between two tables: (exits, entries_by_destination, entries) and the keys with demand."""
    out_w, in_w, pair_w, chip = dem
    eu, et = exit_of(U, z), exit_of(T, z)
    return ([s for s in sorted(out_w) if eu[s] != et[s]], [d for d in sorted(in_w) if U[2][d] != T[2][d]], [k for k in sorted(pair_w) if U[1][k] != T[1][k]])


def a2(nproc):
    from multiprocessing import Pool
    gitignore()
    bad31 = check_t31()
    ctl = fcells(index=1)                                   # the control: mask 1 of every (size, share)
    todo = [(e['size'], 'hotspot', e['mask']) for e in fcells()] + [(e['size'], 'uniform', e['mask']) for e in ctl]
    for z, p, m in todo:
        E5.gen_tables(z, p, [demand_path(z, p, m)[1]])
    tf = os.path.join(LUTD, 'gen_seconds.json')
    secs = json.load(open(tf)) if os.path.exists(tf) else {}
    t = time.time()
    with Pool(min(nproc, len(todo))) as pool:
        for (z, p, m), s in pool.imap_unordered(_gen32, sorted(todo, key=lambda c: -SIZES.index(c[0])), chunksize=1):
            if s is not None:
                secs['%s__%s__%s' % (z, p, m)] = s
                json.dump(secs, open(tf, 'w'), indent=1)
                print('%s table %s %s %s: %.0f s' % (time.strftime('%H:%M:%S'), z, p, m, s), flush=True)
    print('tables: %d, %.0f s wall' % (len(todo), time.time() - t), flush=True)

    rec, checked_yaml = [], 0
    for e in fcells():
        z, m = e['size'], e['mask']
        G = X31._G(z)
        n, ncp = G.CHIPLET_ROUTER_COUNT, G.CHIPLET_COUNT
        U = X31.read_lut(X23.lut23(z, m))
        T = X31.read_lut(lut_hot(z, m))
        if z == '2x2' or e['index'] == 1:                   # the line parser against a YAML parser
            assert T == X31.read_lut_yaml(lut_hot(z, m)), ('parser', z, m)
            checked_yaml += 1
        path, rate = demand_path(z, 'hotspot', m)
        dem = demand_of(z, path)
        out_w, in_w, pair_w, chip = dem
        for tab in (U, T):
            assert len(tab[0]) == len(tab[1]) == n * (ncp - 1) and len(tab[2]) == n, (z, m)
        d_exit, d_ebd, d_ent = diff_keys(z, U, T, dem)
        eu, et = exit_of(U, z), exit_of(T, z)
        su, st_ = X31.shares(U, dem), X31.shares(T, dem)
        c = dict(size=z, rate=e['rate'], index=e['index'], mask=m, pattern='hotspot', demand_table=os.path.relpath(path, HERE).replace(os.sep, '/'), lsat_load=rate,
                 rho=E10.CH5[z]['DeFT'], seconds=secs.get('%s__hotspot__%s' % (z, m)), md5=E19.md5(lut_hot(z, m)),
                 exits_keys=len(out_w), exits_diff=len(d_exit), ebd_keys=len(in_w), ebd_diff=len(d_ebd), entries_keys=len(pair_w), entries_diff=len(d_ent),
                 exits_diff_all=sum(1 for s in range(n) if eu[s] != et[s]), ebd_diff_all=sum(1 for d in range(n) if U[2][d] != T[2][d]),
                 entries_diff_all=sum(1 for k in U[1] if U[1][k] != T[1][k]),
                 share_out=[su[0][0], st_[0][0]], share_in_P=[su[1][0], st_[1][0]], share_in_B=[su[2][0], st_[2][0]],
                 hot_share=[X31.hot_share(z, U, dem), X31.hot_share(z, T, dem)],
                 selected=dict(exits=''.join(str(et[s] % 4) for s in range(n)), entries_by_destination=''.join(str(T[2][d] % 4) for d in range(n)),
                               entries=''.join(str(T[1][k] % 4) for k in sorted(T[1]))))
        c['run_P'] = bool(c['exits_diff'] or c['ebd_diff'])
        c['run_B'] = bool(c['exits_diff'] or c['entries_diff'])
        c['run_L'] = bool(c['exits_diff'] or (z == '2x2' and c['ebd_diff']))
        rec.append(c)
        print('%s %-5s %2d %-20s exits %d/%d  ebd %d/%d  entries %d/%d' % (z, e['rate'], e['index'], m, c['exits_diff'], c['exits_keys'], c['ebd_diff'], c['ebd_keys'],
                                                                          c['entries_diff'], c['entries_keys']), flush=True)
    crec, cbad = [], []
    for e in ctl:
        z, m = e['size'], e['mask']
        U = X31.read_lut(X23.lut23(z, m))
        T = X31.read_lut(lut_ctl(z, m))
        assert T == X31.read_lut_yaml(lut_ctl(z, m)), ('parser', z, m)
        path, rate = demand_path(z, 'uniform', m)
        dem = demand_of(z, path)
        d_exit, d_ebd, d_ent = diff_keys(z, U, T, dem)
        cx, cy = E5.SIZES[z]
        n = 16 * cx * cy
        c = dict(size=z, rate=e['rate'], index=e['index'], mask=m, pattern='uniform', demand_table=os.path.relpath(path, HERE).replace(os.sep, '/'), lsat_load=rate,
                 seconds=secs.get('%s__uniform__%s' % (z, m)), md5=E19.md5(lut_ctl(z, m)), md5_round23=E19.md5(X23.lut23(z, m)),
                 exits_keys=len(dem[0]), exits_diff=len(d_exit), ebd_keys=len(dem[1]), ebd_diff=len(d_ebd), entries_keys=len(dem[2]), entries_diff=len(d_ent),
                 all_keys_have_demand=bool(len(dem[0]) == n and len(dem[1]) == n and len(dem[2]) == len(U[1])))
        crec.append(c)
        if c['exits_diff'] or c['ebd_diff'] or c['entries_diff']:
            cbad.append('%s %s mask %d `%s`: exits %d, entries_by_destination %d, entries %d' % (z, e['rate'], e['index'], m, c['exits_diff'], c['ebd_diff'], c['entries_diff']))
        print('control %s %-5s %-20s exits %d/%d  ebd %d/%d  entries %d/%d' % (z, e['rate'], m, c['exits_diff'], c['exits_keys'], c['ebd_diff'], c['ebd_keys'],
                                                                             c['entries_diff'], c['entries_keys']), flush=True)
    regen = []
    if os.path.exists(TABLES):                              # a regeneration: are the tables the ones of the record?
        byk = {(c['size'], c['mask']): c for c in json.load(open(TABLES))['patterns']}
        for c in rec:
            o = byk.get((c['size'], c['mask']))
            if o and o['selected'] != c['selected']:
                regen.append('%s %s' % (c['size'], c['mask']))
            if o and c['seconds'] is None:
                c['seconds'] = o.get('seconds')
    json.dump(dict(note='patterns: one entry per table of luts_v32/lut_<size>_hotspot_<mask>.yaml, the table for hotspot traffic of a fault pattern of round 26. '
                        '*_keys: keys with demand; *_diff: keys with demand whose selected VL differs from the table of round 23 (luts/v23/lut_<size>_<mask>.yaml); '
                        '*_diff_all: the same over all keys. share_*: largest share of one VL in the inter-chiplet demand of its chiplet [table of round 23, table '
                        'for the traffic]. hot_share: the share of the entry VL of a hot router in the demand into its chiplet (DeFT_P), largest of the three hot '
                        'chiplets. selected: the slot (VL id mod 4) per key, in the order of the router id (exits: source router; entries_by_destination: '
                        'destination router; entries: source router, then destination chiplet). run_P / run_B / run_L: a selection that DeFT_P / DeFT_B / the '
                        'main row reads differs in a key with demand. control: the table generated from the uniform traffic table against the table of round 23. '
                        'round31: the cells of results_v31_review/tables_v31.json with run_L added.',
                   solver=X31.solver_info(), patterns=rec, control=crec, control_mismatches=cbad, round31_tables_wrong=bad31,
                   round31=[dict(size=c['size'], pattern=c['pattern'], mask=c['mask'], kind=c['kind'], scenario=c['scenario'], md5=c['md5'], exits_diff=c['exits_diff'],
                                 ebd_diff=c['ebd_diff'], entries_diff=c['entries_diff'], run_P=c['run_P'], run_B=c['run_B'], run_L=c['run_L']) for c in t31()]),
              open(TABLES, 'w'), indent=1)
    write_lut_diff(rec, crec, cbad, regen, bad31, checked_yaml)
    return not cbad and not regen and not bad31


def write_lut_diff(rec, crec, cbad, regen, bad31, checked_yaml):
    def pc(x):
        return '%.1f' % (100 * x)

    def rng(xs):
        return '%.1f (%d-%d)' % (sum(xs) / len(xs), min(xs), max(xs))
    L = ['# A2: the tables for hotspot traffic of the 192 fault patterns against the tables for uniform traffic (experiments_v32.py a2)', '',
         'One table per fault pattern of round 26 (`results_v26_faults/masks_v26.json`: three sizes, four faulty shares, 16 masks each): the generator call of round',
         '31 (`--rho` %s, `--fault-mask` of the pattern, `--entry-model both`) with `--demand-table` = the hotspot traffic' % ' / '.join('%s on %s' % (E10.CH5[z]['DeFT'], z) for z in SIZES),
         'table at the Lsat load of the pattern (the fourth of its nine loads in `results_v30_grid/load_points_v30.json`: the Lsat of `DeFT_P` with the table for',
         'uniform traffic under that mask). %d tables in `luts_v32/` (not in the repository; made again by `python3 experiments_v32.py a2` and checked against' % len(rec),
         '`tables_v32.json`, which has the selected VL of every key of every table and the md5 of each file). The table for uniform traffic is the file of round 23',
         'that the stored runs read (`luts/v23/lut_<size>_<mask>.yaml`; `reuse_check.md`). The three selections of a table and "key with demand" are those of round',
         '31 (`results_v31_review/lut_diff.md`). Under hotspot every router sends to and receives from other chiplets, so all keys of `exits` and',
         '`entries_by_destination` have demand.', '',
         '## The control: uniform traffic gives the table of round 23', '',
         'For mask 1 of every (size, share), the table generated by the same call from the *uniform* traffic table at the Lsat load of the pattern, against the table of',
         'round 23, in every key with demand (under uniform traffic every key has demand). `differ / keys with demand`.', '',
         '| size | share | mask | `exits` | `entries_by_destination` | `entries` | the two files |', '|---|---|---|---|---|---|---|']
    for c in crec:
        L.append('| %s | %s | `%s` | %d / %d | %d / %d | %d / %d | %s |' % (c['size'], c['rate'], c['mask'], c['exits_diff'], c['exits_keys'], c['ebd_diff'], c['ebd_keys'],
                                                                       c['entries_diff'], c['entries_keys'], 'same selected VL in every key' if not (c['exits_diff'] or c['ebd_diff'] or c['entries_diff']) else '**differ**'))
    L += ['', '**Patterns of the control in which a key differs: %d of %d.**' % (len(cbad), len(crec))]
    if cbad:
        L += ['', 'The round stops here:', ''] + ['* ' + b for b in cbad]
    L += ['', 'So under uniform traffic the table for the traffic is the table of round 23, and `DeFT_P_T`, `DeFT_B_T` and `LaBFAR_T` under uniform traffic are the stored',
          'rows `DeFT_P`, `DeFT_B` and the main row.', '',
          '## Hotspot: in how many patterns a table differs, and what is run', '',
          '`DeFT_P_T` is run on a pattern if `exits` or `entries_by_destination` differ in a key with demand, `DeFT_B_T` if `exits` or `entries` differ, `LaBFAR_T` if',
          '`exits` differ, or on 2x2 (where `lut_bias` is 2) `entries_by_destination` (`DECISIONS.md`, (a)). Elsewhere the row is the stored row and is not run.',
          'Patterns of 16 per (size, share); in brackets the mean number of keys with demand that differ, with the range.', '',
          '| size | share | `exits` differ | `entries_by_destination` differ | `entries` differ | `DeFT_P_T` run | `DeFT_B_T` run | `LaBFAR_T` run |', '|---|---|---|---|---|---|---|---|']
    tot = dict(P=0, B=0, L=0)
    for z in SIZES:
        for r in X26.RATES:
            cs = [c for c in rec if c['size'] == z and c['rate'] == X26.rate_name(r)]
            L.append('| %s | %s | %d [%s] | %d [%s] | %d [%s] | %d | %d | %d |' % (
                z, X26.rate_name(r), sum(1 for c in cs if c['exits_diff']), rng([c['exits_diff'] for c in cs]), sum(1 for c in cs if c['ebd_diff']), rng([c['ebd_diff'] for c in cs]),
                sum(1 for c in cs if c['entries_diff']), rng([c['entries_diff'] for c in cs]), sum(c['run_P'] for c in cs), sum(c['run_B'] for c in cs), sum(c['run_L'] for c in cs)))
            for k in tot:
                tot[k] += sum(c['run_' + k] for c in cs)
    L += ['', '`DeFT_P_T` is run on **%d** of the 192 patterns (%d runs), `LaBFAR_T` on **%d** (%d runs), `DeFT_B_T` on **%d** (%d runs): nine loads, two seeds.' % (
        tot['P'], 18 * tot['P'], tot['L'], 18 * tot['L'], tot['B'], 18 * tot['B']), '',
          '## How uneven the tables are under hotspot', '',
          'The share of the VL by which the packets of a hot router enter (`DeFT_P`: `entries_by_destination`) in the inter-chiplet demand into its chiplet, largest of',
          'the three hot chiplets; and the largest share of one VL over all chiplets, outgoing (`exits`) and incoming (`DeFT_P`, `DeFT_B`). Per cent, table for uniform',
          'traffic -> table for the traffic, mean over the 16 patterns of a (size, share).', '',
          '| size | share | VL of the hot router | outgoing (`exits`) | incoming, `DeFT_P` | incoming, `DeFT_B` |', '|---|---|---|---|---|---|']

    def two(cs, f):
        return '%s -> %s' % (pc(sum(c[f][0] for c in cs) / len(cs)), pc(sum(c[f][1] for c in cs) / len(cs)))
    for z in SIZES:
        for r in X26.RATES:
            cs = [c for c in rec if c['size'] == z and c['rate'] == X26.rate_name(r)]
            L.append('| %s | %s | %s | %s | %s | %s |' % (z, X26.rate_name(r), two(cs, 'hot_share'), two(cs, 'share_out'), two(cs, 'share_in_P'), two(cs, 'share_in_B')))
    L += ['', '## The tables of round 31 that this round reads', '',
          'Parts E, C and D and the north-mask runs of B2 read the 33 tables of round 31 (`results_v31_review/luts_v31/`) as they are on disk. Their md5 against',
          '`results_v31_review/tables_v31.json`: %s.' % ('**all 33 the same**' if not bad31 else '**wrong: ' + '; '.join(bad31) + '**'),
          '`LaBFAR_T` is another row than the main row in these cells of round 31 (a selection that it reads differs in a key with demand): ' + '; '.join(
              '%s %s (`exits` %d, `entries_by_destination` %d)' % (c['size'], c['scenario'], c['exits_diff'], c['ebd_diff']) for c in t31() if c['run_L']) + '.',
          '`DeFT_B_T` with the north VL of every chiplet faulty: ' + '; '.join('%s %s (`exits` %d, `entries` %d)' % (c['size'], c['scenario'], c['exits_diff'], c['entries_diff'])
                                                                           for c in t31() if c['run_B'] and c['kind'] == 'north') + '.', '',
          '## Per pattern', '',
          '`differ / keys with demand`.', '',
          '| size | share | no. | mask | `exits` | `entries_by_destination` | `entries` | `DeFT_P_T` | `DeFT_B_T` | `LaBFAR_T` | seconds |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for c in rec:
        L.append('| %s | %s | %d | `%s` | %d / %d | %d / %d | %d / %d | %s | %s | %s | %s |' % (
            c['size'], c['rate'], c['index'], c['mask'], c['exits_diff'], c['exits_keys'], c['ebd_diff'], c['ebd_keys'], c['entries_diff'], c['entries_keys'],
            'run' if c['run_P'] else '=', 'run' if c['run_B'] else '=', 'run' if c['run_L'] else '=', ('%.0f' % c['seconds']) if c['seconds'] is not None else 'n/a'))
    L += ['', '`=`: the row is the stored row on this pattern. Seconds of one generator call (one table, all its problems), several calls at a time on the PC; solver:',
          '%s. The line parser that reads the tables for this file was checked against a YAML parser on %d tables (every 2x2 table and mask 1 of' % (X31.solver_info(), checked_yaml),
          'every (size, share) on 3x3 and 4x4) and on the 12 tables of the control: the same selected VLs.']
    if regen:
        L += ['', '**Made again, these tables do not have the selected VLs of the record `tables_v32.json` that was there before:** ' + ', '.join(regen) + '.']
    wmd('lut_diff.md', L)


# =====================================================================================================================
# A3: drain tests
# =====================================================================================================================
def drain_cells(z):
    """[(kind, pattern, mask, Lsat load)]: 8 cells per size."""
    f, n = E5.FREE[z], E5.NORTH[z]
    cs = [('free', p, f, X31.ladder(z, p, f)['eval'][3]) for p in ('hotspot', 'chipperm', 'randperm')]
    cs.append(('north', 'hotspot', n, X31.ladder(z, 'hotspot', n)['eval'][3]))
    cs += [('pattern', 'hotspot', e['mask'], flad(z, 'hotspot', e['mask'])[3]) for e in fcells([z], index=1)]
    return cs


def table_of(row, z, kind, p, m):
    if row == 'LaBFAR_N':
        return lut_near(z, m)
    return lut_hot(z, m) if kind == 'pattern' else X31.lut31(z, p, m)


def drain_jobs():
    js = []
    for z in SIZES:
        over = E10.DRAIN_OVERSAT_2X2 if z == '2x2' else E10.DRAIN_OVERSAT
        allp = E10.DRAIN_ALLPAIRS_2X2 if z == '2x2' else E10.DRAIN_ALLPAIRS
        for kind, p, m, rate in drain_cells(z):
            E5.gen_tables(z, p, [rate])
            for row in NEW_ROWS:
                lut = table_of(row, z, kind, p, m)
                tail = E5.size_args(z) + row_args(z, row) + X23.pipe(2) + X24.TRNG
                a = common_args(1, m, traffic=E5.REL + '%s/%s_%.4f.txt' % (E5.tdir(z), p, rate), lut=lut) + tail + over
                js.append(('%s%.4f__%s-p2__%s-%s-%s__s1' % (p, rate, row, z, kind, m), a))
                a = common_args(1, m, hardcoded=E5.REL + '%s/allpairs_burst.txt' % E5.tdir(z), lut=lut) + tail + allp
                js.append(('allpairs-%s__%s-p2__%s-%s-%s__s1' % (p, row, z, kind, m), a))
    return js


def a3(nproc):
    js = drain_jobs()
    miss = [f for f in sorted({a[a.index('-deft_vl_lut') + 1] for _, a in js}) if not os.path.exists(f)]
    if miss:
        print('tables missing: %s' % miss[:5])
        return False
    print('drain jobs: %d' % len(js), flush=True)
    res = run_jobs(js, raw('drain'), nproc=width(nproc), timeout=14400)
    fails = E19.drain_report(res, os.path.join(RES, 'drain_v32.csv'))
    print('drain tests: %d, failures %d' % (len(js), fails), flush=True)
    if not fails:
        shutil.rmtree(raw('drain'))
    return not fails


# =====================================================================================================================
# The parts
# =====================================================================================================================
def ff_jobs(stage, cells_of, lut_of, loads_of=None):
    """Jobs of rows in cells of rounds 25 and 29 (ten seeds per cell). cells_of(sizes) -> [(row, size, pattern, mask)]."""
    def f(nseed=None, idx=range(9), sizes=SIZES, index=None):
        js = []
        for row, z, p, m in cells_of(sizes):
            lad = loads_of(z, p, m) if loads_of else X31.ladder(z, p, m)['eval']
            for i in idx:
                js += [job_new(stage, z, row, p, m, lad[i], s, lut_of(row, z, p, m)) for s in seeds_of(p)[:nseed]]
        return js
    return f


def pat_jobs(stage, rows, patterns, flag):
    """Jobs of rows on the 192 fault patterns (the two seeds of the stored rows). flag: only where the table of the row differs."""
    def f(nseed=None, idx=range(9), sizes=SIZES, index=None):
        js = []
        for e in fcells(sizes, index):
            z, m = e['size'], e['mask']
            for p in patterns:
                lad = flad(z, p, m)
                for row in rows:
                    if flag and not pcell(z, m)[READS[row]]:
                        continue
                    lut = lut_near(z, m) if row == 'LaBFAR_N' else lut_hot(z, m)
                    for i in idx:
                        js += [job_new(stage, z, row, p, m, lad[i], s, lut) for s in SEEDS_26[:nseed]]
        return js
    return f


def near_of(row, z, p, m):
    return lut_near(z, m)


def t31_of(row, z, p, m):
    return X31.lut31(z, p, m)


def beyond_of(z, p, m):
    return lp30()['beyond'][lkey(z, p, m)]['beyond']


def n0_cells(sizes):
    return [('LaBFAR_N', z, p, E5.FREE[z]) for z in sizes for p in PAT25 + PAT29]


def n1_cells(sizes):
    return [('LaBFAR_N', z, p, E5.NORTH[z]) for z in sizes for p in ('uniform', 'hotspot')]


def e_cells(sizes):
    return [('LaBFAR_T', z, p, m) for z, p, m in v31_cells('run_L', ('free', 'north'), sizes=sizes)]


def c_cells(sizes):
    return [('DeFT_P_T_i7', z, p, m) for z, p, m in v31_cells('run_P', ('free',), PAT25, sizes)] + \
           [('DeFT_B_T_i7', z, p, m) for z, p, m in v31_cells('run_B', ('free',), PAT25, sizes)]


def d_cells(sizes):
    return [('DeFT_P_T', z, p, m) for z, p, m in v31_cells('run_P', ('free',), sizes=sizes)] + \
           [('DeFT_B_T', z, p, m) for z, p, m in v31_cells('run_B', ('free',), sizes=sizes)] + \
           [('LaBFAR_T', z, p, m) for z, p, m in v31_cells('run_L', ('free',), sizes=sizes)]


def b2a_cells(sizes):
    return [('DeFT_B_T', z, p, m) for z, p, m in v31_cells('run_B', ('north',), sizes=sizes)]


PARTS = {      # part: (raw folder, per-run CSV, jobs, kind, text)
    'n0': ('nff', 'tm_nolut_runs.csv', ff_jobs('nff', n0_cells, near_of), 'ff', 'N0, `LaBFAR_N` on the 27 fault-free cells'),
    'n1': ('nnorth', 'tm_nolut_runs.csv', ff_jobs('nnorth', n1_cells, near_of), 'ff', 'N, `LaBFAR_N` with the north VLs faulty'),
    'n2': ('npat', 'tm_nolut_runs.csv', pat_jobs('npat', ['LaBFAR_N'], ('uniform', 'hotspot'), False), 'pat', 'N, `LaBFAR_N` on the 192 fault patterns'),
    'e': ('lt', 'tm_main_runs.csv', ff_jobs('lt', e_cells, t31_of), 'ff', 'E, `LaBFAR_T`'),
    'c': ('ti7', 'tm_ipos7_runs.csv', ff_jobs('ti7', c_cells, t31_of), 'ff', 'C, `DeFT_P_T_i7` and `DeFT_B_T_i7`'),
    'd': ('tbeyond', 'tm_beyond_runs.csv', ff_jobs('tbeyond', d_cells, t31_of, beyond_of), 'ff', 'D, 3.0 and 4.0 x Lsat'),
    'b1': ('tfault', 'tm_fault_runs.csv', pat_jobs('tfault', ['DeFT_P_T', 'LaBFAR_T'], ('hotspot',), True), 'pat', 'B1, `DeFT_P_T` and `LaBFAR_T` on the fault patterns'),
    'b2a': ('bnorth', 'tm_main_runs.csv', ff_jobs('bnorth', b2a_cells, t31_of), 'ff', 'B2, `DeFT_B_T` with the north VLs faulty'),
    'b2b': ('bfault', 'tm_fault_runs.csv', pat_jobs('bfault', ['DeFT_B_T'], ('hotspot',), True), 'pat', 'B2, `DeFT_B_T` on the fault patterns'),
}
IDX = {'d': (0, 1)}                               # the loads of a part (indices into its list of loads); every other part: the nine loads
TIMING_IDX = {'d': (0, 1)}                        # the loads of its timing set; every other part: 0.2, 1.2 and 2.4 x Lsat
CSVS = ['tm_nolut_runs.csv', 'tm_main_runs.csv', 'tm_ipos7_runs.csv', 'tm_beyond_runs.csv', 'tm_fault_runs.csv']


def order():
    """The parts in the order of work: N, E, C, D, B1, B2; n0 first if A5 found a difference."""
    return ([] if a5_identical() else ['n0']) + ['n1', 'n2', 'e', 'c', 'd', 'b1', 'b2a', 'b2b']


def part_jobs(part, **kw):
    return PARTS[part][2](idx=kw.pop('idx', IDX.get(part, range(9))), **kw)


def part_todo(part):
    """(all jobs, the jobs whose row is not in the per-run CSV yet)."""
    js = part_jobs(part)
    have = csv_keys(os.path.join(RES, PARTS[part][1]))
    return js, [j for j in js if jkey(j[0]) not in have]


def part_eval(part, nproc):
    rawf = PARTS[part][0]
    js, todo = part_todo(part)
    if not js:
        print('%s: no cell (the table of the row differs nowhere here)' % part)
        return True
    if not todo and not os.path.isdir(raw(rawf)):
        print('%s: done' % part)
        return True
    miss = sorted({a[a.index('-deft_vl_lut') + 1] for _, a in todo if not os.path.exists(a[a.index('-deft_vl_lut') + 1])})
    if miss:
        print('%s: tables missing: %s' % (part, miss[:5]))
        return False
    rates = {}
    for n, _ in todo:
        _, _, zp, _, rate, _ = n.split('__')
        rates.setdefault(tuple(zp.split('-', 1)), set()).add(float(rate))
    for (z, p), rs in rates.items():
        E5.gen_tables(z, p, sorted(rs))
    print('%s jobs: %d (%d of them not in the per-run file yet)' % (part, len(js), len(todo)), flush=True)
    t = time.time()
    miss = run_seg(todo, raw(rawf), nproc, 14400)
    if miss:                                       # once more: an output that cannot be read is removed and the run made again
        for n in miss:
            f = os.path.join(raw(rawf), n + '.json')
            if os.path.exists(f):
                os.remove(f)
        print('%s: %d runs without a readable output, made again' % (part, len(miss)), flush=True)
        miss = run_seg([j for j in todo if j[0] in set(miss)], raw(rawf), nproc, 14400)
    print('done in %.0f s; missing outputs: %d' % (time.time() - t, len(miss)), flush=True)
    return not miss


def part_check(part):
    js, todo = part_todo(part)
    if not todo:
        return True
    return E19.check_raw(raw(PARTS[part][0]), todo, 'eval')


def part_csv(part):
    rawf, fn = PARTS[part][0], PARTS[part][1]
    js, todo = part_todo(part)
    if not todo:
        shutil.rmtree(raw(rawf), ignore_errors=True)
        return True
    rows = to_rows(raw(rawf), [n for n, _ in todo], part)
    dead = sum(int(r['dead_ends']) for r in rows)
    want, have = {jkey(n) for n, _ in todo}, {rkey(r) for r in rows}
    extra = {os.path.basename(f)[:-5] for f in glob.glob(os.path.join(raw(rawf), '*.json'))} - {n for n, _ in js}
    print('%s: %d rows of %d; outputs that are not in the job list %d; dead-end events %d' % (part, len(want & have), len(todo), len(extra), dead), flush=True)
    ok = have == want and len(rows) == len(todo) and dead == 0 and not extra
    if ok:
        ok = merge_rows(fn, rows)
    if ok:
        shutil.rmtree(raw(rawf), ignore_errors=True)
    return ok


def status():
    for p in (['n0'] if os.path.exists(A5_FILE) and not a5_identical() else []) + ['n1', 'n2', 'e', 'c', 'd', 'b1', 'b2a', 'b2b']:
        rawf, fn = PARTS[p][0], PARTS[p][1]
        try:
            js = part_jobs(p)
        except Exception as e:
            print('%-4s the job list cannot be built yet (%s)' % (p, type(e).__name__))
            continue
        keys = csv_keys(os.path.join(RES, fn))
        have = {os.path.basename(f)[:-5] for f in glob.glob(os.path.join(raw(rawf), '*.json'))}
        incsv = sum(1 for n, _ in js if jkey(n) in keys)
        inraw = sum(1 for n, _ in js if n in have and jkey(n) not in keys)
        print('%-4s %5d runs: %5d in %s, %5d in the raw folder, %5d to run' % (p, len(js), incsv, fn, inraw, len(js) - incsv - inraw))


# =====================================================================================================================
# A4: timing runs
# =====================================================================================================================
def size_of(name):
    return name.split('__')[2].split('-')[0]


def count_by_size(names):
    c = {z: 0 for z in SIZES}
    for n in names:
        c[size_of(n)] += 1
    return c


def timing(nproc):
    """One timing set per (part, size): the runs of the part on that size at the loads 0.2, 1.2 and 2.4 x Lsat (Part D: its two loads) with the
    first seeds, as many as make the set at least as large as the number of processes; for the parts on the fault patterns: seed 151, masks 1
    and 2 of every share. One set after the other. The runs are runs of the design and are kept. Nothing of their results is read here."""
    nproc = width(nproc)
    os.makedirs(RAW, exist_ok=True)
    pf = os.path.join(RAW, 'timing_sets.json')
    T = json.load(open(pf)) if os.path.exists(pf) else {}
    parts = order()
    for p in parts:
        rawf, fn, jobs, kind, _ = PARTS[p]
        idx = TIMING_IDX.get(p, (0, 4, 8))
        for z in SIZES:
            if '%s_%s' % (p, z) in T:
                continue
            if kind == 'pat':
                js = jobs(nseed=1, idx=idx, sizes=[z], index=2)
            else:
                ncell = len(jobs(nseed=1, idx=idx[:1], sizes=[z]))
                js = jobs(nseed=min(10, -(-nproc // (len(idx) * ncell))), idx=idx, sizes=[z]) if ncell else []
            fresh = [j for j in js if not os.path.exists(os.path.join(raw(rawf), j[0] + '.json'))]
            if not js or len(fresh) < len(js):
                if js:
                    print('timing set %s %s: %d of %d runs exist already; no time is taken' % (p, z, len(js) - len(fresh), len(js)), flush=True)
                continue
            rates = {}
            for n, _ in js:
                rates.setdefault(n.split('__')[2].split('-', 1)[1], set()).add(float(n.split('__')[4]))
            for pt, rs in rates.items():
                E5.gen_tables(z, pt, sorted(rs))
            t = time.time()
            r = run_jobs(js, raw(rawf), nproc=nproc, timeout=14400)
            T['%s_%s' % (p, z)] = dict(seconds=time.time() - t, runs=len(js), missing=sum(1 for x in r.values() if x is None), nproc=nproc)
            json.dump(T, open(pf, 'w'), indent=1)
            print('%s timing set %s %s: %d runs, %.0f s' % (time.strftime('%H:%M:%S'), p, z, len(js), T['%s_%s' % (p, z)]['seconds']), flush=True)
    per = {k: v['seconds'] / v['runs'] for k, v in T.items()}
    H = {}
    for p in parts:
        c = count_by_size([n for n, _ in part_jobs(p)])
        known = [per['%s_%s' % (p, z)] for z in SIZES if '%s_%s' % (p, z) in per]
        H[p] = (sum(c[z] * per.get('%s_%s' % (p, z), 0.0) for z in SIZES) / 3600.0, sum(c.values()), c, bool(known) or not sum(c.values()))
    total_h, total_n = sum(h[0] for h in H.values()), sum(h[1] for h in H.values())
    json.dump(dict(nproc=nproc, timing=T, estimate_hours=total_h, runs=total_n, parts={p: dict(hours=H[p][0], runs=H[p][1], runs_by_size=H[p][2]) for p in parts}),
              open(EST, 'w'), indent=1)
    L = ['# Run-time estimate v32 (experiments_v32.py timing)', '',
         'Timing runs (runs of the designs, kept; nothing of their results was looked at), %d processes, one set after the other, no other job of this round next to a' % nproc,
         'set. One set per part and size: the runs of the part on that size at the loads 0.2, 1.2 and 2.4 x Lsat (Part D: its two loads, 3.0 and 4.0 x Lsat) with the',
         'first seeds of the cell, as many seeds as make the set at least as large as the number of processes; for the parts on the 192 fault patterns: seed 151 on',
         'masks 1 and 2 of every share. A part is estimated with the seconds per run of its own sets.', '',
         '| part (in the order of work) | size | timing runs | wall | per run |', '|---|---|---|---|---|']
    for p in parts:
        for z in SIZES:
            k = '%s_%s' % (p, z)
            if k in T:
                L.append('| %s | %s | %d (%d missing) | %.0f s | %.2f s |' % (PARTS[p][4], z, T[k]['runs'], T[k]['missing'], T[k]['seconds'], per[k]))
    L += ['', '| part (in the order of work) | runs (2x2 / 3x3 / 4x4) | estimate |', '|---|---|---|']
    for p in parts:
        L.append('| %s | %d (%s) | %s |' % (PARTS[p][4], H[p][1], ' / '.join(str(H[p][2][z]) for z in SIZES), ('%.2f h' % H[p][0]) if H[p][1] else 'no cell'))
    L += ['', 'Together **%.1f h** for %d runs (the timing runs are among them). `PROMPT.md` sets no budget in hours; all parts are run, in this order. If the run has to' % (total_h, total_n),
          'be cut, the last part (`DeFT_B_T` on the fault patterns) is what is left out, as `PROMPT.md` says, and the report says so.']
    wmd('runtime_estimate.md', L)
    return not any(v['missing'] for v in T.values())


if __name__ == '__main__':
    stage = sys.argv[1]
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 12
    os.makedirs(RES, exist_ok=True)
    os.makedirs(RAW, exist_ok=True)
    if stage == 'a0':
        sys.exit(0 if a0() else 1)
    elif stage == 'near_tables':
        sys.exit(0 if near_tables(nproc) else 1)
    elif stage == 'a5':
        sys.exit(0 if a5(nproc) else 1)
    elif stage == 'a1':
        sys.exit(0 if a1(nproc) else 1)
    elif stage == 'a2':
        sys.exit(0 if a2(nproc) else 1)
    elif stage == 'a3':
        sys.exit(0 if a3(nproc) else 1)
    elif stage == 'timing':
        sys.exit(0 if timing(nproc) else 1)
    elif stage == 'order':
        print(' '.join(order()))
    elif stage == 'status':
        status()
    elif '_' in stage and stage.rsplit('_', 1)[0] in PARTS and stage.rsplit('_', 1)[1] in ('eval', 'check', 'csv'):
        part, what = stage.rsplit('_', 1)
        fn = {'eval': lambda: part_eval(part, nproc), 'check': lambda: part_check(part), 'csv': lambda: part_csv(part)}[what]
        sys.exit(0 if fn() else 1)
    else:
        raise SystemExit(__doc__)
