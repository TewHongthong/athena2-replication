# Study 3: eligibility for H1-S3, decided on the development part before the freeze

Rule (HYPOTHESES_v2_study3 Section 3.2): a (standard, benchmark) pair is included in H1-S3 if its test part holds at least
20 tasks and the mean core_ok_s3 of condition none on its development tasks, over the five models, is below 90%.

core_ok_s3 of condition none on the development tasks, percent:

| pair | dev tasks | test tasks | luna | gemini31fl | qwen35_9b_or_s2 | gemma4_s3 | deepseek41f_s3 | mean | in H1-S3 |
|---|---|---|---|---|---|---|---|---|---|
| godot-b4 | 25 | 73 | 88.0 | 80.0 | 28.0 | 64.0 | 68.0 | 65.6 | yes |
| dotnet-b5 | 25 | 53 | 100.0 | 80.0 | 36.0 | 76.0 | 84.0 | 75.2 | yes |
| mozilla-b5 | 23 | 50 | 56.5 | 56.5 | 13.0 | 21.7 | 60.9 | 41.7 | yes |
| django-b5 | 28 | 51 | 100.0 | 100.0 | 85.7 | 100.0 | 96.4 | 96.4 | no: condition none is not below 90% |
| odoo-b5 | 5 | 14 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | no: fewer than 20 test tasks and condition none is not below 90% |
| godot-b6 | 29 | 64 | 62.1 | 48.3 | 48.3 | 20.7 | 34.5 | 42.8 | yes |
| mozilla-b6 | 30 | 70 | 86.7 | 83.3 | 46.7 | 63.3 | 80.0 | 72.0 | yes |
| odoo-b6 | 31 | 53 | 87.1 | 83.9 | 45.2 | 77.4 | 38.7 | 66.5 | yes |
| django-b6 | 23 | 64 | 30.4 | 4.3 | 8.7 | 13.0 | 4.3 | 12.2 | yes |

H1-S3 holds 7 pairs x 5 models = 35 tests: godot-b4, dotnet-b5, mozilla-b5, godot-b6, mozilla-b6, odoo-b6, django-b6.
The excluded pairs are still run for the other hypotheses.

## Development rounds

- meta family: 5 models x 9 pairs x 7 conditions, 7,665 trials; infer family: 5 models x 5 naming pairs, 530 trials.
  No record holds an error.
- No setting or condition was tuned, and no task set, core, checker, prompt or ontology was changed, so the rounds were
  not repeated.
- After the round of the meta family the runner was extended with the infer family; the prompts of the meta family did not
  change.
- After both rounds the reason codes of the confirmation were written into the exemption files of the five packs (and two
  outdated notes in that of Django). A mock run over all nine pairs (the conditions of the meta family except dense) gives the same prompts
  and grades before and after.
