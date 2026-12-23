# Athena Sim Study 3 summary

161 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## mozilla-b5 - openai:openai/gpt-6-luna - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 23 | 100.0% | 56.5% [37-74] | - | 5.23 | 8143/11303 | 0.0065 |
| fulldoc | 23 | 100.0% | 100.0% [86-100] | - | 3.00 | 221054/4725 | 0.0245 |
| section | 23 | 100.0% | 100.0% [86-100] | - | 2.57 | 23369/4149 | 0.0044 |
| chunk | 23 | 100.0% | 69.6% [49-84] | - | 3.97 | 12717/9259 | 0.0059 |
| bm25 | 23 | 100.0% | 78.3% [58-90] | - | 4.55 | 13461/10633 | 0.0067 |
| dense | 23 | 100.0% | 69.6% [49-84] | - | 5.79 | 12045/14343 | 0.0084 |
| graph | 23 | 100.0% | 100.0% [86-100] | 100.0% | 2.21 | 8520/3556 | 0.0026 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| field_nonpublic | 7 | 71.4% [36-92] |
| method | 154 | 82.5% [76-88] |
