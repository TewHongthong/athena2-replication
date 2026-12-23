# Athena Sim Study 3 summary

294 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_qwen35_9b_or_s2_odoo-b5_meta` (test split) was started from freeze `frozen_odoo-b5_qwen35_9b_or_s2_meta.json` (sha256 4edf99b1a0b2).

## odoo-b5 - openai:qwen/qwen3.5-9b - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 42 | 95.2% | 95.2% [84-99] | - | 3.83 | 18606/7159 | 0.0029 |
| fulldoc | 42 | 100.0% | 100.0% [92-100] | - | 3.39 | 520212/6211 | 0.0530 |
| section | 42 | 100.0% | 85.7% [72-93] | - | 3.32 | 90174/6850 | 0.0100 |
| chunk | 42 | 92.9% | 85.7% [72-93] | - | 4.66 | 31197/10474 | 0.0047 |
| bm25 | 42 | 95.2% | 85.7% [72-93] | - | 7.13 | 35175/14720 | 0.0057 |
| dense | 42 | 97.6% | 95.2% [84-99] | - | 4.26 | 24123/9311 | 0.0038 |
| graph | 42 | 100.0% | 100.0% [92-100] | 100.0% | 2.80 | 20034/5051 | 0.0028 |
