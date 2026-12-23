# H3-S3 behaviour check (Django)

Applies the outputs of the Django pairs (django-b5 renames, django-b6 rewrites) to Django at the pin and runs the tests
that cover each unit. It reads the trials of Study 3, the coverage map (`s3_covmap/`) and the two selection tables.
Nothing here is part of the freeze code. `run_h3_confirmed.sh` builds the coverage map and runs the controls,
`run_h3_test.sh` runs the check on the test round. `controls_confirmed/` and `test_confirmed/` hold their results, which name
tasks, tests and outputs (by a hash) and hold no code. The outputs themselves are in the run folders of the harness, which
hold code and are not distributed, so running the check again needs new runs; the analysis of the results does not.

Files
- `s3_h3_run.py` runs the check (orchestration, worker pool, controls, results).
- `s3_h3_apply.py` applies one output to a checkout (rewrite of a unit, rename of an identifier) and checks that every
  changed file still parses.
- `s3_h3_testrunner.py` runs the tests of Django and writes one result line per test (use it instead of
  `tests/runtests.py`).
- `test_s3_h3.py` has the tests of the tools (`python3 -W error -m unittest test_s3_h3`).

Needs: Python 3.12 or later, a Django checkout at the pin, and `asgiref`, `sqlparse` and `tblib` (as for the map).
Two workers copy the checkout (about 94 MB each, without .git).

## Run
```
python3 s3_h3_run.py --repo <django at the pin> --work <scratch dir> --out <results dir> \
    --selection out_b5/django-b5_selection.tsv out_b6/django-b6_selection.tsv --map cov_tasks.json \
    --trials <run folder>/trials.jsonl ...  [--conditions none,graph] [--split test] [--workers 2] [--time-cap 60]
```
- The task set is the rule of HYPOTHESES Section 3.3: tasks with at least one covering test in the map whose selected
  tests take at most `--time-cap` seconds. `h3_tasks.json` lists the tasks that were left out and the reason.
- Outputs that are the same for the same task are run once (`h3_jobs.trials.jsonl` lists the trials of each output).
- Before the first change the selected tests run twice on the unchanged checkout; the tests that passed in both runs are
  the tests that must still pass. A task without such a test is `no_baseline`.
- Results per task and output (`h3_results.jsonl`): `pass`, `fail` (a test that passed before does not pass, with the
  first five), `apply_error` (the rename or the file does not parse), `no_parse` (the output was not parsed in the
  trial), `unchanged` (the unit or the name is the same as before; counted as a pass), `timeout`, `no_baseline`,
  `tool_error` (a defect of the tool, never a result; stop and look).
- The run can be stopped and started again; finished outputs are kept.

## How an output is applied
- Rewrite (B6): the lines `unit_index..end` of the file are replaced by the code of the answer. The code is moved to the
  indentation of the first line of the unit if it came with another one; nothing else is changed.
- Rename (B5): the rules are in the head of `s3_h3_apply.py`. In short, a local name is renamed inside its function
  (nested scopes that bind the name again are left alone); a module-level function or class in its module, in the
  imports and uses of it (also through modules that re-export it), in `module.name` accesses and in `__all__`; a class
  member in every definition and attribute access of the name in the repository, except attributes of modules outside
  the repository. Strings, comments and keyword arguments are not changed. The labels of the tests are changed with the
  name (a renamed test method or test class is the same test under its new name).
- An identifier that is a variable of a class or module body is not supported and is an `apply_error`.

## Controls (no model output)
`--control rename_suffix` (new name = old name + `_zz`) and `--control identity` (unit unchanged, run anyway) must pass for
all tasks except where a test compares the name as a string; `--control break_body` (body of the unit replaced by a
raise) and `--control def_only` (only the definition renamed) must fail wherever the unit or its uses are executed.
`h3_results.jsonl` of the controls is the evidence that the tool and the tests can tell a good output from a bad one.

## Limits
- The renamer does not resolve types: a member is renamed everywhere its name appears as a definition or an attribute
  (outside modules of the standard library and other packages), so an unrelated class that has a member of the same name
  is renamed too, consistently. A reference by string (`getattr`, `mock.patch` with a path, a message) is not changed and
  may fail a test; this is what a rename without string search does.
- A test that passed before and is skipped after counts as failed.
- The map (and so the selected tests) was built on the unchanged checkout; a test that reaches the unit only after the
  change is not selected.
