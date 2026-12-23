# Athena Sim Study 3 summary

1113 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_qwen35_9b_or_s2_dotnet-b5_meta` (test split) was started from freeze `frozen_dotnet-b5_qwen35_9b_or_s2_meta.json` (sha256 355d456c4115).

## dotnet-b5 - openai:qwen/qwen3.5-9b - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 159 | 89.3% | 31.4% [25-39] | - | 5.14 | 73425/72041 | 0.0181 |
| fulldoc | 159 | 98.1% | 92.5% [87-96] | - | 2.44 | 362169/28599 | 0.0405 |
| section | 159 | 93.7% | 89.9% [84-94] | - | 2.05 | 116355/23288 | 0.0151 |
| chunk | 159 | 91.8% | 67.3% [60-74] | - | 7.17 | 124851/99074 | 0.0273 |
| bm25 | 159 | 93.7% | 67.9% [60-75] | - | 4.71 | 133914/59314 | 0.0223 |
| dense | 159 | 90.6% | 70.4% [63-77] | - | 4.60 | 103719/60636 | 0.0195 |
| graph | 159 | 100.0% | 97.5% [94-99] | 100.0% | 2.05 | 80754/23669 | 0.0116 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| instance_field | 336 | 74.1% [69-78] |
| local_function | 42 | 66.7% [52-79] |
| method | 210 | 72.9% [66-78] |
| public_field | 168 | 67.3% [60-74] |
| static_field | 336 | 77.7% [73-82] |
| threadstatic_field | 21 | 85.7% [65-95] |
