# Athena Sim Study 3 summary

210 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## mozilla-b6 - openai:deepseek/deepseek-v4.1-flash-1214 - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 30 | 100.0% | 80.0% [63-90] | - | 1.44 | 12470/8367 | 0.0138 |
| fulldoc | 30 | 100.0% | 96.7% [83-99] | - | 1.47 | 302690/8230 | 0.1007 |
| section | 30 | 100.0% | 100.0% [89-100] | - | 1.32 | 20690/8514 | 0.0164 |
| chunk | 30 | 100.0% | 100.0% [89-100] | - | 1.29 | 19129/8123 | 0.0155 |
| bm25 | 30 | 100.0% | 100.0% [89-100] | - | 1.25 | 21039/8408 | 0.0164 |
| dense | 30 | 100.0% | 93.3% [79-98] | - | 1.34 | 17907/8423 | 0.0155 |
| graph | 30 | 100.0% | 100.0% [89-100] | 100.0% | 1.27 | 12950/7984 | 0.0135 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 6 | 1 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 2 | 1 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 2, fulldoc 0, section 0, chunk 0, bm25 0, dense 1, graph 0
