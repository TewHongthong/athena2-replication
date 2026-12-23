# Athena Sim Study 3 summary

217 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## odoo-b6 - openai:qwen/qwen3.5-9b - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 31 | 93.5% | 45.2% [29-62] | - | 10.07 | 17646/30734 | 0.0064 |
| fulldoc | 31 | 100.0% | 90.3% [75-97] | - | 4.87 | 387879/12828 | 0.0407 |
| section | 31 | 100.0% | 87.1% [71-95] | - | 4.84 | 45249/13156 | 0.0065 |
| chunk | 31 | 100.0% | 67.7% [50-81] | - | 4.98 | 27342/13781 | 0.0048 |
| bm25 | 31 | 100.0% | 77.4% [60-89] | - | 4.87 | 29159/13158 | 0.0049 |
| dense | 31 | 96.8% | 93.5% [79-98] | - | 7.73 | 23452/20662 | 0.0054 |
| graph | 31 | 100.0% | 54.8% [38-71] | 100.0% | 5.38 | 17907/14030 | 0.0039 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 2 | 0 | 15 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 2 | 1 | 0 | 0 | 0 | 0 |
| section | 0 | 1 | 3 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 1 | 9 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 |
| dense | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 14 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 5, fulldoc 0, section 0, chunk 2, bm25 3, dense 0, graph 3

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| O1 | 175 | 78.3% [72-84] |
| O2 | 42 | 54.8% [40-69] |
