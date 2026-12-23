# Athena Sim Study 3 summary

35 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## odoo-b5 - openai:openai/gpt-6-luna - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 5 | 100.0% | 100.0% [57-100] | - | 2.64 | 2367/898 | 0.0007 |
| fulldoc | 5 | 100.0% | 100.0% [57-100] | - | 2.34 | 59497/734 | 0.0063 |
| section | 5 | 100.0% | 100.0% [57-100] | - | 2.21 | 10492/764 | 0.0014 |
| chunk | 5 | 100.0% | 100.0% [57-100] | - | 2.42 | 4026/882 | 0.0008 |
| bm25 | 5 | 100.0% | 100.0% [57-100] | - | 2.32 | 4311/751 | 0.0008 |
| dense | 5 | 100.0% | 100.0% [57-100] | - | 2.31 | 3104/861 | 0.0007 |
| graph | 5 | 100.0% | 100.0% [57-100] | 100.0% | 1.83 | 2537/802 | 0.0007 |
