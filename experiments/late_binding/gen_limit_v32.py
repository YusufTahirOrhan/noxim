"""v32, gate A2: the table for the traffic of one fault pattern, for a pattern on which the generator ends with "MILP failed".

The generator (other/deft_vl_lut_generator.py) solves the `entries` selection of a destination chiplet as a MILP when the chiplet has
more than 64 demand points (3x3 and 4x4) and gives the solver 3,600 s per chiplet. When the solver stops at that limit without a proof of
optimality, the generator ends with an error and writes no table. This script calls the same generator with the same arguments
(experiments_v32.gen_cmd) through its own main(), and changes one thing: a MILP that stops at the limit with a feasible assignment counts
as solved, so the table carries the best assignment that the solver found for that chiplet. Every MILP call is logged: seconds, status,
objective, bound and gap. If no call stops at the limit, the output is the file that the plain generator writes. The generator's file is
not changed, and the three selections are written by its code.

usage: python3 gen_limit_v32.py SIZE MASK [OUTPUT [LIMIT_SECONDS]]
  OUTPUT         default: results_v32_tables/luts_v32/lut_<size>_hotspot_<mask>.yaml; an existing file is not replaced
  LIMIT_SECONDS  default: the generator's own limit (3,600 s per MILP); another value is for a trial and is written into the record
-> the table, and results_v32_tables/tables_limit_v32.json (one entry per table made this way; only with the default OUTPUT)
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import experiments_v31 as X31  # noqa: E402
import experiments_v32 as X  # noqa: E402

RECORD = os.path.join(X.RES, 'tables_limit_v32.json')


def main(z, m, out=None, limit=None):
    import scipy.optimize as SO
    default_out = out is None
    out = out or X.lut_hot(z, m)
    if os.path.exists(out):
        print('%s exists; it is not replaced' % out)
        return 1
    orig = SO.milp
    calls = []

    def milp(c, **kw):
        if limit is not None:
            kw = dict(kw)
            kw['options'] = dict(kw.get('options') or {}, time_limit=float(limit))
        t = time.time()
        res = orig(c, **kw)
        gap, bound = res.get('mip_gap'), res.get('mip_dual_bound')
        rec = dict(call=len(calls) + 1, variables=int(len(c)), time_limit=float((kw.get('options') or {}).get('time_limit', 0)), seconds=round(time.time() - t, 1),
                   status=int(res.status), message=str(res.message), objective=None if res.fun is None else float(res.fun),
                   bound=None if bound is None else float(bound), gap=None if gap is None else float(gap), nodes=res.get('mip_node_count'), kept_at_limit=False)
        if not res.success and int(res.status) == 1 and res.x is not None:
            res['success'] = True                 # the one change: the best assignment found at the time limit is used
            rec['kept_at_limit'] = True
        calls.append(rec)
        print('%s MILP %d: %d variables, %.0f s, status %d (%s), objective %s, bound %s, gap %s%s' % (
            time.strftime('%H:%M:%S'), rec['call'], rec['variables'], rec['seconds'], rec['status'], rec['message'], rec['objective'], rec['bound'], rec['gap'],
            '; kept at the limit' if rec['kept_at_limit'] else ''), flush=True)
        return res

    SO.milp = milp
    G = X31._G(z)
    tmp = out + '.limit.tmp'
    argv = X.gen_cmd(z, 'hotspot', m, tmp)[2:]
    print('%s generator arguments: %s' % (time.strftime('%H:%M:%S'), ' '.join(argv)), flush=True)
    t = time.time()
    rc = G.main(argv)
    secs = time.time() - t
    if rc != 0 or not os.path.exists(tmp):
        print('the generator ended with %s' % rc)
        return 1
    if os.path.exists(out):
        print('%s exists now (another generation has ended); the file of this run stays in %s' % (out, tmp))
        return 1
    os.replace(tmp, out)
    kept = [c for c in calls if c['kept_at_limit']]
    print('%s table written in %.0f s: %d MILP calls, %d kept at the time limit' % (time.strftime('%H:%M:%S'), secs, len(calls), len(kept)), flush=True)
    if default_out:
        rec = json.load(open(RECORD)) if os.path.exists(RECORD) else {}
        rec['%s__hotspot__%s' % (z, m)] = dict(
            size=z, mask=m, pattern='hotspot', seconds=round(secs, 1), md5=X.E19.md5(out), solver=X31.solver_info(),
            note='MILP call k is the `entries` selection (destination_entry per source router) of destination chiplet k - 1; kept_at_limit: the solver stopped at '
                 'its time limit and the best assignment found is in the table; gap: the relative gap between that assignment and the bound, as the solver reports it',
            calls=calls, chiplets_kept_at_limit=[c['call'] - 1 for c in kept])
        json.dump(rec, open(RECORD, 'w'), indent=1)
    return 0


if __name__ == '__main__':
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None, sys.argv[4] if len(sys.argv) > 4 else None))
