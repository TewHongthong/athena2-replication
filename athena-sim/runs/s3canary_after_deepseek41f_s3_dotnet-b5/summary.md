# Athena Sim Study 3 summary

25 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## dotnet-b5 - openai:deepseek/deepseek-v4.1-flash-1214 - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 25 | 100.0% | 72.0% [52-86] | - | 1.58 | 11159/4090 | 0.0083 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| instance_field | 8 | 100.0% [68-100] |
| local_function | 1 | 100.0% [21-100] |
| method | 4 | 75.0% [30-95] |
| public_field | 5 | 80.0% [38-96] |
| static_field | 7 | 28.6% [8-64] |
