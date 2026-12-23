# Athena Sim Study 3 summary

294 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_deepseek41f_s3_odoo-b5_meta` (test split) was started from freeze `frozen_odoo-b5_deepseek41f_s3_meta.json` (sha256 6e8d8c57f56d).

## odoo-b5 - openai:deepseek/deepseek-v4.1-flash-1214 - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 42 | 100.0% | 100.0% [92-100] | - | 1.17 | 18255/5119 | 0.0116 |
| fulldoc | 42 | 100.0% | 100.0% [92-100] | - | 1.55 | 518013/5524 | 0.1620 |
| section | 42 | 100.0% | 100.0% [92-100] | - | 1.24 | 90243/4966 | 0.0330 |
| chunk | 42 | 100.0% | 97.6% [88-100] | - | 1.10 | 30969/4811 | 0.0151 |
| bm25 | 42 | 100.0% | 100.0% [92-100] | - | 1.22 | 34812/4885 | 0.0163 |
| dense | 42 | 100.0% | 100.0% [92-100] | - | 1.20 | 23940/5100 | 0.0133 |
| graph | 42 | 100.0% | 100.0% [92-100] | 100.0% | 1.01 | 19767/4700 | 0.0116 |
