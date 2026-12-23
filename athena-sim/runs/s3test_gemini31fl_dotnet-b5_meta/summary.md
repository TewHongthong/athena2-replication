# Athena Sim Study 3 summary

1113 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemini31fl_dotnet-b5_meta` (test split) was started from freeze `frozen_dotnet-b5_gemini31fl_meta.json` (sha256 99308f0033d7).

## dotnet-b5 - openai:google/gemini-3.1-flash-lite - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 159 | 100.0% | 80.5% [74-86] | - | 1.22 | 73752/19649 | 0.0479 |
| fulldoc | 159 | 100.0% | 99.4% [97-100] | - | 1.20 | 374103/16861 | 0.1188 |
| section | 159 | 100.0% | 100.0% [98-100] | - | 1.13 | 118590/17176 | 0.0554 |
| chunk | 159 | 100.0% | 91.2% [86-95] | - | 1.18 | 128184/18412 | 0.0597 |
| bm25 | 159 | 100.0% | 93.1% [88-96] | - | 1.18 | 137937/17820 | 0.0612 |
| dense | 159 | 100.0% | 96.9% [93-99] | - | 1.15 | 105345/17466 | 0.0525 |
| graph | 159 | 100.0% | 100.0% [98-100] | 100.0% | 1.17 | 81471/19525 | 0.0497 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| instance_field | 336 | 99.4% [98-100] |
| local_function | 42 | 100.0% [92-100] |
| method | 210 | 95.7% [92-98] |
| public_field | 168 | 90.5% [85-94] |
| static_field | 336 | 89.6% [86-92] |
| threadstatic_field | 21 | 100.0% [85-100] |
