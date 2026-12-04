#!/usr/bin/env python3
"""Print each scored trial's verifier counts and failed test names. Run from ~/workspace/t41."""
import json, glob, os
for d in sorted(glob.glob("run/jobs/opus-*/*/")):
    v = d + "verifier/"
    if not os.path.isdir(v):
        continue
    job = d.split("/")[2]
    line = job
    try:
        line += " reward=" + open(v + "reward.json").read().replace("\n", "").replace(" ", "")[:40]
    except Exception:
        line += " reward=?"
    try:
        c = json.load(open(v + "ctrf.json"))["results"]
        s = c["summary"]
        line += " tests %d failed %d" % (s["tests"], s["failed"])
        for t in c["tests"]:
            if t.get("status") != "passed":
                line += "\n   - %s: %s" % (t.get("name"), (t.get("message") or t.get("trace") or "")[:220].replace("\n", " "))
    except Exception as e:
        line += " (no ctrf: %s)" % type(e).__name__
        try:
            tail = open(v + "test-stdout.txt", errors="replace").read().strip().splitlines()[-3:]
            line += "\n   " + " | ".join(x[:160] for x in tail)
        except Exception:
            pass
    print(line)
