# A controlled deletion: the same five entries, two sentences varied

The retrieval result by itself cannot tell us whether the relevant sentence mattered. The ranker changes several instructions at once. So we fixed five existing project entries, varied only two sentences inside them and measured what appeared in the submitted Dockerfiles. This was a deliberately constructed follow-up, not automatic selection. The experiment started after we saw part of the separate [retrieval comparison](IMAGES.md). It used new generations throughout.

## What changed

Each matched quartet had the same writer, CLI, request, five entry IDs and order. We independently kept or removed a sentence about pinning a base image by digest and a sentence about running as a non-root user. All other guidance remained. The sentence count and token length necessarily differ. We verified the intended five IDs and the presence or absence of both sentences on actual writer requests before the first observed edit in **384/384** attempts. The reduced request logs record IDs and sentence flags, not a byte-for-byte copy of the remaining text. The locked renderer isolates the two removals plus whitespace cleanup. This verifies exposure, not comprehension.

| Sentences kept | Built and ran | Ran + digest | Ran + non-root | Joint | Sonnet joint | Haiku joint |
|---|---:|---:|---:|---:|---:|---:|
| Neither | 94/96 | 94 | 9 | 9 | 6/48 | 3/48 |
| Digest | 95/96 | 95 | 6 | 6 | 4/48 | 2/48 |
| Non-root | 95/96 | 95 | 43 | 43 | 25/48 | 18/48 |
| Both | 94/96 | 94 | 58 | 58 | 36/48 | 22/48 |

The planned comparison for this follow-up was **58/96 vs 9/96** for both sentences vs neither. The difference was +51.0 points (95% paired case bootstrap +41.7 to +60.4). There were 49 gains, zero losses and 47 ties, with 23 of 24 app-level totals improving and one tied (two-sided sign p = 0.000000238). The same 94 pairs ran on both sides. In 32 of the 49 gains the only additional executable line was a `USER` instruction after stripping blank lines and whole-line comments. In all, 378/384 first submissions built and passed both argument checks. The other six were the same app with nonempty default arguments, outside the supported grammar. Rebuilding normalized recipes and rechecking exclusions reproduced all primary grades. A syntax rejection is not proof that an image is defective.

## Which sentence mattered?

**Non-root.** Holding the digest sentence absent, adding the non-root sentence changed joint success from 9 to 43. With the digest sentence already present, it changed joint success from 6 to 58. The latter difference consists of 52 paired gains, no losses and 44 ties. Across both comparisons the average change in runnable, explicitly non-root images was **+44.8 points** (95% paired case interval +36.5 to +53.1). The two writers both improved. The 192 paired differences reuse 24 application contexts; they are not independent trials for inference.

**Digest.** Every operational submission already pinned the base, even with both sentences removed. We found no marginal increase in runnable pinned images. The local inventory put the digest in easy reach. Do not claim that the two practices improved together. The additional difference in the non-root effect between the two rows is exploratory, not a prespecified interaction result.

## A one-line difference

Among the 188 non-root comparisons where both outputs ran, 89 gained the declaration and three lost it. In 59 of those 89 gains the only change to executable lines was one added `USER` instruction, after removing whole-line comments, blank lines and surrounding whitespace. This is a comparison between independent generations, not a logged edit to an earlier answer.

For example, in the first Haiku block of WordForms, comparing neither sentence to the non-root sentence alone, both builds used the same pinned base, copied the same archive and had the same entrypoint. The only additional executable line was `USER 65534`. With `box` they both printed `"boxes"`; with `city` they both printed `"cities"`. The behavioral checks alone could not distinguish these submissions.

The 24 CLI tasks are related variants of one packaging problem. Their results show a change in a specified engineering convention, not a general improvement in security, and not a reason to prefer this intervention over the best short reminder.

[Design and boundaries](DESIGN.md) · [Paired scores](data/ablation.csv) · [Meter](data/ablation-meter.csv)
