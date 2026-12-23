# Athena Sim Study 3 summary

35 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## odoo-b5 - openai:google/gemma-4-26b-a4b-it - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 5 | 100.0% | 100.0% [57-100] | - | 1.14 | 2773/593 | 0.0005 |
| fulldoc | 5 | 100.0% | 100.0% [57-100] | - | 1.76 | 67038/585 | 0.0069 |
| section | 5 | 100.0% | 100.0% [57-100] | - | 1.14 | 11863/613 | 0.0014 |
| chunk | 5 | 100.0% | 100.0% [57-100] | - | 1.16 | 4706/650 | 0.0007 |
| bm25 | 5 | 100.0% | 100.0% [57-100] | - | 1.20 | 5031/632 | 0.0007 |
| dense | 5 | 100.0% | 100.0% [57-100] | - | 1.15 | 3542/632 | 0.0005 |
| graph | 5 | 100.0% | 100.0% [57-100] | 100.0% | 1.11 | 2948/575 | 0.0005 |
