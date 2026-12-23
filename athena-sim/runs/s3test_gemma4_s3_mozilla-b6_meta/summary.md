# Athena Sim Study 3 summary

1470 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemma4_s3_mozilla-b6_meta` (test split) was started from freeze `frozen_mozilla-b6_gemma4_s3_meta.json` (sha256 5468e1ca6117).

## mozilla-b6 - openai:google/gemma-4-26b-a4b-it - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 210 | 99.0% | 68.6% [62-74] | - | 7.81 | 85032/96234 | 0.0374 |
| fulldoc | 210 | 100.0% | 99.5% [97-100] | - | 3.65 | 2231652/51509 | 0.2386 |
| section | 210 | 100.0% | 100.0% [98-100] | - | 3.64 | 145092/58519 | 0.0321 |
| chunk | 210 | 100.0% | 98.6% [96-100] | - | 3.50 | 134910/53476 | 0.0295 |
| bm25 | 210 | 100.0% | 98.6% [96-100] | - | 3.42 | 140892/53352 | 0.0301 |
| dense | 210 | 100.0% | 95.7% [92-98] | - | 3.87 | 125499/55391 | 0.0292 |
| graph | 210 | 100.0% | 100.0% [98-100] | 100.0% | 3.49 | 87972/54166 | 0.0250 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 2 | 0 | 63 | 1 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 9 | 1 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 13, fulldoc 0, section 0, chunk 2, bm25 3, dense 3, graph 0
