#!/usr/bin/env bash
# Usage: agg.sh ID... ; fetches each box tarball from Files, merges, and writes report.md + trials.jsonl here.
cd ~/workspace/full-agg; rm -rf boxes; mkdir -p boxes
for id in "$@"; do curl -fsS -H "x-agent-capability: $AGENT_API_TOKEN" "$AGENT_API_URL/v1/files/$id/content" | tar xz -C boxes; done
cat boxes/box-*/collect.jsonl > all.jsonl; cat boxes/box-*/invalid.jsonl > invalid.jsonl
echo "boxes: $(ls boxes | tr '\n' ' ')"; echo "valid $(wc -l < all.jsonl), set aside $(wc -l < invalid.jsonl)"
python3 - <<'P'
import json,collections
rows=[json.loads(l) for l in open('all.jsonl')]
meta=json.load(open('/home/user/workspace/full-kit/tasks-meta.json')); tasks=[m['task'] for m in meta]
c=collections.Counter((r['arm'],r['task'],r['attempt']) for r in rows)
print('duplicates:', [(k,v) for k,v in c.items() if v>1])
miss=[(a,t,i) for a in ('cp','base') for t in tasks for i in (1,2,3) if (a,t,i) not in c]
print('missing', len(miss), miss[:10])
print('unexpected', [k for k in c if k[1] not in tasks])
P
