# Athena Sim Study 3 summary

1050 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemma4_s3_mozilla-b5_meta` (test split) was started from freeze `frozen_mozilla-b5_gemma4_s3_meta.json` (sha256 faffb49ddf97).

## mozilla-b5 - openai:google/gemma-4-26b-a4b-it - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 150 | 94.7% | 39.3% [32-47] | - | 2.06 | 61311/31926 | 0.0157 |
| fulldoc | 150 | 99.3% | 98.0% [94-99] | - | 3.12 | 1594611/41052 | 0.1718 |
| section | 150 | 99.3% | 98.7% [95-100] | - | 2.48 | 166911/36330 | 0.0276 |
| chunk | 150 | 98.7% | 85.3% [79-90] | - | 3.00 | 101316/52303 | 0.0258 |
| bm25 | 150 | 97.3% | 86.0% [80-91] | - | 1.87 | 113283/28494 | 0.0199 |
| dense | 150 | 96.0% | 67.3% [59-74] | - | 4.16 | 85212/72954 | 0.0304 |
| graph | 150 | 100.0% | 100.0% [98-100] | 100.0% | 1.39 | 64893/16602 | 0.0115 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| field_nonpublic | 252 | 86.5% [82-90] |
| method | 798 | 80.7% [78-83] |
