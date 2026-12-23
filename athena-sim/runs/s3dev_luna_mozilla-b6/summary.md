# Athena Sim Study 3 summary

210 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

## mozilla-b6 - openai:openai/gpt-6-luna - split dev

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 30 | 100.0% | 86.7% [70-95] | - | 4.51 | 11846/17406 | 0.0099 |
| fulldoc | 30 | 100.0% | 100.0% [89-100] | - | 3.19 | 289556/12418 | 0.0352 |
| section | 30 | 100.0% | 100.0% [89-100] | - | 2.62 | 19286/9484 | 0.0067 |
| chunk | 30 | 100.0% | 100.0% [89-100] | - | 2.60 | 17842/9770 | 0.0067 |
| bm25 | 30 | 100.0% | 100.0% [89-100] | - | 2.67 | 19643/10057 | 0.0070 |
| dense | 30 | 100.0% | 96.7% [83-99] | - | 3.32 | 16989/12799 | 0.0081 |
| graph | 30 | 100.0% | 100.0% [89-100] | 100.0% | 2.60 | 12176/9720 | 0.0061 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 0, fulldoc 0, section 0, chunk 0, bm25 0, dense 1, graph 0
