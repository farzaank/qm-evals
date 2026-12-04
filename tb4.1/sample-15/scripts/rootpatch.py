#!/usr/bin/env python3
"""Make this box run Harbor as root. Some graders refuse a reward directory that is not owned by root; Harbor bind-mounts a
host directory there, so the host process has to be root for the directory to be. usage: rootpatch.py [<box>]"""
import json, os, sys
kit = os.path.expanduser("~/workspace/tb41-kit"); p = kit + "/driver" + "41.py"; s = open(p).read()
old = """    shutil.rmtree(JOBS / job, ignore_errors=True)
    with open(OUT / 'logs' / f'{job}.log', 'w') as lg:
        subprocess.run([str(H / '.fh-venv/bin/harbor'), 'run', '-c', str(cfgp), '-y', '-q'], cwd=FH, env=ENV, stdout=lg, stderr=subprocess.STDOUT, timeout=timeout)"""
new = """    cmd = [str(H / '.fh-venv/bin/harbor'), 'run', '-c', str(cfgp), '-y', '-q']
    if plan.get('harbor_root'):
        # this task's grader insists its reward directory is owned by root; Harbor bind-mounts a host directory there, so Harbor itself runs as root
        subprocess.run(['sudo', 'rm', '-rf', str(JOBS / job)]); cmd = ['sudo', 'env'] + [f'{k}={v}' for k, v in ENV.items()] + cmd
    else:
        shutil.rmtree(JOBS / job, ignore_errors=True)
    with open(OUT / 'logs' / f'{job}.log', 'w') as lg:
        subprocess.run(cmd, cwd=FH, env=ENV, stdout=lg, stderr=subprocess.STDOUT, timeout=timeout)"""
if "harbor_root" not in s:
    assert old in s; open(p, "w").write(s.replace(old, new))
if len(sys.argv) > 1:
    pp = kit + "/plan41.json"; pl = json.load(open(pp)); pl[sys.argv[1]]["harbor_root"] = True; json.dump(pl, open(pp, "w"), indent=1)
print("patched")
