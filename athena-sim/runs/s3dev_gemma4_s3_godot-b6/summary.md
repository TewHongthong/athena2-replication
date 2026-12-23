# Athena Sim Study 3 summary

203 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## godot-b6 - openai:google/gemma-4-26b-a4b-it - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 29 | 75.9% | 20.7% [10-38] | - | 15.68 | 14168/75173 | 0.0240 |
| fulldoc | 29 | 93.1% | 79.3% [62-90] | - | 6.92 | 137853/28170 | 0.0222 |
| section | 29 | 100.0% | 96.6% [83-99] | - | 2.28 | 39788/9948 | 0.0070 |
| chunk | 29 | 96.6% | 75.9% [58-88] | - | 4.02 | 33422/17859 | 0.0087 |
| bm25 | 29 | 100.0% | 75.9% [58-88] | - | 2.45 | 33838/10531 | 0.0065 |
| dense | 29 | 100.0% | 86.2% [69-95] | - | 2.33 | 32511/10431 | 0.0064 |
| graph | 29 | 100.0% | 96.6% [83-99] | 100.0% | 2.05 | 14385/9223 | 0.0042 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 7 | 1 | 15 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 2 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| chunk | 1 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 1, fulldoc 1, section 0, chunk 0, bm25 2, dense 1, graph 1

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| G1 | 7 | 57.1% [25-84] |
| G6 | 196 | 76.5% [70-82] |
