#!/usr/bin/env bash
# Run units handed over from a slower box on this idle box. Usage: extra.sh BOX PLANFILE
BOX=${1:?}; PLANF=${2:?}; KIT=~/workspace/full-kit; OUT=~/workspace/full
if pgrep -f '[d]river\.py' >/dev/null; then echo "scheduler still running on box $BOX"; exit 1; fi
touch $OUT/keep-images; echo '{"maxtrials":6}' > $OUT/capacity.json
cd $OUT; PLAN=$PLANF setsid nohup python3 $KIT/driver.py $BOX >> $OUT/driver.log 2>&1 < /dev/null &
sleep 3; tail -n 1 $OUT/driver.log
