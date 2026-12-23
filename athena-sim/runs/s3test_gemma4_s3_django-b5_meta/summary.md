# Athena Sim Study 3 summary

1071 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemma4_s3_django-b5_meta` (test split) was started from freeze `frozen_django-b5_gemma4_s3_meta.json` (sha256 0392b958ae08).

## django-b5 - openai:google/gemma-4-26b-a4b-it - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 153 | 100.0% | 100.0% [98-100] | - | 1.12 | 69096/18287 | 0.0124 |
| fulldoc | 153 | 100.0% | 100.0% [98-100] | - | 1.27 | 648507/18934 | 0.0705 |
| section | 153 | 100.0% | 100.0% [98-100] | - | 1.13 | 190119/17905 | 0.0244 |
| chunk | 153 | 99.3% | 96.7% [93-99] | - | 1.34 | 103803/23765 | 0.0175 |
| bm25 | 153 | 99.3% | 96.1% [92-98] | - | 1.27 | 108978/20544 | 0.0171 |
| dense | 153 | 98.7% | 96.1% [92-98] | - | 1.25 | 104184/21111 | 0.0168 |
| graph | 153 | 100.0% | 100.0% [98-100] | 100.0% | 1.05 | 71556/17799 | 0.0125 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| class | 84 | 100.0% [96-100] |
| function | 210 | 100.0% [98-100] |
| method | 357 | 95.8% [93-97] |
| variable | 420 | 99.5% [98-100] |
