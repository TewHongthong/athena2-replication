# Study 3 task lists: pool builders for B4, B5 and B6 and the selection of tasks

Tools that build the task lists of Study 3. The folders `out_b4/`, `out_b5/` and `out_b6/` hold their output on the pinned
repositories: the pools, the dropped candidates with their reason codes, the build reports and the draft selections. The
confirmed lists are in `../s3_confirmed/`. `scan/` holds the scans that come before the builders, with
`scan/godot_b4_d13_decl.tsv`, the input of the B4 builder (the author and subject columns of the commits are left out).

| File | What it does |
|---|---|
| `s3_build_b6.py` | builds the B6 pool of one pair (godot, mozilla, odoo, django) from the candidates of the scan `scan/s3_b6_scan.py` and the checkers of `s3_checkers/s3_rules.py` |
| `s3_build_b5.py` | builds the B5 pool of one pair (dotnet, mozilla, django, odoo) from the candidates of the naming scan `scan/s3_naming_scan.py` and the extractors of the curation package |
| `s3_build_b4.py` | builds the B4 pool of Godot (real renames of a parameter to p_ or r_ after the cutoff) from the pair list of `scan/b4_decl_check.py` (made from the output of `scan/b4_prefilter.py` and `scan/b4_rebin.py`) and the git history of the repository |
| `s3_select.py` | selects the tasks of one pair from a pool: split by path hash, seeded shuffle, cap per file, equal shares of the strata (HYPOTHESES_v2_study3 Section 1.3, D22) |
| `s3_cost_estimate.py` | cost and run time of the trials of Study 3 for the selected task lists, from the number of tasks and the unit lengths in the selection files (`python3 -I s3_cost_estimate.py --build-dir . --out-dir DIR`); the token constants are calibrated on the trials of Studies 1 and 2 and are named in the file |

Neither tool writes repository code. A pool row holds a path, line numbers, the rule, the line of the violation and the SHA-256 of the unit text.

## Pool builder

```
python3 -I s3_build_b6.py --pair odoo --hits odoo_b6_hits.tsv --root <checkout at the pin> --out-dir out/ \
        --pins study3_pins.json --curation <athena-corpus/curation> [--exemptions core_exemptions.json] [--select]
```

The checkout must be at the commit of `study3_pins.json` (HEAD, or FETCH_HEAD for a checkout made with `git fetch <sha>`); otherwise the tool stops. A candidate unit of the scan becomes a task only when:

1. it is in the scope of the pair (Odoo: source only, D31) and in the 60-line window;
2. it has exactly one violation of its rule outside the signature (D44): the scan and the checker agree on the line;
3. for O2, no hit carries a `pylint: disable` comment (D31);
4. for Python it is a function or a method, not a class (D47 option A);
5. it parses.

Every other candidate is written to `<pair>-b6_dropped.tsv` with a reason code: `several_hits`, `pylint_disabled`, `not_a_function_unit`, `parse_error`, `signature_only`, `missing_file`, `checker_count`, `checker_line`. The counts, the pinned commit and the number of tasks at a cap of 3 per file are in `<pair>-b6_build.json`.

## B5 pool builder

```
python3 -I s3_build_b5.py --pair django --scan django_nonconforming.tsv --root <checkout at the pin> --out-dir out/ \
        --pins study3_pins.json --curation <athena-corpus/curation> [--exemptions core_exemptions.json] \
        [--multi one|first] [--keep-generated] [--select]
```

The scan file is the 40-line `<pair>_nonconforming.tsv` (Mozilla: `.gz`). The checkout must hold the files of the pool at the pinned commit (the commit is checked as for B6). For every candidate row the builder extracts the file with the extractor that the scan used and decides:

