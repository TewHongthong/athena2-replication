# Athena Sim Study 3 summary

196 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## django-b5 - openai:google/gemini-3.1-flash-lite - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 28 | 100.0% | 100.0% [88-100] | - | 1.22 | 12011/3518 | 0.0083 |
| fulldoc | 28 | 100.0% | 100.0% [88-100] | - | 1.34 | 117795/3445 | 0.0346 |
| section | 28 | 100.0% | 89.3% [73-96] | - | 1.27 | 34159/3503 | 0.0138 |
| chunk | 28 | 100.0% | 89.3% [73-96] | - | 1.24 | 17634/3583 | 0.0098 |
| bm25 | 28 | 100.0% | 92.9% [77-98] | - | 1.24 | 18952/3565 | 0.0101 |
| dense | 28 | 100.0% | 92.9% [77-98] | - | 1.26 | 18979/3584 | 0.0101 |
| graph | 28 | 100.0% | 100.0% [88-100] | 100.0% | 1.18 | 12461/3349 | 0.0081 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| class | 14 | 100.0% [78-100] |
| method | 98 | 100.0% [96-100] |
| variable | 84 | 88.1% [79-93] |
