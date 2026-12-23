# Athena Sim Study 3 summary

161 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## mozilla-b5 - openai:qwen/qwen3.5-9b - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 23 | 95.7% | 13.0% [5-32] | - | 7.97 | 8770/13636 | 0.0029 |
| fulldoc | 23 | 91.3% | 73.9% [54-87] | - | 6.92 | 233020/12430 | 0.0252 |
| section | 23 | 95.7% | 65.2% [45-81] | - | 2.91 | 24548/3909 | 0.0030 |
| chunk | 23 | 87.0% | 52.2% [33-71] | - | 17.80 | 13635/29669 | 0.0058 |
| bm25 | 23 | 91.3% | 34.8% [19-55] | - | 10.02 | 14429/14425 | 0.0036 |
| dense | 23 | 87.0% | 21.7% [10-42] | - | 15.13 | 12862/25320 | 0.0051 |
| graph | 23 | 100.0% | 95.7% [79-99] | 100.0% | 2.06 | 9148/2966 | 0.0014 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| field_nonpublic | 7 | 57.1% [25-84] |
| method | 154 | 50.6% [43-58] |
