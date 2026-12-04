#!/usr/bin/env bash
# Stop this box's scheduler and its running trials, set aside results an infrastructure fault decided, and start the
# scheduler again for whatever is missing. Usage: restart.sh BOX TRY_BASE
BOX=${1:?}; TRYB=${2:?}; KIT=~/workspace/full-kit; OUT=~/workspace/full
pkill -f '[d]river\.py'; pkill -f '[h]arbor run'; sleep 2
docker ps -aq | xargs -r docker rm -f >/dev/null 2>&1; docker network prune -f >/dev/null 2>&1
python3 $KIT/invalidate.py | head -45
cd $OUT; TRY_BASE=$TRYB setsid nohup python3 $KIT/driver.py $BOX >> $OUT/driver.log 2>&1 < /dev/null &
sleep 3; tail -n 1 $OUT/driver.log
