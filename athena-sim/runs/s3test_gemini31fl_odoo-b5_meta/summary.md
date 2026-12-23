# Athena Sim Study 3 summary

294 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemini31fl_odoo-b5_meta` (test split) was started from freeze `frozen_odoo-b5_gemini31fl_meta.json` (sha256 d8e2b7901dff).

## odoo-b5 - openai:google/gemini-3.1-flash-lite - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 42 | 100.0% | 100.0% [92-100] | - | 1.26 | 19371/4995 | 0.0123 |
| fulldoc | 42 | 100.0% | 100.0% [92-100] | - | 1.42 | 558525/4852 | 0.1469 |
| section | 42 | 100.0% | 100.0% [92-100] | - | 1.21 | 95727/4904 | 0.0313 |
| chunk | 42 | 100.0% | 100.0% [92-100] | - | 1.25 | 33336/5090 | 0.0160 |
| bm25 | 42 | 100.0% | 100.0% [92-100] | - | 1.22 | 37854/4956 | 0.0169 |
| dense | 42 | 100.0% | 100.0% [92-100] | - | 1.21 | 25155/5237 | 0.0141 |
| graph | 42 | 100.0% | 100.0% [92-100] | 100.0% | 1.15 | 20841/4725 | 0.0123 |
