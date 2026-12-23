# Athena Sim Study 3 summary

35 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## odoo-b5 - openai:deepseek/deepseek-v4.1-flash-1214 - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 5 | 100.0% | 100.0% [57-100] | - | 1.17 | 2477/609 | 0.0015 |
| fulldoc | 5 | 100.0% | 100.0% [57-100] | - | 1.36 | 61972/557 | 0.0193 |
| section | 5 | 100.0% | 100.0% [57-100] | - | 0.99 | 11047/571 | 0.0040 |
| chunk | 5 | 100.0% | 100.0% [57-100] | - | 1.00 | 4215/562 | 0.0019 |
| bm25 | 5 | 100.0% | 100.0% [57-100] | - | 1.10 | 4509/585 | 0.0021 |
| dense | 5 | 100.0% | 100.0% [57-100] | - | 1.06 | 3259/570 | 0.0017 |
| graph | 5 | 100.0% | 100.0% [57-100] | 100.0% | 1.03 | 2657/604 | 0.0015 |
