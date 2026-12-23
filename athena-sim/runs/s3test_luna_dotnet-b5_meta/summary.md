# Athena Sim Study 3 summary

1113 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_luna_dotnet-b5_meta` (test split) was started from freeze `frozen_dotnet-b5_luna_meta.json` (sha256 482606fdd3cb).

## dotnet-b5 - openai:openai/gpt-6-luna - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 159 | 100.0% | 93.7% [89-97] | - | 3.61 | 68217/44534 | 0.0291 |
| fulldoc | 159 | 100.0% | 100.0% [98-100] | - | 2.64 | 343764/27406 | 0.0481 |
| section | 159 | 100.0% | 100.0% [98-100] | - | 2.52 | 110988/24623 | 0.0234 |
| chunk | 159 | 100.0% | 96.9% [93-99] | - | 3.02 | 116232/35113 | 0.0292 |
| bm25 | 159 | 100.0% | 96.2% [92-98] | - | 2.99 | 124263/36113 | 0.0305 |
| dense | 159 | 100.0% | 95.6% [91-98] | - | 2.90 | 98022/34360 | 0.0270 |
| graph | 159 | 100.0% | 100.0% [98-100] | 100.0% | 2.22 | 75480/23751 | 0.0194 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| instance_field | 336 | 92.9% [90-95] |
| local_function | 42 | 100.0% [92-100] |
| method | 210 | 100.0% [98-100] |
| public_field | 168 | 100.0% [98-100] |
| static_field | 336 | 98.8% [97-100] |
| threadstatic_field | 21 | 100.0% [85-100] |
