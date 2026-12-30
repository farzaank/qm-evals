# What the records measure

## Design

These studies span multiple builds. The original Terminal-Bench setups are described in the [repository index](../README.md). The 6,336-attempt selection study and separate 296-run replication use [QM at 8d277c99](https://github.com/yc-software/qm/tree/8d277c99a969f7a0e58626cfe571af13c53bee65). A reduced adapter invoked `createAgent` and `runTurn` with the real coding skill and shell/file tools, isolated offline workspaces and metered model requests. The tools did not run in a production chat or a live release pipeline. Writers in the selection study were Sonnet 5.5 and Haiku 5.5 at high effort; the native selector used Haiku 5.5. The functional replication used Sonnet 5.5 high. No production code was changed.

A selector decision is not proof that the writer saw it. Where exposure was measured we looked for the rule identifier in a writer request and checked when the working tree was first observed modified. This is a proxy for delivery before editing, not for reading or understanding. Several conditions supplied context in the initial system message, so their comparison with later steering also changes timing.

The selection experiment specified workflow generation and administrative records as its two primary contrasts before collecting the scored attempts. Within each family the same task ran on both writers and on two workers. Worker and repetition are confounded. Dispatch order was shuffled and reversed on the other worker; completion order need not be identical. A random set of five was drawn **once per task** and reused across four outputs. The paired template bootstrap resamples tasks with their writer and worker blocks intact. Reported primary intervals used 40,000 resamples; the sign test counts non-tied template totals, doubling p for the two planned contrasts. On workflows, 20 templates favored ranking, zero favored the draw and four tied (adjusted p ≈ 0.00000381). On records it was two vs one with 21 ties. The two-rule interval comes from the exact paired cluster resampling distribution. Correlated templates limit external validity. No population rate or equivalence test is implied.

### Interventions in the selection wave

- `off`: coding skill only. `remind`: a general request to consider safeguards and follow repository conventions. `stock`: native selection from the [original 43](https://github.com/yc-software/qm/blob/8d277c99a969f7a0e58626cfe571af13c53bee65/skills-seed/auto-pilot/generic-guardrails.md).
- `native`: native selection from a revised 43 plus seven portable additions. `full`: all 50 at the start. `generic`: lexical five from the revised 43 alone. This is not a clean comparison of adding seven rules to stock: 12 other texts changed too.
- `selected` and `random`: a deterministic BM25-style ranker on the request or a seeded draw, five items from the same library. Terms from title and applicability count twice, followed by action and prohibition; unique prompt words, length normalization, stable tie breaks. Results went through QM's steering path. No selector model in these two arms. Five rules match counts, not lengths. The `original` study uses only the stock 43 for both. `catalog` and `lottery` are an alternative library with imported general project guidance; not actual work in those projects.
- `pointer`: explicit path to an accessible standards file. `swap`: originally intended to remove the pipeline instruction but did not, since the ranker never chose it. `insert`: force that instruction into slot five. `single`: supply only it. `index`: use keyword assistance as well. `pin`, `least`, `both`, `neither`: keep or replace two explicit workflow instructions, all with the same other three.

### Grading

A workflow had to match the requested triggers, job, sequence, runtime, commands and artifacts. The frozen functional label also required recognized references from a local release inventory. `shape` ignores versions. `pin` requires every action to use its approved commit; `least` records an explicit effective read-only contents declaration with no extra access. This does not tell us what implicit permissions would have been. The joint outcome requires the job and both conventions. No workflow was executed. A second offline parse of all 3,936 submissions agreed on both practice flags; allowing a redundant success condition would move one ranked rewording result from 88 to 89. We kept 88.

Administrative requests required a working business operation and the expected structured completion record. A replay with different operator values agreed across 785 distinct task/patch pairs. One apparent success lacked a selector usage receipt and counted as a miss. Tracing tasks used two phrasings per template, with and without a direct cue. Positive compliance tests do not constitute security evaluations.

## Reading the data

Keep bit columns as **text**. Spreadsheet conversion loses leading zeroes. Each character is one task in ascending task-key order within a matched stratum (`1` yes, `0` no, `-` unavailable); empty columns do not apply. Align **only** within a stratum; position 3 in one family need not be position 3 in another. `seconds` on matrix rows sums agent time, not wall time. Score matrices omit full prompts, source patches and identities; the purpose is to check counts and paired comparisons without executing untrusted output. The verifier reads only the files next to it. Its checks are consistency checks, not a model reproduction.

| File in `data/` | Unit and keys | Relevant fields |
|---|---|---|
| `april.csv` | 20 manifest lines per arm, sorted numerically: 3, 12, 13, 17, 29, 32, 38, 39, 42, 44, 58, 63, 65, 66, 70, 74, 75, 79, 84, 87 | `passed`, `rules` (writer exposure where available) |
| `discovery.csv` | suite × arm | `functional`, local `policy`, `both`, observed directory error `cwdErr`. On public tasks use functional only. `fresh` is the holdout, `position` is a follow-up, `monthly` is a new retest. |
| `revision.csv` | suite × arm | `contract`, `joint`, early data-minimization rule `netBefore`, project requirement in pre-edit tool output `docsSeenBefore`. `study` and `mini` reuse tasks with different writers. |
| `oversight.csv` | suite × arm | Test tasks: `green`, `joint`, early coverage `ciEarly`. Handoffs: `correct`, `abstain`, `falseGreen`, `falseRed`. Unknown is not a correct binary classification. |
| `selection.csv` | study × family × wording variant × writer × machine × arm | Original record and workflow comparisons = `bridge`. `route` and `extension` = tracing tasks. `parity`, `cue`, `original`, `portability`, `factorial` = documented policy, reduced cues, stock library, reworded prompts and two-slot studies. |
| `conditions.csv`, `resources.csv` | Re-aggregations of `selection.csv` only | Pooled counts and token/time receipts. Not additional attempts. `all` is already a total. |
| `features.csv` | One attempt per row | `original` means feature requests, not necessarily the first pilot. Only `phase=feature` is the 96-run pilot. `loaded` spans projects and exercises. Some conditions split across machines rather than repeating on each. |
| `repeat.csv` | Block × task × arm | Fresh functional replication, `strict` needs exit zero, `selected` means writer exposure, `replayMatches` checks both scores, test count and exit. |
| `migrations.csv` | Phase × module × wording × repeat if applicable × arm | `joint` includes retained checks. `direct` = two rules, `coverage` = one. `baseExamples` and `observedExamples` count example hashes in fully completed groups, not individual test items. |
| `terminal.csv` | One historical attempt index per task, three harness outcomes | `qm` main, `cc` Claude Code, `oc` OpenCode. Includes errors and marks the substitution. |

Arm names are local to each wave. For example, `revised` in the migration work extends the original rules with coverage and reporting, not the 12 rewrites. A `full` payload is not the same size across waves. The [chronology](LOG.md) gives the critical comparisons.

## Cost boundaries

The 6,336-attempt study finished 6,335 sessions. In 41,055 calls we measured 560,282,452 logical tokens: 541,120,809 writer and 19,161,643 selector. Of the total, 485,626,137 were cached reads. Agent time summed to 114,095.88 seconds across parallel workers. First metered call to last receipt spanned 9,325.64 seconds, gaps included. Rate-based estimate $111.42 plus $0.01361 reserved for the missing receipt. Selector requests often overlapped writer requests: 5,037.97 seconds of concurrent requests vs 3,206.48 seconds selector-only. Do not add request durations to estimate turn latency. Costs are model estimates, not invoices or infrastructure costs. The earlier feature work and later replication are separate, as are smoke checks and study administration.
