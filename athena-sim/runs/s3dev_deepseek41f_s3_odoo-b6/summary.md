# Athena Sim Study 3 summary

217 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## odoo-b6 - openai:deepseek/deepseek-v4.1-flash-1214 - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 31 | 100.0% | 38.7% [24-56] | - | 2.92 | 17401/21107 | 0.0305 |
| fulldoc | 31 | 100.0% | 48.4% [32-65] | - | 1.97 | 386270/13675 | 0.1323 |
| section | 31 | 100.0% | 41.9% [26-59] | - | 1.83 | 45852/14310 | 0.0309 |
| chunk | 31 | 100.0% | 54.8% [38-71] | - | 1.72 | 27204/13451 | 0.0243 |
| bm25 | 31 | 100.0% | 83.9% [67-93] | - | 1.74 | 29040/13185 | 0.0245 |
| dense | 31 | 100.0% | 93.5% [79-98] | - | 1.51 | 23367/12252 | 0.0217 |
| graph | 31 | 100.0% | 96.8% [84-99] | 100.0% | 1.58 | 17718/12440 | 0.0202 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 19 | 1 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 16 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 18 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 0 | 14 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 2, fulldoc 0, section 0, chunk 2, bm25 3, dense 0, graph 1

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| O1 | 175 | 64.6% [57-71] |
| O2 | 42 | 69.0% [54-81] |
