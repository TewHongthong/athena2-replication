# Athena Sim Study 3 summary

1470 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemini31fl_mozilla-b6_meta` (test split) was started from freeze `frozen_mozilla-b6_gemini31fl_meta.json` (sha256 1e4e5c7c7217).

## mozilla-b6 - openai:google/gemini-3.1-flash-lite - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 210 | 100.0% | 73.3% [67-79] | - | 1.44 | 82302/52443 | 0.0992 |
| fulldoc | 210 | 100.0% | 100.0% [98-100] | - | 1.61 | 2228922/51697 | 0.6348 |
| section | 210 | 100.0% | 100.0% [98-100] | - | 1.42 | 142362/53519 | 0.1159 |
| chunk | 210 | 100.0% | 98.6% [96-100] | - | 1.42 | 132180/52170 | 0.1113 |
| bm25 | 210 | 100.0% | 98.6% [96-100] | - | 1.37 | 138162/52070 | 0.1126 |
| dense | 210 | 100.0% | 98.1% [95-99] | - | 1.38 | 122769/52054 | 0.1088 |
| graph | 210 | 100.0% | 100.0% [98-100] | 100.0% | 1.41 | 85242/50929 | 0.0977 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 56 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 11, fulldoc 0, section 0, chunk 0, bm25 0, dense 2, graph 0
