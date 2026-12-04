# QM coding-pack vs base, full Terminal-Bench 2.1 set (52 tasks x 3)

Runs Garry's Harbor rig for two QM commits side by side, with the model forced to `claude-opus-5-5` (effort high, adaptive
thinking) through the YC model gateway. Results: `../results/report.md`, one row per counted trial in `../results/trials.jsonl`,
runs set aside in `../results/invalid.jsonl`.

| file | what it does |
|---|---|
| `setup.sh` | provisions a machine: Docker, egress proxy with the blocklist, Harbor 0.24.0, tb21 checkout, QM images |
| `full_agents.py` | the two arms: `FrontierQmCodingPack` (5efec128) and `FrontierQmCodingPackBase` (3a305695) |
| `services.sh`, `strip-query.ts` | gateway relay, metering proxy, broker |
| `plan.json`, `plan-extra.json`, `plan-rerun*.json` | which (task, attempt) units each machine ran; extras are units handed to idle machines, reruns are spoiled trials |
| `driver.py` | scheduler: one Harbor job per trial, both arms of a unit started together, infra faults retried |
| `go.sh`, `extra.sh`, `restart.sh`, `rerun.sh`, `handoff.py` | start, hand over, restart |
| `status.sh`, `janitor.py`, `raise.py` | progress, image cleanup, raise the metering lease |
| `invalidate.py`, `sweep.py` | set aside results the rig decided (spend cap refusals, tests out of disk, setup timeouts) |
| `collect.py`, `finish.sh`, `agg.sh`, `aggregate.py` | per-machine collection, merge, report |
| `garry/` | Garry's published per-trial results used for the reference rows |

Lessons for a rerun: give each machine at least 40 GB of disk (several task test suites install a 5–6 GB torch), and set
the metering lease well above expected spend, because cut-off calls are charged a full reservation.