1. scope: .NET runtime, a directory named `Interop` or a file name that contains `Interop` is left out (D28); Odoo, source only (D32);
2. Mozilla: a name that is a C++ keyword is not an identifier (`keyword_name`); a file with a generated marker in its first 1,500 bytes is left out and listed (`generated_header`, D39; `--keep-generated` keeps it);
3. the unit: the smallest accepted unit that holds the identifier, a function or method of 6 to 40 lines (Python: also a class of 6 to 40 lines), or for the field kinds of the .NET runtime and the non-public members of Mozilla classes the class or struct of 6 to 60 lines, with no parse error inside;
4. Django, Odoo: the checker of `s3_rules.py` runs on the unit text; a row that it does not report is exempt (`exempt_by_rule`, D38, D40);
5. `--multi one` (default, D48 option A): the unit holds exactly one core violation, counted over everything inside it, nested units included; `--multi first` keeps one task per unit with its first violation;
6. a unit whose text (white space collapsed) and target name equal those of an earlier unit is dropped (`duplicate_unit`).

Rows outside every unit are not tasks, but they count as violations inside a class unit. Other drop codes: `tests_scope`, `interop_path`, `several_violations`, `not_first_in_unit`, and the agreement checks `missing_file`, `parse_error`, `decl_not_found`, `no_unit` and `class_lines_differ`, which are 0 on the pinned pools.

Outputs: `<pair>-b5_pool.tsv` (path, unit_index = first line of the unit, stratum, end, unit_kind, target_line, target_name, slot, label, note, n_violations, unit_lines, unit_sha256), `<pair>-b5_dropped.tsv`, `<pair>-b5_build.json`; with `--select` also the selection of the next section, with the kinds as strata.

## B4 pool builder (Godot)

```
python3 -I s3_build_b4.py --decl godot_b4_d13_decl.tsv --repo <git history of godot> --out-dir out/ \
        --pins study3_pins.json [--curation DIR] [--cap 40|60] [--multi first|one] [--tool-shas a3088fecf1] [--select]
```

The input is the list of old and new names per commit and file (`godot_b4_d13_decl.tsv` of `b4_decl_check.py`; only the columns sha, file, old, new, subkind, day, bin and bulk are used). The repository is a clone that holds the commits and the pinned commit (the cloud run used `git fetch --filter=blob:none --shallow-since=<date> origin <pinned sha>`); the builder checks that every commit is an ancestor of the pinned commit. For every pair it reads the file before the commit (first parent) and after it and decides again, with the checks of `b4_decl_check.py`: the old name is declared as a parameter in a unit of 6 to `--cap` lines (no parse error inside) and is gone from every unit of the same label after the commit; the new name is declared in a unit of that label after it and was not there before. Every label that passes is a unit. The task is the unit **as it was before the commit**; the developer's name is kept in the pool.

