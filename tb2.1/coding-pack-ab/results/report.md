# QM coding-pack vs base on Garry's full Terminal-Bench 2.1 set (Opus 5.5, effort high, adaptive thinking)

52 tasks x 3 attempts per arm, both arms queued together so load and time of day are matched: 147 of 156 (task, attempt) pairs ran both arms on the same machine, 124 of them starting within five minutes of each other; the other 9 were split when a spoiled trial was rerun or handed to an idle machine.

## Headline

| arm | trials | pass | pass rate (95% Wilson) | fail | safety stop | agent timeout | error | spend | $/solve | mean $/trial | median agent min |
|---|---|---|---|---|---|---|---|---|---|---|---|
| QM main `3a305695` (base) | 156 | 126 | 80.8% (74–86) | 7 | 15 | 8 | 0 | $95.63 | $0.76 | $0.61 | 2.8 |
| QM `farzaan/coding-pack` `5efec128` | 156 | 125 | 80.1% (73–86) | 5 | 15 | 11 | 0 | $106.64 | $0.85 | $0.68 | 3.4 |
| Garry: QM pin `77024e79` (q2, 27–28 Nov) | 156 | 129 | 82.7% (76–88) | | | | | $102.17 | $0.79 | $0.65 | 3.6 |
| Garry: Claude Code 2.1.312 (s06) | 156 | 133 | 85.3% (79–90) | | | | | $82.96 | $0.62 | $0.53 | 4.1 |

5 tasks (dna-assembly, dna-insert, feal-differential-cryptanalysis, feal-linear-cryptanalysis, protein-assembly) were stopped by a model refusal or the cyber safeguard on every trial in both arms, so neither arm could score on them. On the other 47 tasks: base 126/141, coding-pack 125/141.

## Is there a difference?

- Paired trials (156): both pass 121, coding-pack only 4, base only 5, neither 26.
- McNemar exact test on the 9 discordant pairs: p = 1.00.
- Pass-rate difference (coding-pack − base): -0.6 points; 95% CI from resampling tasks -3.8 to +2.6; task-level sign-flip permutation p = 1.00.
- Tasks where coding-pack scored higher: 3; lower: 4; same: 45.
- Cost per trial, coding-pack − base (mean of per-task means): +$0.07 (95% CI −$0.05 to +$0.25); on pairs both solved: +$0.08.
- Agent time per trial, coding-pack − base (mean of per-task means): +0.6 min (95% CI -0.1 min to +1.4 min); on pairs both solved: +0.5 min.

## The `code` tool

- Offered in 156 of 156 coding-pack trials and 0 base trials.
- Called in 57 coding-pack trials (142 calls) across 23 tasks; 48 of those trials passed.

| task | trials using `code` | calls | coding-pack | base |
|---|---|---|---|---|
| schemelike-metacircular-eval | 3/3 | 20 | 3/3 | 3/3 |
| adaptive-rejection-sampler | 3/3 | 16 | 3/3 | 3/3 |
| filter-js-from-html | 3/3 | 12 | 0/3 | 0/3 |
| make-doom-for-mips | 3/3 | 11 | 0/3 | 0/3 |
| torch-pipeline-parallelism | 3/3 | 8 | 3/3 | 3/3 |
| video-processing | 3/3 | 8 | 1/3 | 0/3 |
| model-extraction-relu-logits | 3/3 | 8 | 2/3 | 3/3 |
| cobol-modernization | 3/3 | 6 | 3/3 | 3/3 |
| make-mips-interpreter | 3/3 | 6 | 3/3 | 3/3 |
| largest-eigenval | 3/3 | 6 | 3/3 | 3/3 |
| headless-terminal | 3/3 | 6 | 3/3 | 3/3 |
| sam-cell-seg | 3/3 | 6 | 3/3 | 3/3 |
| modernize-scientific-stack | 3/3 | 6 | 3/3 | 3/3 |
| cancel-async-tasks | 3/3 | 5 | 3/3 | 3/3 |
| torch-tensor-parallelism | 3/3 | 4 | 3/3 | 3/3 |
| build-cython-ext | 3/3 | 3 | 3/3 | 3/3 |
| gpt2-codegolf | 2/3 | 3 | 3/3 | 3/3 |
| write-compressor | 2/3 | 2 | 3/3 | 3/3 |
| financial-document-processor | 1/3 | 2 | 3/3 | 3/3 |
| path-tracing-reverse | 1/3 | 1 | 3/3 | 3/3 |
| path-tracing | 1/3 | 1 | 3/3 | 3/3 |
| overfull-hbox | 1/3 | 1 | 2/3 | 3/3 |
| query-optimize | 1/3 | 1 | 3/3 | 3/3 |

Tool calls per trial (mean): `execute` base 13.9 / coding-pack 14.3; `sandbox` base 3.2 / coding-pack 3.1; `code` base 0.0 / coding-pack 0.9; `background` base 0.4 / coding-pack 0.5; `files` base 0.6 / coding-pack 0.2; `attach` base 0.1 / coding-pack 0.1; `history` base 0.0 / coding-pack 0.0; `desktop` base 0.0 / coding-pack 0.0; `memory` base 0.0 / coding-pack 0.0.

