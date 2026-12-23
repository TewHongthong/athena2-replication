# Athena Sim Study 3 summary

175 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## godot-b4 - openai:openai/gpt-6-luna - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 25 | 100.0% | 88.0% [70-96] | - | 3.59 | 9879/6757 | 0.0044 |
| fulldoc | 25 | 100.0% | 84.0% [65-94] | - | 2.65 | 105579/3737 | 0.0124 |
| section | 25 | 100.0% | 88.0% [70-96] | - | 2.46 | 13429/4328 | 0.0035 |
| chunk | 25 | 100.0% | 84.0% [65-94] | - | 3.48 | 19408/6232 | 0.0051 |
| bm25 | 25 | 100.0% | 80.0% [61-91] | - | 3.58 | 21747/6186 | 0.0053 |
| dense | 25 | 100.0% | 80.0% [61-91] | - | 3.14 | 16017/6601 | 0.0049 |
| graph | 25 | 100.0% | 100.0% [87-100] | 100.0% | 2.25 | 13754/4075 | 0.0034 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| input_parameter | 119 | 92.4% [86-96] |
| output_parameter | 56 | 73.2% [60-83] |
