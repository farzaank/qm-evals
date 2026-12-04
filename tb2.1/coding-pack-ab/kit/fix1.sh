#!/usr/bin/env bash
# Free disk (shrink swap when it is nearly unused, drop apt caches), start the image janitor, report trials hit by upstream resets.
BOX=$1
used=$(awk '/SwapTotal/{t=$2}/SwapFree/{f=$2}END{print int((t-f)/1024)}' /proc/meminfo); avail=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
if [ -f /swapfile ] && [ "$(stat -c %s /swapfile)" -gt 1700000000 ] && [ "$used" -lt 400 ] && [ "$avail" -gt 2500 ]; then
  sudo swapoff /swapfile && sudo rm -f /swapfile && sudo fallocate -l 1500M /swapfile && sudo chmod 600 /swapfile && sudo mkswap -q /swapfile >/dev/null && sudo swapon /swapfile
fi
sudo apt-get clean >/dev/null 2>&1; sudo rm -rf /var/lib/apt/lists/* 2>/dev/null
pgrep -f '[j]anitor\.py' >/dev/null || { setsid nohup python3 ~/workspace/full-kit/janitor.py $BOX >> ~/workspace/full/janitor.log 2>&1 < /dev/null & }
echo "box $BOX disk free $(df -h / | awk 'NR==2{print $4}') swap $(awk '/SwapTotal/{print int($2/1024)}' /proc/meminfo)M janitor $(pgrep -f '[j]anitor\.py' | wc -l)"
python3 - <<'P'
import json,os,collections
O=os.path.expanduser('~/workspace/full'); k=collections.defaultdict(lambda:[0,0,None,None])
for l in open(O+'/proxy-usage.ndjson'):
    try: j=json.loads(l)
    except Exception: continue
    if j['at']<'2026-12-02T02:36:50': continue
    r=k[j['key']]
    if j.get('status')!=200 or j.get('charged_reservation'): r[0]+=1; r[2]=j['at'][11:19]
    else:
        r[1]+=1; r[3]=j['at'][11:19]
for key,(bad,ok,lastbad,lastok) in sorted(k.items()):
    if bad: print(f"   hit: {key} interrupted={bad} last_interrupt={lastbad} ok_calls={ok} last_ok={lastok} {'RECOVERED' if lastok and lastok>lastbad else 'NO-CALL-SINCE'}")
P
