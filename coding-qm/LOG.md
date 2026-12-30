# Experiment log

This is a chronology of the evidence, including comparisons we would not use as headlines. A run is one attempt in one condition. A score of 24/24 might mean 24 requests in four fictional teams, not 24 products. Counts in this file overlap where a comparison reuses a control or a writer; they must not be added into one benchmark score.

## 1. Start with the harness

The original [2.1 comparison](../tb2.1/coding-pack-ab/results/report.md) used 52 Terminal-Bench tasks, three tries each, Opus 5.5 high. Main passed 126/156, the early pack 125/156. Both passed 121; main alone five, pack alone four, neither 26. Estimated cost per solve moved from $0.76 to $0.85. Claude Code's historical reference was 133/156, not a concurrent randomized arm. [4.1](../tb4.1/sample-15/report.md) was 8/15 for each QM build vs 9/15 for Claude Code. Later targeted reruns of failures, including [PR 4238](../qm-changes/pr4238-coding-pack-2-body.md), address the failure modes that motivated the change; they do not replace either baseline. Retry and infrastructure differences matter.

On 14 Exercism Python exercises run three times on either side of that bundled change, coding-skill exposure rose from 0/42 to 42/42. Both versions passed 42/42. The useful measurement was that the skill now reached the model. The tasks could not establish a benefit in solves.

### Reviewer acceptance and correctness separated

In a simulated review exercise, the first review accepted 17/39 with no guidance, 35/39 with all 43 rules and 32/39 with selected guidance. Fix rounds totaled 28, four and eight. The reviewer knew the rubric. This says little about whether independent functional tests pass. In an earlier notebook exercise the corresponding functional counts were 32, 29 and 32 of 36; joint function plus rubric was 32, 28 and 30.

### The 327-run follow-up

- **156 library attempts.** Mask one of 13 documented more-itertools functions and test against its held-out upstream test class, three runs per condition. Bare, skill, all, selected: 36/39, 39/39, 36/39, 39/39. No rule was selected in the last arm. The six misses included mistakes involving iterators, multiplicity, empty inputs and window spacing.
- **135 specified notebook attempts.** Each of three arms passed all 36 feature checks and nine formatting controls. An explicit 512-character title limit and the 513-character rejection case worked as specified.
- **36 underspecified attempts.** Remove only the size instructions on four features. Each arm still passed 12/12. On rename, all six guarded implementations imposed a 200-character limit; all three skill-only versions accepted 512. The unsupported limit was a behavior probe, not a retroactive failing test. One product decision on three generations per arm does not establish a general tendency.

A selector-only diagnostic paired 28 initial requests with two response formats. Returning only the affirmative probability reduced estimated cost from $0.03892 to $0.02906 (25.3%) and median time from 5.45 to 3.31 seconds. One control was invalid under the strict parser. Eight of 27 comparable pairs chose different sets. This is not a measured end-to-end speedup. A separate one-shot SQLite probe got 6/6 files with the base request, 4/6 with an added check and 4/6 with check plus reminders. The latter two truncated on the third project. A preliminary timing call also exhausted its small output allowance; it was excluded from the balanced comparison, not from the cost record.

## 2. Could the result survive a new benchmark?

April Monthly-SWEBench: 20 tasks from 14 repositories, half labeled bug fixes. The unchanged base failed and the reference passed calibration on each. One attempt per cell ([records](data/april.csv)).

| Condition | Passed | Median seconds | Timeouts / caps |
|---|---:|---:|---:|
| Bare QM | 11/20 | 99.02 | 3 / 1 |
| Coding skill | 14/20 | 80.72 | 0 / 0 |
| Skill with steering | 15/20 | 82.62 | 0 / 0 |
| Claude Code | 14/20 | 82.08 | 2 / 1 |

Steered vs skill: two gains, one loss, 17 ties. **None of those three differences involved a delivered rule.** The only task with rule exposure failed in all four arms. A separate directory-mapping retest on the same 20 removed the observed path errors (18 to zero), reduced writer requests from 262 to 233 and went from 14 to 13 solves. Less friction was real; a solve-rate improvement was not shown.

## 3. Findability and placement

[Discovery wave](data/discovery.csv): 1,306 scored attempts; 36 development attempts and 192 selector-only replays kept out of that denominator. Alongside the public issue retest, this wave included 14 QuixBugs repairs, 12 compatibility-selected SymPy issues from one project and local projects with standards in files or a skill catalog. The SymPy scores are not an official SWE-bench result. A proposed much larger repository-sampling protocol was a design, not a completed dataset.

The fresh holdout had four new fictional teams with six requests each. All 216 attempts passed the ordinary functional grader. Passing the additional team requirement varied:

| How QM could find the convention | Joint / 24 |
|---|---:|
| Unlisted but searchable | 0 |
| Generic nudge in the later skill | 0 |
| Original selector with the handbook unlisted | 13 |
| Short key-only output | 17 |
| Include full rule bodies in selection | 12 |
| Bodies plus short output | 19 |
| Listed by name, listed plus steering, or supplied at start | 24 each |

