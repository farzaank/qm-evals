#!/usr/bin/env bash
# Publish this box's results: a JSON-lines summary and a tarball of the trial records (request captures left out; they are large).
# usage: collect.sh <box> <files-id-of-upload-helper>
BOX=${1:?box}; UP=${2:?helper id}; OUT=~/workspace/t41; KIT=~/workspace/tb41-kit
cd /tmp && rm -f .qm-upload-*
[ -s /tmp/up.py ] || curl -fsS -H "x-agent-capability: $AGENT_API_TOKEN" "$AGENT_API_URL/v1/files/$UP/content" > /tmp/up.py
python3 $KIT/summ.py $BOX > /tmp/tb41-$BOX-summary.jsonl
sudo chmod -R a+rX $OUT/run/jobs 2>/dev/null
tar czf /tmp/tb41-$BOX-records.tgz -C $OUT --exclude='proxy-capture' --exclude='*.ndjson.thin' --exclude='artifacts' --exclude='sessions' \
  results.jsonl proxy-usage.ndjson driver.log capacity.json run/binds.jsonl run/jobs $(cd $OUT && ls -d set-aside-* first-try task.toml.orig 2>/dev/null) 2>/dev/null
for f in tb41-$BOX-summary.jsonl tb41-$BOX-records.tgz; do
  echo "$f $(stat -c %s /tmp/$f) $(python3 /tmp/up.py --name $f /tmp/$f 2>&1 | tail -n 1 | grep -o '"id": "[0-9a-f]*"')"
done
rm -f /tmp/.qm-upload-*
