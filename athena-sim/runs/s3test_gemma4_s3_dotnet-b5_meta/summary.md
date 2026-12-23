# Athena Sim Study 3 summary

1113 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemma4_s3_dotnet-b5_meta` (test split) was started from freeze `frozen_dotnet-b5_gemma4_s3_meta.json` (sha256 571958c50a5c).

## dotnet-b5 - openai:google/gemma-4-26b-a4b-it - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 159 | 99.4% | 73.0% [66-79] | - | 1.65 | 75819/22940 | 0.0145 |
| fulldoc | 159 | 100.0% | 100.0% [98-100] | - | 1.51 | 376170/16758 | 0.0426 |
| section | 159 | 100.0% | 100.0% [98-100] | - | 1.37 | 120657/16047 | 0.0169 |
| chunk | 159 | 97.5% | 95.0% [90-97] | - | 1.52 | 130251/21940 | 0.0196 |
| bm25 | 159 | 100.0% | 93.1% [88-96] | - | 1.34 | 140004/18018 | 0.0194 |
| dense | 159 | 99.4% | 91.8% [87-95] | - | 1.39 | 107412/19572 | 0.0166 |
| graph | 159 | 100.0% | 100.0% [98-100] | 100.0% | 1.46 | 83538/19400 | 0.0142 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| instance_field | 336 | 94.9% [92-97] |
| local_function | 42 | 97.6% [88-100] |
| method | 210 | 100.0% [98-100] |
| public_field | 168 | 100.0% [98-100] |
| static_field | 336 | 83.9% [80-87] |
| threadstatic_field | 21 | 85.7% [65-95] |
