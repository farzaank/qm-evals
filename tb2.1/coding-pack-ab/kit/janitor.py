#!/usr/bin/env python3
"""Remove a task's image once every trial of that task planned for this box has finished (the disks are 20 GB)."""
import json, os, subprocess, sys, time
H = os.path.expanduser('~'); KIT = H + '/workspace/full-kit'; OUT = H + '/workspace/full'
box = sys.argv[1]
meta = {r['task']: r for r in json.load(open(KIT + '/tasks-meta.json'))}
need = {}
for u in json.load(open(KIT + '/plan.json'))[box]: need.setdefault(u['task'], set()).update({(a, u['attempt']) for a in ('cp', 'base')})
while True:
    done = set()
    try:
        for l in open(OUT + '/results.jsonl'):
            j = json.loads(l)
            if j.get('final'): done.add((j['task'], j['arm'], j['attempt']))
    except FileNotFoundError: pass
    for t, r in meta.items():
        if os.path.exists(OUT + '/keep-images') or any((t, a, i) not in done for a, i in need.get(t, ())): continue
        ref = r['image'].split(':')[0] + '@' + r['digest']
        if subprocess.run(['docker', 'image', 'inspect', ref], capture_output=True).returncode == 0:
            rc = subprocess.run(['docker', 'rmi', ref], capture_output=True, text=True)
            print(time.strftime('%H:%M:%S', time.gmtime()), 'rmi', t, rc.returncode, flush=True)
    time.sleep(60)
