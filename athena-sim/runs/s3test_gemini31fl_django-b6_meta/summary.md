# Athena Sim Study 3 summary

1344 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemini31fl_django-b6_meta` (test split) was started from freeze `frozen_django-b6_gemini31fl_meta.json` (sha256 2d67facf21f7).

## django-b6 - openai:google/gemini-3.1-flash-lite - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 192 | 100.0% | 7.3% [4-12] | - | 1.57 | 79107/52064 | 0.0979 |
| fulldoc | 192 | 100.0% | 46.9% [40-54] | - | 1.62 | 804483/49802 | 0.2758 |
| section | 192 | 100.0% | 46.9% [40-54] | - | 1.47 | 295299/50595 | 0.1497 |
| chunk | 192 | 100.0% | 32.3% [26-39] | - | 1.47 | 122631/50570 | 0.1065 |
| bm25 | 192 | 100.0% | 40.6% [34-48] | - | 1.52 | 129702/50635 | 0.1084 |
| dense | 192 | 100.0% | 46.4% [39-53] | - | 1.46 | 129765/50745 | 0.1086 |
| graph | 192 | 100.0% | 64.1% [57-71] | 100.0% | 1.48 | 80649/49151 | 0.0939 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 178 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 27 | 2 | 0 | 73 | 0 | 0 |
| section | 0 | 0 | 20 | 2 | 0 | 81 | 0 | 0 |
| chunk | 0 | 1 | 39 | 0 | 0 | 90 | 0 | 0 |
| bm25 | 0 | 0 | 39 | 0 | 0 | 75 | 0 | 0 |
| dense | 0 | 0 | 20 | 0 | 0 | 83 | 0 | 0 |
| graph | 0 | 0 | 2 | 0 | 0 | 67 | 0 | 0 |

Answers that returned the code unchanged: none 55, fulldoc 2, section 0, chunk 5, bm25 3, dense 0, graph 0

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| J2 | 294 | 44.9% [39-51] |
| J3 | 1050 | 39.4% [37-42] |
