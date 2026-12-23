# Athena Sim Study 3 summary

1344 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_deepseek41f_s3_django-b6_meta` (test split) was started from freeze `frozen_django-b6_deepseek41f_s3_meta.json` (sha256 3a4d0fede1b7).

## django-b6 - openai:deepseek/deepseek-v4.1-flash-1214 - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 192 | 100.0% | 13.5% [9-19] | - | 1.66 | 73227/51399 | 0.0836 |
| fulldoc | 192 | 99.5% | 71.9% [65-78] | - | 1.46 | 744075/46249 | 0.2787 |
| section | 192 | 100.0% | 75.0% [68-81] | - | 1.38 | 281739/46321 | 0.1401 |
| chunk | 192 | 99.5% | 63.5% [57-70] | - | 1.41 | 116103/47119 | 0.0914 |
| bm25 | 192 | 100.0% | 63.0% [56-70] | - | 1.43 | 122661/47401 | 0.0937 |
| dense | 192 | 97.9% | 74.0% [67-80] | - | 1.38 | 122646/45176 | 0.0910 |
| graph | 192 | 100.0% | 65.1% [58-71] | 100.0% | 1.34 | 75303/44374 | 0.0758 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 1 | 165 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 1 | 0 | 5 | 0 | 0 | 48 | 0 | 0 |
| section | 0 | 0 | 5 | 0 | 0 | 43 | 0 | 0 |
| chunk | 1 | 4 | 34 | 0 | 0 | 31 | 1 | 0 |
| bm25 | 0 | 0 | 37 | 0 | 0 | 34 | 0 | 0 |
| dense | 4 | 0 | 5 | 0 | 0 | 41 | 0 | 0 |
| graph | 0 | 0 | 1 | 0 | 0 | 66 | 0 | 0 |

Answers that returned the code unchanged: none 34, fulldoc 0, section 0, chunk 2, bm25 8, dense 0, graph 0

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| J2 | 294 | 58.5% [53-64] |
| J3 | 1050 | 61.5% [59-64] |
