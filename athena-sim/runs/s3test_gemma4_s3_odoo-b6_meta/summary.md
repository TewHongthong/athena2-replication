# Athena Sim Study 3 summary

1113 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemma4_s3_odoo-b6_meta` (test split) was started from freeze `frozen_odoo-b6_gemma4_s3_meta.json` (sha256 ecbb2d8db7a9).

## odoo-b6 - openai:google/gemma-4-26b-a4b-it - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 159 | 100.0% | 69.8% [62-76] | - | 7.96 | 94536/101790 | 0.0400 |
| fulldoc | 159 | 100.0% | 47.2% [40-55] | - | 5.98 | 2138163/75083 | 0.2363 |
| section | 159 | 100.0% | 61.0% [53-68] | - | 6.38 | 239988/72404 | 0.0457 |
| chunk | 159 | 99.4% | 78.6% [72-84] | - | 8.94 | 154587/114113 | 0.0497 |
| bm25 | 159 | 99.4% | 78.0% [71-84] | - | 7.31 | 164472/93758 | 0.0446 |
| dense | 159 | 100.0% | 85.5% [79-90] | - | 6.71 | 131079/91380 | 0.0405 |
| graph | 159 | 99.4% | 39.0% [32-47] | 100.0% | 9.38 | 96279/95240 | 0.0382 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 48 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 84 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 62 | 0 | 0 | 0 | 0 | 0 |
| chunk | 1 | 0 | 33 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 1 | 0 | 34 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 1 | 22 | 0 | 0 | 0 | 0 | 0 |
| graph | 1 | 0 | 96 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 19, fulldoc 6, section 0, chunk 13, bm25 14, dense 8, graph 12

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| O1 | 882 | 70.2% [67-73] |
| O2 | 231 | 48.1% [42-54] |
