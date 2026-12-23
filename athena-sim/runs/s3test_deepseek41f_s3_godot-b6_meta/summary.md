# Athena Sim Study 3 summary

1344 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_deepseek41f_s3_godot-b6_meta` (test split) was started from freeze `frozen_godot-b6_deepseek41f_s3_meta.json` (sha256 da24066c7964).

## godot-b6 - openai:deepseek/deepseek-v4.1-flash-1214 - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 192 | 100.0% | 37.0% [30-44] | - | 2.15 | 77847/74028 | 0.1122 |
| fulldoc | 192 | 100.0% | 99.5% [97-100] | - | 1.58 | 845079/52008 | 0.3159 |
| section | 192 | 100.0% | 95.8% [92-98] | - | 1.56 | 233043/52604 | 0.1330 |
| chunk | 192 | 100.0% | 90.6% [86-94] | - | 1.54 | 191976/52377 | 0.1204 |
| bm25 | 192 | 100.0% | 91.7% [87-95] | - | 1.62 | 198750/54631 | 0.1252 |
| dense | 192 | 100.0% | 99.0% [96-100] | - | 1.50 | 187161/51784 | 0.1183 |
| graph | 192 | 100.0% | 100.0% [98-100] | 100.0% | 1.39 | 79368/48759 | 0.0823 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 4 | 116 | 0 | 0 | 1 | 0 | 0 |
| fulldoc | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 2 | 16 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 16 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 24, fulldoc 0, section 6, chunk 4, bm25 4, dense 0, graph 0

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| G1 | 63 | 74.6% [63-84] |
| G6 | 1281 | 88.3% [86-90] |
