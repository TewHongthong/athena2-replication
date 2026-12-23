# Athena Sim Study 3 summary

1113 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemini31fl_odoo-b6_meta` (test split) was started from freeze `frozen_odoo-b6_gemini31fl_meta.json` (sha256 8bbd61b46f19).

## odoo-b6 - openai:google/gemini-3.1-flash-lite - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 159 | 100.0% | 79.9% [73-85] | - | 1.73 | 92469/66525 | 0.1229 |
| fulldoc | 159 | 100.0% | 89.3% [84-93] | - | 2.00 | 2133552/67322 | 0.6344 |
| section | 159 | 100.0% | 64.2% [56-71] | - | 2.14 | 237921/70885 | 0.1658 |
| chunk | 159 | 100.0% | 83.6% [77-89] | - | 1.71 | 152520/65484 | 0.1364 |
| bm25 | 159 | 100.0% | 88.1% [82-92] | - | 1.65 | 162405/65609 | 0.1390 |
| dense | 159 | 100.0% | 93.1% [88-96] | - | 1.70 | 129012/65093 | 0.1299 |
| graph | 159 | 100.0% | 78.6% [72-84] | 100.0% | 1.67 | 94212/65106 | 0.1212 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 32 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 17 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 57 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 0 | 25 | 1 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 19 | 1 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 11 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 34 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 8, fulldoc 0, section 0, chunk 4, bm25 6, dense 6, graph 18

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| O1 | 882 | 90.5% [88-92] |
| O2 | 231 | 51.5% [45-58] |
