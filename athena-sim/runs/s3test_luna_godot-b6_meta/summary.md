# Athena Sim Study 3 summary

1344 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_luna_godot-b6_meta` (test split) was started from freeze `frozen_godot-b6_luna_meta.json` (sha256 2e8511328823).

## godot-b6 - openai:openai/gpt-6-luna - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 192 | 100.0% | 50.0% [43-57] | - | 7.81 | 72849/192090 | 0.1033 |
| fulldoc | 192 | 100.0% | 96.9% [93-99] | - | 3.62 | 807825/82944 | 0.1223 |
| section | 192 | 100.0% | 99.5% [97-100] | - | 3.39 | 220095/79699 | 0.0619 |
| chunk | 192 | 100.0% | 74.5% [68-80] | - | 5.21 | 179796/120690 | 0.0783 |
| bm25 | 192 | 100.0% | 74.0% [67-80] | - | 5.16 | 186480/118111 | 0.0777 |
| dense | 192 | 100.0% | 87.5% [82-91] | - | 3.91 | 175854/89207 | 0.0622 |
| graph | 192 | 100.0% | 100.0% [98-100] | 100.0% | 3.00 | 73977/61373 | 0.0381 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 96 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 0 | 49 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 50 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 24 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 6, fulldoc 0, section 0, chunk 5, bm25 0, dense 0, graph 0

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| G1 | 63 | 77.8% [66-86] |
| G6 | 1281 | 83.5% [81-85] |
