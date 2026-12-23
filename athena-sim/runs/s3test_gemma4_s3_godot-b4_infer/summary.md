# Athena Sim Study 3 summary

219 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemma4_s3_godot-b4_infer` (test split) was started from freeze `frozen_godot-b4_gemma4_s3_infer.json` (sha256 67787ce03d8e).

## godot-b4 - openai:google/gemma-4-26b-a4b-it - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| graph[infer] | 219 | 99.5% | 75.3% [69-81] | 64.4% | 5.46 | 134985/46805 | 0.0275 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| input_parameter | 147 | 73.5% [66-80] |
| output_parameter | 72 | 79.2% [68-87] |
