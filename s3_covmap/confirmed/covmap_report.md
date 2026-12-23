# Django coverage map

Tests recorded: 19940 (lines not JSON: 0); sum of test seconds 503 s.
Tasks: 166; tasks with at least one covering test: 140.

| pair | side | stratum | tasks | no test | tests per task: median / p90 / max | seconds of the selected tests: median / p90 / max |
|---|---|---|---|---|---|---|
| django-b5 | dev | all | 28 | 4 | 1 / 2 / 145 | 0.0 / 0.0 / 0.7 |
| django-b5 | dev | class | 2 | 0 | 2 / 2 / 2 | 0.4 / 0.7 / 0.7 |
| django-b5 | dev | method | 14 | 2 | 1 / 1 / 4 | 0.0 / 0.0 / 0.0 |
| django-b5 | dev | variable | 12 | 2 | 1 / 3 / 145 | 0.0 / 0.0 / 0.3 |
| django-b5 | test | all | 51 | 8 | 1 / 48 / 1094 | 0.0 / 0.6 / 37.2 |
| django-b5 | test | class | 4 | 2 | 0 / 1 / 1 | 0.0 / 0.0 / 0.0 |
| django-b5 | test | function | 10 | 0 | 8 / 85 / 1094 | 0.2 / 5.1 / 18.4 |
| django-b5 | test | method | 17 | 1 | 1 / 1 / 57 | 0.0 / 0.0 / 0.4 |
| django-b5 | test | variable | 20 | 5 | 1 / 10 / 281 | 0.0 / 0.3 / 37.2 |
| django-b6 | dev | all | 23 | 6 | 1 / 2 / 4 | 0.0 / 0.1 / 0.2 |
| django-b6 | dev | J2 | 3 | 0 | 1 / 2 / 2 | 0.0 / 0.0 / 0.0 |
| django-b6 | dev | J3 | 20 | 6 | 1 / 1 / 4 | 0.0 / 0.1 / 0.2 |
| django-b6 | test | all | 64 | 8 | 1 / 2 / 32 | 0.0 / 0.0 / 0.3 |
| django-b6 | test | J2 | 14 | 3 | 1 / 5 / 32 | 0.0 / 0.0 / 0.1 |
| django-b6 | test | J3 | 50 | 5 | 1 / 1 / 15 | 0.0 / 0.0 / 0.3 |

## Effort of the behaviour check (upper bound: every output is run; identical outputs run once in the study)

Per run: 1.2 s start-up + the seconds of the selected tests (one process, one core).
- test: 115 tasks x 2 conditions x 5 models x 3 round(s) = 3450 runs, about 1.7 core-hours
- dev: 51 tasks x 2 conditions x 5 models x 1 round(s) = 510 runs, about 0.2 core-hours
- before the change, one run per task: 166 runs, about 0.07 core-hours
- all: about 1.9 core-hours
