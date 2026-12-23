# Athena Sim Study 3 summary

150 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_deepseek41f_s3_mozilla-b5_infer` (test split) was started from freeze `frozen_mozilla-b5_deepseek41f_s3_infer.json` (sha256 9714ed576421).

## mozilla-b5 - openai:deepseek/deepseek-v4.1-flash-1214 - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| graph[infer] | 150 | 100.0% | 89.3% [83-93] | 86.0% | 1.13 | 60381/18440 | 0.0402 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| field_nonpublic | 36 | 100.0% [90-100] |
| method | 114 | 86.0% [78-91] |
