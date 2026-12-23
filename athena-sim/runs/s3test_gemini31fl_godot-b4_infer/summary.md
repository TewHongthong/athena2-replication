# Athena Sim Study 3 summary

219 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemini31fl_godot-b4_infer` (test split) was started from freeze `frozen_godot-b4_gemini31fl_infer.json` (sha256 5c554ae40d22).

## godot-b4 - openai:google/gemini-3.1-flash-lite - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| graph[infer] | 219 | 100.0% | 74.0% [68-79] | 64.4% | 1.21 | 132138/30245 | 0.0784 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| input_parameter | 147 | 70.7% [63-77] |
| output_parameter | 72 | 80.6% [70-88] |
