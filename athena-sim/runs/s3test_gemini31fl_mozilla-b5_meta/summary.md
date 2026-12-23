# Athena Sim Study 3 summary

1050 successful trials, 0 trial keys with only errors. Rates are per trial; repeats of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.

Run `s3test_gemini31fl_mozilla-b5_meta` (test split) was started from freeze `frozen_mozilla-b5_gemini31fl_meta.json` (sha256 16da58ca5288).

## mozilla-b5 - openai:google/gemini-3.1-flash-lite - split test

| condition | n | parsed | core_ok_s3 [95% CI] | rules retrieved | latency s | tokens in/out | cost USD |
|---|---|---|---|---|---|---|---|
| none | 150 | 100.0% | 53.3% [45-61] | - | 1.36 | 59361/22530 | 0.0486 |
| fulldoc | 150 | 100.0% | 98.7% [95-100] | - | 1.36 | 1592661/16578 | 0.4230 |
| section | 150 | 100.0% | 99.3% [96-100] | - | 1.16 | 164961/18288 | 0.0687 |
| chunk | 150 | 100.0% | 90.7% [85-94] | - | 1.26 | 99366/19797 | 0.0545 |
| bm25 | 150 | 100.0% | 88.0% [82-92] | - | 1.29 | 111333/20413 | 0.0585 |
| dense | 150 | 100.0% | 83.3% [77-88] | - | 1.29 | 83262/20491 | 0.0516 |
| graph | 150 | 100.0% | 100.0% [98-100] | 100.0% | 1.13 | 62943/17361 | 0.0418 |

core_ok_s3 by stratum (all conditions pooled):

| stratum | n | core_ok_s3 [95% CI] |
|---|---|---|
| field_nonpublic | 252 | 90.5% [86-94] |
| method | 798 | 86.7% [84-89] |
