#!/usr/bin/env python3
"""Per-box scheduler for the Terminal-Bench 4.1 sample. For each task on this box: run the reference solution through
Harbor first (no model calls) to prove the task builds and grades on this machine, then the arms, one Harbor job per
trial (job <cell>__a<attempt>__<task>). Records memory pressure and OOM kills for every trial so rig faults can be set aside."""
import json, os, re, shutil, subprocess, sys, threading, time
from pathlib import Path

H = Path.home(); WS = H / 'workspace'; KIT = WS / 'tb41-kit'; REPO = WS / 'g-harness-evals'; FH = REPO / 'scripts/frontier-harbor'; TB = WS / 'tb41'
OUT = WS / 't41'; RUN = OUT / 'run'; JOBS = RUN / 'jobs'; RES = OUT / 'results.jsonl'; CAPF = OUT / 'capacity.json'; STAT = OUT / 'status.json'
ARMS = {'cc': ('opus-claude-code', 'agents:FrontierClaudeCode'), 'cp': ('opus-qm-cp', 'full_agents:FrontierQmCodingPack'), 'base': ('opus-qm-base', 'full_agents:FrontierQmCodingPackBase'), 'new': ('opus-qm-cp2', 'full_agents:FrontierQmPack2'), 'new3': ('opus-qm-cp3', 'full_agents:FrontierQmPack3')}
ARM_KW = {'cc': {'version': '2.1.312'}}
box = sys.argv[1]
meta = {r['task']: r for r in json.load(open(KIT / 'tasks-meta41.json'))}
plan = json.load(open(os.environ.get('PLAN', KIT / 'plan41.json')))[box]
units = plan['units']; lock = threading.Lock(); pull_lock = threading.Lock(); samples = []
for d in (JOBS, OUT / 'cfg', OUT / 'logs'): d.mkdir(parents=True, exist_ok=True)
ENV = {'PATH': f'{H}/.bun/bin:{H}/.local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin', 'HOME': str(H), 'TZ': 'UTC',
       'PYTHONPATH': f'{FH}:{KIT}', 'DOCKER_HOST': 'unix:///var/run/docker.sock', 'LITELLM_LOCAL_MODEL_COST_MAP': 'True',
       'NO_PROXY': 'localhost,127.0.0.1,172.17.0.1', 'no_proxy': 'localhost,127.0.0.1,172.17.0.1'}


def log(msg):
    print('[' + time.strftime('%H:%M:%S', time.gmtime()) + '] ' + msg, flush=True)


def cap():
    c = {'maxtrials': plan.get('maxtrials', 3), 'pause': False}
    try: c.update(json.load(open(CAPF)))
    except Exception: pass
    return c


def meminfo():
    d = {}
    for l in open('/proc/meminfo'):
        k, v = l.split(':'); d[k] = int(v.split()[0]) / 1048576
    return d['MemAvailable'], d['SwapTotal'] - d['SwapFree']


def ooms():
    try: out = subprocess.run(['sudo', 'dmesg'], capture_output=True, text=True, timeout=20).stdout
    except Exception: return [], []
    lines = out.splitlines()
    return [l for l in lines if 'Out of memory: Killed process' in l], [l for l in lines if 'Memory cgroup out of memory: Killed process' in l]


def sampler():
    while True:
        try: samples.append((time.time(), *meminfo()))
        except Exception: pass
        time.sleep(10)


def thin(path, big=256 * 1024, keep_last=3):
    """Keep a long trial's request capture bounded: every small line, the last big ones, and each big line whose successor
    is much shorter (the last request before the harness compacted its context)."""
    lens = []
    with open(path, 'rb') as f:
        for line in f: lens.append(len(line))
    bigs = [i for i, l in enumerate(lens) if l >= big]
    keep = {i for i, l in enumerate(lens) if l < big} | set(bigs[-keep_last:])
    keep |= {a for a, b in zip(bigs, bigs[1:]) if lens[b] < 0.7 * lens[a]}
    tmp = path.with_suffix('.thin')
    with open(path, 'rb') as f, open(tmp, 'wb') as o:
        for i, line in enumerate(f):
            if i >= len(lens) or i in keep: o.write(line)
    os.replace(tmp, path)


def janitor():
    seen = {}
    while True:
        time.sleep(120)
        try:
            for p in JOBS.glob('*/*/proxy-capture/proxy-requests.ndjson'):
                sz = p.stat().st_size
                if sz > 200e6 and sz - seen.get(p, 0) > 100e6:
                    thin(p); seen[p] = p.stat().st_size
                    log(f'thinned capture {p.parent.parent.parent.name}: {sz / 1e6:.0f} MB -> {seen[p] / 1e6:.0f} MB')
        except Exception as e:
            log(f'janitor: {type(e).__name__}: {e}')


