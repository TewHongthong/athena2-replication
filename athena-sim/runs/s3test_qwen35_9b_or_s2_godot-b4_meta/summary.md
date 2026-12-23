# Athena Sim Study 3 summary

1533 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_qwen35_9b_or_s2_godot-b4_meta` (test split) was started from freeze `frozen_godot-b4_qwen35_9b_or_s2_meta.json` (sha256 7b75027c8bce).

## godot-b4 - openai:qwen/qwen3.5-9b - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 219 | 99.1% | 23.7% [19-30] | - | 3.94 | 95421/46527 | 0.0165 |
| fulldoc | 219 | 97.3% | 71.2% [65-77] | - | 6.15 | 976896/80322 | 0.1097 |
| section | 219 | 97.7% | 69.9% [63-76] | - | 5.17 | 127395/73212 | 0.0237 |
| chunk | 219 | 97.3% | 19.6% [15-25] | - | 6.87 | 184569/91102 | 0.0321 |
| bm25 | 219 | 94.5% | 15.5% [11-21] | - | 6.82 | 208950/92167 | 0.0347 |
| dense | 219 | 97.7% | 33.3% [27-40] | - | 3.54 | 141360/42464 | 0.0205 |
| graph | 219 | 100.0% | 98.6% [96-100] | 100.0% | 3.31 | 129804/36937 | 0.0185 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| input_parameter | 1029 | 58.3% [55-61] |
| output_parameter | 504 | 25.2% [22-29] |
