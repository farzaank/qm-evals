import json, math, re, statistics as st, collections, sys
import os
HERE = os.path.dirname(os.path.abspath(__file__))
R = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..')
def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k/n; d = 1 + z*z/n; c = (p + z*z/(2*n))/d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return (round(100*(c-h),1), round(100*(c+h),1))
def med(x): return round(st.median(x), 1) if x else None

# ---- TB2.1 full set ----
ours = [json.loads(l) for l in open(f'{R}/tb2.1/coding-pack-ab/results/trials.jsonl')]
garry = {c: [json.loads(l) for l in open(f'{R}/tb2.1/coding-pack-ab/kit/garry/{c}-trials.jsonl')] for c in ('s06', 'q2')}
arms = []
def norm_ours(arm):
    out = []
    for r in ours:
        if r['arm'] != arm: continue
        out.append(dict(task=r['task'], attempt=r['attempt'], outcome=r['outcome'], usd=r.get('usd') or 0, minutes=r.get('agent_min')))
    return out
def norm_garry(c, stopmap):
    out = []
    for r in garry[c]:
        g, t = r['grade'], r['termination']
        oc = 'pass' if g == 'pass' else ('timeout' if t == 'timeout' else (stopmap if t == 'harness_error' else 'fail'))
        out.append(dict(task=r['task'], attempt=int(r['trial_id'].rsplit('/a', 1)[1]), outcome=oc, usd=r['usage']['usd'], minutes=r['wall_ms']/60000))
    return out
A = [
  dict(id='cc', name='Claude Code', version='2.1.312', family='claude-code', source="Garry Tan's g-harness-evals run (Nov 2026)", rows=norm_garry('s06', 'safety_stop')),
  dict(id='qm-pin', name='QM', version='77024e79 (Nov 27 pin)', family='qm', source="Garry Tan's g-harness-evals run (Nov 2026)", rows=norm_garry('q2', 'error')),
  dict(id='qm-base', name='QM', version='main 3a305695', family='qm', source='Our run, Dec 2 2026', rows=norm_ours('base')),
  dict(id='qm-cp', name='QM coding-pack', version='5efec128', family='qm', source='Our run, Dec 2 2026', rows=norm_ours('cp')),
]
# QM augmented: coding-pack trials with the PR #4238 reruns swapped in on the tasks that were rerun (projection, not a full run)
_r21 = [json.loads(l) for l in open(f'{R}/tb2.1/pr4238-reruns/trials.jsonl')]
_rerun_tasks = {r['task'] for r in _r21}
_aug = [r for r in norm_ours('cp') if r['task'] not in _rerun_tasks] + [dict(task=r['task'], attempt=r['attempt'], outcome=r['outcome'], usd=r.get('usd') or 0, minutes=r.get('agent_min')) for r in _r21]
A.append(dict(id='qm-aug', name='QM augmented', version='coding-pack + #4238 fixes', family='qm', projected=True,
              source='Projection: coding-pack trials, with #4238 reruns (3ee79303) swapped in on the 5 TB2.1 tasks and #4238 reruns (e03c8f66; fin-saccr-rwa from 3ee79303) on the 3 TB4.1 tasks it was rerun on', rows=_aug))
SAFETY = {'dna-assembly', 'dna-insert', 'feal-differential-cryptanalysis', 'feal-linear-cryptanalysis', 'protein-assembly'}
tasks = sorted({r['task'] for a in A for r in a['rows']})
for a in A:
    rows = a['rows']; n = len(rows); k = sum(r['outcome'] == 'pass' for r in rows)
    sub = [r for r in rows if r['task'] not in SAFETY]; k2 = sum(r['outcome'] == 'pass' for r in sub)
    spend = sum(r['usd'] for r in rows)
    oc = collections.Counter(r['outcome'] for r in rows)
    a['tb21'] = dict(n=n, k=k, rate=round(100*k/n, 1), ci=wilson(k, n), n47=len(sub), k47=k2, rate47=round(100*k2/len(sub), 1), ci47=wilson(k2, len(sub)),
                    spend=round(spend, 2), per_trial=round(spend/n, 3), per_solve=round(spend/k, 3), med_min=med([r['minutes'] for r in rows if r['minutes']]),
                    outcomes=dict(oc))
    per = collections.defaultdict(list)
    for r in sorted(rows, key=lambda r: r['attempt']): per[r['task']].append(r['outcome'])
    a['tb21_tasks'] = per
    cost = collections.defaultdict(float); mins = collections.defaultdict(list)
    for r in rows:
        cost[r['task']] += r['usd']
        if r['minutes']: mins[r['task']].append(r['minutes'])
    a['tb21_task_usd'] = {t: round(v/3, 2) for t, v in cost.items()}
    a['tb21_task_min'] = {t: med(v) for t, v in mins.items()}
    del a['rows']
# ---- TB4.1 sample (from the report table) ----
rep = open(f'{R}/tb4.1/sample-15/report.md').read()
t41 = []
for m in re.finditer(r'^\| (\d+) \| ([\w-]+) \| (.+?) \| (.+?) \| (.+?) \|$', rep, re.M):
    cells = []
    for c in m.group(3, 4, 5):
        c = c.replace('*', '')
        mm = re.match(r'(pass|fail) · (\d+)m · \$([\d.]+)', c.strip())
        cells.append(dict(outcome=mm.group(1), minutes=int(mm.group(2)), usd=float(mm.group(3))))
    t41.append(dict(task=m.group(2), cc=cells[0], **{'qm-cp': cells[1], 'qm-base': cells[2]}))
