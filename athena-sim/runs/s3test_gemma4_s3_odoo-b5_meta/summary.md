# Athena Sim Study 3 summary

294 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemma4_s3_odoo-b5_meta` (test split) was started from freeze `frozen_odoo-b5_gemma4_s3_meta.json` (sha256 976bbfabaa98).

## odoo-b5 - openai:google/gemma-4-26b-a4b-it - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 42 | 100.0% | 100.0% [92-100] | - | 1.16 | 19917/4908 | 0.0035 |
| fulldoc | 42 | 100.0% | 100.0% [92-100] | - | 1.54 | 559743/4830 | 0.0574 |
| section | 42 | 100.0% | 100.0% [92-100] | - | 1.19 | 96273/5315 | 0.0112 |
| chunk | 42 | 100.0% | 100.0% [92-100] | - | 1.15 | 33882/5446 | 0.0050 |
| bm25 | 42 | 100.0% | 100.0% [92-100] | - | 1.16 | 38400/5266 | 0.0054 |
| dense | 42 | 100.0% | 100.0% [92-100] | - | 1.14 | 25701/5594 | 0.0042 |
| graph | 42 | 100.0% | 100.0% [92-100] | 100.0% | 1.09 | 21387/4800 | 0.0036 |
