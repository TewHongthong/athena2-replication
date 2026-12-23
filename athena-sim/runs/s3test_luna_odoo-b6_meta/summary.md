# Athena Sim Study 3 summary

1113 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_luna_odoo-b6_meta` (test split) was started from freeze `frozen_odoo-b6_luna_meta.json` (sha256 a354c5873922).

## odoo-b6 - openai:openai/gpt-6-luna - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 159 | 99.4% | 82.4% [76-88] | - | 4.71 | 78171/97762 | 0.0567 |
| fulldoc | 159 | 100.0% | 99.4% [97-100] | - | 3.69 | 1894905/69561 | 0.2243 |
| section | 159 | 100.0% | 100.0% [98-100] | - | 3.27 | 215919/67455 | 0.0553 |
| chunk | 159 | 100.0% | 84.3% [78-89] | - | 3.68 | 130602/77231 | 0.0517 |
| bm25 | 159 | 100.0% | 88.7% [83-93] | - | 3.61 | 138738/75946 | 0.0518 |
| dense | 159 | 100.0% | 93.1% [88-96] | - | 3.31 | 111930/69387 | 0.0459 |
| graph | 159 | 100.0% | 100.0% [98-100] | 100.0% | 3.08 | 79662/63577 | 0.0398 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 1 | 0 | 27 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 0 | 25 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 18 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 11 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 0, fulldoc 0, section 0, chunk 2, bm25 1, dense 5, graph 0

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| O1 | 882 | 99.1% [98-100] |
| O2 | 231 | 67.5% [61-73] |
