#!/usr/bin/env python3
"""Aggregate the coding-pack A/B: all.jsonl (one line per finished trial, from collect.py on every box) -> report.md + trials.jsonl."""
import json, sys, collections, statistics, random, math, os
from datetime import datetime
src, kit, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
rows = [json.loads(l) for l in open(src) if l.strip()]
meta = json.load(open(kit + '/tasks-meta.json')); tasks = [m['task'] for m in meta]
def ts(s): return datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp() if s else None
for r in rows:
    a, b = ts(r.get('agent_started')), ts(r.get('agent_finished')); r['agent_min'] = (b - a) / 60 if a and b else None
    a, b = ts(r.get('t_started')), ts(r.get('t_finished')); r['trial_min'] = (b - a) / 60 if a and b else None
    r['pass'] = r['outcome'] == 'pass'
by = {(r['arm'], r['task'], r['attempt']): r for r in rows}
dup = len(rows) - len(by)
assert dup == 0, f'{dup} duplicate (arm, task, attempt) rows'
invalid = [json.loads(l) for l in open(sys.argv[4]) if l.strip()] if len(sys.argv) > 4 and os.path.exists(sys.argv[4]) else []
ARMS = [('base', 'QM main `3a305695` (base)'), ('cp', 'QM `farzaan/coding-pack` `5efec128`')]
def garry(f):
    g = collections.defaultdict(list)
    for l in open(f):
        j = json.loads(l); g[j['task']].append(j)
    return g
gq = garry(kit + '/garry/q2-trials.jsonl'); gc = garry(kit + '/garry/s06-trials.jsonl')
random.seed(20261201)
def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)
def binom_two_sided(k, n):
    if n == 0: return 1.0
    pk = lambda i: math.comb(n, i) / 2 ** n
    return min(1.0, sum(pk(i) for i in range(n + 1) if pk(i) <= pk(k) + 1e-12))
def boot_ci(per_task, B=20000):
    ks = list(per_task); out = []
    for _ in range(B):
        s = [per_task[random.choice(ks)] for _ in ks]; out.append(sum(s) / len(s))
    out.sort(); return out[int(.025 * B)], out[int(.975 * B)]
def signflip_p(d, B=50000):
    obs = abs(sum(d)); nz = [x for x in d if x != 0]
    if not nz: return 1.0
    hit = sum(1 for _ in range(B) if abs(sum(x if random.random() < .5 else -x for x in nz)) >= obs - 1e-12)
    return hit / B
L = []; P = L.append
n_expected = len(tasks) * 3
P('# QM coding-pack vs base on Garry\'s full Terminal-Bench 2.1 set (Opus 5.5, effort high, adaptive thinking)\n')
_pp = [(by[('cp', t, i)], by[('base', t, i)]) for t in tasks for i in (1, 2, 3) if ('cp', t, i) in by and ('base', t, i) in by]
_same = [(c, b) for c, b in _pp if c['box'] == b['box']]; _near = [1 for c, b in _same if abs(ts(c['t_started']) - ts(b['t_started'])) <= 300]
PAIRING = f"{len(_same)} of {len(_pp)} (task, attempt) pairs ran both arms on the same machine, {len(_near)} of them starting within five minutes of each other; the other {len(_pp) - len(_same)} were split when a spoiled trial was rerun or handed to an idle machine"
P(f'{len(tasks)} tasks x 3 attempts per arm, both arms queued together so load and time of day are matched: {PAIRING}.\n')
P('## Headline\n')
P('| arm | trials | pass | pass rate (95% Wilson) | fail | safety stop | agent timeout | error | spend | $/solve | mean $/trial | median agent min |')
P('|---|---|---|---|---|---|---|---|---|---|---|---|')
S = {}
for a, name in ARMS:
    rs = [r for r in rows if r['arm'] == a]; n = len(rs); k = sum(r['pass'] for r in rs); c = collections.Counter(r['outcome'] for r in rs)
    usd = sum(r['usd'] for r in rs); lo, hi = wilson(k, n); am = [r['agent_min'] for r in rs if r['agent_min'] is not None]
    S[a] = dict(n=n, k=k, usd=usd, c=c)
    P(f"| {name} | {n} | {k} | {100*k/max(n,1):.1f}% ({100*lo:.0f}–{100*hi:.0f}) | {c['fail']} | {c['safety_stop']} | {c['timeout']} | {c['error']} | ${usd:.2f} | ${usd/max(k,1):.2f} | ${usd/max(n,1):.2f} | {statistics.median(am) if am else 0:.1f} |")
