# Athena Sim Study 3 summary

175 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## dotnet-b5 - openai:google/gemini-3.1-flash-lite - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 25 | 100.0% | 80.0% [61-91] | - | 1.21 | 11770/2960 | 0.0074 |
| fulldoc | 25 | 100.0% | 100.0% [87-100] | - | 1.17 | 58995/2700 | 0.0188 |
| section | 25 | 100.0% | 100.0% [87-100] | - | 1.15 | 18820/2783 | 0.0089 |
| chunk | 25 | 100.0% | 92.0% [75-98] | - | 1.18 | 19744/2859 | 0.0092 |
| bm25 | 25 | 100.0% | 96.0% [80-99] | - | 1.19 | 21856/2906 | 0.0098 |
| dense | 25 | 100.0% | 96.0% [80-99] | - | 1.52 | 16766/2775 | 0.0084 |
| graph | 25 | 100.0% | 100.0% [87-100] | 100.0% | 1.13 | 12990/3034 | 0.0078 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| instance_field | 56 | 100.0% [94-100] |
| local_function | 7 | 100.0% [65-100] |
| method | 28 | 100.0% [88-100] |
| public_field | 35 | 85.7% [71-94] |
| static_field | 49 | 91.8% [81-97] |
