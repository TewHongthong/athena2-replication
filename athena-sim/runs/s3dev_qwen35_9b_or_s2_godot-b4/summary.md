# Athena Sim Study 3 summary

175 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## godot-b4 - openai:qwen/qwen3.5-9b - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 25 | 100.0% | 28.0% [14-48] | - | 3.26 | 10666/5551 | 0.0019 |
| fulldoc | 25 | 100.0% | 72.0% [52-86] | - | 2.27 | 111291/3566 | 0.0117 |
| section | 25 | 100.0% | 68.0% [48-83] | - | 2.39 | 14316/3877 | 0.0020 |
| chunk | 25 | 100.0% | 24.0% [11-43] | - | 2.53 | 20852/4133 | 0.0027 |
| bm25 | 25 | 100.0% | 12.0% [4-30] | - | 2.51 | 23345/4145 | 0.0030 |
| dense | 25 | 96.0% | 28.0% [14-48] | - | 2.36 | 17139/3851 | 0.0023 |
| graph | 25 | 100.0% | 100.0% [87-100] | 100.0% | 2.52 | 14591/4155 | 0.0021 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| input_parameter | 119 | 60.5% [52-69] |
| output_parameter | 56 | 19.6% [11-32] |
