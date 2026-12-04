#!/usr/bin/env python3
"""Per-box scheduler for the coding-pack A/B: runs this box's (task, attempt) units, both arms side by side, one Harbor
job per trial (job <cell>__a<attempt>__<task>, which Garry's slot broker accepts), under CPU and memory budgets."""
import json, os, re, shutil, subprocess, sys, threading, time
from pathlib import Path

H = Path.home(); WS = H / 'workspace'; KIT = WS / 'full-kit'; REPO = WS / 'g-harness-evals'; FH = REPO / 'scripts/frontier-harbor'; TB = WS / 'tb21'
OUT = WS / 'full'; RUN = OUT / 'run'; JOBS = RUN / 'jobs'; RES = OUT / 'results.jsonl'; CAPF = OUT / 'capacity.json'; STAT = OUT / 'status.json'
ARMS = {'cp': ('opus-qm-cp', 'full_agents:FrontierQmCodingPack'), 'base': ('opus-qm-base', 'full_agents:FrontierQmCodingPackBase')}
OVERHEAD = 0.75  # GB per trial: harbor process, QM core, Postgres, exec daemon
box = sys.argv[1]
TRY0 = int(os.environ.get('TRY_BASE', '0'))  # reruns of trials set aside by invalidate.py get fresh job names
meta = {r['task']: r for r in json.load(open(KIT / 'tasks-meta.json'))}
units = json.load(open(os.environ.get('PLAN', KIT / 'plan.json'))).get(box, [])  # PLAN: units handed over from a slower box
lock = threading.Lock(); pull_locks = {}
for d in (RUN / 'tasks', JOBS, OUT / 'cfg', OUT / 'logs'): d.mkdir(parents=True, exist_ok=True)

def log(msg):
    print(f"[{time.strftime('%H:%M:%S', time.gmtime())}] {msg}", flush=True)

def res(task):
    r = meta[task]; return r['cpus'], {2048: 0.3, 4096: 1.8, 8192: 2.75}[r['mem']] + OVERHEAD

def cap():
    try: return {'cpu': 8, 'mem': 7.2, 'maxtrials': 4, 'pause': False, **json.load(open(CAPF))}
    except Exception: return {'cpu': 8, 'mem': 7.2, 'maxtrials': 4, 'pause': False}

def memavail():
    for l in open('/proc/meminfo'):
        if l.startswith('MemAvailable:'): return int(l.split()[1]) / 1048576
    return 0.0

def image_ref(task):
    r = meta[task]; return r['image'].split(':')[0] + '@' + r['digest']

def prepare(task):
    with lock: l = pull_locks.setdefault(task, threading.Lock())
    with l:
        dst = RUN / 'tasks' / task; ref = image_ref(task)
        if not dst.exists():
            tmp = RUN / 'tasks' / ('.' + task); shutil.rmtree(tmp, ignore_errors=True); shutil.copytree(TB / 'tasks' / task, tmp)
            p = tmp / 'task.toml'; s = p.read_text(); s2 = re.sub(r'(?m)^docker_image = .*$', f'docker_image = "{ref}"', s)
            if s2 == s: raise RuntimeError(f'{task}: no docker_image line')
            p.write_text(s2); tmp.rename(dst)
        if subprocess.run(['docker', 'image', 'inspect', ref], capture_output=True).returncode != 0:
            for i in range(10):
                pr = subprocess.run(['docker', 'pull', '-q', ref], capture_output=True, text=True)
                if pr.returncode == 0: break
                log(f'pull {task} failed: {pr.stderr.strip()[-140:]}'); time.sleep(min(60 * (i + 1), 300))
            else: raise RuntimeError(f'{task}: image pull failed')

def classify(rw, et, em):
    if rw is not None and rw >= 1: return 'pass'
    if re.search(r'refused to complete|safeguards flagged|SafetyRefusal', (et or '') + ' ' + em): return 'safety_stop'
    if et is None: return 'fail' if rw is not None else 'infra'
    if 'Setup' in et: return 'infra'  # the harness could not be installed in the task container; the agent never ran
    if 'Timeout' in et and 'Agent' in et: return 'timeout'
    if rw is not None: return 'fail'
    return 'infra'

