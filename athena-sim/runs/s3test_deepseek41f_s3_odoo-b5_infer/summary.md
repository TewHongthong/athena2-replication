# Athena Sim Study 3 summary

42 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_deepseek41f_s3_odoo-b5_infer` (test split) was started from freeze `frozen_odoo-b5_deepseek41f_s3_infer.json` (sha256 56b83e1e5407).

## odoo-b5 - openai:deepseek/deepseek-v4.1-flash-1214 - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| graph[infer] | 42 | 100.0% | 100.0% [92-100] | 100.0% | 1.12 | 19767/4676 | 0.0115 |
