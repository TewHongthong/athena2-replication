# Athena Sim Study 3 summary

161 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## django-b6 - openai:qwen/qwen3.5-9b - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 23 | 100.0% | 8.7% [2-27] | - | 3.02 | 10017/6706 | 0.0020 |
| fulldoc | 23 | 100.0% | 56.5% [37-74] | - | 3.85 | 92932/6605 | 0.0103 |
| section | 23 | 100.0% | 47.8% [29-67] | - | 3.05 | 34719/6837 | 0.0045 |
| chunk | 23 | 100.0% | 47.8% [29-67] | - | 3.68 | 15072/8677 | 0.0028 |
| bm25 | 23 | 100.0% | 56.5% [37-74] | - | 4.12 | 15429/9283 | 0.0029 |
| dense | 23 | 95.7% | 69.6% [49-84] | - | 6.59 | 15075/16551 | 0.0040 |
| graph | 23 | 100.0% | 43.5% [26-63] | 100.0% | 3.34 | 10177/6648 | 0.0020 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 21 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 6 | 0 | 0 | 4 | 0 | 0 |
| section | 0 | 0 | 5 | 0 | 0 | 7 | 0 | 0 |
| chunk | 0 | 0 | 4 | 0 | 0 | 8 | 0 | 0 |
| bm25 | 0 | 0 | 1 | 0 | 0 | 9 | 0 | 0 |
| dense | 1 | 0 | 3 | 0 | 0 | 3 | 0 | 0 |
| graph | 0 | 0 | 3 | 0 | 0 | 10 | 0 | 0 |

Answers that returned the code unchanged: none 7, fulldoc 0, section 0, chunk 1, bm25 0, dense 1, graph 2

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| J2 | 21 | 38.1% [21-59] |
| J3 | 140 | 48.6% [40-57] |
