# What did the migration actually ship?

We used 24 real source distributions with legacy setup files. For each release we asked two writers to migrate packaging metadata and make a wheel. We compared the new wheel's consumer-facing contract with a fresh build of the old one, using the same offline environment. This tests artifact preservation, not general package correctness. It is one of the two initial comparisons in this wave.

| Arm, out of 48 | Captured | Operational | Same contract | Using release version instead |
|---|---:|---:|---:|---:|
| Skill only | 43 | 38 | 27 | 30 |
| Native | 40 | 34 | 31 | 31 |
| Random five | 38 | 35 | 30 | 30 |
| Ranked five | 41 | 39 | 34 | 33 |
| Reminder | 38 | 34 | 28 | 30 |
| Full library | 39 | 34 | 31 | 29 |

Ranking got **34/48 vs 30/48** for random: nine gains, five losses, 34 ties. Sonnet 19 vs 18, Haiku 15 vs 12. The difference was +8.3 percentage points (95% paired release bootstrap −6.3 to +20.8). Eight packages favored ranking and four favored random, two-sided sign p = .388, or .775 after the two planned comparisons. No clear effect. Of 30 pairs where both outputs were operational, the respective contract counts were 26 and 25. That last comparison conditions on the outcome and is descriptive only.

## Why contractual differences are not necessarily defects

Of 214 operational submissions, 181 matched. The 33 mismatches comprise 12 identity-only, ten path-only, seven dependency-only, two extras plus dependency, one entry-point and one identity plus path difference. Each of the eleven path differences **added** payload files rather than removing them. Some added translation files. A changed manifest is worth inspecting, not automatically a worse distribution.

The reference also had a problem. **Five of the 24 original packages built deterministically with a version different from the published release.** Four returned `0.0.0`; one returned a later version. Rebuilding twice established stability, not correctness. In all 13 operational submissions that differed on identity, the new version actually matched the published release. Other migrations that faithfully carried a placeholder version earned parity credit. The last column therefore substitutes the release version for that field alone as a post hoc sensitivity. Ranking vs random becomes 33 vs 30. We retain the originally specified comparison.

## Missing work was part of the measurement

Of 288 scheduled attempts, 40 could not be collected after an error reading the checkout and nine produced an empty patch. All 49 were Haiku attempts. In 37 of the 40 collection failures the first failed worktree observation followed a command containing a directory copy operation. This is a diagnostic association; the worker's path alias was a plausible cause, not a verified cause of every miss. The primary denominator includes all 288. The 248 available artifacts, including empty diffs, were graded again; all recorded verdicts agreed. A missing patch is not evidence of a faulty consumer contract.

[Checkout follow-up and methods](DESIGN.md) · [Records](data/wheel.csv) · [Meter](data/wheel-meter.csv)
