# Athena Sim Study 3 summary

1344 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemma4_s3_django-b6_meta` (test split) was started from freeze `frozen_django-b6_gemma4_s3_meta.json` (sha256 4b6eab340e1d).

## django-b6 - openai:google/gemma-4-26b-a4b-it - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 192 | 98.4% | 22.4% [17-29] | - | 5.54 | 81603/123100 | 0.0451 |
| fulldoc | 192 | 100.0% | 46.9% [40-54] | - | 3.80 | 808707/71359 | 0.1023 |
| section | 192 | 100.0% | 49.0% [42-56] | - | 2.56 | 297795/54769 | 0.0462 |
| chunk | 192 | 100.0% | 25.0% [19-32] | - | 2.59 | 125136/54576 | 0.0289 |
| bm25 | 192 | 100.0% | 25.5% [20-32] | - | 2.86 | 132207/60688 | 0.0314 |
| dense | 192 | 100.0% | 39.6% [33-47] | - | 2.64 | 132261/53997 | 0.0294 |
| graph | 192 | 100.0% | 64.6% [58-71] | 100.0% | 2.43 | 83145/51346 | 0.0237 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 3 | 0 | 146 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 2 | 13 | 0 | 0 | 87 | 0 | 0 |
| section | 0 | 1 | 7 | 1 | 0 | 89 | 0 | 0 |
| chunk | 0 | 0 | 38 | 0 | 0 | 106 | 0 | 0 |
| bm25 | 0 | 0 | 36 | 1 | 0 | 107 | 0 | 0 |
| dense | 0 | 3 | 10 | 0 | 0 | 103 | 0 | 0 |
| graph | 0 | 0 | 6 | 0 | 0 | 62 | 0 | 0 |

Answers that returned the code unchanged: none 58, fulldoc 3, section 1, chunk 3, bm25 8, dense 1, graph 0

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| J2 | 294 | 54.4% [49-60] |
| J3 | 1050 | 34.7% [32-38] |
