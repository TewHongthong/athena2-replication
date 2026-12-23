# Athena Sim Study 3 summary

1344 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemini31fl_godot-b6_meta` (test split) was started from freeze `frozen_godot-b6_gemini31fl_meta.json` (sha256 7ab1848e69dc).

## godot-b6 - openai:google/gemini-3.1-flash-lite - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 192 | 100.0% | 42.7% [36-50] | - | 1.50 | 84636/57130 | 0.1069 |
| fulldoc | 192 | 100.0% | 97.9% [95-99] | - | 1.64 | 903516/57003 | 0.3114 |
| section | 192 | 100.0% | 100.0% [98-100] | - | 1.47 | 254082/58237 | 0.1509 |
| chunk | 192 | 100.0% | 93.2% [89-96] | - | 1.46 | 211020/57411 | 0.1389 |
| bm25 | 192 | 100.0% | 97.9% [95-99] | - | 1.48 | 217977/57298 | 0.1404 |
| dense | 192 | 100.0% | 100.0% [98-100] | - | 1.45 | 204570/57237 | 0.1370 |
| graph | 192 | 100.0% | 99.5% [97-100] | 100.0% | 1.42 | 86175/54361 | 0.1031 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 0 | 0 | 110 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| chunk | 0 | 2 | 11 | 0 | 0 | 0 | 0 | 0 |
| bm25 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 43, fulldoc 2, section 0, chunk 1, bm25 1, dense 0, graph 1

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| G1 | 63 | 88.9% [79-95] |
| G6 | 1281 | 90.2% [88-92] |
