# Athena Sim Study 3 summary

1344 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_qwen35_9b_or_s2_godot-b6_meta` (test split) was started from freeze `frozen_godot-b6_qwen35_9b_or_s2_meta.json` (sha256 3f163dcf5718).

## godot-b6 - openai:qwen/qwen3.5-9b - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 192 | 96.9% | 62.5% [55-69] | - | 13.30 | 78471/129275 | 0.0272 |
| fulldoc | 192 | 99.5% | 91.7% [87-95] | - | 9.27 | 851271/83621 | 0.0977 |
| section | 192 | 100.0% | 95.3% [91-98] | - | 8.03 | 233520/62390 | 0.0327 |
| chunk | 192 | 99.0% | 79.2% [73-84] | - | 12.17 | 192012/113846 | 0.0363 |
| bm25 | 192 | 98.4% | 74.5% [68-80] | - | 11.90 | 199305/109700 | 0.0364 |
| dense | 192 | 98.4% | 85.4% [80-90] | - | 10.11 | 188232/84518 | 0.0315 |
| graph | 192 | 100.0% | 51.6% [45-59] | 100.0% | 6.22 | 79590/46374 | 0.0149 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 6 | 5 | 61 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 1 | 1 | 12 | 2 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 9 | 0 | 0 | 0 | 0 | 0 |
| chunk | 2 | 6 | 32 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 3 | 6 | 40 | 0 | 0 | 0 | 0 | 0 |
| dense | 3 | 1 | 24 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 1 | 92 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 22, fulldoc 2, section 5, chunk 2, bm25 5, dense 5, graph 1

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| G1 | 63 | 79.4% [68-88] |
| G6 | 1281 | 77.0% [75-79] |
