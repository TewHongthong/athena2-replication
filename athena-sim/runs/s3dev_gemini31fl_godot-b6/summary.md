# Athena Sim Study 3 summary

203 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## godot-b6 - openai:google/gemini-3.1-flash-lite - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 29 | 100.0% | 48.3% [31-66] | - | 1.50 | 13791/9796 | 0.0181 |
| fulldoc | 29 | 100.0% | 93.1% [78-98] | - | 1.63 | 137476/9676 | 0.0489 |
| section | 29 | 100.0% | 100.0% [88-100] | - | 1.54 | 39411/9783 | 0.0245 |
| chunk | 29 | 100.0% | 96.6% [83-99] | - | 1.51 | 33045/9700 | 0.0228 |
| bm25 | 29 | 100.0% | 100.0% [88-100] | - | 1.56 | 33461/9684 | 0.0229 |
| dense | 29 | 100.0% | 100.0% [88-100] | - | 1.52 | 32134/9731 | 0.0226 |
| graph | 29 | 100.0% | 100.0% [88-100] | 100.0% | 1.40 | 14008/9325 | 0.0175 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 15 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 7, fulldoc 2, section 0, chunk 0, bm25 0, dense 0, graph 0

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| G1 | 7 | 85.7% [49-97] |
| G6 | 196 | 91.3% [87-95] |