def prepull(task):
    """Pull every base image the task's Dockerfiles name, through the daemon. A build that has to fetch a registry token itself
    does it from the compose client, which has no route out of the sandbox, so the images must already be local."""
    refs = set()
    for f in (TB / 'tasks' / task).rglob('Dockerfile*'):
        stages = set()
        for line in f.read_text(errors='replace').splitlines():
            m = re.match(r'\s*FROM\s+(?:--platform=\S+\s+)?(\S+)(?:\s+[Aa][Ss]\s+(\S+))?', line)
            if m:
                if m.group(1) not in stages and m.group(1) != 'scratch' and '$' not in m.group(1): refs.add(m.group(1))
                if m.group(2): stages.add(m.group(2))
            for r in re.findall(r'--from=(\S+)', line):
                if r not in stages and not r.isdigit() and '$' not in r and re.search(r'[/:@]', r): refs.add(r)
    for ref in sorted(refs):
        if subprocess.run(['docker', 'image', 'inspect', ref], capture_output=True).returncode == 0: continue
        for i in range(8):
            pr = subprocess.run(['docker', 'pull', '-q', ref], capture_output=True, text=True)
            if pr.returncode == 0: break
            log(f'pull {ref[:60]} failed: {pr.stderr.strip()[-120:]}'); time.sleep(min(30 * (i + 1), 180))
        else: raise RuntimeError(f'{task}: could not pull {ref}')



def classify(rw, et, em):
    if rw is not None and rw >= 1: return 'pass'
    if re.search(r'refused to complete|safeguards flagged|SafetyRefusal', (et or '') + ' ' + em): return 'safety_stop'
    if et is None: return 'fail' if rw is not None else 'infra'
    if 'Setup' in et: return 'infra'  # the harness could not be installed in the task container; the agent never ran
    if 'Timeout' in et and 'Agent' in et: return 'timeout'
    if rw is not None: return 'fail'
    return 'infra'


def harbor(job, agent, task, timeout):
    cfg = {'job_name': job, 'jobs_dir': str(JOBS), 'n_attempts': 1, 'n_concurrent_trials': 1, 'retry': {'max_retries': 0},
           'environment': {'type': 'docker'}, 'agents': [agent], 'tasks': [{'path': str(TB / 'tasks' / task)}]}
    cfgp = OUT / 'cfg' / f'{job}.json'; cfgp.write_text(json.dumps(cfg, indent=1))
    shutil.rmtree(JOBS / job, ignore_errors=True)
    with open(OUT / 'logs' / f'{job}.log', 'w') as lg:
        subprocess.run([str(H / '.fh-venv/bin/harbor'), 'run', '-c', str(cfgp), '-y', '-q'], cwd=FH, env=ENV, stdout=lg, stderr=subprocess.STDOUT, timeout=timeout)
    rj = sorted((JOBS / job).glob('*/result.json'))
    if not rj:
        return dict(outcome='infra', exc='no result.json: ' + (OUT / 'logs' / f'{job}.log').read_text(errors='replace')[-300:])
    j = json.load(open(rj[0])); ex = j.get('exception_info') or {}
    rewards = (j.get('verifier_result') or {}).get('rewards') or {}; rw = rewards.get('reward')
    et = ex.get('exception_type'); em = ex.get('exception_message') or ''; ae = j.get('agent_execution') or {}; ve = j.get('verifier') or {}
    return dict(trial=rj[0].parent.name, reward=rw, rewards=rewards, exc_type=et, exc=em[:600], t_started=j.get('started_at'), t_finished=j.get('finished_at'),
                agent_started=ae.get('started_at'), agent_finished=ae.get('finished_at'), verifier_started=ve.get('started_at'), verifier_finished=ve.get('finished_at'),
                outcome=classify(rw, et, em))


