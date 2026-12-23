# Athena Sim Study 3 summary

210 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## mozilla-b6 - openai:google/gemini-3.1-flash-lite - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 30 | 100.0% | 83.3% [66-93] | - | 1.42 | 13044/8619 | 0.0162 |
| fulldoc | 30 | 100.0% | 100.0% [89-100] | - | 1.64 | 319704/8721 | 0.0930 |
| section | 30 | 100.0% | 100.0% [89-100] | - | 1.43 | 21624/8909 | 0.0188 |
| chunk | 30 | 100.0% | 100.0% [89-100] | - | 1.39 | 20153/8833 | 0.0183 |
| bm25 | 30 | 100.0% | 100.0% [89-100] | - | 1.44 | 22262/8716 | 0.0186 |
| dense | 30 | 100.0% | 100.0% [89-100] | - | 1.42 | 18703/8723 | 0.0178 |
| graph | 30 | 100.0% | 100.0% [89-100] | 100.0% | 1.37 | 13464/8536 | 0.0162 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 5 | 1 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 1, fulldoc 0, section 0, chunk 0, bm25 0, dense 0, graph 0
