# Athena Sim Study 3 summary

219 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_luna_godot-b4_infer` (test split) was started from freeze `frozen_godot-b4_luna_infer.json` (sha256 ebdc92eddaa9).

## godot-b4 - openai:openai/gpt-6-luna - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| graph[infer] | 219 | 100.0% | 72.1% [66-78] | 64.4% | 2.93 | 119664/52118 | 0.0380 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| input_parameter | 147 | 68.7% [61-76] |
| output_parameter | 72 | 79.2% [68-87] |