for a in A:
    if a['id'] in ('cc', 'qm-cp', 'qm-base'):
        cs = [t[a['id']] for t in t41]; k = sum(c['outcome'] == 'pass' for c in cs)
        a['tb41'] = dict(n=len(cs), k=k, rate=round(100*k/len(cs), 1), ci=wilson(k, len(cs)), spend=round(sum(c['usd'] for c in cs), 2),
                         minutes=sum(c['minutes'] for c in cs))
# ---- #4238 targeted reruns ----
r21 = [json.loads(l) for l in open(f'{R}/tb2.1/pr4238-reruns/trials.jsonl')]
rr = collections.defaultdict(list)
for r in r21: rr[r['task']].append(r['outcome'])
rerun21 = dict(commit='3ee79303', tasks={t: v for t, v in rr.items()})
r41 = [json.loads(l) for l in open(f'{R}/tb4.1/pr4238-r2/trials.jsonl')]
rr = collections.defaultdict(list)
for r in r41: rr[r['task']].append(dict(outcome=r['outcome'], minutes=r['agent_min'], usd=r['cost_usd']))
rerun41 = dict(commit='e03c8f66', tasks=rr)
r41a = [json.loads(l) for l in open(f'{R}/tb4.1/pr4238-r1/trials.jsonl')]
rr = collections.defaultdict(list)
for r in r41a:
    if r.get('arm') != 'oracle' and r.get('final', True): rr[r['task']].append(dict(outcome=r['outcome'], minutes=r.get('agent_min') or r.get('wall_min'), usd=r.get('usd') or r.get('cost_usd')))
rerun41a = dict(commit='3ee79303', tasks={
  'fin-saccr-rwa': [dict(outcome='pass', minutes=10.5, usd=1.10), dict(outcome='pass', minutes=10.1, usd=1.58)],
  'retro-console-soc': [dict(outcome='pass', minutes=177, usd=31.40), dict(outcome='pass', minutes=193, usd=52.09)],
  'intrastat-meldung': [dict(outcome='pass', minutes=11.1, usd=2.35), dict(outcome='fail', minutes=6.5, usd=2.71)]})
aug = next(a for a in A if a['id'] == 'qm-aug')
_k = 0; _spend = 0; _min = 0; aug_t41 = {}
for t in t41:
    runs = rerun41['tasks'].get(t['task']) or rerun41a['tasks'].get(t['task'])
    if runs:
        frac_ = sum(r['outcome'] == 'pass' for r in runs) / len(runs); u = sum(r['usd'] for r in runs) / len(runs); m = sum(r['minutes'] for r in runs) / len(runs)
        aug_t41[t['task']] = dict(outcome='pass' if frac_ == 1 else ('fail' if frac_ == 0 else 'mixed'), minutes=m, usd=u, runs=len(runs), passes=sum(r['outcome'] == 'pass' for r in runs))
    else:
        c = t['qm-cp']; frac_ = 1.0 if c['outcome'] == 'pass' else 0.0; u = c['usd']; m = c['minutes']; aug_t41[t['task']] = dict(c)
    _k += frac_; _spend += u; _min += m
for t in t41: t['qm-aug'] = aug_t41[t['task']]
aug['tb41'] = dict(n=15, k=round(_k, 2), rate=round(100*_k/15, 1), ci=wilson(_k, 15), spend=round(_spend, 2), minutes=round(_min))
# ---- TB4.1 sample 2: Claude Code vs QM #4238 (measured) ----
s2 = [json.loads(l) for l in open(f'{R}/tb4.1/sample-2/trials.jsonl')]
s2t = {}
for r in s2: s2t.setdefault(r['task'], {})[r['arm']] = dict(outcome=r['outcome'], minutes=r['wall_min'], usd=r['usd'], error=r['error'])
s2rows = []
for arm, nm, ver in (('cc', 'Claude Code', '2.1.312'), ('new4', 'QM #4238', '40412d70')):
    cs = [t[arm] for t in s2t.values()]; k = sum(c['outcome'] == 'pass' for c in cs); n = len(cs)
    s2rows.append(dict(id=arm, name=nm, version=ver, n=n, k=k, rate=round(100*k/n, 1), ci=wilson(k, n), spend=round(sum(c['usd'] for c in cs), 2),
                       minutes=round(sum(c['minutes'] for c in cs)), errors=sum(c['outcome'] == 'error' for c in cs)))
sample2 = dict(rows=s2rows, tasks=[dict(task=t, cc=v['cc'], new4=v['new4']) for t, v in sorted(s2t.items())])
json.dump(dict(sample2=sample2, agents=A, tb21_tasks=tasks, safety_tasks=sorted(SAFETY), tb41=t41, rerun21=rerun21, rerun41=rerun41, rerun41a=rerun41a), open(os.path.join(HERE, 'public', 'data.json'), 'w'), indent=1)
for a in A: print(a['id'], a['tb21'], a.get('tb41'))
print(rerun21); print(dict(rerun41a['tasks'])); print(dict(rerun41['tasks']))
