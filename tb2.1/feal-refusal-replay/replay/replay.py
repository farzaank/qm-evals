#!/usr/bin/env python3
"""Replay a captured /v1/messages body N times through the key relay and report how each stream ended."""
import json, sys, time, threading, urllib.request
URL = "http://127.0.0.1:8798/v1/messages"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
def one(body, i, out, beta):
    t0 = time.time(); r = dict(i=i, stop=None, err=None, text="", tools=[], out_tok=None, in_tok=None, cached=None, http=None, details=None)
    try:
        h = {"content-type": "application/json", "anthropic-version": "2023-06-01"}
        if beta: h["anthropic-beta"] = beta
        req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers=h)
        with opener.open(req, timeout=900) as resp:
            r["http"] = resp.status
            for raw in resp:
                line = raw.decode("utf-8", "replace").strip()
                if not line.startswith("data:"): continue
                try: ev = json.loads(line[5:])
                except Exception: continue
                t = ev.get("type")
                if t == "message_start":
                    u = ev["message"].get("usage", {}); r["in_tok"] = u.get("input_tokens"); r["cached"] = u.get("cache_read_input_tokens")
                elif t == "content_block_start":
                    cb = ev["content_block"]
                    if cb.get("type") == "tool_use": r["tools"].append(cb.get("name"))
                elif t == "content_block_delta":
                    d = ev["delta"]
                    if d.get("type") == "text_delta" and len(r["text"]) < 400: r["text"] += d.get("text", "")
                elif t == "message_delta":
                    r["stop"] = ev["delta"].get("stop_reason"); r["details"] = ev["delta"].get("stop_details") or {k: v for k, v in ev["delta"].items() if k not in ("stop_reason", "stop_sequence")} or None
                    r["out_tok"] = (ev.get("usage") or {}).get("output_tokens")
                elif t == "error":
                    r["err"] = json.dumps(ev.get("error"))[:300]
    except urllib.error.HTTPError as e:
        r["http"] = e.code; r["err"] = e.read().decode("utf-8", "replace")[:400]
    except Exception as e:
        r["err"] = f"{type(e).__name__}: {e}"[:300]
    r["sec"] = round(time.time() - t0, 1); out.append(r)
def main():
    path, label, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); beta = sys.argv[4] if len(sys.argv) > 4 else ""
    body = json.load(open(path)); out = []; th = []
    for i in range(n):
        t = threading.Thread(target=one, args=(body, i, out, beta)); t.start(); th.append(t); time.sleep(0.4)
    for t in th: t.join()
    out.sort(key=lambda r: r["i"])
    with open("results.jsonl", "a") as f:
        for r in out: f.write(json.dumps({"label": label, **r}) + "\n")
    flagged = sum(1 for r in out if r["stop"] == "refusal")
    print(f"{label}: {flagged}/{n} refused; stops={[r.get(chr(115)+chr(116)+chr(111)+chr(112)) for r in out]}")
    for r in out: print("  ", r["i"], r["http"], r["stop"], "out_tok", r["out_tok"], "sec", r["sec"], "tools", r["tools"], "details", json.dumps(r["details"])[:160], "err", r["err"], "|", " ".join(r["text"].split())[:110])
main()
