# Athena Sim Study 3 summary

42 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemma4_s3_odoo-b5_infer` (test split) was started from freeze `frozen_odoo-b5_gemma4_s3_infer.json` (sha256 dd77a84870b3).

## odoo-b5 - openai:google/gemma-4-26b-a4b-it - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| graph[infer] | 42 | 100.0% | 100.0% [92-100] | 100.0% | 1.18 | 21387/4777 | 0.0036 |
