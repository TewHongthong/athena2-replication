# Athena Sim Study 3 summary

1470 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_deepseek41f_s3_mozilla-b6_meta` (test split) was started from freeze `frozen_mozilla-b6_deepseek41f_s3_meta.json` (sha256 03bc1da1c8dd).

## mozilla-b6 - openai:deepseek/deepseek-v4.1-flash-1214 - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 210 | 100.0% | 81.4% [76-86] | - | 1.42 | 78036/48510 | 0.0816 |
| fulldoc | 210 | 100.0% | 99.5% [97-100] | - | 1.49 | 2109576/49201 | 0.6919 |
| section | 210 | 100.0% | 100.0% [98-100] | - | 1.35 | 135576/50382 | 0.1011 |
| chunk | 210 | 99.5% | 98.6% [96-100] | - | 1.32 | 124566/48048 | 0.0950 |
| bm25 | 210 | 100.0% | 96.7% [93-98] | - | 1.29 | 130095/49157 | 0.0980 |
| dense | 210 | 100.0% | 99.0% [97-100] | - | 1.35 | 116955/50050 | 0.0951 |
| graph | 210 | 100.0% | 100.0% [98-100] | 100.0% | 1.28 | 81396/47233 | 0.0811 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 1 | 38 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| chunk | 1 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 13, fulldoc 0, section 0, chunk 0, bm25 0, dense 0, graph 0
