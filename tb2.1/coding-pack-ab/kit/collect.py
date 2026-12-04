#!/usr/bin/env python3
"""Emit one JSON line per finished trial on this box: outcome, wall time, spend, tokens, and tool calls by name."""
import json, os, sys, collections, glob
O = os.path.expanduser('~/workspace/full')
usage = collections.defaultdict(list)
for l in open(O + '/proxy-usage.ndjson'):
    try: j = json.loads(l)
    except Exception: continue
    usage[j.get('key')].append(j)
def tools_of(trial_dir):
    best = collections.Counter(); offered = set(); nreq = 0
    for f in glob.glob(trial_dir + '/proxy-capture/proxy-requests.ndjson'):
        for l in open(f, errors='replace'):
            try: r = json.loads(l)
            except Exception: continue
            b = r.get('body') or r.get('request') or r
            if isinstance(b, str):
                try: b = json.loads(b)
                except Exception: continue
            if 'opus' not in str(b.get('model', '')): continue
            names = {t.get('name') for t in (b.get('tools') or [])}
            if not names: continue
            nreq += 1; offered |= names; c = collections.Counter()
            for m in b.get('messages', []):
                if m.get('role') == 'assistant' and isinstance(m.get('content'), list):
                    for p in m['content']:
                        if p.get('type') == 'tool_use': c[p.get('name')] += 1
            if sum(c.values()) >= sum(best.values()): best = c
    return dict(best), sorted(n for n in offered if n), nreq
out = []
for l in open(O + '/results.jsonl'):
    r = json.loads(l)
    if not r.get('final'): continue
    u = usage.get(r.get('trial'), [])
    tools, offered, nreq = tools_of(f"{O}/run/jobs/{r['job']}/{r.get('trial')}") if r.get('trial') else ({}, [], 0)
    bad = [x for x in u if x.get('status') != 200 or x.get('charged_reservation')]; good = [x for x in u if not (x.get('status') != 200 or x.get('charged_reservation'))]
    # A call cut off upstream is metered at its full reservation, not its real cost; keep those apart from the spend.
    r.update(usd=round(sum(x.get('actual_usd') or 0 for x in good), 4), usd_reserved=round(sum(x.get('actual_usd') or 0 for x in bad if x.get('charged_reservation')), 4),
             reqs=len(u), non200=sum(1 for x in u if x.get('status') != 200), interrupted=len(bad),
             last_ok=max((x['at'] for x in good), default=None), last_interrupted=max((x['at'] for x in bad), default=None),
             charged_reservation=sum(1 for x in u if x.get('charged_reservation')),
             in_tok=sum(x.get('input_tokens') or 0 for x in u), out_tok=sum(x.get('output_tokens') or 0 for x in u), cached_tok=sum(x.get('cached_tokens') or 0 for x in u),
             opus_usd=round(sum(x.get('actual_usd') or 0 for x in good if 'opus' in str(x.get('model'))), 4), opus_reqs=nreq,
             tools=tools, code_offered='code' in offered, n_tools_offered=len(offered))
    out.append(r)
for r in out: print(json.dumps(r))
