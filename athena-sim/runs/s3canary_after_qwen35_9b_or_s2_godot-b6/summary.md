# Athena Sim Study 3 summary

29 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## godot-b6 - openai:qwen/qwen3.5-9b - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 29 | 96.6% | 51.7% [34-69] | - | 14.04 | 12587/21420 | 0.0045 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 1 | 3 | 10 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 3

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| G1 | 1 | 0.0% [0-79] |
| G6 | 28 | 53.6% [36-70] |
