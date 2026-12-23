# Athena Sim Study 3 summary

219 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_qwen35_9b_or_s2_godot-b4_infer` (test split) was started from freeze `frozen_godot-b4_qwen35_9b_or_s2_infer.json` (sha256 5d6c31fa978f).

## godot-b4 - openai:qwen/qwen3.5-9b - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| graph[infer] | 219 | 99.1% | 64.4% [58-70] | 64.4% | 5.14 | 126762/49151 | 0.0200 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| input_parameter | 147 | 57.8% [50-66] |
| output_parameter | 72 | 77.8% [67-86] |