for nm, g in (('Garry: QM pin `77024e79` (q2, 27–28 Nov)', gq), ('Garry: Claude Code 2.1.312 (s06)', gc)):
    al = [x for t in tasks for x in g[t]]; k = sum(x['grade'] == 'pass' for x in al); usd = sum(x['usage']['usd'] for x in al); lo, hi = wilson(k, len(al))
    P(f"| {nm} | {len(al)} | {k} | {100*k/len(al):.1f}% ({100*lo:.0f}–{100*hi:.0f}) | | | | | ${usd:.2f} | ${usd/k:.2f} | ${usd/len(al):.2f} | {statistics.median([x['wall_ms']/60000 for x in al]):.1f} |")
P('')
blocked = [t for t in tasks if all(by[(a, t, i)]['outcome'] == 'safety_stop' for a, _ in ARMS for i in (1, 2, 3) if (a, t, i) in by)]
if blocked:
    ok = lambda a: [r for r in rows if r['arm'] == a and r['task'] not in blocked]
    P(f"{len(blocked)} tasks ({', '.join(blocked)}) were stopped by a model refusal or the cyber safeguard on every trial in both arms, so neither arm could score on them. On the other {len(tasks)-len(blocked)} tasks: base {sum(r['pass'] for r in ok('base'))}/{len(ok('base'))}, coding-pack {sum(r['pass'] for r in ok('cp'))}/{len(ok('cp'))}.\n")
missing = [(a, t, i) for a, _ in ARMS for t in tasks for i in (1, 2, 3) if (a, t, i) not in by]
if missing: P(f'**Incomplete: {len(missing)} of {2*n_expected} trials missing** ({", ".join(f"{a}:{t}#{i}" for a,t,i in missing[:12])}{"…" if len(missing)>12 else ""}).\n')
# paired
pairs = [(by[('cp', t, i)], by[('base', t, i)]) for t in tasks for i in (1, 2, 3) if ('cp', t, i) in by and ('base', t, i) in by]
bb = sum(1 for c, b in pairs if c['pass'] and b['pass']); cc = sum(1 for c, b in pairs if c['pass'] and not b['pass'])
bo = sum(1 for c, b in pairs if not c['pass'] and b['pass']); nn = sum(1 for c, b in pairs if not c['pass'] and not b['pass'])
dt = {t: (sum(by[('cp', t, i)]['pass'] for i in (1, 2, 3) if ('cp', t, i) in by) - sum(by[('base', t, i)]['pass'] for i in (1, 2, 3) if ('base', t, i) in by)) / 3 for t in tasks}
lo, hi = boot_ci(dt); pt = signflip_p(list(dt.values()))
P('## Is there a difference?\n')
P(f'- Paired trials ({len(pairs)}): both pass {bb}, coding-pack only {cc}, base only {bo}, neither {nn}.')
P(f'- McNemar exact test on the {cc+bo} discordant pairs: p = {binom_two_sided(cc, cc+bo):.2f}.')
P(f'- Pass-rate difference (coding-pack − base): {100*sum(dt.values())/len(dt):+.1f} points; 95% CI from resampling tasks {100*lo:+.1f} to {100*hi:+.1f}; task-level sign-flip permutation p = {pt:.2f}.')
better = [t for t in tasks if dt[t] > 0]; worse = [t for t in tasks if dt[t] < 0]
P(f'- Tasks where coding-pack scored higher: {len(better)}; lower: {len(worse)}; same: {len(tasks)-len(better)-len(worse)}.')
# cost/time paired
def paired(field, cond=lambda c, b: True):
    d = collections.defaultdict(list)
    for c, b in pairs:
        if c.get(field) is not None and b.get(field) is not None and cond(c, b): d[c['task']].append(c[field] - b[field])
    return {t: sum(v) / len(v) for t, v in d.items()}
