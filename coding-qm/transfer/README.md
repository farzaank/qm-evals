# When instructions change a runnable artifact

December 29, 2026 (Pacific). **1,848 additional attempts**, separately scored. [Original work](../README.md) · [Design and grading](DESIGN.md) · [Data dictionary](data/README.md)

Two versions of a command-line app took the same arguments, produced the same answers and used the same pinned Python image. One had a single extra instruction: `USER 65534`. The CLI tests could not tell them apart.

We can isolate the effect of the relevant guidance. We can also ask how likely different selectors are to deliver it. Those are different experiments.

## Three things we learned

1. **What the writer saw mattered.** In a [controlled deletion study](SENTENCES.md), five guidance entries stayed fixed. Restoring two sentences changed joint success from 9/96 to 58/96. Operational success was 94/96 in both conditions. Removing just the non-root sentence while keeping the digest sentence took the score from 58 to six. Across the full factorial, restoring non-root guidance increased adoption by 44.8 percentage points. Pinning was already at a ceiling.
2. **Reading the rule text helped one selector, not the other.** In the [automatic retrieval study](IMAGES.md), indexing the bodies gave 31/48 joint passes vs 1/48 for title and applicability alone and 6/48 for a random five. The native model selector got 3/48. In a separate [chooser follow-up](#showing-the-native-chooser-the-action), adding full action text to selector descriptions did not solve the problem. The lexical ranker and native selector are not interchangeable.
3. **The control set the high-water mark.** A short up-front reminder to consider production container security and reproducibility got 34/48 under the original grader, and 48/48 after separately verifying a valid line-wrapping pattern the grader excluded. Giving all 83 rules up front got 39/48. Ranking cut logical tokens by two thirds vs full context but was not the best intervention here. None of this is a security benchmark score.

The first two, separately planned developer-tool studies had smaller differences than the deployment follow-up. [Test migrations](TESTS.md): ranked vs random 59 vs 53 of 60, all 360 commands green. [Real package migrations](WHEELS.md): 34 vs 30 of 48, with substantial loss of submissions under one harness layout. Neither cleared the original paired comparison criterion. We retained the negative results and did not add trials to the original denominators.

## A working-directory fix changed what we could collect

After observing checkout errors we ran a fresh 192-attempt comparison across the same 24 package releases, two writers and two instruction conditions. We varied whether the advertised working directory was an alias or the real checkout. An alias can change the meaning of an ordinary directory copy. This finding is about **the experimental adapter**, not a measured incident rate in production QM.

| Layout | Haiku patches | Sonnet patches | Total patches | Operational | Same wheel contract |
|---|---:|---:|---:|---:|---:|
| Alias | 33/48 | 48/48 | 81/96 | 72/96 | 59/96 |
| Real directory | 45/48 | 48/48 | 93/96 | 85/96 | 69/96 |

Capture improved 12.5 points (95% paired release bootstrap 4.2 to 20.8; 15 gains, three losses, 78 ties). Ten release totals improved, two declined and 12 tied; two-sided sign p = .0386 before any adjustment. All 11 observed worktree errors were in Haiku's alias condition. The real-directory condition had no such errors, but still had three empty patches. This is an exploratory diagnosis, not grounds to replace the original scores. [Records](data/layout.csv) · [Meter](data/layout-meter.csv)

## Showing the native chooser the action

In this 288-attempt follow-up, each selection saw 83 candidates. We changed only the descriptions for 40 imported items. In the matched arm each item was described by its own action. In the rotated arm the same action texts were assigned to other entries in the same category. If selected, the original ID always delivered its own action to the writer. We checked the mapping and writer-side payloads. These inputs strongly favor repeated content and may be cached. A rotated description is an active mismatch, not a neutral baseline.

| Chooser input | Any early rule | Early imported entry | Ran | Joint | Logical tokens | Mean agent time |
|---|---:|---:|---:|---:|---:|---:|
| Broad categories | 60/96 | 0/96 | 95/96 | 7/96 | 9.42M | 17.8s |
| Matched action | 47/96 | 0/96 | 96/96 | 0/96 | 11.12M | 20.0s |
| Rotated actions | 33/96 | 1/96 | 96/96 | 1/96 | 11.26M | 30.7s |

The planned matched vs rotated comparison had one loss and 95 ties. The selector saw all 40 descriptions in both extended arms, yet it delivered **no imported project item at all** in the matched arm. Twenty rotated attempts had an incomplete selection response versus none in the other two arms. There is no demonstrated gain. A choice of no rule, a failed selection, and a selected rule that the agent did not apply require different diagnoses. [Records](data/selector.csv) · [Meter](data/selector-meter.csv)

## Accounting and reproduction

| New study | Attempts | Calls | Logical tokens | Agent seconds | Estimated USD |
|---|---:|---:|---:|---:|---:|
| Test changes | 360 | 2,566 | 33,551,889 | 6,949.00 | 5.57 |
| Wheel migrations | 288 | 3,268 | 73,411,296 | 20,858.20 | 14.26 |
| Checkout paths | 192 | 1,884 | 44,927,148 | 13,306.54 | 8.32 |
| Image retrieval | 336 | 2,101 | 35,218,689 | 6,908.22 | 6.12 |
| Sentence removal | 384 | 2,029 | 31,199,858 | 7,338.60 | 7.26 |
| Chooser descriptions | 288 | 2,903 | 31,801,534 | 6,567.10 | 5.68 |
| Total | 1,848 | 14,751 | 250,110,414 | 61,927.66 | 47.20 |

Totals use unrounded values. There were 210,963,813 cached reads and 13,218,013 selector tokens (overlapping categories), no missing call receipts. First to last scored call spanned 40 minutes 8 seconds in parallel. Summed agent time was 17 hours 12 minutes. The estimate covers scored calls only, not research administration or infrastructure. In 51 attempts the checkout was not collectable. All 1,797 available regrades, including empty diffs and unsupported syntax, agreed with their primary flags. Rejection is not an executed artifact.

Run `python3 coding-qm/transfer/recount.py` from the repository root. It recomputes the key paired effects, exact empirical case-bootstrap intervals, sign tests and resource totals from the reduced scores. Keep [case order](data/cases.csv) fixed and read bit strings as text. This is an offline recount, not a public release of third-party catalogs or private model traces. Reused tasks and repeated writers are not independent projects; no pooled success rate is meaningful.