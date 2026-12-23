# Athena Sim Study 3 summary

150 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_qwen35_9b_or_s2_mozilla-b5_infer` (test split) was started from freeze `frozen_mozilla-b5_qwen35_9b_or_s2_infer.json` (sha256 08947a6c935d).

## mozilla-b5 - openai:qwen/qwen3.5-9b - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| graph[infer] | 150 | 98.7% | 86.7% [80-91] | 86.0% | 6.19 | 62073/37225 | 0.0118 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| field_nonpublic | 36 | 100.0% [90-100] |
| method | 114 | 82.5% [74-88] |
