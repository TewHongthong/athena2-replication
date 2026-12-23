# Athena Sim Study 3 summary

1050 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_qwen35_9b_or_s2_mozilla-b5_meta` (test split) was started from freeze `frozen_mozilla-b5_qwen35_9b_or_s2_meta.json` (sha256 b4b844d84d26).

## mozilla-b5 - openai:qwen/qwen3.5-9b - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 150 | 96.0% | 21.3% [16-29] | - | 5.79 | 59013/68600 | 0.0162 |
| fulldoc | 150 | 96.7% | 90.7% [85-94] | - | 4.14 | 1521513/41591 | 0.1584 |
| section | 150 | 96.0% | 62.7% [55-70] | - | 3.50 | 161913/38664 | 0.0220 |
| chunk | 150 | 93.3% | 55.3% [47-63] | - | 8.48 | 96702/92706 | 0.0236 |
| bm25 | 150 | 89.3% | 54.0% [46-62] | - | 6.86 | 107880/77971 | 0.0225 |
| dense | 150 | 93.3% | 39.3% [32-47] | - | 9.44 | 82101/104560 | 0.0239 |
| graph | 150 | 100.0% | 99.3% [96-100] | 100.0% | 2.02 | 62451/19699 | 0.0092 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| field_nonpublic | 252 | 74.2% [68-79] |
| method | 798 | 56.0% [53-59] |
