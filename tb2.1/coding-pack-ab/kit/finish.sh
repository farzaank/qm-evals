#!/usr/bin/env bash
# Collect this box's finished trials and upload them, with the raw records, to Files. Prints the file id. Usage: finish.sh BOX
BOX=${1:?}; KIT=~/workspace/full-kit; OUT=~/workspace/full; D=/tmp/box-$BOX
[ -s /tmp/up.py ] || curl -fsS -H "x-agent-capability: $AGENT_API_TOKEN" "$AGENT_API_URL/v1/files/upload-client" -o /tmp/up.py
rm -rf $D; mkdir -p $D
python3 $KIT/collect.py > $D/collect.jsonl 2>$D/collect.err || { tail -3 $D/collect.err; exit 1; }
python3 $KIT/invalidate.py --dry > $D/still-invalid.txt 2>&1
python3 $KIT/sweep.py $BOX > $D/sweep.jsonl 2>/dev/null
touch $OUT/results-invalid.jsonl; cp $OUT/results-invalid.jsonl $D/invalid.jsonl; cp $OUT/results.jsonl $OUT/proxy-usage.ndjson $OUT/driver.log $D/
echo "box $BOX: $(wc -l < $D/collect.jsonl) valid trials, $(wc -l < $D/invalid.jsonl) set aside; check: $(head -1 $D/still-invalid.txt); disk-hit non-pass: $(grep -c '"verifier_enospc": true' $D/sweep.jsonl)"
tar czf /tmp/box-$BOX.tgz -C /tmp box-$BOX && python3 /tmp/up.py --name box-$BOX.tgz /tmp/box-$BOX.tgz 2>/dev/null | jq -r '"FILE " + .file.id'
