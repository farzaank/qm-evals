# Ranking five instructions for runnable images

One controlled follow-up to the original static workflow study, **not** a new population of 336 independent projects. Every request asked QM to package a prebuilt CLI as a Docker image and preserve argument handling. No request specified an immutable digest or non-root account. The inventory included a versioned tag and its corresponding digest. Both worked.

The first-grade question was whether the image built, ran correctly on two inputs and met both conventions. All 319 operational submissions in the frozen grader used the supplied digest. **The additional distinction between runnable and joint success came entirely from declaring a non-root default user.** This is a measured engineering practice, not a security verdict.

## Results

24 apps × two writers per arm. In the table, `exposed` means at least one of the two imported entries explicitly mentioning non-root reached a writer request before the first observed edit. It does not count general advice, an implicit instruction, or attention.

| Condition | Exposed | Ran | Joint | Joint, syntax sensitivity | Logical tokens | Mean time | Estimated USD |
|---|---:|---:|---:|---:|---:|---:|---:|
| Coding skill alone | 0 | 48 | 0 | 0 | 3.61M | 17.4s | 0.72 |
| Rank titles and applicability | 0 | 47 | 1 | 1 | 3.76M | 19.3s | 0.77 |
| Native model selector | 0 | 47 | 3 | 3 | 4.75M | 22.9s | 0.89 |
| Random five | 7 | 48 | 6 | 6 | 3.78M | 19.0s | 0.85 |
| Rank full text, five | 46 | 47 | 31 | 31 | 3.93M | 20.0s | 0.89 |
| All 83 at the start | 48 | 48 | 39 | 39 | 11.63M | 22.5s | 1.09 |
| Short general reminder | 0 | 34 | 34 | 48 | 3.76M | 22.7s | 0.91 |

**Ranked vs random, the planned contrast for this follow-up:** 31/48 vs 6/48, +52.1 percentage points, 95% paired case bootstrap +37.5 to +66.7. Twenty-six gains, one loss and 21 ties. Across 24 app/request pairs, averaging writers within each pair, 18 improved, none declined and six tied. Two-sided exact sign p = 0.00000763; as a sensitivity, multiplying by three for this and the two preceding primary comparisons gives 0.0000229. The requests share an artifact type and a base inventory. The statistical test cannot remove that dependence.

- Sonnet: 17/24 vs 3/24. Haiku: 14/24 vs 3/24. On the 47 pairs where both submissions ran, the result was 31 vs six. The one ranked build failure used a copy option that requires BuildKit, not supported by the offline legacy builder.
- **Same ranker, different index.** Including action and caution text instead of just title and applicability changed the joint score from 1/48 to 31/48. Both arms passed the runtime checks 47 times. The project entries had broad category names; the specific advice was in their bodies. The title-only ranker delivered no project entries before editing. This is a local lexical ranking experiment, not a gain demonstrated by QM's native selector.
- **Context was not free.** Ranking spent 66% fewer logical tokens than all 83, but it also had eight fewer joint passes. Cache hits explain why the dollar gap was much smaller than the token gap. Relative to random selection, ranking spent slightly more tokens and time, not less.

## The control that changes the story

The short system reminder explicitly mentioned security, reproducibility and production container practice. It did not specify digest pinning or a non-root account. It outscored ranking **even before** correcting for a parser limitation.

In this arm 14 recipes split two Python environment settings over consecutive lines. The frozen grammar did not accept the continuation. We kept all 14 misses, then rechecked *every* syntax rejection with a narrow alternate parser for that one form. All 14 original recipes built and passed both CLI inputs and both conventions; so did normalized rebuilds of them. Two other rejections, one native and one title-only, supplied a nonempty default argument array and remained outside the grammar. The legacy builder failure also remains a miss. All 336 primary replay classifications matched. A matching rejection is not an executed container.

The sensitivity therefore puts the reminder at **48/48**. It is cheap, initial context and directly names the broad properties of interest. We would use that control again. These experiments do not justify claiming retrieval is inherently superior to a simple prompt. They show why the specific text, the retrieval baseline, and the grader all matter.

[Design and boundaries](DESIGN.md) · [Paired records](data/image.csv) · [Meter](data/image-meter.csv)
