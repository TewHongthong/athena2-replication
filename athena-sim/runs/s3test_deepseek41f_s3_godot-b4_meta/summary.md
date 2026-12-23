# Athena Sim Study 3 summary

1533 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_deepseek41f_s3_godot-b4_meta` (test split) was started from freeze `frozen_godot-b4_deepseek41f_s3_meta.json` (sha256 1ce8ea121351).

## godot-b4 - openai:deepseek/deepseek-v4.1-flash-1214 - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 219 | 99.5% | 69.9% [63-76] | - | 1.29 | 93066/31287 | 0.0655 |
| fulldoc | 219 | 100.0% | 93.6% [90-96] | - | 1.19 | 968190/27188 | 0.3231 |
| section | 219 | 100.0% | 92.2% [88-95] | - | 1.09 | 126792/28586 | 0.0723 |
| chunk | 219 | 100.0% | 57.5% [51-64] | - | 1.26 | 181596/30936 | 0.0916 |
| bm25 | 219 | 100.0% | 58.0% [51-64] | - | 1.29 | 205614/30767 | 0.0986 |
| dense | 219 | 100.0% | 71.7% [65-77] | - | 1.19 | 139164/29468 | 0.0771 |
| graph | 219 | 100.0% | 100.0% [98-100] | 100.0% | 1.12 | 129492/31085 | 0.0761 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| input_parameter | 1029 | 84.1% [82-86] |
| output_parameter | 504 | 64.3% [60-68] |
