# Athena Sim Study 3 summary

161 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## mozilla-b5 - openai:deepseek/deepseek-v4.1-flash-1214 - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 23 | 100.0% | 60.9% [41-78] | - | 1.65 | 8399/4007 | 0.0073 |
| fulldoc | 23 | 100.0% | 100.0% [86-100] | - | 1.27 | 230901/2731 | 0.0725 |
| section | 23 | 100.0% | 95.7% [79-99] | - | 1.11 | 24085/2812 | 0.0106 |
| chunk | 23 | 100.0% | 60.9% [41-78] | - | 1.36 | 13145/3096 | 0.0077 |
| bm25 | 23 | 100.0% | 52.2% [33-71] | - | 1.49 | 13886/3312 | 0.0081 |
| dense | 23 | 100.0% | 39.1% [22-59] | - | 1.55 | 12468/3414 | 0.0078 |
| graph | 23 | 100.0% | 100.0% [86-100] | 100.0% | 1.07 | 8823/2613 | 0.0058 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| field_nonpublic | 7 | 57.1% [25-84] |
| method | 154 | 73.4% [66-80] |
