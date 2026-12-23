# Athena Sim Study 3 summary

1344 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_luna_django-b6_meta` (test split) was started from freeze `frozen_django-b6_luna_meta.json` (sha256 8a220c911ce9).

## django-b6 - openai:openai/gpt-6-luna - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 192 | 100.0% | 23.4% [18-30] | - | 8.64 | 70509/213114 | 0.1136 |
| fulldoc | 192 | 100.0% | 88.5% [83-92] | - | 4.81 | 724845/114108 | 0.1295 |
| section | 192 | 99.5% | 89.1% [84-93] | - | 5.13 | 271149/127726 | 0.0910 |
| chunk | 192 | 99.5% | 74.0% [67-80] | - | 6.11 | 112551/150725 | 0.0866 |
| bm25 | 192 | 100.0% | 70.8% [64-77] | - | 5.92 | 118977/149221 | 0.0865 |
| dense | 192 | 99.0% | 86.5% [81-91] | - | 5.20 | 118734/124465 | 0.0741 |
| graph | 192 | 100.0% | 75.0% [68-81] | 100.0% | 4.06 | 71901/97158 | 0.0558 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 144 | 0 | 0 | 3 | 0 | 0 |
| fulldoc | 0 | 0 | 0 | 0 | 0 | 22 | 0 | 0 |
| section | 1 | 0 | 1 | 0 | 0 | 19 | 0 | 0 |
| chunk | 1 | 0 | 34 | 0 | 0 | 15 | 0 | 0 |
| bm25 | 0 | 0 | 34 | 0 | 0 | 22 | 0 | 0 |
| dense | 2 | 0 | 4 | 0 | 0 | 20 | 0 | 0 |
| graph | 0 | 0 | 1 | 0 | 0 | 47 | 0 | 0 |

Answers that returned the code unchanged: none 17, fulldoc 0, section 0, chunk 2, bm25 6, dense 0, graph 0

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| J2 | 294 | 64.6% [59-70] |
| J3 | 1050 | 74.7% [72-77] |
