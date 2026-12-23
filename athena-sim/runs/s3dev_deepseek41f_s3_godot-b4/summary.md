# Athena Sim Study 3 summary

175 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## godot-b4 - openai:deepseek/deepseek-v4.1-flash-1214 - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 25 | 100.0% | 68.0% [48-83] | - | 1.36 | 10268/3291 | 0.0070 |
| fulldoc | 25 | 100.0% | 76.0% [57-89] | - | 1.38 | 110168/3108 | 0.0368 |
| section | 25 | 100.0% | 88.0% [70-96] | - | 1.17 | 14118/3131 | 0.0080 |
| chunk | 25 | 100.0% | 52.0% [33-70] | - | 1.41 | 20332/3366 | 0.0101 |
| bm25 | 25 | 100.0% | 52.0% [33-70] | - | 1.44 | 22798/3598 | 0.0112 |
| dense | 25 | 100.0% | 76.0% [57-89] | - | 1.28 | 16659/3287 | 0.0089 |
| graph | 25 | 100.0% | 100.0% [87-100] | 100.0% | 1.22 | 14426/3533 | 0.0086 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| input_parameter | 119 | 84.0% [76-90] |
| output_parameter | 56 | 50.0% [37-63] |
