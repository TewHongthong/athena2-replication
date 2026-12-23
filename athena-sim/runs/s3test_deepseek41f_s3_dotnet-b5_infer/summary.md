# Athena Sim Study 3 summary

159 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_deepseek41f_s3_dotnet-b5_infer` (test split) was started from freeze `frozen_dotnet-b5_deepseek41f_s3_infer.json` (sha256 da06889327c3).

## dotnet-b5 - openai:deepseek/deepseek-v4.1-flash-1214 - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| graph[infer] | 159 | 100.0% | 100.0% [98-100] | 96.2% | 1.16 | 77757/20375 | 0.0478 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| instance_field | 48 | 100.0% [93-100] |
| local_function | 6 | 100.0% [61-100] |
| method | 30 | 100.0% [89-100] |
| public_field | 24 | 100.0% [86-100] |
| static_field | 48 | 100.0% [93-100] |
| threadstatic_field | 3 | 100.0% [44-100] |
