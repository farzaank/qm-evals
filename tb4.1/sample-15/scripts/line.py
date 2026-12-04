#!/usr/bin/env python3
"""One short line for this box: per arm, state, minutes, spend, calls; plus memory, disk and whether the scheduler is alive.
Also refreshes the gateway token file from this command's environment. usage: line.py <box>"""
import json, os, shutil, subprocess, sys
from pathlib import Path

box = sys.argv[1]; kit = Path.home() / 'workspace/tb41-kit'; out = Path.home() / 'workspace/t41'
tok = os.environ.get('MODEL_GATEWAY_TOKEN')
if tok:
    tmp = Path.home() / '.gwtok.tmp'; fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600); os.write(fd, tok.encode()); os.close(fd); os.replace(tmp, Path.home() / '.gwtok')
rows = [json.loads(l) for l in subprocess.run([sys.executable, str(kit / 'summ.py'), box], capture_output=True, text=True).stdout.splitlines() if l.strip()]
parts = []
for r in rows:
    if r['job'] == '__box_total__': continue
    arm = r['job'].split('__')[0].replace('opus-', '').replace('claude-code', 'cc').replace('qm-', '')
    if arm == 'oracle' and r['outcome'] == 'pass': continue
    bad = (' BAD' + json.dumps(r['bad'])) if r.get('bad') else ''
    oom = ' OOM' if r.get('oom_host') else ''
    state = 'run' if r['outcome'] == 'running' else r['outcome'].upper()
    parts.append('%s %s %.0fm $%.2f/%dc%s%s%s' % (arm, state, r['wall_min'], r.get('est', r.get('usd', 0)), r.get('calls', 0), (' +%dresv' % r['resv']) if r.get('resv') else '', bad, oom))
m = {}
for l in open('/proc/meminfo'):
    k, v = l.split(':'); m[k] = int(v.split()[0]) / 1048576
task = '-'
for r in rows:
    if r['job'] == '__box_total__': continue
    task = r.get('task') or r['job'].split('__')[-1]; break
alive = subprocess.run(['pgrep', '-f', '[d]river41[.]py'], capture_output=True).returncode == 0
print('%s %s | %s | mem %.1fG sw %.1fG disk %.1fG%s' % (box, task, '; '.join(parts) or '-', m['MemAvailable'], m['SwapTotal'] - m['SwapFree'], shutil.disk_usage('/').free / 1e9, '' if alive else ' | scheduler stopped'))
