# Athena Sim Study 3 summary

1050 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_deepseek41f_s3_mozilla-b5_meta` (test split) was started from freeze `frozen_mozilla-b5_deepseek41f_s3_meta.json` (sha256 f0c51b373696).

## mozilla-b5 - openai:deepseek/deepseek-v4.1-flash-1214 - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 150 | 99.3% | 70.0% [62-77] | - | 1.60 | 57021/25906 | 0.0482 |
| fulldoc | 150 | 100.0% | 98.7% [95-100] | - | 1.30 | 1508121/17489 | 0.4734 |
| section | 150 | 100.0% | 98.7% [95-100] | - | 1.11 | 159321/18248 | 0.0697 |
| chunk | 150 | 98.7% | 73.3% [66-80] | - | 1.37 | 94281/20936 | 0.0534 |
| bm25 | 150 | 100.0% | 73.3% [66-80] | - | 1.33 | 105378/21339 | 0.0572 |
| dense | 150 | 100.0% | 56.7% [49-64] | - | 1.50 | 80205/23125 | 0.0518 |
| graph | 150 | 99.3% | 98.7% [95-100] | 100.0% | 1.09 | 60759/17626 | 0.0394 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| field_nonpublic | 252 | 81.0% [76-85] |
| method | 798 | 81.5% [79-84] |
