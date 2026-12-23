# Athena Sim Study 3 summary

1533 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_luna_godot-b4_meta` (test split) was started from freeze `frozen_godot-b4_luna_meta.json` (sha256 6b4a10c4618b).

## godot-b4 - openai:openai/gpt-6-luna - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 219 | 100.0% | 94.1% [90-96] | - | 3.29 | 88605/58744 | 0.0382 |
| fulldoc | 219 | 100.0% | 92.2% [88-95] | - | 2.50 | 926937/35355 | 0.1104 |
| section | 219 | 100.0% | 94.5% [91-97] | - | 2.46 | 119703/39786 | 0.0319 |
| chunk | 219 | 100.0% | 78.1% [72-83] | - | 3.21 | 172347/58081 | 0.0463 |
| bm25 | 219 | 100.0% | 80.8% [75-85] | - | 3.30 | 195168/61393 | 0.0502 |
| dense | 219 | 100.0% | 87.7% [83-91] | - | 2.83 | 132522/49992 | 0.0382 |
| graph | 219 | 100.0% | 100.0% [98-100] | 100.0% | 2.26 | 122550/36643 | 0.0306 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| input_parameter | 1029 | 94.9% [93-96] |
| output_parameter | 504 | 78.8% [75-82] |
