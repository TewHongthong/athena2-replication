# Athena Sim Study 3 summary

175 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## dotnet-b5 - openai:deepseek/deepseek-v4.1-flash-1214 - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 25 | 100.0% | 84.0% [65-94] | - | 1.63 | 11159/3831 | 0.0079 |
| fulldoc | 25 | 100.0% | 100.0% [87-100] | - | 1.09 | 55109/2826 | 0.0199 |
| section | 25 | 100.0% | 100.0% [87-100] | - | 1.11 | 18134/2794 | 0.0088 |
| chunk | 25 | 100.0% | 96.0% [80-99] | - | 1.32 | 18237/2998 | 0.0091 |
| bm25 | 25 | 100.0% | 92.0% [75-98] | - | 1.24 | 19889/2998 | 0.0096 |
| dense | 25 | 100.0% | 88.0% [70-96] | - | 1.23 | 16028/3197 | 0.0086 |
| graph | 25 | 100.0% | 96.0% [80-99] | 100.0% | 1.12 | 12343/3265 | 0.0076 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| instance_field | 56 | 94.6% [85-98] |
| local_function | 7 | 85.7% [49-97] |
| method | 28 | 92.9% [77-98] |
| public_field | 35 | 94.3% [81-98] |
| static_field | 49 | 93.9% [83-98] |
