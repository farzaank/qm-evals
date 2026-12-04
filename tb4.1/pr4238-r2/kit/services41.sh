#!/usr/bin/env bash
# Start (once) the key relay, Garry's metering proxy and slot broker for this box.
set -euo pipefail
export NO_PROXY=localhost,127.0.0.1,172.17.0.1 no_proxy=localhost,127.0.0.1,172.17.0.1
export PATH=$HOME/.bun/bin:$HOME/.local/bin:$PATH
BOX=${1:?box}; LEASE=${LEASE:-120}; GW=172.17.0.1
KIT=~/workspace/tb41-kit; REPO=~/workspace/g-harness-evals; FH=$REPO/scripts/frontier-harbor; OUT=~/workspace/t41; RUN=$OUT/run
mkdir -p $RUN/jobs $RUN/tasks $OUT/cfg $OUT/logs
(umask 077; printf %s "$MODEL_GATEWAY_TOKEN" > ~/.gwtok.tmp && mv ~/.gwtok.tmp ~/.gwtok)
MODELS=$(cd $FH && $HOME/.fh-venv/bin/python -c 'import frontier_settings as f;print(",".join(f.slot_models("qm","anthropic:claude-opus-5-5")))')
MAXOUT=$(jq '[.models[].max_output_tokens]|max' $FH/pin.json)
[ -f $OUT/.ct ] || (umask 077; openssl rand -hex 32 > $OUT/.ct); CT=$(cat $OUT/.ct)
pgrep -f '[b]un .*tb41-kit/strip-query' >/dev/null || ( env -i PATH=$PATH HOME=$HOME HTTPS_PROXY=$HTTPS_PROXY NO_PROXY=127.0.0.1 UPSTREAM=$MODEL_GATEWAY_URL TOKEN_FILE=$HOME/.gwtok setsid nohup bun $KIT/strip-query.ts >> $OUT/relay.log 2>&1 & )
sleep 1
pgrep -f '[b]un runner/proxy/metering-proxy' >/dev/null || ( cd $REPO; env -i PATH=$PATH HOME=$HOME TZ=UTC NO_PROXY=$NO_PROXY ANTHROPIC_API_KEY=via-relay SHOOTOUT_PROXY_CONTROL_TOKEN=$CT \
  setsid nohup bun runner/proxy/metering-proxy.ts --listen $GW:8790 --budget-ledger $OUT/ledger.sqlite --lease-usd $LEASE --run-id tb41-$BOX \
  --usage-log $OUT/proxy-usage.ndjson --allow-models $MODELS --refuse-hosted-tools --capture-bodies $RUN/jobs --capture-max-bytes 8589934592 --max-output-tokens $MAXOUT \
  --upstream anthropic=http://127.0.0.1:8798 >> $OUT/proxy.log 2>&1 & )
pgrep -f '[b]un .*frontier-harbor/broker' >/dev/null || ( cd $REPO; env -i PATH=$PATH HOME=$HOME TZ=UTC NO_PROXY=$NO_PROXY SHOOTOUT_PROXY_CONTROL_TOKEN=$CT setsid nohup bun $FH/broker.ts --listen 127.0.0.1:8791 \
  --proxy http://$GW:8790 --gateway http://$GW:8790 --models $MODELS --log $RUN/binds.jsonl --capture >> $OUT/broker.log 2>&1 & )
for i in $(seq 30); do curl -fsS $GW:8790/__proxy/status >/dev/null 2>&1 && curl -fsS 127.0.0.1:8791/binds >/dev/null 2>&1 && break; sleep 1; done
curl -fsS $GW:8790/__proxy/status | head -c 160; echo
