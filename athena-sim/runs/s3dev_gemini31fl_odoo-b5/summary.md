# Athena Sim Study 3 summary

35 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## odoo-b5 - openai:google/gemini-3.1-flash-lite - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 5 | 100.0% | 100.0% [57-100] | - | 1.15 | 2703/585 | 0.0016 |
| fulldoc | 5 | 100.0% | 100.0% [57-100] | - | 1.50 | 66888/617 | 0.0176 |
| section | 5 | 100.0% | 100.0% [57-100] | - | 1.26 | 11793/575 | 0.0038 |
| chunk | 5 | 100.0% | 100.0% [57-100] | - | 1.17 | 4636/600 | 0.0021 |
| bm25 | 5 | 100.0% | 100.0% [57-100] | - | 1.23 | 4961/564 | 0.0021 |
| dense | 5 | 100.0% | 100.0% [57-100] | - | 1.15 | 3472/614 | 0.0018 |
| graph | 5 | 100.0% | 100.0% [57-100] | 100.0% | 1.26 | 2878/580 | 0.0016 |
