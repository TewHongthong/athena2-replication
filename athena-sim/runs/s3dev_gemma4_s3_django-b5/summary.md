# Athena Sim Study 3 summary

196 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## django-b5 - openai:google/gemma-4-26b-a4b-it - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 28 | 100.0% | 100.0% [88-100] | - | 1.13 | 12375/3547 | 0.0023 |
| fulldoc | 28 | 100.0% | 96.4% [82-99] | - | 1.30 | 118411/3601 | 0.0129 |
| section | 28 | 100.0% | 100.0% [88-100] | - | 1.17 | 34523/3398 | 0.0045 |
| chunk | 28 | 96.4% | 96.4% [82-99] | - | 1.59 | 18001/5461 | 0.0034 |
| bm25 | 28 | 100.0% | 96.4% [82-99] | - | 1.49 | 19325/4683 | 0.0033 |
| dense | 28 | 100.0% | 96.4% [82-99] | - | 1.30 | 19343/3915 | 0.0031 |
| graph | 28 | 100.0% | 100.0% [88-100] | 100.0% | 1.18 | 12825/3469 | 0.0023 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| class | 14 | 100.0% [78-100] |
| method | 98 | 99.0% [94-100] |
| variable | 84 | 96.4% [90-99] |
