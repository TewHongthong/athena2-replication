# Athena Sim Study 3 summary

196 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## django-b5 - openai:qwen/qwen3.5-9b - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 28 | 96.4% | 85.7% [69-94] | - | 2.89 | 11578/4576 | 0.0018 |
| fulldoc | 28 | 92.9% | 82.1% [64-92] | - | 3.03 | 112518/4752 | 0.0120 |
| section | 28 | 92.9% | 85.7% [69-94] | - | 3.06 | 32942/4765 | 0.0040 |
| chunk | 28 | 96.4% | 82.1% [64-92] | - | 3.36 | 16552/5662 | 0.0025 |
| bm25 | 28 | 96.4% | 85.7% [69-94] | - | 3.87 | 17742/5671 | 0.0026 |
| dense | 28 | 96.4% | 82.1% [64-92] | - | 4.38 | 17617/8011 | 0.0030 |
| graph | 28 | 100.0% | 100.0% [88-100] | 100.0% | 2.87 | 12004/3576 | 0.0017 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| class | 14 | 85.7% [60-96] |
| method | 98 | 88.8% [81-94] |
| variable | 84 | 83.3% [74-90] |
