# Athena Sim Study 3 summary

161 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## mozilla-b5 - openai:google/gemma-4-26b-a4b-it - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 23 | 91.3% | 21.7% [10-42] | - | 1.60 | 9090/5172 | 0.0025 |
| fulldoc | 23 | 100.0% | 100.0% [86-100] | - | 1.55 | 244196/2595 | 0.0252 |
| section | 23 | 100.0% | 95.7% [79-99] | - | 1.18 | 25282/2823 | 0.0034 |
| chunk | 23 | 91.3% | 82.6% [63-93] | - | 3.65 | 14161/13058 | 0.0053 |
| bm25 | 23 | 100.0% | 82.6% [63-93] | - | 1.48 | 14954/4664 | 0.0029 |
| dense | 23 | 100.0% | 65.2% [45-81] | - | 1.49 | 13351/4872 | 0.0028 |
| graph | 23 | 100.0% | 100.0% [86-100] | 100.0% | 1.08 | 9472/2473 | 0.0017 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| field_nonpublic | 7 | 85.7% [49-97] |
| method | 154 | 77.9% [71-84] |