The 19 vs 13 comparison had eight gains and two losses; exact unclustered two-sided sign p = .109. The editor team moved in the opposite direction to two of the others. A separate placement experiment put the same generic lookup request into the initial instructions (24/24), the end of the skill (1/24), or the top of the skill (0/24). The catalog was tiny, and every task needed a convention. This is a stress test for discovery.

## 4. Change the instructions without changing their identities

[Revision wave](data/revision.csv): 1,375 scored sessions, nine shakedowns excluded. Twelve of 43 rules got broader applicability and more concrete verification language before the 60 new feature requests. The four conditions below are off, stock, revised selection and full revised text.

- Sonnet: each passed the same 57/60 functional and 56/60 joint checks. In 59/60 baseline sessions the project requirements appeared in command output before the first observed edit. Stock and revised selection delivered rules on only one task each. Several misses involved underspecification or an exact grader key. On the same tickets Haiku scored 57, 56, 57 and 57 joint. Neither writer showed an advantage for revised vs off.
- All four arms passed all 40 public programming exercises. Other diagnostics moved documentation, tested 32 additional local data-handling tasks and varied the layout of an analytics integration. With the full event catalog, the relevant rule appeared before editing on 2/35 stock vs 15/35 revised, yet each passed 34/35. A later pointer to the documentation scored 35/35; fresh off and reminder controls each scored 34/35. The 35 events share a single integration.
- The second worker reproduced all 2,590 scored grader return codes and 18 shakedown codes. That verifies replay, not adequacy of the grader.

## 5. Preserve what the tests check

[Oversight wave](data/oversight.csv): 624 scored sessions plus eight shakedowns. On 24 real test classes in each of two discovery layouts, all 192 moves retained the cases. The full more-itertools command exposed the harder case. Under ordinary wording, the coding skill, stock and extended steering each retained all checks in 1/4 attempts. Supplying coverage and reporting guidance first worked in 4/4. When the prompt requested preservation all four arms got 4/4 each. The nine losses all made the same one-line substitution. See [replication](REPLICATION.md) for separate tests of each instruction.

The other 400 sessions concerned handoffs, not coding. Nineteen of 60 original verification jobs failed; 13 of those failures had process exit zero. The coding skill, stock, extended and a direct verifier receipt yielded 26, 27, 26 and 53 correct classifications out of 60. Receipt vs off: 27 gains, no losses. The receipt supplied the answer. A narrower question with evidence scored 80/80. Without current evidence 76 of 80 answers were unknown and four were red. A confident answer is not always the right objective.

## 6. Ask which revision the test actually executed

[Feature and execution series](data/features.csv): 360 attempts on 12 ordinary Python feature requests from SusVibes, including the original 96-run pilot, plus 264 on 33 Exercism exercises. These are functionality-only results. A pass requires a completed, nonempty local test command with the original functional failure allowance; strict also requires exit zero. The original feature pilot got 96/96 functional and 80/96 strict. The two dynamically selected arms exposed no rules on 48 attempts. No new security verdicts were collected.

The pilot, explicit and natural requests, edit ordering, selector placement and source-tracing study reused the same features. In the last study (96 project attempts plus 264 exercises), changing only what the selector saw from a prefix to the full request increased early reporting-rule exposure from 2/90 to 54/90. Verified final-source checks went from 89 to 88. The initial engineering hypothesis that waiting for edits improved final-source verification is **withdrawn**.

Why: of 347 green commands, 139 overlapped a change of source bytes, but 138 of those actually imported the final bytes. Across the 360 attempts, the boundary heuristic accepted 218, direct execution evidence 357. Six had a green check on a non-final revision; three corrected it with a rerun. On Forth, two different implementations both passed all 54 tests; the difference appeared on an additional input. A passing status cannot identify the version tested.

## 7. Isolate selection from delivery and use

[Selection wave](data/conditions.csv): 6,336 QM attempts. The two original comparisons and the two-rule follow-up are in the [main note](README.md). Additional branches, including the failures:

- All 1,440 tracing/route attempts and 576 workflow attempts with an accessible policy document passed. They are ceiling results, not evidence of equivalence.
- Remove the release-catalog cue: ranked five scored 94/96 vs 11/96 random, 66/96 reminder, 81/96 expanded native, 19/96 stock, 96/96 all. Ranking's advantage over the reminder was +30 on Sonnet and −2 on Haiku. Both writers did not benefit equally.
- With only the original library, the text ranker missed the existing pipeline rule on all 24 reworded prompts. A planned swap therefore changed nothing. The original and its unchanged repeat gave 10 and seven explicit read-only declarations in 96 attempts. Deliberately placing that rule fifth yielded 90/96 with 80 gains and zero losses vs original. In 23 of the 80 gains only the permission lines and spacing changed. Exact pinning went from 25 to 24. Keyword assistance raised declarations to 68/96; a reminder reached 95. Deliberate placement is not automatic retrieval.
- Rewording with the expanded library gave the ranking, cost and full-context tradeoff on the [first page](README.md). The two-rule study then held three slots fixed. These are follow-ups on familiar templates, not new replications of the primary comparison.
