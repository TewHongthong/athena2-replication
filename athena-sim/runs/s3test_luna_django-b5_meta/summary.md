# Athena Sim Study 3 summary

1071 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_luna_django-b5_meta` (test split) was started from freeze `frozen_django-b5_luna_meta.json` (sha256 e46661a0d627).

## django-b5 - openai:openai/gpt-6-luna - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 153 | 100.0% | 100.0% [98-100] | - | 3.08 | 59877/31908 | 0.0219 |
| fulldoc | 153 | 100.0% | 100.0% [98-100] | - | 2.85 | 581301/27501 | 0.0719 |
| section | 153 | 100.0% | 100.0% [98-100] | - | 2.78 | 170190/28934 | 0.0315 |
| chunk | 153 | 100.0% | 98.7% [95-100] | - | 3.04 | 91470/33043 | 0.0257 |
| bm25 | 153 | 100.0% | 99.3% [96-100] | - | 2.87 | 95961/31139 | 0.0252 |
| dense | 153 | 100.0% | 97.4% [93-99] | - | 3.14 | 92409/38108 | 0.0283 |
| graph | 153 | 100.0% | 100.0% [98-100] | 100.0% | 2.31 | 62280/22996 | 0.0177 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| class | 84 | 98.8% [94-100] |
| function | 210 | 99.5% [97-100] |
| method | 357 | 98.9% [97-100] |
| variable | 420 | 99.8% [99-100] |