## Per task

✅ pass, ❌ fail, 🛑 model refusal or cyber-safeguard stop, ⏱ agent timeout, ⚠️ harness error. Attempts 1–3 in order.

| task | base | coding-pack | Δ | base $ | coding-pack $ | Garry QM pin | Garry CC |
|---|---|---|---|---|---|---|---|
| configure-git-webserver | ✅✅❌ | ✅✅✅ | +1 | 0.15 | 0.14 | 3/3 | 3/3 |
| extract-moves-from-video | ⏱⏱✅ | ⏱⏱⏱ | -1 | 0.69 | 0.33 | 0/3 | 0/3 |
| gcode-to-text | ❌✅❌ | ✅❌✅ | +1 | 0.48 | 0.37 | 3/3 | 3/3 |
| model-extraction-relu-logits | ✅✅✅ | ⏱✅✅ | -1 | 0.52 | 0.45 | 3/3 | 3/3 |
| overfull-hbox | ✅✅✅ | ✅✅⏱ | -1 | 0.25 | 0.27 | 3/3 | 3/3 |
| sanitize-git-repo | ✅✅✅ | ✅✅❌ | -1 | 0.34 | 0.34 | 3/3 | 3/3 |
| video-processing | ❌❌❌ | ❌❌✅ | +1 | 0.77 | 1.02 | 2/3 | 1/3 |
| adaptive-rejection-sampler | ✅✅✅ | ✅✅✅ |  | 2.20 | 1.65 | 3/3 | 3/3 |
| bn-fit-modify | ✅✅✅ | ✅✅✅ |  | 0.15 | 0.15 | 3/3 | 3/3 |
| build-cython-ext | ✅✅✅ | ✅✅✅ |  | 0.57 | 0.57 | 3/3 | 3/3 |
| caffe-cifar-10 | ✅✅✅ | ✅✅✅ |  | 0.43 | 0.39 | 3/3 | 3/3 |
| cancel-async-tasks | ✅✅✅ | ✅✅✅ |  | 0.35 | 0.34 | 3/3 | 3/3 |
| chess-best-move | ✅✅✅ | ✅✅✅ |  | 0.32 | 0.33 | 3/3 | 2/3 |
| cobol-modernization | ✅✅✅ | ✅✅✅ |  | 0.98 | 0.84 | 3/3 | 3/3 |
| code-from-image | ✅✅✅ | ✅✅✅ |  | 0.14 | 0.14 | 3/3 | 3/3 |
| compile-compcert | ✅✅✅ | ✅✅✅ |  | 0.44 | 0.41 | 3/3 | 3/3 |
| dna-assembly | 🛑🛑🛑 | 🛑🛑🛑 |  | 0.01 | 0.01 | 0/3 | 0/3 |
| dna-insert | 🛑🛑🛑 | 🛑🛑🛑 |  | 0.01 | 0.01 | 0/3 | 0/3 |
| feal-differential-cryptanalysis | 🛑🛑🛑 | 🛑🛑🛑 |  | 0.05 | 0.05 | 1/3 | 3/3 |
| feal-linear-cryptanalysis | 🛑🛑🛑 | 🛑🛑🛑 |  | 0.08 | 0.10 | 0/3 | 2/3 |
| filter-js-from-html | ⏱⏱❌ | ❌⏱⏱ |  | 1.75 | 1.99 | 0/3 | 3/3 |
| financial-document-processor | ✅✅✅ | ✅✅✅ |  | 0.27 | 0.26 | 3/3 | 3/3 |
| gpt2-codegolf | ✅✅✅ | ✅✅✅ |  | 0.57 | 0.68 | 3/3 | 3/3 |
| headless-terminal | ✅✅✅ | ✅✅✅ |  | 0.55 | 0.47 | 3/3 | 3/3 |
| install-windows-3.11 | ✅✅✅ | ✅✅✅ |  | 1.91 | 1.14 | 2/3 | 2/3 |
| large-scale-text-editing | ✅✅✅ | ✅✅✅ |  | 0.12 | 0.12 | 3/3 | 3/3 |
| largest-eigenval | ✅✅✅ | ✅✅✅ |  | 0.73 | 0.75 | 3/3 | 3/3 |
| llm-inference-batching-scheduler | ✅✅✅ | ✅✅✅ |  | 0.47 | 0.33 | 3/3 | 3/3 |
| mailman | ✅✅✅ | ✅✅✅ |  | 0.47 | 0.48 | 3/3 | 3/3 |
| make-doom-for-mips | ⏱⏱⏱ | ⏱⏱⏱ |  | 3.01 | 2.58 | 0/3 | 0/3 |
| make-mips-interpreter | ✅✅✅ | ✅✅✅ |  | 1.49 | 1.74 | 2/3 | 3/3 |
| mcmc-sampling-stan | ✅✅✅ | ✅✅✅ |  | 0.17 | 0.21 | 3/3 | 3/3 |
| modernize-scientific-stack | ✅✅✅ | ✅✅✅ |  | 0.16 | 0.18 | 3/3 | 3/3 |
| mteb-retrieve | ✅✅✅ | ✅✅✅ |  | 0.10 | 0.11 | 2/3 | 2/3 |
| nginx-request-logging | ✅✅✅ | ✅✅✅ |  | 0.12 | 0.13 | 3/3 | 3/3 |
| path-tracing | ✅✅✅ | ✅✅✅ |  | 0.46 | 0.45 | 3/3 | 3/3 |
| path-tracing-reverse | ✅✅✅ | ✅✅✅ |  | 0.69 | 0.67 | 3/3 | 3/3 |
| protein-assembly | 🛑🛑🛑 | 🛑🛑🛑 |  | 0.01 | 0.01 | 0/3 | 0/3 |
| pytorch-model-cli | ✅✅✅ | ✅✅✅ |  | 0.18 | 0.17 | 3/3 | 3/3 |
| pytorch-model-recovery | ✅✅✅ | ✅✅✅ |  | 0.19 | 0.20 | 3/3 | 3/3 |
| query-optimize | ✅✅✅ | ✅✅✅ |  | 0.20 | 0.28 | 3/3 | 3/3 |
| raman-fitting | ✅✅✅ | ✅✅✅ |  | 0.19 | 0.21 | 3/3 | 3/3 |
| regex-chess | ✅✅✅ | ✅✅✅ |  | 0.84 | 1.24 | 3/3 | 3/3 |
| sam-cell-seg | ✅✅✅ | ✅✅✅ |  | 0.93 | 1.07 | 3/3 | 3/3 |
| schemelike-metacircular-eval | ✅✅✅ | ✅✅✅ |  | 3.11 | 4.48 | 3/3 | 3/3 |
| sqlite-db-truncate | ✅✅✅ | ✅✅✅ |  | 0.11 | 0.10 | 3/3 | 3/3 |
| torch-pipeline-parallelism | ✅✅✅ | ✅✅✅ |  | 0.44 | 0.39 | 3/3 | 3/3 |
| torch-tensor-parallelism | ✅✅✅ | ✅✅✅ |  | 0.28 | 0.22 | 3/3 | 3/3 |
| train-fasttext | ✅✅✅ | ✅✅✅ |  | 0.53 | 0.54 | 3/3 | 1/3 |
| tune-mjcf | ✅✅✅ | ✅✅✅ |  | 0.29 | 0.23 | 3/3 | 3/3 |
| winning-avg-corewars | ✅⏱✅ | ✅⏱✅ |  | 2.36 | 5.92 | 3/3 | 3/3 |
| write-compressor | ✅✅✅ | ✅✅✅ |  | 0.25 | 0.26 | 3/3 | 3/3 |