def run_trial(it):
    task, arm, att, tr = it['task'], it['arm'], it['attempt'], it['try']
    cell, agent = ARMS[arm]; job = f"{cell}__a{att}__{task}" + (f"__r{tr}" if tr else '')
    rec = dict(box=box, task=task, arm=arm, attempt=att, try_=tr, job=job, started=time.time())
    try:
        prepare(task)
        cfg = {"job_name": job, "jobs_dir": str(JOBS), "n_attempts": 1, "n_concurrent_trials": 1, "retry": {"max_retries": 0},
               "environment": {"type": "docker"},
               "agents": [{"import_path": agent, "model_name": "anthropic/claude-opus-5-5", "kwargs": {"broker_url": "http://127.0.0.1:8791", "cell": cell, "attempt": att}}],
               "tasks": [{"path": str(RUN / 'tasks' / task)}]}
        cfgp = OUT / 'cfg' / f'{job}.json'; cfgp.write_text(json.dumps(cfg, indent=1))
        env = {'PATH': f"{H}/.bun/bin:{H}/.local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", 'HOME': str(H), 'TZ': 'UTC',
               'PYTHONPATH': f'{FH}:{KIT}', 'DOCKER_HOST': 'unix:///var/run/docker.sock', 'LITELLM_LOCAL_MODEL_COST_MAP': 'True',
               'NO_PROXY': 'localhost,127.0.0.1,172.17.0.1', 'no_proxy': 'localhost,127.0.0.1,172.17.0.1'}
        with open(OUT / 'logs' / f'{job}.log', 'w') as lg:
            subprocess.run([str(H / '.fh-venv/bin/harbor'), 'run', '-c', str(cfgp), '-y', '-q'], cwd=FH, env=env, stdout=lg, stderr=subprocess.STDOUT, timeout=meta[task]['agent_to'] + 3600)
        rj = sorted((JOBS / job).glob('*/result.json'))
        if not rj:
            tail = (OUT / 'logs' / f'{job}.log').read_text(errors='replace')[-300:]
            rec.update(outcome='infra', exc='no result.json: ' + tail)
        else:
            j = json.load(open(rj[0])); ex = j.get('exception_info') or {}
            rw = ((j.get('verifier_result') or {}).get('rewards') or {}).get('reward')
            et = ex.get('exception_type'); em = ex.get('exception_message') or ''
            ae = j.get('agent_execution') or {}
            rec.update(trial=rj[0].parent.name, reward=rw, exc_type=et, exc=em[:400], t_started=j.get('started_at'), t_finished=j.get('finished_at'),
                       agent_started=ae.get('started_at'), agent_finished=ae.get('finished_at'), outcome=classify(rw, et, em))
    except Exception as e:
        rec.update(outcome='infra', exc=f'{type(e).__name__}: {e}'[:400])
    rec['ended'] = time.time()
    retry = rec['outcome'] == 'infra' and tr < TRY0 + 2
    if rec['outcome'] == 'infra' and not retry: rec['outcome'] = 'error'
    rec['final'] = not retry
    with lock:
        with open(RES, 'a') as f: f.write(json.dumps(rec) + '\n')
        if retry: pending.insert(0, {**it, 'try': tr + 1, 'not_before': time.time() + 45})
    log(f"{job}: {rec['outcome']} in {(rec['ended'] - rec['started']) / 60:.1f}m" + (f" ({rec.get('exc', '')[:110]})" if rec['outcome'] not in ('pass', 'fail') else ''))

done = {}
if RES.exists():
    for l in RES.read_text().splitlines():
        j = json.loads(l)
        if j.get('final'): done[(j['task'], j['arm'], j['attempt'])] = j
pending = []
for u in units:
    cpu, mem = res(u['task'])
    for arm in (('cp', 'base') if u['attempt'] % 2 else ('base', 'cp')):
        if arm in u.get('arms', ('cp', 'base')) and (u['task'], arm, u['attempt']) not in done:
            pending.append(dict(task=u['task'], arm=arm, attempt=u['attempt'], cpu=cpu, mem=mem, **{'try': TRY0}))
log(f"box {box}: {len(units)} units, {len(pending)} trials to run, {len(done)} already done")
running = []; last_start = 0.0
while True:
    running = [(t, i) for t, i in running if t.is_alive()]
    with lock: todo = list(pending)
    if not todo and not running: break
    c = cap(); ucpu = sum(i['cpu'] for _, i in running); umem = sum(i['mem'] for _, i in running)
    if not c['pause'] and time.time() - last_start >= 5:
        for it in todo:
            if it.get('not_before', 0) > time.time(): continue
            if len(running) + 1 <= c['maxtrials'] and ucpu + it['cpu'] <= c['cpu'] and umem + it['mem'] <= c['mem'] and memavail() >= 0.8 + (it['mem'] - OVERHEAD) * 0.5 and shutil.disk_usage('/').free / 1e9 >= 3.5:
                with lock: pending.remove(it)
                t = threading.Thread(target=run_trial, args=(it,), daemon=True); t.start(); running.append((t, it)); last_start = time.time()
                break
    try:
        tmp = STAT.with_suffix('.tmp')
        tmp.write_text(json.dumps({'box': box, 'at': time.time(), 'running': [f"{i['arm']}:{i['task']}#{i['attempt']}" for _, i in running], 'pending': len(todo), 'cap': c}))
        tmp.rename(STAT)
    except Exception: pass
    time.sleep(2)
STAT.write_text(json.dumps({'box': box, 'at': time.time(), 'running': [], 'pending': 0, 'finished': True}))
log('ALL DONE')
