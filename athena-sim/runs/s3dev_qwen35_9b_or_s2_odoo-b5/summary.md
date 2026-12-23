# Athena Sim Study 3 summary

35 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## odoo-b5 - openai:qwen/qwen3.5-9b - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 5 | 100.0% | 100.0% [57-100] | - | 4.16 | 2513/769 | 0.0004 |
| fulldoc | 5 | 100.0% | 100.0% [57-100] | - | 3.42 | 62228/630 | 0.0063 |
| section | 5 | 100.0% | 80.0% [38-96] | - | 3.81 | 11033/735 | 0.0012 |
| chunk | 5 | 100.0% | 100.0% [57-100] | - | 4.18 | 4285/806 | 0.0005 |
| bm25 | 5 | 100.0% | 100.0% [57-100] | - | 3.81 | 4596/786 | 0.0006 |
| dense | 5 | 100.0% | 100.0% [57-100] | - | 3.35 | 3263/707 | 0.0004 |
| graph | 5 | 100.0% | 100.0% [57-100] | 100.0% | 3.23 | 2683/637 | 0.0004 |
