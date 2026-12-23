# Athena Sim Study 3 summary

1071 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_deepseek41f_s3_django-b5_meta` (test split) was started from freeze `frozen_django-b5_deepseek41f_s3_meta.json` (sha256 e6ca03baf74e).

## django-b5 - openai:deepseek/deepseek-v4.1-flash-1214 - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 153 | 100.0% | 98.7% [95-100] | - | 1.32 | 62064/19452 | 0.0420 |
| fulldoc | 153 | 100.0% | 99.3% [96-100] | - | 1.42 | 596646/19862 | 0.2028 |
| section | 153 | 100.0% | 98.7% [95-100] | - | 1.22 | 177579/17412 | 0.0742 |
| chunk | 153 | 100.0% | 94.1% [89-97] | - | 1.30 | 94692/18425 | 0.0505 |
| bm25 | 153 | 100.0% | 96.1% [92-98] | - | 1.27 | 99450/18701 | 0.0523 |
| dense | 153 | 100.0% | 95.4% [91-98] | - | 1.33 | 95787/19308 | 0.0519 |
| graph | 153 | 100.0% | 100.0% [98-100] | 100.0% | 1.16 | 64926/17872 | 0.0409 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| class | 84 | 94.0% [87-97] |
| function | 210 | 95.7% [92-98] |
| method | 357 | 98.3% [96-99] |
| variable | 420 | 98.3% [97-99] |
