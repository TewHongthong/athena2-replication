# Athena Sim Study 3 summary

25 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## dotnet-b5 - openai:qwen/qwen3.5-9b - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 25 | 92.0% | 48.0% [30-67] | - | 2.13 | 11647/3831 | 0.0017 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| instance_field | 8 | 50.0% [22-78] |
| local_function | 1 | 100.0% [21-100] |
| method | 4 | 75.0% [30-95] |
| public_field | 5 | 60.0% [23-88] |
| static_field | 7 | 14.3% [3-51] |
