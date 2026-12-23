# Study 3 checkers for the non-naming rules

`s3_rules.py` checks the seven non-naming rules of Study 3 (HYPOTHESES_v2_study3 Section 1.2) and computes the metric `core_ok_s3` for a non-naming task. It has two uses:

1. the build of the B6 task lists (which units violate which rule), and
2. the scoring of a model's answer to a B6 task.

The files do not change any file that Studies 1 and 2 froze.

## Rules

| Rule | Standard | Violation |
|---|---|---|
| G1 | Godot | an STL type of the restricted list (`std::vector`, `string`, `map`, `unordered_map`, `set`, `unordered_set`, `list`, `deque`, `array`, `pair`, `tuple`, `optional`, `variant`, `function`, `shared_ptr`, `unique_ptr`, `wstring`) |
| G6 | Godot | an error macro (`ERR_FAIL_*`, `ERR_CONTINUE`, `ERR_BREAK`, `CRASH_*`) used without its `_MSG` / `_EDMSG` variant |
| M2 | Mozilla | a `NS_ENSURE_*` macro |
| O1 | Odoo | `cr.commit()`, unless the code created the cursor itself and a comment explains the commit |
| O2 | Odoo | `_()` called with a non-literal, or with formatting inside or outside the call |
| J2 | Django | an f-string with an expression that is not a plain name or an attribute chain |
| J3 | Django | `assertRaises` / `assertWarns` instead of `assertRaisesMessage` / `assertWarnsMessage` |

Facts that hold for every rule:

- The input is the text of one unit, a function or a method.
- A comment never removes a violation. A `pylint: disable` comment on an O2 violation sets `suppressed` on it, so that the task-list build can drop the unit, but the violation is still returned.
- For C++ a violation in the signature (the text before the opening brace of the body, found with the tree-sitter grammar) is not counted, because the signature of a unit stays unchanged.
- The rules of the scan that built the candidate lists (`s3_b6_scan.py`) are reproduced. On real units the violations found here are the same lines as the scan's hits (see "Checks").

## Metric `core_ok_s3` of a non-naming task

`core_ok_nonnaming(task_rule, original, rewritten, scope="src", exemptions=None)` returns `Result(ok, reasons, detail)`. A rewritten unit passes when none of these reasons applies.

| Reason | Meaning |
|---|---|
| `parse_error` | the rewritten unit does not parse and the original did |
| `signature_changed` | the signature differs from the original (C++: token list without layout; Python: name, arguments, return annotation, decorators) |
| `rule_remains` | the rule of the task is still violated in the rewritten unit |
| `new_violation:<rule>` | another non-naming rule of the same standard is violated and the original did not violate it |
| `empty_message` | a message that the rule asks for is empty (`_MSG` argument of G6; message of `assertRaisesMessage` / `assertWarnsMessage` of J3) |
| `new_naming_violation` | Django and Odoo only: a core naming violation (kind and name) that the original did not have |
| `original_not_a_function_unit` | the original is a class, not a function or a method; such a unit is not a task unit |

Core naming rules that can occur inside a unit body are those of the registered core: Django class, function, method, variable and field; Odoo parameters of nested functions. C++ naming is not checked, because the identifiers of the C++ core (Godot parameters, Mozilla methods and fields) are in the signature, which must stay unchanged. This is a limitation of B6 and is reported as one.

A method that stands alone is wrapped in a class for the naming check, so that the extractor reads it as in the file: `self.x = ...` is a field. Django exemptions are read from `core_exemptions.json`: names listed by the author, names that begin with `assert` or `skip` in test files, and an InitialCaps variable assigned from a call. A pattern text that the module does not know raises an error.

`new_violation` and `new_naming_violation` compare against the original. A violation that the original already had is not new.

## Use

```
python3 -I s3_rules.py check --rule G6 --original a.txt --rewritten b.txt [--scope src|tests] \
        [--curation DIR] [--exemptions core_exemptions.json]
python3 -I s3_rules.py violations --rule J3 --file unit.txt [--curation DIR]
```

From Python: `import s3_rules as R; R.configure(curation=DIR, django_exemptions=PATH)`, then `R.violations(rule, text)`, `R.core_ok_nonnaming(...)`, `R.naming_violations(standard, text, scope)` and `R.python_unit_kind(text)` ("function", "class" or "other").

The module needs the curation package of `athena-corpus` (`tsbind.py`, `lang_python.py`, `facts.py`, `libtsall.so`). It looks for it in the environment variable `ATHENA_CURATION`, next to itself, and under `../athena2/athena-corpus/curation`. Python 3.10 or later; no other package.

## Checks

Tests on small synthetic units:

```
cd s3_checkers
ATHENA_CURATION=<curation dir> DJANGO_EXEMPTIONS=<core_exemptions.json> python3 -I tests/test_s3_rules.py
```

The 43 tests cover each rule, the signature and parse checks, the messages, the naming check with its exemptions, and the metric. They pass on Python 3.10 and 3.13.

Tests on real units of the pinned repositories (`tools/`; the code of the repositories is fetched with git at the pin and is not stored with the study files):

- `real_check.py compare` cuts each chosen unit out of a checked-out file and compares the lines of the checker with the lines of the scan. All units of G1, G6, M2, O2, J2 and J3 give the same lines; for O1 the totals agree (85 scan hits, 85 violations).
- `real_metric_check.py` runs the metric on real units with rewrites made by program: `identity` (the only reason that may appear is `rule_remains`), `fix` (G6 and J3 mechanical fix: must pass) and `rename` (the first parameter is renamed in the signature: `signature_changed` must appear).
- The Django naming check agrees with the scan of the pool on all 734 units of the Django B6 lists, after the exemption of InitialCaps variables assigned from a call.

## Not part of this module

- The 1-hit filter, the unit-length filter, the cap per file, the `suppressed` filter of O2 and the class-unit filter belong to the build scripts of the task lists.
- O1 and O2 are scored with this module. An agreement report against pylint-odoo on the pinned Odoo files is a separate run and is not done here.
