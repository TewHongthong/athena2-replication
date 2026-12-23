# Athena Sim Study 3 summary

1113 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_qwen35_9b_or_s2_odoo-b6_meta` (test split) was started from freeze `frozen_odoo-b6_qwen35_9b_or_s2_meta.json` (sha256 e17b395ab9aa).

## odoo-b6 - openai:qwen/qwen3.5-9b - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 159 | 92.5% | 39.0% [32-47] | - | 18.68 | 84603/191158 | 0.0371 |
| fulldoc | 159 | 100.0% | 93.1% [88-96] | - | 6.74 | 1983540/59943 | 0.2073 |
| section | 159 | 100.0% | 91.2% [86-95] | - | 6.80 | 226311/61925 | 0.0319 |
| chunk | 159 | 100.0% | 69.2% [62-76] | - | 9.05 | 139827/86823 | 0.0270 |
| bm25 | 159 | 97.5% | 74.2% [67-80] | - | 9.69 | 148434/95590 | 0.0292 |
| dense | 159 | 100.0% | 86.2% [80-91] | - | 7.15 | 119709/69674 | 0.0224 |
| graph | 159 | 100.0% | 52.8% [45-60] | 100.0% | 6.45 | 85935/61400 | 0.0178 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 12 | 0 | 85 | 2 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 1 | 10 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 1 | 13 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 4 | 40 | 5 | 0 | 0 | 0 | 0 |
| bm25 | 4 | 2 | 35 | 1 | 0 | 0 | 0 | 0 |
| dense | 0 | 5 | 17 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 75 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 12, fulldoc 8, section 3, chunk 7, bm25 6, dense 3, graph 3

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| O1 | 882 | 78.3% [76-81] |
| O2 | 231 | 48.9% [43-55] |
