# Athena Sim Study 3 summary

175 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## dotnet-b5 - openai:openai/gpt-6-luna - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 25 | 100.0% | 100.0% [87-100] | - | 4.39 | 10808/8921 | 0.0055 |
| fulldoc | 25 | 100.0% | 100.0% [87-100] | - | 2.97 | 54133/4280 | 0.0076 |
| section | 25 | 100.0% | 100.0% [87-100] | - | 2.74 | 17533/4263 | 0.0039 |
| chunk | 25 | 100.0% | 96.0% [80-99] | - | 2.63 | 17862/5124 | 0.0043 |
| bm25 | 25 | 100.0% | 100.0% [87-100] | - | 3.13 | 19605/5259 | 0.0046 |
| dense | 25 | 100.0% | 100.0% [87-100] | - | 2.86 | 15547/5119 | 0.0041 |
| graph | 25 | 100.0% | 100.0% [87-100] | 100.0% | 2.23 | 11961/3718 | 0.0031 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| instance_field | 56 | 98.2% [91-100] |
| local_function | 7 | 100.0% [65-100] |
| method | 28 | 100.0% [88-100] |
| public_field | 35 | 100.0% [90-100] |
| static_field | 49 | 100.0% [93-100] |
