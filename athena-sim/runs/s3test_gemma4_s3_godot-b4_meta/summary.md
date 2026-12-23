# Athena Sim Study 3 summary

1533 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemma4_s3_godot-b4_meta` (test split) was started from freeze `frozen_godot-b4_gemma4_s3_meta.json` (sha256 24bdb5f744b5).

## godot-b4 - openai:google/gemma-4-26b-a4b-it - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 219 | 96.3% | 60.7% [54-67] | - | 5.83 | 103002/104961 | 0.0418 |
| fulldoc | 219 | 100.0% | 85.4% [80-89] | - | 1.71 | 1037037/28573 | 0.1123 |
| section | 219 | 98.6% | 82.2% [77-87] | - | 3.26 | 136290/68225 | 0.0341 |
| chunk | 219 | 97.3% | 57.5% [51-64] | - | 2.75 | 199605/67123 | 0.0401 |
| bm25 | 219 | 94.5% | 63.0% [56-69] | - | 3.42 | 226068/91746 | 0.0501 |
| dense | 219 | 96.8% | 71.7% [65-77] | - | 2.40 | 152100/50995 | 0.0305 |
| graph | 219 | 100.0% | 100.0% [98-100] | 100.0% | 1.57 | 138261/27893 | 0.0222 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| input_parameter | 1029 | 90.1% [88-92] |
| output_parameter | 504 | 42.3% [38-47] |
