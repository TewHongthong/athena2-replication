# Athena Sim Study 3 summary

153 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_luna_django-b5_infer` (test split) was started from freeze `frozen_django-b5_luna_infer.json` (sha256 659903d3f3c0).

## django-b5 - openai:openai/gpt-6-luna - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| graph[infer] | 153 | 100.0% | 100.0% [98-100] | 94.1% | 2.40 | 62280/22536 | 0.0175 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| class | 12 | 100.0% [76-100] |
| function | 30 | 100.0% [89-100] |
| method | 51 | 100.0% [93-100] |
| variable | 60 | 100.0% [94-100] |
