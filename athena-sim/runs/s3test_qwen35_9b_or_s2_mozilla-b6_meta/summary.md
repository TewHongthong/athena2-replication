# Athena Sim Study 3 summary

1470 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_qwen35_9b_or_s2_mozilla-b6_meta` (test split) was started from freeze `frozen_mozilla-b6_qwen35_9b_or_s2_meta.json` (sha256 781b550dc6db).

## mozilla-b6 - openai:qwen/qwen3.5-9b - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 210 | 90.5% | 55.7% [49-62] | - | 21.56 | 80109/226493 | 0.0420 |
| fulldoc | 210 | 100.0% | 95.7% [92-98] | - | 6.33 | 2127609/53386 | 0.2208 |
| section | 210 | 100.0% | 100.0% [98-100] | - | 6.45 | 133869/52194 | 0.0212 |
| chunk | 210 | 100.0% | 97.6% [95-99] | - | 5.46 | 124854/51894 | 0.0203 |
| bm25 | 210 | 100.0% | 97.6% [95-99] | - | 5.94 | 130428/52160 | 0.0209 |
| dense | 210 | 100.0% | 92.4% [88-95] | - | 6.53 | 118029/64566 | 0.0215 |
| graph | 210 | 100.0% | 100.0% [98-100] | 100.0% | 5.79 | 81789/51080 | 0.0158 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 20 | 1 | 71 | 2 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 9 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 0 | 4 | 1 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 6 | 4 | 7 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 11, fulldoc 3, section 0, chunk 1, bm25 0, dense 3, graph 0
