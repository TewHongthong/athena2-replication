# Athena Sim Study 3 summary

217 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## odoo-b6 - openai:google/gemini-3.1-flash-lite - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 31 | 100.0% | 83.9% [67-93] | - | 1.79 | 19373/14188 | 0.0261 |
| fulldoc | 31 | 100.0% | 80.6% [64-91] | - | 2.03 | 417320/14485 | 0.1261 |
| section | 31 | 100.0% | 48.4% [32-65] | - | 1.86 | 47709/15316 | 0.0349 |
| chunk | 31 | 100.0% | 90.3% [75-97] | - | 1.67 | 30050/14117 | 0.0287 |
| bm25 | 31 | 100.0% | 93.5% [79-98] | - | 1.64 | 31985/13948 | 0.0289 |
| dense | 31 | 100.0% | 96.8% [84-99] | - | 1.63 | 25406/13888 | 0.0272 |
| graph | 31 | 100.0% | 80.6% [64-91] | 100.0% | 1.68 | 19715/14075 | 0.0260 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 16 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 2, fulldoc 1, section 0, chunk 0, bm25 0, dense 0, graph 2

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| O1 | 175 | 86.3% [80-91] |
| O2 | 42 | 64.3% [49-77] |
