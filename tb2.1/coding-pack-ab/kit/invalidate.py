#!/usr/bin/env python3
"""Set aside trials that an infrastructure fault decided, so the scheduler runs them again. Run only while the scheduler is stopped.
Invalid: a harness error; any call refused by the metering lease (402); or a non-passing, non-timeout trial whose last model
call failed upstream (5xx or a stream cut off); or a non-passing trial whose tests ran out of disk."""
import json, os, collections, sys, re, glob
ENOSPC = re.compile(r'No\s+space\s+left|os error 28|Errno 28')
def tests_out_of_disk(job):
    return any(ENOSPC.search(open(f, errors='replace').read()) for f in glob.glob(f"{O}/run/jobs/{job}/*/verifier/test-stdout.txt"))
O = os.path.expanduser('~/workspace/full'); dry = '--dry' in sys.argv
usage = collections.defaultdict(list)
for l in open(O + '/proxy-usage.ndjson'):
    try: j = json.loads(l)
    except Exception: continue
    usage[j.get('key')].append(j)
keep, bad = [], []
for l in open(O + '/results.jsonl'):
    r = json.loads(l)
    if not r.get('final'): keep.append(l); continue
    u = sorted(usage.get(r.get('trial'), []), key=lambda x: x['at']); why = None
    if r['outcome'] == 'error': why = 'harness error'
    elif 'Setup' in (r.get('exc_type') or ''): why = 'harness setup timed out before the agent started'
    elif any(x.get('status') == 402 for x in u): why = 'lease refused a call'
    elif r['outcome'] == 'fail' and u and ((u[-1].get('status') or 0) >= 500 or u[-1].get('charged_reservation')): why = 'last model call failed upstream'
    if not why and r['outcome'] != 'pass' and tests_out_of_disk(r['job']): why = 'the tests ran out of disk installing their own dependencies'
    if why: r['invalid'] = why; bad.append(r)
    else: keep.append(l)
print(f"{len(bad)} invalid of {len(bad) + sum(1 for l in keep if json.loads(l).get('final'))} finished")
for r in bad: print('  ', r['job'], r['outcome'], '-', r['invalid'])
if bad and not dry:
    with open(O + '/results-invalid.jsonl', 'a') as f:
        for r in bad: f.write(json.dumps(r) + '\n')
    tmp = O + '/results.jsonl.tmp'
    open(tmp, 'w').write(''.join(keep)); os.replace(tmp, O + '/results.jsonl')