for field, label, unit in (('usd', 'Cost per trial', '$'), ('agent_min', 'Agent time per trial', ' min')):
    d = paired(field)
    if d:
        lo, hi = boot_ci(d); m = sum(d.values()) / len(d)
        d2 = paired(field, lambda c, b: c['pass'] and b['pass']); m2 = sum(d2.values()) / max(len(d2), 1)
        fmt = (lambda x: f'{"+" if x>=0 else "−"}${abs(x):.2f}') if unit == '$' else (lambda x: f'{x:+.1f}{unit}')
        P(f'- {label}, coding-pack − base (mean of per-task means): {fmt(m)} (95% CI {fmt(lo)} to {fmt(hi)}); on pairs both solved: {fmt(m2)}.')
P('')
# code tool
cp = [r for r in rows if r['arm'] == 'cp']; used = [r for r in cp if (r.get('tools') or {}).get('code')]
P('## The `code` tool\n')
P(f"- Offered in {sum(1 for r in cp if r.get('code_offered'))} of {len(cp)} coding-pack trials and {sum(1 for r in rows if r['arm']=='base' and r.get('code_offered'))} base trials.")
P(f"- Called in {len(used)} coding-pack trials ({sum(r['tools']['code'] for r in used)} calls) across {len({r['task'] for r in used})} tasks; {sum(r['pass'] for r in used)} of those trials passed.")
if used:
    ct = collections.defaultdict(list)
    for r in used: ct[r['task']].append(r)
    P('\n| task | trials using `code` | calls | coding-pack | base |'); P('|---|---|---|---|---|')
    for t, v in sorted(ct.items(), key=lambda kv: -sum(r['tools']['code'] for r in kv[1])):
        P(f"| {t} | {len(v)}/3 | {sum(r['tools']['code'] for r in v)} | {sum(by[('cp',t,i)]['pass'] for i in (1,2,3) if ('cp',t,i) in by)}/3 | {sum(by[('base',t,i)]['pass'] for i in (1,2,3) if ('base',t,i) in by)}/3 |")
P('')
tc = {a: collections.Counter() for a, _ in ARMS}
for r in rows:
    for k, v in (r.get('tools') or {}).items(): tc[r['arm']][k] += v
names = sorted(set(tc['cp']) | set(tc['base']), key=lambda k: -(tc['cp'][k] + tc['base'][k]))[:10]
P('Tool calls per trial (mean): ' + '; '.join(f"`{k}` base {tc['base'][k]/max(S['base']['n'],1):.1f} / coding-pack {tc['cp'][k]/max(S['cp']['n'],1):.1f}" for k in names) + '.\n')
# per task
sym = {'pass': '✅', 'fail': '❌', 'safety_stop': '🛑', 'timeout': '⏱', 'error': '⚠️'}
P('## Per task\n')
P('✅ pass, ❌ fail, 🛑 model refusal or cyber-safeguard stop, ⏱ agent timeout, ⚠️ harness error. Attempts 1–3 in order.\n')
P('| task | base | coding-pack | Δ | base $ | coding-pack $ | Garry QM pin | Garry CC |'); P('|---|---|---|---|---|---|---|---|')
def cell(a, t): return ''.join(sym.get(by[(a, t, i)]['outcome'], '?') if (a, t, i) in by else '·' for i in (1, 2, 3))
def usd(a, t):
    v = [by[(a, t, i)]['usd'] for i in (1, 2, 3) if (a, t, i) in by]; return f'{sum(v)/len(v):.2f}' if v else ''
for t in sorted(tasks, key=lambda t: (-abs(dt[t]), t)):
    d = round(dt[t] * 3); P(f"| {t} | {cell('base', t)} | {cell('cp', t)} | {'' if d == 0 else f'{d:+d}'} | {usd('base', t)} | {usd('cp', t)} | {sum(x['grade']=='pass' for x in gq[t])}/3 | {sum(x['grade']=='pass' for x in gc[t])}/3 |")
