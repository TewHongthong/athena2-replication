# Athena Sim Study 3 summary

161 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## django-b6 - openai:google/gemini-3.1-flash-lite - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 23 | 100.0% | 4.3% [1-21] | - | 1.74 | 10578/7249 | 0.0135 |
| fulldoc | 23 | 100.0% | 26.1% [13-46] | - | 1.72 | 97472/7193 | 0.0352 |
| section | 23 | 100.0% | 21.7% [10-42] | - | 1.65 | 36476/7116 | 0.0198 |
| chunk | 23 | 100.0% | 26.1% [13-46] | - | 1.58 | 16430/7263 | 0.0150 |
| bm25 | 23 | 100.0% | 34.8% [19-55] | - | 1.52 | 16815/7177 | 0.0150 |
| dense | 23 | 100.0% | 34.8% [19-55] | - | 1.56 | 16388/7271 | 0.0150 |
| graph | 23 | 100.0% | 47.8% [29-67] | 100.0% | 1.51 | 10781/7015 | 0.0132 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 22 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 7 | 0 | 0 | 10 | 0 | 0 |
| section | 0 | 0 | 5 | 0 | 0 | 13 | 0 | 0 |
| chunk | 0 | 0 | 5 | 0 | 0 | 12 | 0 | 0 |
| bm25 | 0 | 0 | 5 | 0 | 0 | 10 | 0 | 0 |
| dense | 0 | 0 | 4 | 0 | 0 | 11 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 12 | 0 | 0 |

Answers that returned the code unchanged: none 7, fulldoc 0, section 0, chunk 1, bm25 0, dense 0, graph 0

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| J2 | 21 | 52.4% [32-72] |
| J3 | 140 | 24.3% [18-32] |