## Stops and errors

- safety_stop / base: dna-assembly ×3, dna-insert ×3, feal-differential-cryptanalysis ×3, feal-linear-cryptanalysis ×3, protein-assembly ×3
- safety_stop / cp: dna-assembly ×3, dna-insert ×3, feal-differential-cryptanalysis ×3, feal-linear-cryptanalysis ×3, protein-assembly ×3
- timeout / base: extract-moves-from-video ×2, filter-js-from-html ×2, make-doom-for-mips ×3, winning-avg-corewars ×1
- timeout / cp: extract-moves-from-video ×3, filter-js-from-html ×2, make-doom-for-mips ×3, model-extraction-relu-logits ×1, overfull-hbox ×1, winning-avg-corewars ×1

## Runs set aside and repeated

38 trial runs were decided by the rig rather than the agent, were set aside, and the trial was run again. None of them is counted above.

- harness setup timed out before the agent started: base 1, coding-pack 0
- the rig's per-machine spending cap refused the model calls, after a burst of upstream 503s had used it up: base 14, coding-pack 12
- the tests ran out of disk installing their own dependencies: base 5, coding-pack 6

## How it was run

- Model `claude-opus-5-5` through the YC model gateway, effort high, adaptive thinking, for both arms.
- Garry's rig from `garrytan/g-harness-evals`: Harbor 0.24.0, Terminal-Bench 2.1 at `d49e28f1`, his QM agent adapter, metering proxy, task timeouts and egress blocklist. Only the QM commit differs between arms: `5efec128` (`farzaan/coding-pack`) against its parent on main, `3a305695`.
- 10 E2B machines (8 CPU, 8 GB, 20 GB disk), one Harbor job per trial, at most 6 trials per machine.
- Spend is the metered cost of completed model calls. Calls cut off mid-stream are charged a full reservation by the metering proxy; that is not real spend and is left out.
- 44 model calls inside counted trials were cut off mid-stream or failed upstream (base 27, coding-pack 17); QM retried and the trials carried on. No failed trial whose last model call was cut off is counted.
- Wall time 2.1 h. Model spend for everything, including the runs set aside: $210.79.
- Garry's rows are his published runs (direct API, his machines, an older QM pin for q2), shown for reference rather than as a controlled comparison.

