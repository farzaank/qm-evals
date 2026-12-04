#!/usr/bin/env bash
# One-line box status; also refreshes the gateway key file.
(umask 077; printf %s "$MODEL_GATEWAY_TOKEN" > ~/.gwtok.tmp && mv ~/.gwtok.tmp ~/.gwtok)
[ -n "${1:-}" ] && echo "$1" > ~/workspace/full/capacity.json
python3 - <<'P'
import json,os,time,collections,subprocess
O=os.path.expanduser('~/workspace/full')
st=json.load(open(O+'/status.json')) if os.path.exists(O+'/status.json') else {}
res=[json.loads(l) for l in open(O+'/results.jsonl')] if os.path.exists(O+'/results.jsonl') else []
fin=[r for r in res if r.get('final')]
by=collections.Counter((r['arm'],r['outcome']) for r in fin)
us=collections.Counter(); usd=0.0; n=0
if os.path.exists(O+'/proxy-usage.ndjson'):
    for l in open(O+'/proxy-usage.ndjson'):
        try: j=json.loads(l)
        except Exception: continue
        n+=1; usd+=j.get('actual_usd') or 0
        if j.get('status')!=200: us[str(j.get('status'))+'/'+str(j.get('outcome'))]+=1
mem=[l.split()[1] for l in open('/proc/meminfo') if l.startswith(('MemAvailable','SwapFree'))]
drv=subprocess.run("pgrep -f '[d]river.py' | wc -l",shell=True,capture_output=True,text=True).stdout.strip()
disk=subprocess.run("df -h / | awk 'NR==2{print $4}'",shell=True,capture_output=True,text=True).stdout.strip()
age=int(time.time()-st.get('at',0)) if st else -1
f=lambda a:"/".join(str(by[(a,o)]) for o in ('pass','fail','safety_stop','timeout','error'))
print(f"box {st.get('box','?')} drv={drv} fin={st.get('finished',False)} done={len(fin)} pend={st.get('pending','?')} run={len(st.get('running',[]))} | cp p/f/s/t/e {f('cp')} | base {f('base')} | infra-retries {sum(1 for r in res if not r.get('final'))} | reqs {n} ${usd:.2f} non200 {dict(us)} | memfree {int(mem[0])//1024}M swapfree {int(mem[1])//1024 if len(mem)>1 else 0}M disk {disk} | status-age {age}s")
print('   running:', ' '.join(st.get('running',[])))
P
