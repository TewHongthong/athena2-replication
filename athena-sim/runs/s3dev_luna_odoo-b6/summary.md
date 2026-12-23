# Athena Sim Study 3 summary

217 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## odoo-b6 - openai:openai/gpt-6-luna - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 31 | 100.0% | 87.1% [71-95] | - | 5.33 | 16326/22078 | 0.0127 |
| fulldoc | 31 | 100.0% | 100.0% [89-100] | - | 3.44 | 370532/14683 | 0.0444 |
| section | 31 | 100.0% | 100.0% [89-100] | - | 3.38 | 43163/14613 | 0.0116 |
| chunk | 31 | 100.0% | 90.3% [75-97] | - | 4.44 | 25530/18661 | 0.0119 |
| bm25 | 31 | 100.0% | 93.5% [79-98] | - | 3.66 | 27267/16053 | 0.0108 |
| dense | 31 | 100.0% | 93.5% [79-98] | - | 3.42 | 21920/14960 | 0.0097 |
| graph | 31 | 100.0% | 100.0% [89-100] | 100.0% | 3.16 | 16618/13864 | 0.0086 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 0, fulldoc 0, section 0, chunk 0, bm25 0, dense 0, graph 0

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| O1 | 175 | 99.4% [97-100] |
| O2 | 42 | 76.2% [61-87] |
