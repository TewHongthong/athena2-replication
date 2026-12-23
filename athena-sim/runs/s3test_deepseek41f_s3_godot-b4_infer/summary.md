# Athena Sim Study 3 summary

219 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_deepseek41f_s3_godot-b4_infer` (test split) was started from freeze `frozen_godot-b4_deepseek41f_s3_infer.json` (sha256 ceb7a572c874).

## godot-b4 - openai:deepseek/deepseek-v4.1-flash-1214 - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| graph[infer] | 219 | 100.0% | 66.2% [60-72] | 64.4% | 1.25 | 126357/33205 | 0.0778 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| input_parameter | 147 | 59.9% [52-67] |
| output_parameter | 72 | 79.2% [68-87] |