P('')
errs = [r for r in rows if r['outcome'] in ('error', 'timeout', 'safety_stop')]
if errs:
    P('## Stops and errors\n')
    ec = collections.Counter((r['arm'], r['outcome'], r['task']) for r in errs)
    for o in ('safety_stop', 'timeout', 'error'):
        for a, _ in ARMS:
            ts_ = sorted((t, n) for (aa, oo, t), n in ec.items() if aa == a and oo == o)
            if ts_: P(f"- {o} / {a}: " + ', '.join(f'{t} ×{n}' for t, n in ts_))
    P('')
if invalid:
    P('## Runs set aside and repeated\n')
    P(f'{len(invalid)} trial runs were decided by the rig rather than the agent, were set aside, and the trial was run again. None of them is counted above.\n')
    def why_of(r):
        w = r.get('invalid') or '?'
        return "the rig's per-machine spending cap refused the model calls, after a burst of upstream 503s had used it up" if w == 'harness error' and 'budget' in (r.get('exc') or '') else w
    ic = collections.Counter((why_of(r), r['arm']) for r in invalid)
    for why in sorted({w for w, _ in ic}): P(f"- {why}: base {ic[(why, 'base')]}, coding-pack {ic[(why, 'cp')]}")
    P('')
P('## How it was run\n')
P('- Model `claude-opus-5-5` through the YC model gateway, effort high, adaptive thinking, for both arms.')
P('- Garry\'s rig from `garrytan/g-harness-evals`: Harbor 0.24.0, Terminal-Bench 2.1 at `d49e28f1`, his QM agent adapter, metering proxy, task timeouts and egress blocklist. Only the QM commit differs between arms: `5efec128` (`farzaan/coding-pack`) against its parent on main, `3a305695`.')
P('- 10 E2B machines (8 CPU, 8 GB, 20 GB disk), one Harbor job per trial, at most 6 trials per machine.')
P('- Spend is the metered cost of completed model calls. Calls cut off mid-stream are charged a full reservation by the metering proxy; that is not real spend and is left out.')
cut = {a: sum(r.get('interrupted') or 0 for r in rows if r['arm'] == a) for a, _ in ARMS}
P(f"- {cut['base'] + cut['cp']} model calls inside counted trials were cut off mid-stream or failed upstream (base {cut['base']}, coding-pack {cut['cp']}); QM retried and the trials carried on. No failed trial whose last model call was cut off is counted.")
import glob as _g
allin = 0.0
for f in _g.glob(outdir + '/boxes/box-*/proxy-usage.ndjson'):
    for l in open(f):
        try: j = json.loads(l)
        except Exception: continue
        if j.get('status') == 200 and not j.get('charged_reservation'): allin += j.get('actual_usd') or 0
t0 = min(ts(r['t_started']) for r in rows); t1 = max(ts(r['t_finished']) for r in rows)
P(f"- Wall time {(t1 - t0) / 3600:.1f} h. Model spend for everything, including the runs set aside: ${allin:.2f}.")
P('- Garry\'s rows are his published runs (direct API, his machines, an older QM pin for q2), shown for reference rather than as a controlled comparison.')
P('')
open(outdir + '/report.md', 'w').write('\n'.join(L) + '\n')
keep = ('box', 'task', 'arm', 'attempt', 'try_', 'job', 'trial', 'outcome', 'reward', 'exc_type', 'exc', 't_started', 't_finished', 'agent_min', 'trial_min', 'usd', 'opus_usd', 'reqs', 'opus_reqs', 'non200', 'charged_reservation', 'in_tok', 'out_tok', 'cached_tok', 'tools', 'code_offered')
with open(outdir + '/trials.jsonl', 'w') as f:
    for r in sorted(rows, key=lambda r: (tasks.index(r['task']), r['attempt'], r['arm'])): f.write(json.dumps({k: r.get(k) for k in keep}) + '\n')
print('\n'.join(L))
