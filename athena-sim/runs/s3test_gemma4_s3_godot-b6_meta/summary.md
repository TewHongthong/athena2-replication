# Athena Sim Study 3 summary

1344 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemma4_s3_godot-b6_meta` (test split) was started from freeze `frozen_godot-b6_gemma4_s3_meta.json` (sha256 c986f7c7d7da).

## godot-b6 - openai:google/gemma-4-26b-a4b-it - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 192 | 91.7% | 33.9% [28-41] | - | 13.56 | 87132/264404 | 0.0880 |
| fulldoc | 192 | 99.5% | 66.1% [59-72] | - | 4.28 | 906012/88247 | 0.1171 |
| section | 192 | 100.0% | 88.5% [83-92] | - | 3.41 | 256578/64837 | 0.0451 |
| chunk | 192 | 99.5% | 63.5% [57-70] | - | 4.35 | 213516/81839 | 0.0459 |
| bm25 | 192 | 100.0% | 72.9% [66-79] | - | 3.28 | 220473/61662 | 0.0405 |
| dense | 192 | 100.0% | 80.2% [74-85] | - | 3.33 | 207066/64626 | 0.0401 |
| graph | 192 | 100.0% | 98.4% [96-99] | 100.0% | 3.14 | 88671/56353 | 0.0258 |

Reasons that a rewrite failed (a trial can have several):

| condition | no code | parse error | rule remains | signature changed | new violation | empty message | new naming violation | original not a unit |
|---|---|---|---|---|---|---|---|---|
| none | 16 | 2 | 109 | 0 | 0 | 0 | 0 | 0 |
| fulldoc | 1 | 0 | 64 | 1 | 0 | 0 | 0 | 0 |
| section | 0 | 0 | 22 | 0 | 0 | 0 | 0 | 0 |
| chunk | 1 | 0 | 68 | 0 | 0 | 1 | 0 | 0 |
| bm25 | 0 | 0 | 52 | 0 | 0 | 0 | 0 | 0 |
| dense | 0 | 0 | 38 | 0 | 0 | 0 | 0 | 0 |
| graph | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |

Answers that returned the code unchanged: none 20, fulldoc 5, section 0, chunk 6, bm25 3, dense 3, graph 2

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| G1 | 63 | 73.0% [61-82] |
| G6 | 1281 | 71.9% [69-74] |
