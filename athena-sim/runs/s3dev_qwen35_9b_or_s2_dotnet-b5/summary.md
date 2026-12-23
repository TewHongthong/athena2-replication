# Athena Sim Study 3 summary

175 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## dotnet-b5 - openai:qwen/qwen3.5-9b - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 25 | 100.0% | 36.0% [20-55] | - | 2.43 | 11647/4131 | 0.0018 |
| fulldoc | 25 | 100.0% | 92.0% [75-98] | - | 2.55 | 57047/4563 | 0.0064 |
| section | 25 | 96.0% | 96.0% [80-99] | - | 2.75 | 18397/5041 | 0.0026 |
| chunk | 25 | 88.0% | 68.0% [48-83] | - | 9.42 | 19199/20583 | 0.0050 |
| bm25 | 25 | 80.0% | 56.0% [37-73] | - | 3.92 | 21183/7881 | 0.0033 |
| dense | 25 | 92.0% | 80.0% [61-91] | - | 6.26 | 16457/12564 | 0.0035 |
| graph | 25 | 100.0% | 100.0% [87-100] | 100.0% | 2.13 | 12807/3648 | 0.0018 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| instance_field | 56 | 69.6% [57-80] |
| local_function | 7 | 100.0% [65-100] |
| method | 28 | 82.1% [64-92] |
| public_field | 35 | 62.9% [46-77] |
| static_field | 49 | 83.7% [71-91] |
