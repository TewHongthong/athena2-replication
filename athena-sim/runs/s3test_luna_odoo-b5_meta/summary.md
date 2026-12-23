# Athena Sim Study 3 summary

294 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_luna_odoo-b5_meta` (test split) was started from freeze `frozen_odoo-b5_luna_meta.json` (sha256 a77d5b517a57).

## odoo-b5 - openai:openai/gpt-6-luna - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 42 | 100.0% | 100.0% [92-100] | - | 2.86 | 17475/8804 | 0.0061 |
| fulldoc | 42 | 100.0% | 83.3% [69-92] | - | 3.85 | 497367/12316 | 0.0559 |
| section | 42 | 100.0% | 92.9% [81-98] | - | 3.41 | 85725/11207 | 0.0142 |
| chunk | 42 | 100.0% | 100.0% [92-100] | - | 2.89 | 29457/8385 | 0.0071 |
| bm25 | 42 | 100.0% | 100.0% [92-100] | - | 2.86 | 33105/7891 | 0.0073 |
| dense | 42 | 100.0% | 92.9% [81-98] | - | 3.11 | 22842/10467 | 0.0075 |
| graph | 42 | 100.0% | 100.0% [92-100] | 100.0% | 2.56 | 18903/6432 | 0.0051 |
