# Addendum to HYPOTHESES_v2_study3: analysis steps specified after the freeze

The registered file is not changed. Each entry states what it fixes, and what was known when it was written.

## S3-A1. Age of the code of a task

Why. Sections 1.4 and 5 of the registered file require the age of the code of each B5 and B6 task, and the results separately for code changed before and after the cutoff. They do not say how the age is measured or how the results are split, and neither analysis script computes it.

Known when written. No result of the test round had been scored or read. The results of the development round were known.

Rule.
- The source is `git blame -w` over the lines of the unit at the pinned commit, with the full history of the repository. The date is the committer date (UTC).
- Two dates are recorded for each task: the last change of the line that holds the violation, and the last change of any line of the unit.
- The cutoff is the date recorded in the pins of Studies 1 and 2, 1 June 2026. A task is "after" when the last change of any line of its unit is on or after this date, and "before" otherwise. The split by the date of the violating line is reported as counts only.
- For every pair of B5 and B6 and every model, the mean core_ok_s3 of none and of selection and their difference are reported for the tasks before and after, on the test part, with the number of tasks. No test is made. A group with fewer than 10 tasks is reported with its count and marked as small.
- B4 is not split: its renames are later than the cutoff by construction.

Limits. A moved file or a merged repository can carry a later date than the code it holds, and code that was changed after the cutoff can still be close to an older version that a model has seen.

Scripts: `athena-sim/tools/age_of_code_s3.py`, `athena-sim/analyse_s3_a1.py`. Outputs: `analysis/s3_a1_age_of_code.tsv`, `analysis/s3_a1.md`, `analysis/s3_a1.json`.

## S3-A2. Why repairs of Django B6 fail the tests

Why. H3-S3 was inconclusive for every model, and the difference between selection and none came from Django B6 only. The registered analysis counts the failures but does not say what kind they are.

Known when written. The complete output of the registered analysis of H3-S3 (analyse_h3_s3.py), including the list of the tasks that fail most often. No result of the other hypotheses had been computed.

Rule. Descriptive, no test, test part of Django B6, conditions none and selection, trials pooled over the models.
- Trials and failed trials are counted by rule (J2, J3) and by core_ok_s3.
- A failed trial is a "message failure" when its rule is J3, its rewritten unit calls assertRaisesMessage or assertWarnsMessage, the unit is a test method, and that same test is the only one that fails. In that case the change that the rule asks for is the only thing the failing test checks anew.
- Up to ten message failures, one per task in the order of the task rank, are read by hand and compared with the message that the pinned code raises.

Script: `athena-sim/analyse_s3_a2.py`. Outputs: `analysis/s3_a2.md`, `analysis/s3_a2.json`.

## S3-A3. Why selection did not raise compliance for Qwen on Godot B6 and for three models on Odoo B6

Why. On rules G6 and O1, selection was not higher than none for Qwen3.5-9B (both pairs), Gemini 3.1 Flash-Lite, and Gemma 4 26B (Odoo B6), and for some of them it was lower than the whole standard. The registered analysis only reports that the rule remains violated.

Known when written. All results of the registered analysis on the test part. No failed output of these cells had been read.

Rule. Descriptive, no test, test part, all conditions, per model. A program sorts the outputs that still violate the rule. For O1: the unit is unchanged; the call of commit stays and a comment was added; the call stays without a new comment. For G6: the unit is unchanged; the output still calls a macro without _MSG on the named line's condition; the number of macros without _MSG that the original unit holds is reported with it. The text that each condition shows for the rule is quoted.

Refinement, made after three failed outputs of Gemma on O1 and three of Qwen on G6 had been read and before any count: for G6 the outputs that pass a new text to a macro whose name still lacks _MSG are counted; for O1 the outputs whose new comment stands on the line of the call or on one of the two lines above it are counted as "comment added".

Script: `athena-sim/analyse_s3_a3.py`. Outputs: `analysis/s3_a3.md`, `analysis/s3_a3.json`.
