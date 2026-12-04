#!/usr/bin/env bash
# Reuse a box whose own task is finished for one more trial of another task, when that task's own box has no disk for
# all three arms at once. The reference solution is not rerun here; it already passed on the task's own box (same image).
# usage: helper.sh <box> <task> <arm>
BOX=${1:?box}; TASK=${2:?task}; ARM=${3:?arm}; KIT=~/workspace/tb41-kit; OUT=~/workspace/t41
pgrep -f "[d]river41[.]py" >/dev/null && { echo "scheduler still running on this box"; exit 1; }
[ -n "${MODEL_GATEWAY_TOKEN:-}" ] && (umask 077; printf %s "$MODEL_GATEWAY_TOKEN" > ~/.gwtok.tmp && mv ~/.gwtok.tmp ~/.gwtok)
[ -d ~/workspace/tb41/tasks/$TASK ] || { echo "task directory missing"; exit 1; }
cd ~/workspace/tb41/tasks && ls | grep -vx "$TASK" | xargs -r rm -rf
rm -rf ~/workspace/tb41/.git ~/.cache/uv ~/.cache/pip ~/.npm/_cacache; sudo rm -rf /opt/ms-playwright /usr/local/aws-cli
python3 - "$BOX" "$TASK" "$ARM" <<"P"
import json, os, sys
box, task, arm = sys.argv[1:4]
kit = os.path.expanduser("~/workspace/tb41-kit"); out = os.path.expanduser("~/workspace/t41")
json.dump({box: {"maxtrials": 1, "oracle": False, "units": [{"task": task, "arms": [arm], "attempt": 1}]}}, open(kit + "/plan-extra.json", "w"))
json.dump({"oracle_only": False, "maxtrials": 1}, open(out + "/capacity.json", "w"))
P
curl -fsS --noproxy "*" --max-time 5 172.17.0.1:8790/__proxy/status | cut -c1-80 || { echo; echo "proxy down"; exit 1; }
echo
PLAN=$KIT/plan-extra.json setsid -f nohup $HOME/.fh-venv/bin/python $KIT/driver41.py $BOX >> $OUT/driver.log 2>&1 < /dev/null
sleep 8; tail -n 2 $OUT/driver.log | cut -c1-200; df -h / | awk 'NR==2{print $4}'
