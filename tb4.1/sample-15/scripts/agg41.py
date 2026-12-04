#!/usr/bin/env python3
"""Merge per-box summaries (tb41-NN-summary.jsonl in a directory) into one table and a trials file.
usage: agg41.py <dir-with-summaries> [--md] [--out trials.jsonl]
A cell's result is the final scored try (pass or fail) for that task and arm. Tries the rig decided (infra, error) are
listed separately and never scored. Cost is `est`: what the proxy booked, with whole-reservation bookings (responses that
arrived without usage) replaced by the usage the provider did report."""
import json, sys, glob, os, collections
from datetime import datetime

d = sys.argv[1]; md = '--md' in sys.argv
outp = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
ARMS = [('cc', 'opus-claude-code'), ('cp', 'opus-qm-cp'), ('base', 'opus-qm-base')]
# Arms that ran on a second box because the task's own box had no disk for them; decided before any result was known.
PREFER = {('coq-block-bound', 'opus-qm-cp'): '12', ('coq-block-bound', 'opus-qm-base'): '02', ('sglang-qwen-burst', 'opus-qm-base'): '14', ('sglang-qwen-burst', 'opus-claude-code'): '07'}
ORDER = ['html-js-filter', 'sound-change-cascade', 'telecom-entity-resolution', 'retro-console-soc', 'wal-recovery-ordering', 'vba-userform-port', 'batched-eval-parity',
         'layout-config-recreation2', 'coq-block-bound', 'ks-solver-cpp', 'fin-saccr-rwa', 'roy-polymorph-cn', 'sglang-qwen-burst', 'intrastat-meldung', 'cargo-flight-dispatch']
rows = []; totals = {}
for f in sorted(glob.glob(os.path.join(d, 'tb41-*-summary.jsonl'))):
    box = os.path.basename(f).split('-')[1]
    for l in open(f):
        if not l.strip(): continue
        r = json.loads(l); r['box'] = box
        if r['job'] == '__box_total__': totals[box] = r
        else: rows.append(r)
p = lambda s: datetime.fromisoformat(s.replace('Z', '+00:00'))
by = {}; infra = []
for r in rows:
    cell = r['job'].split('__')[0]; task = r.get('task') or r['job'].split('__')[2]; r['task'] = task; r['cell'] = cell
    r['cost'] = r.get('est', r.get('usd', 0)) or 0
    r['agent_min'] = round((p(r['agent_finished']) - p(r['agent_started'])).total_seconds() / 60, 1) if r.get('agent_started') and r.get('agent_finished') else None
    if cell == 'oracle': continue
    if r['outcome'] in ('pass', 'fail'):
        want = PREFER.get((task, cell))
        if want and r['box'] != want: r['outcome_note'] = 'superseded by box ' + want; infra.append(r); continue
        if (task, cell) in by: print('DUPLICATE', task, cell, by[(task, cell)]['box'], r['box'], file=sys.stderr)
        by[(task, cell)] = r
    else: infra.append(r)
tot = {c: dict(n=0, p=0, usd=0.0, mins=0.0, out=0, calls=0) for _, c in ARMS}
lines = []
for i, task in enumerate(ORDER, 1):
    cells = []
    for short, c in ARMS:
        r = by.get((task, c))
        if not r: cells.append('pending'); continue
        t = tot[c]; t['n'] += 1; t['p'] += r['outcome'] == 'pass'; t['usd'] += r['cost']; t['out'] += r.get('out', 0) or 0; t['calls'] += r.get('calls', 0); t['mins'] += r['agent_min'] or 0
        cells.append('%s · %s · $%.2f' % ('**pass**' if r['outcome'] == 'pass' else 'fail', ('%.0fm' % r['agent_min']) if r['agent_min'] is not None else '?', r['cost']))
    lines.append((i, task, cells))
if md:
    print('| # | Task | Claude Code | QM coding-pack | QM baseline |'); print('|---|---|---|---|---|')
    for i, task, cells in lines: print('| %d | %s | %s |' % (i, task, ' | '.join(cells)))
    print('| | **Passed** | %s |' % ' | '.join('**%d/%d**' % (tot[c]['p'], tot[c]['n']) for _, c in ARMS))
    print('| | Agent time, total | %s |' % ' | '.join('%.0f min' % tot[c]['mins'] for _, c in ARMS))
    print('| | Model cost, scored trials | %s |' % ' | '.join('$%.2f' % tot[c]['usd'] for _, c in ARMS))
    print('| | Output tokens | %s |' % ' | '.join('{:,}'.format(tot[c]['out']) for _, c in ARMS))
else:
    for i, task, cells in lines: print('%2d %-28s %s' % (i, task, ' | '.join('%-26s' % c.replace('*', '') for c in cells)))
    for short, c in ARMS:
        t = tot[c]; print('%-5s %d/%d  agent %.0f min  $%.2f  out-tokens %d  calls %d' % (short, t['p'], t['n'], t['mins'], t['usd'], t['out'], t['calls']))
print()
print('tries not scored:', len(infra))
for r in infra: print('  box', r['box'], r['job'], r['outcome'], r.get('exc_type') or r.get('outcome_note') or '', '$%.2f' % r['cost'])
scored = sum(t['usd'] for t in tot.values())
allspend = sum(totals[b].get('est', 0) for b in totals) if totals else sum(r['cost'] for r in rows)
booked = sum(totals[b].get('usd', 0) for b in totals) if totals else sum(r.get('usd', 0) for r in rows)
print('cost: scored trials $%.2f; everything incl. tries not scored $%.2f (boxes with totals: %d); proxy booked $%.2f' % (scored, allspend, len(totals), booked))
if outp:
    keep = ('task', 'cell', 'box', 'job', 'trial', 'outcome', 'reward', 'exc_type', 'agent_started', 'agent_finished', 'agent_min', 'wall_min', 'calls', 'cost', 'usd', 'resv', 'inp', 'out', 'cached', 'bad', 'models', 'outcome_note')
    with open(outp, 'w') as f:
        for r in rows: f.write(json.dumps({k: r.get(k) for k in keep}) + '\n')
