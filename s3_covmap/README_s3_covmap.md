# Coverage map of Django for Study 3 (H3-S3)

The tools of the coverage map. They find, for every Django task, the tests that execute at least one line of the
task's unit. The map is built once at the pinned commit (`study3_pins.json`, django `80c997fc23b08897d8611b5439c1877485a4676f`).

## Files
| File | Use |
|---|---|
| `s3_covmap_watch.py` | writes `watch.json` (path -> [first line, last line, task id]) from the two selection lists |
| `s3_covmap_run.py` | runs the Django test suite once and writes, for every test, the number of lines of each task that it executed |
| `s3_covmap_report.py` | reads the output and writes the report and the task -> tests map (`--json`) |
| `watch.json`, `cov_tasks.json`, `covmap_report.md` | the result for the confirmed task lists (166 tasks), in `confirmed/`: the watch file, the map and the report |

`watch.json` and the map hold paths, line numbers, test ids, seconds and counts; no repository code.

## How it works
`s3_covmap_run.py` uses `sys.monitoring` (Python 3.12 or later, which Django at the pin also needs): it watches only the
files that hold a task, so the suite runs at about the normal speed (456 s against 433 s for the same suite without it, two
processes). A test counts for a task when it executes at least one line between the first and the last line of the unit.
Lines that run in `setUpClass` and `setUpTestData` count for every test of the class; lines that run only when a module
is imported (class bodies, decorators) belong to no test. The line counts were checked against an independent recorder
(`sys.settrace`) on 13,490 tests: 13,481 equal; the 9 that differ run their lines in worker threads, which `sys.settrace`
does not follow and `sys.monitoring` does.

## Commands (Linux, Python 3.12 or later)
```
cd <work folder>
git clone https://github.com/django/django.git django && git -C django checkout 80c997fc23b08897d8611b5439c1877485a4676f
python3 -m pip install asgiref sqlparse tblib            # the dependencies of the test suite (the map used asgiref 3.14.0, sqlparse 0.6.1, tblib 3.2.2)
python3 s3_covmap_watch.py out_b5/django-b5_selection.tsv out_b6/django-b6_selection.tsv > watch.json
PYTHONPATH=$PWD/django COVMAP_WATCH=$PWD/watch.json COVMAP_OUT=$PWD/covout \
    python3 s3_covmap_run.py $PWD/django --parallel 2 -v 1
python3 s3_covmap_report.py covout out_b5/django-b5_selection.tsv out_b6/django-b6_selection.tsv --json cov_tasks.json > covmap_report.md
```
`--parallel` takes the number of processes; the run needs about 8 minutes with two. Optional libraries of the test suite
(`tests/requirements/py3.txt`) change which tests are skipped, and so which tasks are covered. The task list must be the
final list: rebuild the map after the author's confirmation changes it (the task ids come from the selection lists).

## Known limits
- Tests that fail or are skipped in the environment (10 failures here: permissions of the root user, a subprocess of
  `admin_scripts`; 1,665 skipped: GIS, PostgreSQL, Oracle, Selenium and missing optional libraries) cover nothing.
- Which test executes a cached line depends on the order of the tests: two builds differed in the attribution of 20 of
  15,990 tests (0.13%).
- Rename tasks change every occurrence in the repository, and the map covers the lines of the unit only.
