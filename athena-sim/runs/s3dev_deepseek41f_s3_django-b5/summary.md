# Athena Sim Study 3 summary

196 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## django-b5 - openai:deepseek/deepseek-v4.1-flash-1214 - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 28 | 100.0% | 96.4% [82-99] | - | 1.20 | 11220/3480 | 0.0075 |
| fulldoc | 28 | 100.0% | 100.0% [88-100] | - | 1.25 | 109052/3542 | 0.0370 |
| section | 28 | 100.0% | 100.0% [88-100] | - | 1.12 | 32360/3337 | 0.0137 |
| chunk | 28 | 100.0% | 89.3% [73-96] | - | 1.20 | 16741/3468 | 0.0092 |
| bm25 | 28 | 100.0% | 92.9% [77-98] | - | 1.15 | 17919/3608 | 0.0097 |
| dense | 28 | 100.0% | 92.9% [77-98] | - | 1.18 | 17599/3464 | 0.0094 |
| graph | 28 | 100.0% | 100.0% [88-100] | 100.0% | 0.96 | 11744/3270 | 0.0074 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| class | 14 | 100.0% [78-100] |
| method | 98 | 94.9% [89-98] |
| variable | 84 | 96.4% [90-99] |
