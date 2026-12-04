#!/usr/bin/env bash
# Provision this box (idempotent), start the relay/proxy/broker, then the scheduler. usage: go41.sh <box> ; LEASE=<usd>
BOX=${1:?box}; KIT=~/workspace/tb41-kit; OUT=~/workspace/t41; mkdir -p $OUT
bash $KIT/setup41.sh > $OUT/setup.log 2>&1 || { echo "SETUP-FAILED" >> $OUT/go.log; exit 1; }
[ -f $OUT/capacity.json ] || echo "{\"oracle_only\": true}" > $OUT/capacity.json
LEASE=${LEASE:-150} bash $KIT/services41.sh $BOX >> $OUT/services.log 2>&1 || { echo "SERVICES-FAILED" >> $OUT/go.log; exit 1; }
pgrep -f "[d]river41.py" >/dev/null || PLAN=$KIT/plan41.json setsid nohup $HOME/.fh-venv/bin/python $KIT/driver41.py $BOX >> $OUT/driver.log 2>&1 < /dev/null &
echo "GO-OK $(date -u +%T)" >> $OUT/go.log
