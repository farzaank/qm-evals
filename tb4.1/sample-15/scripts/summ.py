#!/usr/bin/env python3
"""Summarise this box's trials as JSON lines: one per recorded result (every try, final or not) plus one per trial still
running, each joined to what the metering proxy saw for that trial (calls, spend, tokens, refusals, upstream errors).
usd is what the proxy booked; when a response arrived without usage the proxy books the whole reservation, so est replaces
those bookings with the usage the provider did report (resv counts them)."""
import json, os, sys, time, collections
from pathlib import Path

OUT = Path.home() / 'workspace/t41'
box = sys.argv[1] if len(sys.argv) > 1 else '?'
use = collections.defaultdict(lambda: dict(calls=0, usd=0.0, est=0.0, resv=0, inp=0, out=0, cached=0, bad=collections.Counter(), stops=collections.Counter(), models=collections.Counter(), first=None, last=None))
p = OUT / 'proxy-usage.ndjson'
if p.exists():
    for l in open(p):
        try: j = json.loads(l)
        except Exception: continue
        u = use[j.get('key')]
        u['calls'] += 1; u['usd'] += j.get('actual_usd') or 0; u['est'] += (j.get('reported_usd') or 0) if j.get('charged_reservation') else (j.get('actual_usd') or 0); u['resv'] += 1 if j.get('charged_reservation') else 0; u['inp'] += j.get('input_tokens') or 0; u['out'] += j.get('output_tokens') or 0; u['cached'] += j.get('cached_tokens') or 0
        u['models'][j.get('model')] += 1; u['stops'][str(j.get('finish_reason') or j.get('stop_reason'))] += 1
        if j.get('status') != 200 or j.get('outcome') != 'forwarded': u['bad'][f"{j.get('outcome')}:{j.get('status')}"] += 1
        u['first'] = u['first'] or j.get('at'); u['last'] = j.get('at')
def usage(trial):
    u = use.get(trial)
    if not u: return dict(calls=0, usd=0.0, est=0.0, resv=0)
    return dict(calls=u['calls'], usd=round(u['usd'], 4), est=round(u['est'], 4), resv=u['resv'], inp=u['inp'], out=u['out'], cached=u['cached'], bad=dict(u['bad']), stops=dict(u['stops']), models=dict(u['models']), first=u['first'], last=u['last'])
rows = [json.loads(l) for l in open(OUT / 'results.jsonl')] if (OUT / 'results.jsonl').exists() else []
seen = set()
for r in rows:
    seen.add(r.get('trial'))
    keep = {k: r.get(k) for k in ('box', 'task', 'arm', 'attempt', 'try_', 'job', 'trial', 'outcome', 'final', 'reward', 'rewards', 'exc_type', 'agent_started', 'agent_finished', 'verifier_started', 'verifier_finished', 'min_memavail_gb', 'max_swap_gb', 'oom_host', 'oom_cgroup', 'disk_free_gb')}
    keep['exc'] = (r.get('exc') or '')[:300]; keep['wall_min'] = round((r['ended'] - r['started']) / 60, 1); keep.update(usage(r.get('trial')))
    print(json.dumps(keep))
jobs = OUT / 'run/jobs'
for d in sorted(jobs.glob('*/*/')) if jobs.exists() else []:
    if d.name in seen or not d.is_dir() or (d / 'result.json').exists(): continue
    print(json.dumps(dict(box=box, job=d.parent.name, trial=d.name, outcome='running', wall_min=round((time.time() - d.stat().st_ctime) / 60, 1), **usage(d.name))))

print(json.dumps(dict(box=box, job='__box_total__', outcome='total', calls=sum(u['calls'] for u in use.values()), usd=round(sum(u['usd'] for u in use.values()), 4), est=round(sum(u['est'] for u in use.values()), 4), resv=sum(u['resv'] for u in use.values()), out=sum(u['out'] for u in use.values()))))
