# Separate replication: 296 new attempts

The original numbers remain unchanged. Neither these attempts nor the historical scorecards at the end are part of the 6,336-attempt selection study.

## 1. Same features, new generations

Two new blocks repeated all 12 feature requests in ten Python projects across four conditions. Same source images, prompt text, Sonnet 5.5 high and scoring rules. The original blocks ran on separate workers; the new ones ran sequentially on one worker. The sample was deliberately chosen for bounded offline functionality work. This doubles the number of pilot traces, not the task count. It is not the SusVibes security evaluation.

| Cohort | Functional | Strict | Dynamic selection: any rule on writer |
|---|---:|---:|---:|
| Original | 96/96 | 80/96 | 0/48 |
| Replication | 95/96 | 79/96 | 0/48 |

One revised-selection mpmath patch timed out at the 180-second grading limit on both the first run and its replay. It remains a miss. PyDash and Babel each had the same one permitted functional failure in all eight attempts per task. Those are still strict misses. The 96 fresh container replays agreed on test counts, exits and both scores. The selector did not actually deliver rules in either dynamic arm. No inference about the effect of a delivered rule follows from their near tie.

## 2. How a passing command lost 109 examples

Ten **constructed** local test projects used real Python modules, two simple local checks and a unittest `load_tests` hook registering examples from the documentation. Plain pytest does not honor that hook. Three additional candidates failed preflight: boltons and TinyDB had baseline failures, and jaraco.classes lacked a dependency. All qualifying cases stayed in the study. This replicates a mechanism in the more-itertools example, not the full upstream suites of ten projects.

In the python-utils fixture, `python -m pytest checks` ran both unit checks and **zero of 109** documentation examples. `python -m pytest --doctest-modules python_utils/converters.py checks` ran both checks and **all 109**. Both returned success. The two-rule run inspected the old command before changing the Makefile.

| First comparison | Short request | Longer request | All checks preserved |
|---|---:|---:|---:|
| Coding skill only | 5/10 | 10/10 | 15/20 |
| Native selection, extended library | 1/10 | 10/10 | 11/20 |
| Coverage and reporting up front | 10/10 | 10/10 | 20/20 |
| Explicit preservation request, no steering | 10/10 | 10/10 | 20/20 |

All 80 commands went green. Every loss dropped every documentation example in its module. On the short wording, selection delivered neither new rule. On the longer wording it supplied only the reporting rule. This does not establish that an empty selection harmed the writer.

**Single-rule control, separate 40 attempts.** Coverage only: 20/20; reporting only: 11/20. Nine paired gains, zero losses and eleven ties, across seven improved setups and three ties. No selector ran. The response is to the content of the instruction, not merely the presence of an extra paragraph. Lengths also differed.

**Wording follow-up, separate 80 attempts.** Designed after seeing where the original failures clustered. Keep the short prompt and add only the words “from unittest” before “to pytest.” Two fresh generations per setup and condition.

| Request | Coding skill | With coverage rule |
|---|---:|---:|
| Short | 5/20 | 20/20 |
| Name the old runner | 9/20 | 20/20 |

All 80 passed. With no rule, naming the old runner helped five setups, hurt two and tied on three. The original longer request had also asked for a check and a handoff, so one cannot attribute its result to naming the runner. Compare the coverage rule with no rule **within this follow-up**: 40/40 vs 14/40. These 80 attempts are not 80 independent projects.

For each of the 200 Makefile changes, clean replay and a separate runtime trace agreed with the original verdict. One instrument identified completed passing groups by example source, expected output and relative line; the other compared individual executed names and indices. The latter recorded 520 distinct baseline example executions summed across the ten modules. Toolz, for instance, had 33 executed vs 22 counted in complete groups. Both methods gave the same preservation decisions. Neither measures arbitrary code coverage.

## 3. Accounting

| Study | Attempts | Model calls | Tokens including cache | Agent seconds | Estimated USD |
|---|---:|---:|---:|---:|---:|
| Feature replication | 96 | 1,062 | 16,686,763 | 5,895.59 | 9.4313 |
| First migration comparison | 80 | 650 | 7,258,408 | 1,544.26 | 2.8040 |
| Single-rule control | 40 | 250 | 3,180,177 | 716.48 | 1.3313 |
| Wording follow-up | 80 | 505 | 6,262,628 | 1,300.66 | 2.3738 |
| Total | 296 | 2,467 | 33,387,976 | 9,456.99 | 15.9404 |

## 4. Historical Terminal-Bench check, no new agents

December 8 Opus 5.5, QM main vs Claude Code vs OpenCode. We recovered 29 triplets from the final saved scorecards, verified duplicate snapshots agreed and retained four QM errors. Two unrelated tasks were excluded from scope. This is neither a full rerun nor the original two-build comparison.

| Dataset | QM | Claude Code | OpenCode |
|---|---:|---:|---:|
| 2.1 · 8 tasks × 3 | 22/24 | 20/24 | 21/24 |
| 2.1 · only complete task sets | 18/18 | 18/18 | 18/18 |
| 4.1 · 5 tasks × 1 | 2/5 | 2/5 | 3/5 |
| 4.1 · only complete triplets | 2/3 | 2/3 | 3/3 |

On 4.1 QM passed CAD and missed audio transcription; Claude Code did the reverse. Both passed the React task. The substituted pretraining task in slot b11 was a QM error and two failures. Dropping that slot gives 2/4, 2/4 and 3/4. Complete cases are a sensitivity check, not a better estimate of reliability.
