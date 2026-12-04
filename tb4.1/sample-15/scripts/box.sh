#!/usr/bin/env bash
# One visit to a box: refresh the gateway token, optionally set the spend lease and release the arms, print one status line.
# usage: box.sh <box> [keep|arms|pause|resume] ; env BUDGET=<usd> MAXTRIALS=<n>
BOX=${1:?box}; MODE=${2:-keep}; OUT=~/workspace/t41; KIT=~/workspace/tb41-kit
[ -n "${MODEL_GATEWAY_TOKEN:-}" ] && (umask 077; printf %s "$MODEL_GATEWAY_TOKEN" > ~/.gwtok.tmp && mv ~/.gwtok.tmp ~/.gwtok)
python3 - "$MODE" <<"P"
import json, os, sqlite3, sys, time
out = os.path.expanduser("~/workspace/t41"); mode = sys.argv[1]
b = os.environ.get("BUDGET")
if b:
    c = sqlite3.connect(out + "/ledger.sqlite", timeout=60)
    c.execute("UPDATE runs SET budget_usd=? WHERE finished_at IS NULL", (float(b),))
    c.execute("INSERT INTO caps (program_cap_usd, kind, reason, by, at) VALUES (?,?,?,?,?)", (float(b), "lease", "set in place", "qm", time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime())))
    c.commit()
p = out + "/capacity.json"
try: cap = json.load(open(p))
except Exception: cap = {}
if mode == "arms": cap["oracle_only"] = False
if mode == "pause": cap["pause"] = True
if mode == "resume": cap["pause"] = False
if os.environ.get("MAXTRIALS"): cap["maxtrials"] = int(os.environ["MAXTRIALS"])
if os.environ.get("MIN_DISK"): cap["min_disk"] = float(os.environ["MIN_DISK"])
json.dump(cap, open(p, "w"))
try:
    c = sqlite3.connect(out + "/ledger.sqlite", timeout=60)
    print("ledger", c.execute("select budget_usd, round(committed_usd,2) from runs").fetchall(), "cap", cap, end=" | ")
except Exception as e: print("ledger?", e, end=" | ")
P
python3 $KIT/status41.py $BOX
tail -n 1 $OUT/driver.log | cut -c1-260
