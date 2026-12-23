# Athena Sim Study 3 summary

203 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## godot-b6 - openai:openai/gpt-6-luna - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 29 | 100.0% | 62.1% [44-77] | - | 7.63 | 11655/30501 | 0.0164 |
| fulldoc | 29 | 100.0% | 96.6% [83-99] | - | 3.37 | 122667/12653 | 0.0186 |
| section | 29 | 100.0% | 100.0% [88-100] | - | 3.33 | 33896/12407 | 0.0096 |
| chunk | 29 | 100.0% | 69.0% [51-83] | - | 4.85 | 27946/18492 | 0.0120 |
| bm25 | 29 | 100.0% | 79.3% [62-90] | - | 4.50 | 28390/16954 | 0.0113 |
| dense | 29 | 100.0% | 82.8% [65-92] | - | 4.25 | 27317/15626 | 0.0105 |
| graph | 29 | 100.0% | 100.0% [88-100] | 100.0% | 2.95 | 11811/9932 | 0.0061 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 11 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 0 | 9 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 1, fulldoc 0, section 0, chunk 1, bm25 0, dense 0, graph 0

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| G1 | 7 | 57.1% [25-84] |
| G6 | 196 | 85.2% [80-89] |
