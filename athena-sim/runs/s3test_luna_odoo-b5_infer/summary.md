# Athena Sim Study 3 summary

42 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_luna_odoo-b5_infer` (test split) was started from freeze `frozen_odoo-b5_luna_infer.json` (sha256 2f8919961904).

## odoo-b5 - openai:openai/gpt-6-luna - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| graph[infer] | 42 | 100.0% | 100.0% [92-100] | 100.0% | 2.46 | 18903/6147 | 0.0050 |
