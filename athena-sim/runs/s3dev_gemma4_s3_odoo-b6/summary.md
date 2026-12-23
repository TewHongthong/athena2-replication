# Athena Sim Study 3 summary

217 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## odoo-b6 - openai:google/gemma-4-26b-a4b-it - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 31 | 96.8% | 77.4% [60-89] | - | 4.43 | 19776/22772 | 0.0088 |
| fulldoc | 31 | 100.0% | 41.9% [26-59] | - | 4.81 | 418219/15368 | 0.0464 |
| section | 31 | 100.0% | 54.8% [38-71] | - | 3.52 | 48112/17707 | 0.0101 |
| chunk | 31 | 96.8% | 80.6% [64-91] | - | 4.69 | 30453/23465 | 0.0101 |
| bm25 | 31 | 100.0% | 87.1% [71-95] | - | 2.91 | 32388/15000 | 0.0077 |
| dense | 31 | 100.0% | 90.3% [75-97] | - | 2.78 | 25809/14208 | 0.0068 |
| graph | 31 | 100.0% | 25.8% [14-43] | 100.0% | 3.36 | 20118/17597 | 0.0073 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 1 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 18 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 14 | 0 | 0 | 0 | 0 | 0 |
| chunk | 1 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 23 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 1, fulldoc 0, section 0, chunk 1, bm25 2, dense 0, graph 3

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| O1 | 175 | 66.9% [60-73] |
| O2 | 42 | 59.5% [44-73] |
