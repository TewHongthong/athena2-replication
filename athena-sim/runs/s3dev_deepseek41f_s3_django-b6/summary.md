# Athena Sim Study 3 summary

161 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## django-b6 - openai:deepseek/deepseek-v4.1-flash-1214 - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 23 | 100.0% | 4.3% [1-21] | - | 1.56 | 9690/7077 | 0.0114 |
| fulldoc | 23 | 100.0% | 87.0% [68-95] | - | 1.86 | 90052/6669 | 0.0350 |
| section | 23 | 100.0% | 60.9% [41-78] | - | 1.30 | 34668/6616 | 0.0183 |
| chunk | 23 | 100.0% | 69.6% [49-84] | - | 1.33 | 15385/6491 | 0.0124 |
| bm25 | 23 | 100.0% | 65.2% [45-81] | - | 1.40 | 15742/6549 | 0.0126 |
| dense | 23 | 100.0% | 69.6% [49-84] | - | 1.71 | 15368/6401 | 0.0123 |
| graph | 23 | 100.0% | 60.9% [41-78] | 100.0% | 1.27 | 9959/6247 | 0.0105 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 22 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 |
| section | 0 | 0 | 0 | 0 | 0 | 9 | 0 | 0 |
| chunk | 0 | 0 | 2 | 0 | 0 | 5 | 0 | 0 |
| bm25 | 0 | 0 | 1 | 0 | 0 | 7 | 0 | 0 |
| dense | 0 | 0 | 1 | 0 | 0 | 6 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 9 | 0 | 0 |

Answers that returned the code unchanged: none 3, fulldoc 0, section 0, chunk 0, bm25 0, dense 0, graph 0

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| J2 | 21 | 71.4% [50-86] |
| J3 | 140 | 57.9% [50-66] |
