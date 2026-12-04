#!/usr/bin/env python3
"""For every finished trial that did not pass, say whether the machine ran out of disk during the tests or the agent's
work. A test run that could not install its own dependencies is an infrastructure fault, not an agent result."""
import json, os, re, glob, sys
O = os.path.expanduser('~/workspace/full'); box = sys.argv[1] if len(sys.argv) > 1 else '?'
pat = re.compile(r'No\s*(?:\\n)?\s*space\s*(?:\\n)?\s*left|os error 28|Errno 28')
skip = re.compile(r'ENOSPC\s+28|#define')
for l in open(O + '/results.jsonl'):
    r = json.loads(l)
    if not r.get('final') or r['outcome'] == 'pass': continue
    d = f"{O}/run/jobs/{r['job']}"; v = ''
    for f in glob.glob(d + '/*/verifier/test-stdout.txt'): v += open(f, errors='replace').read()
    vhit = bool(pat.search(v)); ahit = 0
    for f in glob.glob(d + '/*/proxy-capture/proxy-requests.ndjson'):
        for line in open(f, errors='replace'):
            for m in pat.finditer(line):
                ctx = line[max(0, m.start() - 60):m.end() + 20]
                if not skip.search(ctx): ahit += 1
    m = re.findall(r'=+ (.*?(?:passed|failed|error).*?) in [\d.]+s', v); tail = m[-1] if m else re.sub(r'\s+', ' ', v[-110:])
    print(json.dumps(dict(box=box, job=r['job'], outcome=r['outcome'], verifier_enospc=vhit, agent_enospc=ahit, verifier=tail[:110])))
