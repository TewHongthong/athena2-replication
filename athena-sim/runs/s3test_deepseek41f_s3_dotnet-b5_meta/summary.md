# Athena Sim Study 3 summary

1113 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_deepseek41f_s3_dotnet-b5_meta` (test split) was started from freeze `frozen_dotnet-b5_deepseek41f_s3_meta.json` (sha256 413ada149a6e).

## dotnet-b5 - openai:deepseek/deepseek-v4.1-flash-1214 - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 159 | 100.0% | 68.6% [61-75] | - | 1.50 | 70335/26548 | 0.0530 |
| fulldoc | 159 | 100.0% | 100.0% [98-100] | - | 1.05 | 349857/17998 | 0.1266 |
| section | 159 | 100.0% | 100.0% [98-100] | - | 1.05 | 114696/18079 | 0.0561 |
| chunk | 159 | 100.0% | 94.3% [90-97] | - | 1.16 | 118482/19988 | 0.0595 |
| bm25 | 159 | 100.0% | 90.6% [85-94] | - | 1.17 | 126165/20029 | 0.0619 |
| dense | 159 | 100.0% | 94.3% [90-97] | - | 1.16 | 100908/19826 | 0.0541 |
| graph | 159 | 100.0% | 100.0% [98-100] | 100.0% | 1.06 | 77793/20549 | 0.0480 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| instance_field | 336 | 93.2% [90-95] |
| local_function | 42 | 97.6% [88-100] |
| method | 210 | 100.0% [98-100] |
| public_field | 168 | 95.2% [91-98] |
| static_field | 336 | 85.1% [81-89] |
| threadstatic_field | 21 | 95.2% [77-99] |
