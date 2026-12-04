#!/usr/bin/env bash
# Set aside results an infrastructure fault decided and rerun the trials listed for this box. Usage: rerun.sh BOX [PLANFILE]
BOX=${1:?}; PLANF=${2:-}; KIT=~/workspace/full-kit; OUT=~/workspace/full
if [ "$(jq -r '.running|length' $OUT/status.json)" != 0 ] && pgrep -f '[d]river\.py' >/dev/null; then echo "box $BOX still has trials running"; exit 1; fi
pkill -f '[d]river\.py'; sleep 2
python3 $KIT/invalidate.py | head -12
[ -n "$PLANF" ] || exit 0
touch $OUT/keep-images; echo '{"maxtrials":2}' > $OUT/capacity.json
cd $OUT; PLAN=$PLANF TRY_BASE=5 setsid nohup python3 $KIT/driver.py $BOX >> $OUT/driver.log 2>&1 < /dev/null &
sleep 3; tail -n 1 $OUT/driver.log; df -h / | awk 'NR==2{print "disk free "$4}'
