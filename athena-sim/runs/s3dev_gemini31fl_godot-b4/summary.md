# Athena Sim Study 3 summary

175 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## godot-b4 - openai:google/gemini-3.1-flash-lite - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 25 | 100.0% | 80.0% [61-91] | - | 1.27 | 11069/3280 | 0.0077 |
| fulldoc | 25 | 100.0% | 88.0% [70-96] | - | 1.35 | 117694/2723 | 0.0335 |
| section | 25 | 100.0% | 84.0% [65-94] | - | 1.19 | 14869/3057 | 0.0083 |
| chunk | 25 | 100.0% | 76.0% [57-89] | - | 1.27 | 22163/3246 | 0.0104 |
| bm25 | 25 | 100.0% | 76.0% [57-89] | - | 1.24 | 24858/3245 | 0.0111 |
| dense | 25 | 100.0% | 76.0% [57-89] | - | 1.30 | 17874/3110 | 0.0091 |
| graph | 25 | 100.0% | 100.0% [87-100] | 100.0% | 1.26 | 15094/3385 | 0.0089 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| input_parameter | 119 | 98.3% [94-100] |
| output_parameter | 56 | 50.0% [37-63] |
