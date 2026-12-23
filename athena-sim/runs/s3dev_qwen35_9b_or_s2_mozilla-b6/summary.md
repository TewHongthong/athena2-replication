# Athena Sim Study 3 summary

210 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## mozilla-b6 - openai:qwen/qwen3.5-9b - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 30 | 80.0% | 46.7% [30-64] | - | 19.16 | 12750/57823 | 0.0099 |
| fulldoc | 30 | 100.0% | 86.7% [70-95] | - | 6.44 | 305250/17024 | 0.0331 |
| section | 30 | 100.0% | 100.0% [89-100] | - | 3.35 | 20430/8711 | 0.0033 |
| chunk | 30 | 100.0% | 100.0% [89-100] | - | 3.21 | 19168/8623 | 0.0032 |
| bm25 | 30 | 100.0% | 100.0% [89-100] | - | 3.31 | 21101/8834 | 0.0034 |
| dense | 30 | 100.0% | 96.7% [83-99] | - | 3.30 | 18039/8684 | 0.0031 |
| graph | 30 | 100.0% | 100.0% [89-100] | 100.0% | 3.27 | 12990/8605 | 0.0026 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 6 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 0, fulldoc 1, section 0, chunk 0, bm25 0, dense 0, graph 0
