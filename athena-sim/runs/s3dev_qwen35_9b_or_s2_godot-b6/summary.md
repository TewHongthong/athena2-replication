# Athena Sim Study 3 summary

203 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## godot-b6 - openai:qwen/qwen3.5-9b - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 29 | 96.6% | 48.3% [31-66] | - | 8.54 | 12587/19243 | 0.0041 |
| fulldoc | 29 | 100.0% | 100.0% [88-100] | - | 4.85 | 129312/9417 | 0.0143 |
| section | 29 | 100.0% | 100.0% [88-100] | - | 4.50 | 36017/9168 | 0.0050 |
| chunk | 29 | 96.6% | 72.4% [54-85] | - | 6.79 | 29906/16643 | 0.0055 |
| bm25 | 29 | 100.0% | 82.8% [65-92] | - | 5.71 | 30411/12277 | 0.0049 |
| dense | 29 | 100.0% | 79.3% [62-90] | - | 8.38 | 29250/17755 | 0.0056 |
| graph | 29 | 100.0% | 44.8% [28-62] | 100.0% | 3.90 | 12742/7793 | 0.0024 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 1 | 3 | 11 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| chunk | 1 | 0 | 7 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 1 | 5 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 16 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 6, fulldoc 0, section 0, chunk 1, bm25 2, dense 1, graph 0

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| G1 | 7 | 57.1% [25-84] |
| G6 | 196 | 76.0% [70-81] |
