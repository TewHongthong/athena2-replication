# Athena Sim Study 3 summary

153 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_qwen35_9b_or_s2_django-b5_infer` (test split) was started from freeze `frozen_django-b5_qwen35_9b_or_s2_infer.json` (sha256 23565f5d6824).

## django-b5 - openai:qwen/qwen3.5-9b - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| graph[infer] | 153 | 98.7% | 96.7% [93-99] | 94.1% | 4.83 | 67038/19312 | 0.0096 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| class | 12 | 100.0% [76-100] |
| function | 30 | 100.0% [89-100] |
| method | 51 | 90.2% [79-96] |
| variable | 60 | 100.0% [94-100] |
