# Athena Sim Study 3 summary

161 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## django-b6 - openai:google/gemma-4-26b-a4b-it - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 23 | 100.0% | 13.0% [5-32] | - | 2.58 | 10877/10077 | 0.0041 |
| fulldoc | 23 | 100.0% | 47.8% [29-67] | - | 2.48 | 97978/7633 | 0.0121 |
| section | 23 | 100.0% | 39.1% [22-59] | - | 2.10 | 36775/7209 | 0.0058 |
| chunk | 23 | 100.0% | 13.0% [5-32] | - | 2.10 | 16729/7292 | 0.0039 |
| bm25 | 23 | 100.0% | 13.0% [5-32] | - | 2.41 | 17114/8457 | 0.0042 |
| dense | 23 | 100.0% | 26.1% [13-46] | - | 2.05 | 16687/7198 | 0.0038 |
| graph | 23 | 100.0% | 47.8% [29-67] | 100.0% | 1.93 | 11080/7089 | 0.0032 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 20 | 1 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 1 | 1 | 0 | 10 | 0 | 0 |
| section | 0 | 0 | 1 | 0 | 0 | 13 | 0 | 0 |
| chunk | 0 | 0 | 2 | 0 | 0 | 18 | 0 | 0 |
| bm25 | 0 | 0 | 2 | 0 | 0 | 18 | 0 | 0 |
| dense | 0 | 0 | 0 | 0 | 0 | 17 | 0 | 0 |
| graph | 0 | 0 | 1 | 0 | 0 | 11 | 0 | 0 |

Answers that returned the code unchanged: none 7, fulldoc 0, section 0, chunk 0, bm25 0, dense 0, graph 0

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| J2 | 21 | 61.9% [41-79] |
| J3 | 140 | 23.6% [17-31] |
