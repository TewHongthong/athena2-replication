# Athena Sim Study 3 summary

1071 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_qwen35_9b_or_s2_django-b5_meta` (test split) was started from freeze `frozen_django-b5_qwen35_9b_or_s2_meta.json` (sha256 3280eea4b4b0).

## django-b5 - openai:qwen/qwen3.5-9b - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 153 | 96.1% | 82.4% [76-88] | - | 2.91 | 64707/29431 | 0.0109 |
| fulldoc | 153 | 95.4% | 88.2% [82-92] | - | 4.07 | 616272/44693 | 0.0683 |
| section | 153 | 95.4% | 87.6% [81-92] | - | 2.36 | 181446/23269 | 0.0216 |
| chunk | 153 | 98.0% | 69.3% [62-76] | - | 4.27 | 95481/47182 | 0.0166 |
| bm25 | 153 | 97.4% | 76.5% [69-82] | - | 3.55 | 100326/38027 | 0.0157 |
| dense | 153 | 98.7% | 79.1% [72-85] | - | 2.82 | 95589/29101 | 0.0139 |
| graph | 153 | 98.0% | 95.4% [91-98] | 100.0% | 2.10 | 67038/19363 | 0.0096 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| class | 84 | 79.8% [70-87] |
| function | 210 | 94.8% [91-97] |
| method | 357 | 70.0% [65-75] |
| variable | 420 | 87.9% [84-91] |
