# Athena Sim Study 3 summary

1071 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemini31fl_django-b5_meta` (test split) was started from freeze `frozen_django-b5_gemini31fl_meta.json` (sha256 c1086203fde1).

## django-b5 - openai:google/gemini-3.1-flash-lite - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 153 | 100.0% | 100.0% [98-100] | - | 1.24 | 67107/18682 | 0.0448 |
| fulldoc | 153 | 100.0% | 100.0% [98-100] | - | 1.40 | 645141/17995 | 0.1883 |
| section | 153 | 100.0% | 100.0% [98-100] | - | 1.25 | 188130/18229 | 0.0744 |
| chunk | 153 | 100.0% | 100.0% [98-100] | - | 1.27 | 101796/18573 | 0.0533 |
| bm25 | 153 | 100.0% | 100.0% [98-100] | - | 1.26 | 106953/18561 | 0.0546 |
| dense | 153 | 100.0% | 100.0% [98-100] | - | 1.25 | 102195/18750 | 0.0537 |
| graph | 153 | 100.0% | 100.0% [98-100] | 100.0% | 1.18 | 69567/17991 | 0.0444 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| class | 84 | 100.0% [96-100] |
| function | 210 | 100.0% [98-100] |
| method | 357 | 100.0% [99-100] |
| variable | 420 | 100.0% [99-100] |
