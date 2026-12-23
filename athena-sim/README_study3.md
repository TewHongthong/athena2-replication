# Athena Sim, Study 3

The runner of Study 3 (`HYPOTHESES_v2_study3.md`). It is the Study 1 harness (`athena_sim.py`, `athena/`) with the Study 3
packs, a rewrite task for the non-naming rules, the `section` condition and the checkers of the non-naming rules connected in
the calling process only (`athena_s3/install.py`). No Study 1 or Study 2 file is changed.

## What a run does

- 9 packs, one for each (standard, benchmark) pair: `godot-b4`, `dotnet-b5`, `mozilla-b5`, `django-b5`, `odoo-b5` (naming
  tasks, task `rename`) and `godot-b6`, `mozilla-b6`, `odoo-b6`, `django-b6` (non-naming rules, task `rewrite`). `--task` is
  taken from the pack.
- Conditions: `none`, `fulldoc`, `section`, `chunk`, `bm25`, `dense`, `graph`. The kind comes from the benchmark (the meta
  family). The infer family (`--conditions graph --no-oracle`) infers the identifier kind from the code with the inference of
  Study 2, unchanged (`athena_s2/pipeline.py`; Study 1 inference for Python). It is accepted for the naming pairs only: no
  inference of the construct kind of a rewrite task is built.
- Naming tasks use the Study 1 rename prompt, parser and grader. The grade is `core_ok_s3` = the proposed name passes every core
  naming rule of its kind. B4 has the name the developer chose as a reference (`exact_match`); B5 has none.
- Rewrite tasks show the whole unit (a function or a method), name the line that breaks the standard and ask for the complete
  rewritten unit in one code block. The first complete fenced block is the answer; an answer with no complete block fails.
  `core_ok_s3` = `s3_rules.core_ok_nonnaming`: the rewritten unit parses, the rule is gone, no other non-naming rule of the
  standard is newly violated, the signature is kept, a message that the rule requires is not empty, and no core naming rule is
  newly violated (Python standards). The reasons of a failure are recorded.
- `section` for a naming task: the passages about naming of the pinned document(s) (the pattern of the `naming` condition of
  Study 2); if the naming entry of `section_map.json` lists `headings`, only inside those headings (Odoo: the Python part). For a rewrite task: the passages under the heading(s) that `section_map.json` gives for the rule.
- `graph` for a rewrite task: the `CodeRule` nodes that apply to the construct kind of the task, with their examples.

## Files

| path | content |
|---|---|
| `athena3.py` | command line: `packs`, `run`, `freeze`, `show`, `prompts`, `report` |
| `athena_s3/` | `packs.py` (the nine packs), `retrieval.py`, `task.py` (prompt, parser, graders, mock stand-ins), `report.py`, `freeze.py`, `install.py` |
| `packs/<standard>-s3/` | ontology, `core_rules.json`, `core_exemptions.json` (if any), `documents.json`, `documents/`, `section_map.json` |
| `tools/make_pack_s3.py` | assembles `packs/<standard>-s3/` from its parts and records the SHA-256 of each document |
| `tools/positive_control_s3.py` | mechanical fixes of the M2 and J3 tasks as a replay file (see below) |
| `tools/strip_trials_s3.py` | copies run folders without the code of the repositories; writes the task list `../athena-corpus/pins/study3_tasks.tsv` |
| `tools/age_of_code_s3.py` | the age of the code of the B5 and B6 tasks (addendum S3-A1) |
| `analyse_study3.py`, `analyse_h3_s3.py` | the registered analysis (below) |
| `analyse_s3_a1.py`, `analyse_s3_a2.py`, `analyse_s3_a3.py` | the analyses of `../ADDENDUM_study3.md` |
| `make_study3_tables.py` | LaTeX tables and figures from the analysis outputs |
| `tests_s3/` | tests on synthetic packs and benchmarks, no model call |

The checkers (`s3_rules.py`) are found through `$ATHENA_S3_CHECKERS` (a folder or the file), then `athena_s3/s3_rules.py`, then
the folder `s3_checkers` of the repository. They need the curation package (`$ATHENA_CURATION`, default
`../athena-corpus/curation`).

`packs/<standard>-s3/documents/` (the texts of the standards) is not in git; `documents.json` records the SHA-256 of each
document; the repository, commit and path of the pinned documents are in `../athena-corpus/pins/study3_pins.json` and, for
the documents of Studies 1 and 2, in `../standards/standards.json`. `../standards/fetch_documents_s3.py`
fetches the documents into the packs. The task lists are built with `../s3_build` and confirmed in `../s3_confirmed`; the
behaviour check of H3-S3 is in `../s3_covmap` and `../s3_h3`.

## The benchmark folders

The tasks of a pack are `tasks.jsonl` in the folder written by `s3_export_bench.py` from the selection lists and the pinned
repositories (`athena-corpus/pins/study3_pins.json`). Every unit text is checked against its `unit_sha256`; a mismatch stops the export.
The folders and the run folders hold code of the pinned repositories. They are for use on this computer only: do not commit or
distribute them. `../athena-corpus/pins/study3_bench_sha256.txt` records the SHA-256 and the number of lines of the confirmed
`tasks.jsonl` of each pair. Point the runner at them with `ATHENA_S3_BENCH=<folder with one folder per pair>` or `--corpus <folder>`.

