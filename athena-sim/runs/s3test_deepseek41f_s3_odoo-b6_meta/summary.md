# Athena Sim Study 3 summary

1113 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_deepseek41f_s3_odoo-b6_meta` (test split) was started from freeze `frozen_odoo-b6_deepseek41f_s3_meta.json` (sha256 5ed86893e5ed).

## odoo-b6 - openai:deepseek/deepseek-v4.1-flash-1214 - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 159 | 100.0% | 50.3% [43-58] | - | 3.08 | 83163/102683 | 0.1482 |
| fulldoc | 159 | 100.0% | 57.2% [49-65] | - | 2.16 | 1975104/64464 | 0.6699 |
| section | 159 | 99.4% | 52.8% [45-60] | - | 2.16 | 229167/66091 | 0.1481 |
| chunk | 159 | 100.0% | 72.3% [65-79] | - | 1.89 | 138825/61910 | 0.1159 |
| bm25 | 159 | 100.0% | 80.5% [74-86] | - | 1.97 | 147543/61042 | 0.1175 |
| dense | 159 | 100.0% | 91.2% [86-95] | - | 1.70 | 119022/57108 | 0.1042 |
| graph | 159 | 100.0% | 99.4% [97-100] | 100.0% | 1.80 | 84780/57674 | 0.0946 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 1 | 78 | 2 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 68 | 0 | 0 | 0 | 0 | 0 |
| section | 1 | 0 | 74 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 0 | 44 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 31 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 14 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 15, fulldoc 0, section 0, chunk 12, bm25 7, dense 8, graph 0

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| O1 | 882 | 71.8% [69-75] |
| O2 | 231 | 72.7% [67-78] |