def run_trial(it):
    task, arm, att, tr = it['task'], it['arm'], it['attempt'], it['try']; m = meta[task]
    suffix = f'__r{tr}' if tr else ''
    if arm == 'oracle':
        job = f'oracle__a{att}__{task}{suffix}'; agent = {'name': 'oracle'}
    else:
        cell, cls = ARMS[arm]; job = f'{cell}__a{att}__{task}{suffix}'
        agent = {'import_path': cls, 'model_name': 'anthropic/claude-opus-5-5', 'kwargs': {**ARM_KW.get(arm, {}), **({'turn_wall_clock_ms': int((m['agent_to'] - 60) * 1000)} if arm == 'new3' else {}), 'broker_url': 'http://127.0.0.1:8791', 'cell': cell, 'attempt': att}}
    rec = dict(box=box, task=task, arm=arm, attempt=att, try_=tr, job=job, started=time.time()); g0, c0 = ooms()
    try:
        with pull_lock: prepull(task)
        rec.update(harbor(job, agent, task, m['agent_to'] + m['ver_to'] + 3600))
    except Exception as e:
        rec.update(outcome='infra', exc=f'{type(e).__name__}: {e}'[:400])
    rec['ended'] = time.time(); g1, c1 = ooms()
    win = [s for s in samples if rec['started'] <= s[0] <= rec['ended']]
    rec.update(min_memavail_gb=round(min((s[1] for s in win), default=-1), 2), max_swap_gb=round(max((s[2] for s in win), default=-1), 2),
               oom_host=[l[-110:] for l in g1[len(g0):]], oom_cgroup=[l[-110:] for l in c1[len(c0):]], disk_free_gb=round(shutil.disk_usage('/').free / 1e9, 1))
    retry = rec['outcome'] == 'infra' and tr < 2
    if rec['outcome'] == 'infra' and not retry: rec['outcome'] = 'error'
    rec['final'] = not retry
    with lock:
        with open(RES, 'a') as f: f.write(json.dumps(rec) + '\n')
        if retry: pending.insert(0, {**it, 'try': tr + 1, 'not_before': time.time() + 45})
    mins = (rec['ended'] - rec['started']) / 60
    note = '' if rec['outcome'] in ('pass', 'fail') else ' (' + str(rec.get('exc', ''))[:160] + ')'
    oom = f" [host OOM kills: {len(rec['oom_host'])}]" if rec['oom_host'] else ''
    log(f"{job}: {rec['outcome']} in {mins:.1f}m{note}{oom}")


def finals():
    out = {}
    if RES.exists():
        for l in RES.read_text().splitlines():
            j = json.loads(l)
            if j.get('final'): out[(j['task'], j['arm'], j['attempt'])] = j
    return out


def oracle_state(task, att):
    if not plan.get('oracle', True): return 'ok'
    with lock: queued = any(p['task'] == task and p['arm'] == 'oracle' for p in pending)
    if queued or any(i['task'] == task and i['arm'] == 'oracle' for _, i in running): return 'wait'
    r = finals().get((task, 'oracle', 1))  # one reference check per task covers every attempt
    return 'ok' if r and r['outcome'] == 'pass' else 'bad'


done = finals()
threading.Thread(target=sampler, daemon=True).start(); threading.Thread(target=janitor, daemon=True).start()
pending = []
for u in units:
    if plan.get('oracle', True) and u['attempt'] == 1 and (u['task'], 'oracle', 1) not in done:
        pending.append(dict(task=u['task'], arm='oracle', attempt=u['attempt'], **{'try': 0}))
    for arm in u['arms']:
        if (u['task'], arm, u['attempt']) not in done:
            pending.append(dict(task=u['task'], arm=arm, attempt=u['attempt'], **{'try': 0}))
log(f'box {box}: {len(units)} units, {len(pending)} trials to run, {len(done)} already done')
running = []; last_start = 0.0; skipped = set()
while True:
    running = [(t, i) for t, i in running if t.is_alive()]
    with lock: todo = list(pending)
    if not todo and not running: break
    c = cap()
    if not c['pause'] and time.time() - last_start >= 20:
        for it in todo:
            if it.get('not_before', 0) > time.time(): continue
            if it['arm'] != 'oracle':
                st = oracle_state(it['task'], it['attempt'])
                if st == 'wait': continue
                if st == 'bad':
                    with lock: pending.remove(it)
                    if it['task'] not in skipped:
                        skipped.add(it['task']); log(f"{it['task']}: reference solution did not pass on this box, arms not started")
                    continue
                if c.get('oracle_only'): continue
            if it['arm'] == 'oracle' and running: continue  # the reference check runs alone
            if len(running) + 1 <= c['maxtrials'] and meminfo()[0] >= c.get('min_memavail', 1.5) and shutil.disk_usage('/').free / 1e9 >= c.get('min_disk', 3.0):
                with lock: pending.remove(it)
                t = threading.Thread(target=run_trial, args=(it,), daemon=True); t.start(); running.append((t, it)); last_start = time.time()
                break
    try:
        tmp = STAT.with_suffix('.tmp')
        tmp.write_text(json.dumps({'box': box, 'at': time.time(), 'running': [f"{i['arm']}:{i['task']}" for _, i in running], 'pending': len(todo), 'skipped': sorted(skipped), 'cap': c}))
        tmp.rename(STAT)
    except Exception: pass
    time.sleep(2)
STAT.write_text(json.dumps({'box': box, 'at': time.time(), 'running': [], 'pending': 0, 'skipped': sorted(skipped), 'finished': True}))
log('ALL DONE')