- `--multi first` (default, D33): a unit that holds several renames of the commit is one task, the target is the first renamed parameter in declaration order. `--multi one`: only units with exactly one rename.
- The kind comes from the prefix of the developer's name: p_ is `input_parameter`, r_ is `output_parameter`. The origin is `tool` for the commits named by `--tool-shas` (the clang-tidy sweep) and `developer` for the others.
- Drop codes: `ambiguous_unit` (two or more units before the commit share the label, so the unit after the commit cannot be told), `several_renames` (only `--multi one`), `duplicate_unit` (same text and target as an earlier unit), `same_path_and_line` (the same function renamed in two commits: the developer's commit is kept, otherwise the earlier one), `other_prefix`.
- `<pair>-b4_build.json` also records `confirmed_recomputed` (pairs that pass the checks again) and `disagree_with_recorded` (pairs whose `confirmed40` of the input differs; 0 on the pinned history). `tasks_at_cap3` is the pool at three per file over all origins; `tasks_at_cap3_each_origin_alone` caps each origin on its own, so its sum can exceed `tasks_at_cap3` (the selection caps the files over all origins).

Outputs: `godot-b4_pool.tsv` (path, unit_index = first line of the unit before the commit, stratum, end, unit_kind, target_line, target_name, developer_name, change, commit, parent, day, origin, label, n_renames, unit_lines, unit_sha256), `godot-b4_dropped.tsv`, `godot-b4_build.json`; with `--select` also the selection.

## Selection

```
python3 -I s3_select.py --pair godot-b6 --pool godot-b6_pool.tsv --out-dir out/ --curation <athena-corpus/curation>
```

- The side of a task is `select_tasks.side_of` of Study 1 (SHA-256 of the path, mod 100 < 30 is development); the seed is the seed of Study 1, with the pair and the stratum in the key.
- A pool of fewer than 100 tasks at a cap of 3 per file is used whole. Otherwise the target is 30 development and 70 test tasks, with the cap relaxed to 4 and 5, and the pair size reduced, as in `select_tasks.plan` of Study 1.
- On each side the strata (the rules) get equal shares of the target; a stratum with fewer tasks than its share gives all it has and the rest goes to the others. The cap per file is counted over all strata of a side.
- Output: `<pair>_selection.tsv` (side, rank, stratum, path, unit_index, ...) and `<pair>_selection_report.json` (mode, cap, supply and quota per stratum, tasks per file).

The selection is a draft until the author confirms the tasks (HYPOTHESES_v2_study3 Section 7, step 3).

## Confirmation

```
python3 -I s3_confirm.py make  --build-dir . --bench ../s3_bench --out-dir ../s3_confirm_sheets --o1-list ../s3_pylint_odoo/o1_flagged_list.tsv
python3 -I s3_confirm.py check --build-dir . --sheets ../s3_confirm_sheets --report ../s3_confirm_sheets/confirm_report.md
python3 -I s3_confirm.py apply --build-dir . --sheets ../s3_confirm_sheets --out-dir ../s3_confirmed
```

`make` writes for each pair `<pair>_confirm.tsv` (the blank sheet: task id, side, rank, stratum, path, line, item, flags, decision, reason, note; no code) and `<pair>_confirm.html` (one page that shows the unit of every task with the target line marked; keys K keep, R remove, 1 to 5 the reason, arrows to move, N next undecided; Export TSV writes `<pair>_confirm_filled.tsv`). The page holds code of the repositories: local use only, never committed, never distributed. The flags are hints and decide nothing: `duplicate_unit` (the same unit text occurs twice in the list), `comment_on_line`, `not_flagged_by_pylint_odoo` (the 7 O1 units of the agreement report), `tool_origin` (B4 renames made by the tool), `stl_style_name` (Mozilla methods named get, begin, end or size).

Reason codes of a removal: `external_interface`, `extractor_misread`, `generated_file`, `duplicate_unit`, `not_a_violation` (the list is `CODES` in `s3_confirm.py`).

`check` reads `<pair>_confirm_filled.tsv` (else the blank sheet), compares the fixed columns with the draft list, and reports the tasks kept, removed and undecided, the removals per reason code, the tasks per side and stratum that remain, and the candidates that the builders dropped. `apply` refuses to write while a task is undecided or an error is reported, and then writes `<out-dir>/out_bN/<pair>_selection.tsv` (the kept rows in the layout of the draft list, ranks unchanged; `s3_export_bench.py --build-dir <out-dir>` reads it), `<out-dir>/confirmation/<pair>_labels.tsv` (every row of the sheet), `<pair>_rejected.tsv` and `confirmation_summary.json`. A removed task is not replaced.

## Tests

```
ATHENA_CURATION=<athena-corpus/curation> python3 -I -W error tests/test_s3_build.py
ATHENA_CURATION=<athena-corpus/curation> python3 -I -W error tests/test_s3_build_b5.py
ATHENA_CURATION=<athena-corpus/curation> python3 -I -W error tests/test_s3_build_b4.py
```

`test_s3_build.py`: 14 tests on synthetic pools and a synthetic checkout: the equal shares and their redistribution, the whole-pool mode, the cap shared by the strata, the determinism of the draw, and the filters of the B6 builder. `test_s3_build_b5.py`: 11 tests on small Python, C++ and C# files: the one-violation rule and `--multi first`, the Django exemption, a violating method inside a class unit, scope, generated files, duplicates, the Interop rule, and that the pool file holds no code.

`test_s3_build_b4.py`: 13 tests on small git histories: the first-rename target and `--multi one`, the kind and the origin, the text before the commit, p_ to r_, the cap, a pair that does not hold, overloads (ambiguous and partly renamed), a pair that holds in two functions, equal units, the same function in two commits, the history check, and that the pool file holds no code (the tests need `git`).
