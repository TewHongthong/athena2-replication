# Athena Sim Study 3 summary

161 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## mozilla-b5 - openai:google/gemini-3.1-flash-lite - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 23 | 100.0% | 56.5% [37-74] | - | 1.34 | 8791/3430 | 0.0073 |
| fulldoc | 23 | 100.0% | 100.0% [86-100] | - | 1.37 | 243897/2625 | 0.0649 |
| section | 23 | 100.0% | 100.0% [86-100] | - | 1.09 | 24983/2833 | 0.0105 |
| chunk | 23 | 100.0% | 91.3% [73-98] | - | 1.19 | 13862/3103 | 0.0081 |
| bm25 | 23 | 100.0% | 78.3% [58-90] | - | 1.30 | 14655/3125 | 0.0084 |
| dense | 23 | 100.0% | 73.9% [54-87] | - | 1.35 | 13052/3313 | 0.0082 |
| graph | 23 | 100.0% | 100.0% [86-100] | 100.0% | 1.15 | 9173/2671 | 0.0063 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| field_nonpublic | 7 | 71.4% [36-92] |
| method | 154 | 86.4% [80-91] |
