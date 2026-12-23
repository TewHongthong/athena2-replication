# Athena Sim Study 3 summary

175 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## godot-b4 - openai:google/gemma-4-26b-a4b-it - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 25 | 96.0% | 64.0% [45-80] | - | 1.50 | 11394/5127 | 0.0027 |
| fulldoc | 25 | 100.0% | 76.0% [57-89] | - | 1.22 | 118019/2563 | 0.0126 |
| section | 25 | 100.0% | 88.0% [70-96] | - | 1.21 | 15194/2995 | 0.0024 |
| chunk | 25 | 100.0% | 60.0% [41-77] | - | 1.43 | 22488/4557 | 0.0036 |
| bm25 | 25 | 100.0% | 60.0% [41-77] | - | 1.46 | 25183/4490 | 0.0039 |
| dense | 25 | 100.0% | 60.0% [41-77] | - | 1.33 | 18199/3884 | 0.0030 |
| graph | 25 | 100.0% | 100.0% [87-100] | 100.0% | 1.20 | 15419/3103 | 0.0025 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| input_parameter | 119 | 89.1% [82-94] |
| output_parameter | 56 | 37.5% [26-51] |
