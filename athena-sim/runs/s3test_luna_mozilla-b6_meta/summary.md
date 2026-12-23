# Athena Sim Study 3 summary

1470 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_luna_mozilla-b6_meta` (test split) was started from freeze `frozen_mozilla-b6_luna_meta.json` (sha256 d06ae618939f).

## mozilla-b6 - openai:openai/gpt-6-luna - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 210 | 100.0% | 86.7% [81-91] | - | 4.85 | 74280/122354 | 0.0686 |
| fulldoc | 210 | 100.0% | 100.0% [98-100] | - | 3.38 | 2018250/77768 | 0.2407 |
| section | 210 | 100.0% | 100.0% [98-100] | - | 2.70 | 126360/61422 | 0.0433 |
| chunk | 210 | 100.0% | 99.5% [97-100] | - | 2.84 | 115974/64658 | 0.0439 |
| bm25 | 210 | 100.0% | 98.6% [96-100] | - | 2.94 | 121383/67046 | 0.0457 |
| dense | 210 | 100.0% | 96.7% [93-98] | - | 3.21 | 111198/75824 | 0.0490 |
| graph | 210 | 100.0% | 100.0% [98-100] | 100.0% | 2.58 | 76590/58530 | 0.0369 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 28 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 1 | 6 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 0, fulldoc 0, section 0, chunk 0, bm25 0, dense 6, graph 0
