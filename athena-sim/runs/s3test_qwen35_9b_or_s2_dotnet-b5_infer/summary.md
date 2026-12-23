# Athena Sim Study 3 summary

159 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_qwen35_9b_or_s2_dotnet-b5_infer` (test split) was started from freeze `frozen_dotnet-b5_qwen35_9b_or_s2_infer.json` (sha256 130848cdfc5d).

## dotnet-b5 - openai:qwen/qwen3.5-9b - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| graph[infer] | 159 | 99.4% | 97.5% [94-99] | 96.2% | 4.10 | 80724/24264 | 0.0117 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| instance_field | 48 | 100.0% [93-100] |
| local_function | 6 | 100.0% [61-100] |
| method | 30 | 93.3% [79-98] |
| public_field | 24 | 91.7% [74-98] |
| static_field | 48 | 100.0% [93-100] |
| threadstatic_field | 3 | 100.0% [44-100] |
