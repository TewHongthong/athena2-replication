# Athena Sim Study 3 summary

196 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## django-b5 - openai:openai/gpt-6-luna - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 28 | 100.0% | 100.0% [88-100] | - | 2.77 | 10802/5026 | 0.0036 |
| fulldoc | 28 | 100.0% | 100.0% [88-100] | - | 2.47 | 106226/4610 | 0.0129 |
| section | 28 | 100.0% | 100.0% [88-100] | - | 2.60 | 30990/4922 | 0.0056 |
| chunk | 28 | 100.0% | 96.4% [82-99] | - | 2.91 | 16114/5913 | 0.0046 |
| bm25 | 28 | 100.0% | 100.0% [88-100] | - | 2.96 | 17276/6648 | 0.0051 |
| dense | 28 | 100.0% | 92.9% [77-98] | - | 3.35 | 16923/6927 | 0.0052 |
| graph | 28 | 100.0% | 100.0% [88-100] | 100.0% | 2.41 | 11242/4293 | 0.0033 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| class | 14 | 100.0% [78-100] |
| method | 98 | 96.9% [91-99] |
| variable | 84 | 100.0% [96-100] |
