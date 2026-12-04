#!/usr/bin/env python3
"""One compact status line for this box: driver, running trials with elapsed minutes and spend, finished outcomes, lease, memory, disk."""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

OUT = Path.home() / 'workspace/t41'
def sh(c):
    try: return subprocess.run(c, shell=True, capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception: return ''
alive = bool(sh("pgrep -f '[d]river41.py'"))
st = {}
try: st = json.load(open(OUT / 'status.json'))
except Exception: pass
rows = []
if (OUT / 'results.jsonl').exists():
    rows = [json.loads(l) for l in open(OUT / 'results.jsonl')]
spend = {}; calls = {}; last = {}
if (OUT / 'proxy-usage.ndjson').exists():
    for l in open(OUT / 'proxy-usage.ndjson'):
        try: j = json.loads(l)
        except Exception: continue
        k = j.get('key'); spend[k] = spend.get(k, 0) + (j.get('actual_usd') or 0); calls[k] = calls.get(k, 0) + 1; last[k] = j.get('finish_reason')
run = []
jobs = OUT / "run/jobs"
for d in sorted(jobs.glob("*/*/")) if jobs.exists() else []:
    if (d / "result.json").exists() or not alive: continue
    arm = d.parent.name.split("__")[0].replace("opus-", "")
    run.append(f"{arm} {(time.time() - d.stat().st_ctime) / 60:.0f}m ${spend.get(d.name, 0):.2f}/{calls.get(d.name, 0)}c")
fin = [f"{r['arm']}:{r['outcome']}({(r['ended'] - r['started']) / 60:.0f}m,${spend.get(r.get('trial'), 0):.2f})" + ('!OOM' if r.get('oom_host') else '') for r in rows if r.get('final')]
px = sh("curl -fsS --noproxy '*' --max-time 5 172.17.0.1:8790/__proxy/status")
try: p = json.loads(px); lease = f"${p.get('committed_usd', 0):.2f}/{p.get('lease_usd')}"
except Exception: lease = 'proxy?'
mem = {}
for l in open('/proc/meminfo'):
    k, v = l.split(':'); mem[k] = int(v.split()[0]) / 1048576
task = (st.get('running') or ['-:-'])[0].split(':')[-1] if st.get('running') else (rows[-1]['task'] if rows else '-')
print(f"{sys.argv[1] if len(sys.argv) > 1 else st.get('box', '?')} {task} | drv={'up' if alive else ('done' if st.get('finished') else 'DOWN')} pend={st.get('pending', '?')} | run: {'; '.join(run) or '-'} | fin: {' '.join(fin) or '-'} | lease {lease} | mem {mem['MemAvailable']:.1f}G sw {mem['SwapTotal'] - mem['SwapFree']:.1f}G disk {shutil.disk_usage('/').free / 1e9:.1f}G"
      + (f" | skipped {st['skipped']}" if st.get('skipped') else ''))
