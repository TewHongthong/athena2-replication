# Athena Sim Study 3 summary

175 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## dotnet-b5 - openai:google/gemma-4-26b-a4b-it - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 25 | 100.0% | 76.0% [57-89] | - | 1.11 | 12095/3094 | 0.0021 |
| fulldoc | 25 | 100.0% | 100.0% [87-100] | - | 1.17 | 59320/2929 | 0.0068 |
| section | 25 | 100.0% | 100.0% [87-100] | - | 1.07 | 19145/2646 | 0.0027 |
| chunk | 25 | 96.0% | 92.0% [75-98] | - | 1.22 | 20069/3319 | 0.0030 |
| bm25 | 25 | 100.0% | 100.0% [87-100] | - | 1.13 | 22181/2903 | 0.0031 |
| dense | 25 | 100.0% | 100.0% [87-100] | - | 1.08 | 17091/3044 | 0.0026 |
| graph | 25 | 100.0% | 100.0% [87-100] | 100.0% | 1.10 | 13315/3283 | 0.0023 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| instance_field | 56 | 100.0% [94-100] |
| local_function | 7 | 100.0% [65-100] |
| method | 28 | 100.0% [88-100] |
| public_field | 35 | 97.1% [85-99] |
| static_field | 49 | 85.7% [73-93] |
