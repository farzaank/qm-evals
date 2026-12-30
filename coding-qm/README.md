# Coding QM: hardening general agents for coding tasks

Research notebook · December 2026 · [Chronology](LOG.md) · [Methods and data dictionary](METHODS.md) · [Original vs repeat](REPLICATION.md) · [Six further studies, including actual container builds](transfer/README.md)

QM was asked to move `make test` from unittest to pytest on the released source of more-itertools. All 32 migrations came back green. Nine stopped running 152 of the 822 checks. The messages acknowledged a gap or qualified what had been verified. The problem was not a fabricated exit code. It was accepting a different definition of done.

That example motivates three separate questions:

1. **Can the agent do the work?** Compare against an external verifier on a fresh checkout. Fixing the working directory removed 18 path errors in a 20-task retest but did not raise the solve count.
2. **Did it see the requirement in time?** Count actual writer requests, not decisions in a selection log. Naming an otherwise unlisted team handbook changed compliance from 0/24 to 24/24 without changing functional passes. When requirements were already easy to find, four conditions passed the same 56 of 60 tickets.
3. **Did the guidance change the artifact?** Keep the number of rules constant, change their content and inspect the submitted files. Also compare against a plain reminder and giving the writer everything.

## The most diagnostic comparison

In a follow-up, QM wrote 384 workflow files. Every run received five rules. Three stayed fixed. The other two slots held instructions about approved versions and explicit permissions, or other real rules from the library. All 384 files had the requested job structure when versions were ignored. These were static checks, not executed builds.

| Two slots | Approved commit pins | Explicit read-only contents | Both plus required structure |
|---|---:|---:|---:|
| Neither instruction | 32/96 | 7/96 | 6/96 |
| Pinning only | 96/96 | 4/96 | 4/96 |
| Permissions only | 25/96 | 90/96 | 22/96 |
| Both | 93/96 | 89/96 | 89/96 |

The middle rows tell us more than the last one. The instruction about versions changed the versions; the one about permissions changed the declaration. With both versus neither there were 83 paired gains, no losses and 13 ties. The difference was 86.5 percentage points (95% paired template bootstrap, 78.1–93.8). There were 24 related templates, two writers and two runs per writer, **not 96 independent repositories**. The rules addressed the practices we deliberately scored. This tests the effect of the supplied text; it does not show the selector will find those rules, or measure vulnerabilities prevented.

## How well did automatic selection work?

In the two planned comparisons, a local text ranker picked five rules from 50. The control drew five from the same set. Neither was QM's native model selector. The outcome required both the requested behavior and the additional engineering convention.

| Original comparison | Ranked | Random | Paired gains / losses / ties | Difference, 95% template interval |
|---|---:|---:|---:|---:|
| Workflow generation | 96/96 | 20/96 | 76 / 0 / 20 | +79.2 pp [63.5, 92.7] |
| Administrative records | 88/96 | 87/96 | 3 / 2 / 91 | +1.0 pp [−2.1, 5.2] |

A generic reminder also got 96/96 on the original workflows. With a standards document linked in the checkout, **even the coding skill alone got 96/96**. On reworded briefs, loading the full library beat selection. A claim that selection is always better, faster or cheaper would be wrong.

| Reworded briefs, same templates | Joint | Logical tokens | Mean seconds | Estimated cost for 96 |
|---|---:|---:|---:|---:|
| Random five | 5/96 | 6.33M | 14.24 | $1.15 |
| Native selection from 50 | 83/96 | 9.08M | 19.12 | $1.72 |
| Lexical top five | 88/96 | 7.45M | 17.30 | $1.53 |
| All 50 up front | 96/96 | 11.18M | 16.00 | $1.52 |

## Check the numbers

From the repository root, run `python3 coding-qm/verify.py` with Python 3.11 or later. No packages, credentials, network, builds, generated code or model calls are needed. This re-counts the published score records, including paired outcomes. It does **not** rescore the original private workspaces. See [methods](METHODS.md) for boundaries, cost accounting and how to read the CSVs as strings.

The original studies and the 296-run replication are separate snapshots. The [replication](REPLICATION.md) adds a controlled test of the migration example and doubles the QM feature pilot, not the number of independent tasks. This public record contains reduced QM results. Private transcripts, internal links, model request bodies, the unpublished draft and third-party research awaiting release clearance are not distributed here. No production QM change is part of these experiments.
