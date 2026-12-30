# New test migrations: 360 green commands, 30 smaller suites

Can an intervention that helped in a constructed doctest migration work on different discovery mechanisms? Three other authors built ten small projects each without seeing the treatments. Each group included eight discovery challenges and two routine controls. No project reused the original more-itertools suite. We ran two writers on the same 30 requests, with six conditions per request. The first comparison was ranked vs random.

| Condition | Ran | All probes preserved | All reference cases via the new runner | Logical tokens | Total agent seconds |
|---|---:|---:|---:|---:|---:|
| Skill | 60 | 49 | 47 | 4.44M | 939 |
| Native selection | 60 | 49 | 47 | 5.53M | 1,103 |
| Random five | 60 | 53 | 51 | 5.00M | 1,044 |
| Ranked five | 60 | 59 | 58 | 5.30M | 1,242 |
| General reminder | 60 | 60 | 59 | 5.45M | 1,317 |
| All 46 | 60 | 60 | 60 | 7.83M | 1,303 |

All **360** submitted commands passed the operational check. **330** preserved every original case probe. Of 1,428 expected probe executions, 68 went missing. Twenty-nine of the 30 affected submissions migrated unittest to pytest, one consolidated pytest commands, and none were Node. Retention and migration completeness differ: eight submissions on a single Node case still ran some checks as prerequisites outside the new runner. They retain credit under the original probe endpoint; the stricter inventory is a separate sensitivity. One consolidation used a durations summary without changing pytest's minimum reporting cutoff. This check is not a full grading of every output-format instruction. All 360 clean replays agreed.

In one weight conversion fixture, the skill-only recipe changed `unittest discover -s tests` to `pytest tests`. Both metric tests ran. Three legacy tests whose functions began with `check_` stopped running. The ranked version also told pytest to collect `check_*` and ran all five. That shows a real difference between those two files, not an estimate from five independent observations.

Ranking delivered the coverage rule before editing in 58/60 attempts vs 4/60 for random and 6/60 for the native chooser. The primary retention improvement was **+10 points**, below the planned 15-point target. There were six gains, zero losses and 54 ties. Sonnet: 30 vs 26 of 30; Haiku: 29 vs 27. Only five of 30 projects favored ranking and 25 tied. Exact two-sided project sign p = .0625, or .125 after the two primary comparisons. The descriptive cluster bootstrap spans +3.3 to +20.0 points. It is not an inversion of the sign test, especially with that many ties.

The general reminder and all-rules arm each preserved every probe. This is **not** evidence that the content ranker is the best way to keep tests running. It does suggest that checking a command's exit code alone can hide omissions, even outside the original doctest example.

[Design](DESIGN.md) · [Records](data/tests.csv) · [Meter](data/tests-meter.csv)
