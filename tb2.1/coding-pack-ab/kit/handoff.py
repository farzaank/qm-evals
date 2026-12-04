#!/usr/bin/env python3
"""Pause this box's scheduler (running trials finish; nothing new starts) and print the units it has not started,
so an idle box can run them."""
import json, os, sys, time
H = os.path.expanduser('~'); KIT = H + '/workspace/full-kit'; O = H + '/workspace/full'; box = sys.argv[1]
cap = json.load(open(O + '/capacity.json')) if os.path.exists(O + '/capacity.json') else {}
cap['pause'] = True; json.dump(cap, open(O + '/capacity.json', 'w'))
time.sleep(8)
st = json.load(open(O + '/status.json'))
assert st.get('finished') or (st['cap'].get('pause') and time.time() - st['at'] < 10), 'scheduler did not pause'
running = set(st.get('running', [])); done = set()
for l in open(O + '/results.jsonl'):
    j = json.loads(l)
    if j.get('final'): done.add((j['task'], j['arm'], j['attempt']))
out = []
for u in json.load(open(KIT + '/plan.json'))[box]:
    arms = [a for a in ('cp', 'base') if (u['task'], a, u['attempt']) not in done and f"{a}:{u['task']}#{u['attempt']}" not in running]
    if arms: out.append({'task': u['task'], 'attempt': u['attempt'], 'arms': arms})
print(json.dumps(out))
