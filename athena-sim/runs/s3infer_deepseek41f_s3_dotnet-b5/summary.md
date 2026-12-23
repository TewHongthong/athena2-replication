# Athena Sim Study 3 summary

25 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## dotnet-b5 - openai:deepseek/deepseek-v4.1-flash-1214 - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| graph[infer] | 25 | 100.0% | 100.0% [87-100] | 96.0% | 1.12 | 12337/3353 | 0.0077 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| instance_field | 8 | 100.0% [68-100] |
| local_function | 1 | 100.0% [21-100] |
| method | 4 | 100.0% [51-100] |
| public_field | 5 | 100.0% [57-100] |
| static_field | 7 | 100.0% [65-100] |
