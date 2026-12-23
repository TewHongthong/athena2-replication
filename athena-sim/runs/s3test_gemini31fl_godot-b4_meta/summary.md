# Athena Sim Study 3 summary

1533 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemini31fl_godot-b4_meta` (test split) was started from freeze `frozen_godot-b4_gemini31fl_meta.json` (sha256 3b70dcc68322).

## godot-b4 - openai:google/gemini-3.1-flash-lite - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 219 | 100.0% | 90.0% [85-93] | - | 1.30 | 100155/29064 | 0.0686 |
| fulldoc | 219 | 100.0% | 95.0% [91-97] | - | 1.31 | 1034190/24798 | 0.2957 |
| section | 219 | 100.0% | 92.2% [88-95] | - | 1.20 | 133443/28182 | 0.0756 |
| chunk | 219 | 100.0% | 88.1% [83-92] | - | 1.24 | 196758/29403 | 0.0933 |
| bm25 | 219 | 100.0% | 86.3% [81-90] | - | 1.26 | 223221/29170 | 0.0996 |
| dense | 219 | 100.0% | 92.2% [88-95] | - | 1.21 | 149253/27645 | 0.0788 |
| graph | 219 | 100.0% | 99.1% [97-100] | 100.0% | 1.24 | 135414/29333 | 0.0779 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| input_parameter | 1029 | 96.7% [95-98] |
| output_parameter | 504 | 81.9% [78-85] |
