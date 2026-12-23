# Athena Sim Study 3 summary

1050 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_luna_mozilla-b5_meta` (test split) was started from freeze `frozen_mozilla-b5_luna_meta.json` (sha256 0f2a702280a6).

## mozilla-b5 - openai:openai/gpt-6-luna - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 150 | 100.0% | 66.0% [58-73] | - | 4.72 | 54699/65056 | 0.0380 |
| fulldoc | 150 | 100.0% | 100.0% [98-100] | - | 2.82 | 1443249/25384 | 0.1570 |
| section | 150 | 100.0% | 100.0% [98-100] | - | 2.58 | 153999/25303 | 0.0281 |
| chunk | 150 | 100.0% | 82.7% [76-88] | - | 4.17 | 90075/50837 | 0.0344 |
| bm25 | 150 | 100.0% | 89.3% [83-93] | - | 3.60 | 100689/46772 | 0.0335 |
| dense | 150 | 100.0% | 69.3% [62-76] | - | 5.33 | 76710/81398 | 0.0484 |
| graph | 150 | 100.0% | 100.0% [98-100] | 100.0% | 2.28 | 58101/21017 | 0.0163 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| field_nonpublic | 252 | 90.5% [86-94] |
| method | 798 | 85.6% [83-88] |
