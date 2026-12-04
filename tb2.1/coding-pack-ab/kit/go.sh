#!/usr/bin/env bash
# Start services and the scheduler for this box, detached. `go.sh BOX reset` first discards any earlier partial run.
set -euo pipefail
BOX=${1:?box}; KIT=~/workspace/full-kit; OUT=~/workspace/full
if [ "${2:-}" = reset ]; then
  pkill -f '[d]river\.py' || true; pkill -f '[h]arbor run' || true; sleep 1
  docker ps -aq | xargs -r docker rm -f >/dev/null 2>&1 || true
  docker network prune -f >/dev/null 2>&1 || true; docker volume prune -af >/dev/null 2>&1 || true
  pkill -f '[b]un .*full-kit/strip-query' || true; pkill -f '[b]un runner/proxy/metering-proxy' || true; pkill -f '[b]un .*frontier-harbor/broker' || true
  if [ -f $OUT/proxy-usage.ndjson ]; then cat $OUT/proxy-usage.ndjson >> ~/workspace/aborted-usage.ndjson; fi
  rm -rf $OUT
fi
mkdir -p $OUT
[ -f $OUT/capacity.json ] || echo '{"maxtrials":6}' > $OUT/capacity.json
rm -rf ~/workspace/g-harness-evals/docs/benchmarks
bash $KIT/services.sh $BOX
if ! pgrep -f '[d]river\.py' >/dev/null; then cd $OUT; setsid nohup python3 $KIT/driver.py $BOX >> $OUT/driver.log 2>&1 < /dev/null & fi
sleep 3; tail -n 2 $OUT/driver.log
