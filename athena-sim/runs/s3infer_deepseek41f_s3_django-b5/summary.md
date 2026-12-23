# Athena Sim Study 3 summary

28 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## django-b5 - openai:deepseek/deepseek-v4.1-flash-1214 - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| graph[infer] | 28 | 100.0% | 100.0% [88-100] | 100.0% | 1.05 | 11744/3134 | 0.0073 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| class | 2 | 100.0% [34-100] |
| method | 14 | 100.0% [78-100] |
| variable | 12 | 100.0% [76-100] |