## Commands

```
cd athena2/athena-sim
export ATHENA_S3_BENCH=<folder>/s3_bench ATHENA_S3_CHECKERS=<folder>/s3_checkers
python3 athena3.py packs
python3 athena3.py show --pack mozilla-b6 --condition section --index 0
python3 athena3.py run --pack mozilla-b6 --backend mock:echo --split all --conditions none,fulldoc,section,chunk,bm25,graph --out <folder> --run-id dry
python3 athena3.py run --pack mozilla-b6 --model-pin luna --split dev --conditions none,section,graph --out <folder>
python3 athena3.py freeze --pack mozilla-b6 --model-pin luna --conditions ... --out-file frozen_s3/frozen_<name>.json
python3 athena3.py run --pack mozilla-b6 --model-pin luna --conditions ... --split test --frozen frozen_s3/frozen_<name>.json
python3 athena3.py report <run folder> --baseline none
```

`--per-language` defaults to 0 here (every task of the split). Model pins (`--model-pin`): `luna`, `gemini31fl`,
`qwen35_9b_or_s2`, `gemma4_s3`, `deepseek41f_s3` from `../models/model_pins_s3.json`. The OpenRouter key is read from
`OPENAI_API_KEY`; it is never written to a file.

Mock stand-ins (not language models): `mock:echo` returns the name or the code unchanged; for naming tasks `mock:autofix` and
`mock:oracle` apply the rule-based fix of the core rules (B4: `mock:oracle` returns the developer's name). Rewrite tasks have no
reference rewrite, so only `mock:echo` and `replay:<file>` are accepted for them.

## The dry run and the positive control

`mock:echo` on a rewrite pack must give `core_ok_s3` = 0 for every task (every unchanged unit still has its violation).
`tools/positive_control_s3.py` writes mechanical fixes of the M2 and J3 tasks; grading them is the positive control of the
grader: every fixed task must pass. A fixed task that fails is a false negative of a checker and has to be looked at before a
model run.

## The freeze

`freeze` records, besides the Study 1 fingerprint, `athena_s3/*.py`, `athena3.py`, the SHA-256 of `tasks.jsonl`, of the
documents, of the section table, of the core table and of the exemptions (inside `pack`), of `s3_rules.py` and of the curation
files it loads, and of `HYPOTHESES_v2_study3.md`. A test run from a frozen file refuses to start when any of them differs.

There is one frozen file per pair, model and condition family, `frozen_s3/frozen_<pair>_<model>_<family>.json`: 45 of
the meta family and 25 of the infer family (the naming pairs). They are in a folder of their own because the tests of
Studies 1 and 2 read every `frozen_*.json` of `athena-sim`. Both families are frozen and run with
`--per-language 0 --repeats 3 --seed 42`.

- meta: `--conditions none,fulldoc,section,chunk,bm25,dense,graph --embed-pin qwen3_embedding_06b_cpu`. The embedding entry
  has the model file, llama.cpp commit and templates of the entry of the earlier studies and is served on a CPU (see its note
  in `../models/model_pins_s3.json`).
- infer: `--conditions graph --no-oracle`. It has no dense condition and takes no embedding pin.

The pairs included in H1-S3 (Section 3.2) were decided on the development part before the freeze: `eligibility_study3.md`.

## The analysis

`analyse_study3.py` reads the run folders and writes the analysis of HYPOTHESES_v2_study3 Sections 3, 3.1, 3.2 and 5; it runs
no model and is outside `athena_s3/` and `athena3.py`, so it is not part of the code hash of the freeze.

```
python3 analyse_study3.py runs/<dev runs> runs/<test runs> [--canary runs/<canary runs>] \
    [--pins ../models/model_pins_s3.json] [--dropped-dir ../s3_build/out_b4 --dropped-dir ../s3_build/out_b5 \
    --dropped-dir ../s3_build/out_b6] [--out study3.md] [--json study3.json]
```

Give the development and the test run folders of every model and condition family (the family of a run is read from its
`config.json`; the infer runs get the condition `graph[infer]`), and no canary runs among them. Without `--included` the
pairs of H1-S3 are decided by the rule of Section 3.2 (at least 20 test tasks, not Odoo B5, mean core_ok_s3 of `none` on
development below 0.90 over the models); `--included p1,p2` sets them by hand and the report says so. `--compare-split dev`
runs the comparisons on the development round as a check of the procedure and says so at the top of the report. Canary run
folders must have `canary_before` or `canary_after` in their name. Outputs: H1-S3 (Holm over the included pairs x models),
H2-S3 (fulldoc, section, retrieval), H5-S3, the gain against zero-shot compliance, B4 exact match by origin, Mozilla B5 by
group of directories, results by stratum (G1, O2 and J2 at the level of the pair only), cells by condition with tokens, cost and
trials at the output limit, the failure reasons of the rewrite tasks, the checkpoint field against the pin, the drift check and
the candidates dropped by the builders. H3-S3 (the behaviour check on Django) is in `analyse_h3_s3.py` (below); the age of the code is in `analyse_s3_a1.py`.

### H3-S3 (the behaviour check on Django)

`analyse_h3_s3.py` reads the output of `s3_h3_run.py` (the jobs, the results and the list of tasks left out) together with the
run folders of the meta family, and writes the analysis of HYPOTHESES_v2_study3 Sections 3.3 and 5. It runs no model and no
test, and is outside `athena_s3/` and `athena3.py`.

```
python3 analyse_h3_s3.py runs/<test runs of the meta family> --jobs <out>/h3_jobs.trials.jsonl \
    --results <out>/h3_results.jsonl --tasks <out>/h3_tasks.json --selection <django-b5 and django-b6 selection tables> \
    --baseline <out>/h3_baseline.json --controls <control out>/h3_results.jsonl ... [--notes notes.tsv] \
    [--split test|dev] [--out h3.md] [--json h3.json]
```

- A trial joins its result through its key (`--jobs`); its source file is its cluster. Run folders of the infer family are not
  used. `--selection` lets the report tell the trials of the tasks that the check left out from trials that have no job; a
  report with trials that have no job or no result says so at the top and is not to be used.
- The unit is the task: the mean over its rounds of "the output passes" (the result `pass`, or `unchanged`: the unit or the name
  is the same as before), paired with `none` on the same task. `fail`, `apply_error`, `no_parse` and `timeout` fail. A task
  with no test that passed before (`no_baseline`) is left out of every comparison and counted. A result of `tool_error` stops
  the analysis with an error.
- H3-S3 is judged per model on the tasks of both Django pairs together: selection (`graph`) minus `none`, 95% cluster-bootstrap
  interval over source files (the resamples and the seed of Study 1), supported when the lower limit is above -5 pp (clearly
  against when the upper limit is below it). Descriptive: the same difference pooled over the models and for each pair, the
  results of every kind by model and condition, the behaviour of the outputs by `core_ok_s3`, the tasks that failed most often,
  the tasks left out by reason, the tests that had to pass, and the controls (`--controls`; `--notes` is a tab-separated file
  with the columns task, key, reason: why a control task failed, or the kind of a task with no covering test, key `left_out`).
- `--split dev` runs the comparisons on the development round as a check of the procedure and says so at the top of the report.
- `--json` also gives, for every task, the outputs that were run, their results and the number of tests that had to pass.

## The results

The outputs are in `../analysis`: `study3.*` (the registered analysis), `s3_h3.*` (H3-S3), and `s3_a1.*`, `s3_a2.*`,
`s3_a3.*` (the entries of `../ADDENDUM_study3.md`). They were made with these commands, from `athena-sim`:

```
python3 analyse_study3.py runs/s3dev_* runs/s3infer_* runs/s3test_* --canary runs/s3canary_* \
    --dropped-dir ../s3_build/out_b4 --dropped-dir ../s3_build/out_b5 --dropped-dir ../s3_build/out_b6 \
    --out ../analysis/study3.md --json ../analysis/study3.json
python3 analyse_h3_s3.py runs/s3test_*_django-b5_meta runs/s3test_*_django-b6_meta \
    --jobs ../s3_h3/test_confirmed/h3_jobs.trials.jsonl --results ../s3_h3/test_confirmed/h3_results.jsonl \
    --tasks ../s3_h3/test_confirmed/h3_tasks.json --baseline ../s3_h3/test_confirmed/h3_baseline.json \
    --selection ../s3_confirmed/out_b5/django-b5_selection.tsv ../s3_confirmed/out_b6/django-b6_selection.tsv \
    --controls ../s3_h3/controls_confirmed/h3_results.jsonl --notes ../s3_h3/controls_notes.tsv \
    --out ../analysis/s3_h3.md --json ../analysis/s3_h3.json
python3 analyse_s3_a1.py runs/s3test_*_meta --out ../analysis/s3_a1.md --json ../analysis/s3_a1.json
python3 make_study3_tables.py --json ../analysis/study3.json --h3 ../analysis/s3_h3.json --age ../analysis/s3_a1.json \
    --h3failures ../analysis/s3_a2.json --failures ../analysis/s3_a3.json --out <folder>
```

These commands give the same outputs from the run folders of the harness and from the records without code that
`tools/strip_trials_s3.py` writes (under another Python version the JSON files can differ in the last digits of a float).
`analyse_s3_a2.py` and `analyse_s3_a3.py` read the code of the tasks and of the outputs and
need the run folders of the harness; their commands are at the head of each script.

The run folders are `s3dev_*` and `s3infer_*` (development round, meta and infer family), `s3canary_before_*` and
`s3canary_after_*`, and `s3test_*` (55,275 test trials and 310 records of failed requests, whose trials were run again).

## Tests

```
python3 -W error -m unittest discover -s tests_s3
```

The tests that grade rewrites need `s3_rules.py` and the curation package and are skipped without them.
