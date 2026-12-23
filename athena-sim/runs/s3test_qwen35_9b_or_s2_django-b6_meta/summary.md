# Athena Sim Study 3 summary

1344 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_qwen35_9b_or_s2_django-b6_meta` (test split) was started from freeze `frozen_django-b6_qwen35_9b_or_s2_meta.json` (sha256 d577382ee596).

## django-b6 - openai:qwen/qwen3.5-9b - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 192 | 97.4% | 15.6% [11-21] | - | 7.87 | 76584/92196 | 0.0215 |
| fulldoc | 192 | 100.0% | 59.4% [52-66] | - | 5.47 | 768744/48074 | 0.0841 |
| section | 192 | 100.0% | 59.4% [52-66] | - | 4.83 | 282792/47744 | 0.0354 |
| chunk | 192 | 97.4% | 63.0% [56-70] | - | 9.35 | 114573/112993 | 0.0284 |
| bm25 | 192 | 97.4% | 62.5% [55-69] | - | 9.44 | 121056/108146 | 0.0283 |
| dense | 192 | 98.4% | 78.1% [72-83] | - | 7.85 | 121491/84611 | 0.0248 |
| graph | 192 | 100.0% | 65.6% [59-72] | 100.0% | 4.87 | 77784/48182 | 0.0150 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 5 | 5 | 151 | 6 | 0 | 0 | 1 | 0 |
| fulldoc | 0 | 3 | 31 | 3 | 0 | 41 | 2 | 0 |
| section | 0 | 3 | 38 | 0 | 0 | 37 | 0 | 0 |
| chunk | 5 | 0 | 31 | 1 | 0 | 35 | 0 | 0 |
| bm25 | 5 | 2 | 30 | 0 | 0 | 35 | 0 | 0 |
| dense | 3 | 1 | 13 | 0 | 0 | 25 | 0 | 0 |
| graph | 0 | 0 | 13 | 0 | 0 | 53 | 0 | 0 |

Answers that returned the code unchanged: none 69, fulldoc 9, section 8, chunk 4, bm25 3, dense 4, graph 7

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| J2 | 294 | 46.3% [41-52] |
| J3 | 1050 | 60.9% [58-64] |
