# Athena Sim Study 3 summary

203 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## godot-b6 - openai:deepseek/deepseek-v4.1-flash-1214 - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 29 | 100.0% | 34.5% [20-53] | - | 1.77 | 12474/9901 | 0.0156 |
| fulldoc | 29 | 100.0% | 96.6% [83-99] | - | 1.57 | 128358/8563 | 0.0488 |
| section | 29 | 100.0% | 96.6% [83-99] | - | 1.50 | 35928/8818 | 0.0214 |
| chunk | 29 | 100.0% | 96.6% [83-99] | - | 1.43 | 29885/8333 | 0.0190 |
| bm25 | 29 | 100.0% | 96.6% [83-99] | - | 1.43 | 30302/8460 | 0.0192 |
| dense | 29 | 100.0% | 93.1% [78-98] | - | 1.42 | 29116/8496 | 0.0189 |
| graph | 29 | 100.0% | 100.0% [88-100] | 100.0% | 1.25 | 12689/8157 | 0.0136 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 1 | 18 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 6, fulldoc 1, section 1, chunk 0, bm25 0, dense 0, graph 0

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| G1 | 7 | 71.4% [36-92] |
| G6 | 196 | 88.3% [83-92] |
