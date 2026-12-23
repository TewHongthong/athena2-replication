# Athena Sim Study 3 summary

161 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## django-b6 - openai:openai/gpt-6-luna - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 23 | 100.0% | 30.4% [16-51] | - | 8.65 | 9218/24521 | 0.0132 |
| fulldoc | 23 | 100.0% | 87.0% [68-95] | - | 4.79 | 87602/14511 | 0.0160 |
| section | 23 | 100.0% | 91.3% [73-98] | - | 5.08 | 33253/15200 | 0.0109 |
| chunk | 23 | 100.0% | 91.3% [73-98] | - | 6.74 | 14808/20418 | 0.0117 |
| bm25 | 23 | 100.0% | 82.6% [63-93] | - | 5.74 | 15156/17757 | 0.0104 |
| dense | 23 | 100.0% | 100.0% [86-100] | - | 4.79 | 14787/14347 | 0.0087 |
| graph | 23 | 100.0% | 69.6% [49-84] | 100.0% | 3.61 | 9401/10748 | 0.0063 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 15 | 0 | 0 | 1 | 0 | 0 |
| fulldoc | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 |
| section | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| chunk | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 3 | 0 | 0 | 1 | 0 | 0 |
| dense | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 7 | 0 | 0 |

Answers that returned the code unchanged: none 1, fulldoc 0, section 0, chunk 1, bm25 1, dense 0, graph 0

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| J2 | 21 | 66.7% [45-83] |
| J3 | 140 | 80.7% [73-86] |
