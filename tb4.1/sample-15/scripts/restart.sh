#!/usr/bin/env bash
# Stop this box's scheduler, set aside its results so far, and start it again. usage: restart.sh <box> [keep]
BOX=${1:?box}; OUT=~/workspace/t41; KIT=~/workspace/tb41-kit; D=driver""41.py
pkill -f "[d]river41[.]py"; sleep 1
if [ "${2:-}" != keep ]; then n=$(ls -d $OUT/set-aside-* 2>/dev/null | wc -l); mkdir -p $OUT/set-aside-$n; mv $OUT/results.jsonl $OUT/set-aside-$n/ 2>/dev/null; fi
rm -f $OUT/status.json
PLAN=$KIT/plan41.json setsid -f nohup $HOME/.fh-venv/bin/python $KIT/$D $BOX >> $OUT/driver.log 2>&1 < /dev/null
sleep 3; tail -n 1 $OUT/driver.log
