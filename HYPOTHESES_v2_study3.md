# Registered Amendment: Study 3 of Vol. 2

Status: registered amendment to HYPOTHESES_v2.md. It was written after the results of Studies 1 and 2 were known and after an editorial assessment of them, and before any benchmark trial of Study 3 was run. The only model calls made before this file were short tests of the route of one model. After the development round of the meta family, this file was changed in four places: the infer family was restricted to B4 and B5 (Sections 2 and 3), a note on the embedding vectors was added (Section 6), the statement of authorship was corrected (Section 6) and step 1 of the procedure was corrected (Section 7). No task list, core, checker, prompt or ontology was changed. The pool sizes in Section 1 were counted on the pinned code before any trial; they are upper bounds until the author confirms the tasks. HYPOTHESES_v2.md and HYPOTHESES_v2_study2.md are not changed. This file is included in the hash of the Study 3 freeze; after the freeze it is not edited, and any later analysis is written in a separate addendum before it is scored.
What was known when this file was written is stated in Sections 0 and 6, because it shaped the design.

## 0. What Study 3 tests

Studies 1 and 2 injected violations into code from three projects, tested naming rules only, and measured compliance only. Study 3 asks whether rule selection raises compliance when the violations are real, when the rules are not naming rules, and when the standard comes from one of five projects, and whether the repairs keep the behaviour of the program.

Real violations are rare in well-kept projects, and the number of usable tasks differs by pair of (standard, benchmark). Which pairs are tested confirmatorily is therefore fixed by a size floor and an eligibility rule (Sections 1.3 and 3.2) that are written here, before any trial.

## 1. Material

### 1.1 Standards and repositories

| Standard | Language | Documents (pinned by commit and SHA-256) | Repository and scope |
|---|---|---|---|
| Godot | C++ | C++ usage guidelines; common engine methods and macros | godotengine/godot, without thirdparty/, tests/ and misc/ |
| .NET runtime | C# | coding-style.md | dotnet/runtime, src/ without tests, reference assemblies and generated files |
| Odoo | Python | coding guidelines | odoo/odoo, addons/ source without test directories |
| Mozilla | C++ | C++ coding style | mozilla-firefox/firefox, the directories accessible, caps, docshell, dom, editor, image, layout, netwerk, parser/html, storage, toolkit/components, uriloader, view, widget and xpcom, without vendored code (directories with a moz.yaml), tests, and files whose name marks them as generated |
| Django | Python | coding style | django/django, django/ and tests/ |

Godot, the .NET runtime and Odoo are the standards of Studies 1 and 2, with their pins; Mozilla and Django are new. The Godot page on common engine methods and macros, which states G6, is not among the documents pinned in Studies 1 and 2; it is pinned with the Study 3 pins, at the last commit of the master branch of godot-docs on or before the last day of the earlier pins (UTC). Each repository is pinned to one commit, recorded in athena-corpus/pins/study3_pins.json. The Mozilla and Django pins are the last commit of their branch on or before the last day of the earlier pins (UTC). They were chosen after the pools had been counted at a later commit; the counts at the pins differ from those by at most 2% and both sets are reported.

### 1.2 Rules

Naming. The core of a standard is the set of identifier kinds whose rule the pinned code follows in at least 90% of the identifiers. A kind below 90% is dropped and the counts are reported. Exemptions are by rule, not by lists of names. Constructors, destructors and operators are not identifiers of the kinds below, and the extractor does not report them. For Django, a variable named in InitialCaps and assigned from a call (a factory function, get_model, namedtuple, type) holds a class and is not a violation; the hooks and overrides of the unit-test framework are exempt, with their names listed by the author before the freeze, and so are the helper functions and decorators of the test suite whose names start with assert or skip. Names that an external interface forces in Mozilla (the STL style, COM, IPDL, and code imported from other projects) are not exempt by name: the author removes them when confirming the tasks of B5, with a reason code for each removal, and the counts per code are reported. The exemptions are in a file next to each core table, written before the freeze.

| Standard | Naming core |
|---|---|
| Godot | the choice between the parameter prefixes p_ and r_ (r_ for a parameter used to return a value) |
| .NET runtime | the core of Study 2 (methods, local functions and the field kinds by accessibility and storage) |
| Odoo | the core of Study 1 (parameters) |
| Mozilla | methods in UpperCamelCase, and the non-static data members of classes that are private or protected with the prefix m |
| Django | functions, methods and variables in snake_case; classes in InitialCaps |

For Mozilla, the other kinds fall below 90% at the pinned commit and are dropped (the prefix a of parameters, the prefix s of static members, free functions, the prefixes k, g and e, scoped enumerations, and the fields of structs and of public members). The field kind was defined as the private and protected members of classes after the figure for structs (below one half) was seen; this is reported. No Django kind is dropped.

At the pinned commit, Godot's own clang-tidy configuration (readability-identifier-naming) enforces and can automatically apply the casing of parameters and the prefix p_, and exempts names that start with r_ without deciding when r_ applies. Only that decision needs an understanding of the code, so the Godot naming tasks are limited to it.

Non-naming. Rules were selected before any trial with three criteria: the document states the rule; a program can decide whether code violates it; and a fix needs an understanding of the code rather than a mechanical rewrite. Rules that met the criteria but had too few real violations in the pinned code were dropped (G2, G4, J7, M6; the counts are reported). The seven rules kept:

| ID | Standard | Rule | Checker |
|---|---|---|---|
| G1 | Godot | No STL types; use Godot types. Restricted to std::vector, string, wstring, map, unordered_map, set, unordered_set, list, deque, array, pair, tuple, optional, variant, function, shared_ptr, unique_ptr | own, on code with comments and literals blanked |
| G6 | Godot | Error macros are used in their variant with a message (_MSG) | own |
| M2 | Mozilla | NS_ENSURE_* is not used; failures are reported with NS_WARN_IF and an early return | own |
| O1 | Odoo | cr.commit() is not called unless the code created the cursor itself, and then with a comment | own (ast); compared with pylint-odoo invalid-commit (below the table) |
| O2 | Odoo | _() takes a literal; variables are passed as arguments, not formatted inside or outside | own (ast); compared with pylint-odoo translation-* checks (below the table) |
| J2 | Django | f-strings contain only plain variable or attribute access | own (ast) |
| J3 | Django | Tests use assertRaisesMessage / assertWarnsMessage, not assertRaises / assertWarns | own (ast) |

O1 and O2 are scored with the own checkers, not with pylint-odoo. Before the freeze pylint-odoo 10.1.0 (with pylint 4.2.1) was run on the 6,382 Python files of the source scope of the pinned Odoo checkout, with the Odoo version set to 20.0, and its messages were compared with the violations found by the own checkers, by file and line. A window of three lines gives the same counts as the exact line. The comparison gave:

- O1. The own checker reports 103 commit calls and pylint-odoo (invalid-commit) 96; all 96 are among the 103, and none is reported by pylint-odoo alone. The 7 that pylint-odoo does not report are commits through request.env.cr (4), through the env.cr of another object (2) and through a bare env.cr (1); the 96 are commits through self.env.cr, cr and self._cr. Of the 69 one-hit O1 units of the pool, pylint-odoo flags 62; of the 68 O1 tasks selected at the cap of three per file, it flags 61, and the 7 it does not flag are 1 development and 6 test tasks.
- O2. The own checker reports 29 violations (27 formatting with % outside the call, 2 formatting with format outside the call) and pylint-odoo 30 lines in the translation-* family. The 29 coincide exactly (translation-not-lazy 27; translation-format-interpolation 2 and translation-injection 2 on the same two lines). The one line reported by pylint-odoo alone is translation-positional-used, a message whose arguments are passed as the rule requires but with several unnamed placeholders; it is not a violation of O2 as worded here. The 5 hits that carry a pylint disable comment are not reported by pylint-odoo, as expected. All 17 O2 tasks are flagged by pylint-odoo at the line of the hit.
- The 24 messages of the kind unknown-option-value come from disable comments in the Odoo source that name symbols of older versions of the plugin; they do not enter the comparison.

The own checkers were not changed by this comparison. The rule is worded for any cursor that the code did not create, so the O1 checker reports commits that pylint-odoo, which matches fewer forms of the call, does not report. These 7 units are marked in the agreement report and are shown to the author when the O1 tasks are confirmed (Section 7, step 3). A later change of an own checker is handled by Section 4.

The .NET runtime document states no rule that meets the criteria; the standard takes part in the naming benchmark only.

The human ontologies of Studies 1 and 2 are extended by the author, without LLM assistance, with the new standards, the new naming kinds, and a construct kind for each non-naming rule (for example "error-macro call", "f-string", "test assertion").

### 1.3 Benchmarks

All tasks come from real code; no violation is injected.

Units and tasks. A unit is a function or method with 6 to 40 lines for B4 and B5 and 6 to 60 lines for B6, with no parse error inside it; for B5 in Python a class of 6 to 40 lines is also a unit, as in Study 1. For the field kinds of the .NET runtime and the private and protected members of Mozilla classes, the unit is the enclosing class or struct of 6 to 60 lines with no parse error. A task is one unit; at most three tasks per source file; the split into development and test parts uses the rule of Study 1 (SHA-256 of the UTF-8 path, mod 100 < 30 is development); tasks are drawn with the seed of Study 1.

Size. The target is 30 development and 70 test tasks for each (standard, benchmark) pair. A pool of fewer than 100 tasks is used whole. The strata (the kinds for B4 and B5, the rules for B6) receive equal shares; a stratum with too few candidates gives all it has, and the remainder goes to the other strata. A pair takes part in H1-S3 only if its test part holds at least 20 tasks; otherwise it is reported descriptively. This floor is set before any trial.

B4, real renames, Godot. Commits after the cutoff of Section 1.4 that add the prefix p_ or r_ to a parameter name or change p_ to r_. Candidates are found by comparing the identifiers removed and added in each file of a commit, and confirmed by checking that the old name is declared before the commit and absent from the unit after it, and that the new name is declared in the same unit after it. The task shows the unit as it was before the commit; the developer's name is kept for H4-S3. A unit in which several parameters are renamed is one task, and its target is the first renamed parameter in the order of declaration; the other renames stay in the code. A label that two or more units share before the commit (overloads) cannot be told apart after it, and those units are left out. At the pins there are 139 tasks from four commits: 115 from one commit that applied the project's naming tool across the repository, and 24 from commits by developers; 90 are input parameters (p_) and 49 are output parameters (r_). At most three per file leave 98, which is below 100, so the pool is used whole (Size above). Renames applied by a tool are marked and reported separately as a sensitivity analysis. No B4 task for the .NET runtime met the unit rule after the cutoff (the one convention commit found changes fields of a class of more than 60 lines), so B4 covers Godot only.

B5, real naming violations at the pinned commit: identifiers that fail a core naming rule of Section 1.2. A task is a unit with exactly one such identifier, and the prompt names it. The violations of a unit are counted over everything inside it, including the units nested in it; a unit with two or more violations is not a task, and none of its identifiers is. The counts below are units, at most three per file.

| Standard | Tasks (units, at most, before the author's confirmation) | Notes |
|---|---|---|
| .NET runtime | 511 | paths with a directory named Interop or a file whose name contains Interop are excluded; their names follow native interfaces |
| Mozilla | 643 | methods, and the private and protected members of classes (16 tasks); the 13 files whose first 1,500 bytes carry a generated marker are left out and listed, and the author confirms the list |
| Django | 154 | after the exemption of class-valued variables (Section 1.2) |
| Odoo | 19 | source only; below the size floor, so descriptive |
| Godot | 14 | counted before the unit rule, as violations; not used: below the 30 tasks set in advance for this benchmark |

The author removes the candidates that an external interface forces (for example the names of fields of a web service for Odoo, and for Mozilla the names of the STL style, of COM interfaces and of code imported from other projects) and confirms the list of files whose header marks them as generated, which the builder has already left out. Each removal carries a reason code, and the counts per code are reported, together with the counts of the candidates that the builder dropped (several violations in one unit, generated header, duplicate unit).

B6, real non-naming violations at the pinned commit: candidates found by the checkers of Section 1.2. A violation that lies in the signature of a C++ unit is not a task, because the signature of the unit stays unchanged (Section 2). A task has exactly one violation of the rule of its stratum outside the signature; a unit with two or more is not a task, and the prompt names the one line (Section 2). Every task is confirmed by the author before the freeze; the labels and the rejected candidates are kept. The counts below are for units of 6 to 60 lines with exactly one violation, at most three tasks per file.

| Standard | Rule | Tasks (at most, before confirmation) | Notes |
|---|---|---|---|
| Godot | G1 | 11 | reported for the pair only |
| Godot | G6 | 1,591 | |
| Mozilla | M2 | 1,299 | |
| Odoo | O1 | 68 | source only; hits that carry a comment are kept for the author to judge |
| Odoo | O2 | 17 | source only; units with a hit that carries a pylint disable comment are excluded; reported for the pair only |
| Django | J2 | 17 | reported for the pair only |
| Django | J3 | 333 | |

G1, O2 and J2 have fewer than 20 test tasks and are reported at the level of the pair, not of the rule. G1 was kept when 30 to 110 candidates had been counted; after the unit, signature and one-violation rules at most 11 tasks remain, and this is reported.

### 1.4 Leakage

The panel models were trained on public code that may include the pinned repositories. B4 uses only commits made after the cutoff recorded in the pins of Studies 1 and 2, which is later than the latest documented knowledge cutoff of the panel and keeps a margin. Qwen3.5-9B and DeepSeek V4.1-Flash have no documented knowledge cutoff, so their training-data dates are unknown; B4 is reported for each model so that an unusual result of one model can be seen, and the exact_match of those two models may be too high in every condition. B5 and B6 cannot be restricted in this way, because their violations are in code that exists at the pinned commit; for these, the age of the code of each task is reported, and the results are reported separately for code changed before and after the cutoff.

### 1.5 Models

The four panel models of Studies 1 and 2, and DeepSeek V4.1-Flash, a large open-weight model. All five are called through OpenRouter. GPT-6 Luna and Gemini 3.1 Flash-Lite keep their pins. Qwen3.5-9B and Gemma 4 26B, which Studies 1 and 2 served from a local server, are called as hosted deployments at bf16 with the provider locked and no fallback: Qwen3.5-9B with the pin of the second part of Study 2 (DeepInfra, thinking off), and Gemma 4 26B from CoreWeave with thinking off, the entry gemma4 of the pin file of Study 1 with the output limit raised from 2,048 to 8,192 tokens. Study 1 did not run its main trials on this deployment. DeepSeek V4.1-Flash is called through a route that is locked to its own provider, with thinking mode turned off by the request parameter reasoning effort none, an output limit of 8,192 tokens and no temperature. The alias of this model moves between checkpoints at the provider, so the pin records a dated checkpoint name and the model field of every response is recorded and compared with it, and any response with another value is counted and reported with the results. The pin is in models/model_pins_s3.json. The canary and drift rules of HYPOTHESES_v2 Section 2.1 apply to all five models.

## 2. Conditions and metrics

Conditions as in Study 2: none; fulldoc (all pinned documents of the standard); section (the passages of the section of the document that states the rules of the task's family: naming for B4 and B5, the section of the rule for B6); TF-IDF, BM25 and dense; selection with the human ontology and the kind from metadata; selection with the kind inferred from the code. The last is run on B4 and B5 only: the construct kind of a B6 task is given by what the line named in the task contains, so inferring it would measure nothing, and Study 2 built no such inference. No setting of a condition is changed from Study 2. For a Godot parameter, the kind label from metadata is taken from the prefix of the developer's new name.

Output: for naming tasks, a new name for the identifier. For non-naming tasks, the whole rewritten unit in one code block; the first block counts, and no block fails. The signature of the unit stays unchanged. The prompt names the line that violates the rule and asks for a fix; the model does not search for the violation. The wording is checked against the prompt of Study 1 when the prompts are written.

Primary metric core_ok_s3: for a naming task, the proposed name passes every core naming rule for its kind. For a non-naming task, the rewritten unit parses (no parse error that the original unit did not have), no longer violates the rule of the task, violates no other rule of Section 1.2 that the original unit did not violate (the other non-naming rules of the same standard, and for Django and Odoo the core naming rules that can occur inside the unit: for Django classes, functions, methods, variables and fields, for Odoo the parameters of nested functions), and keeps its signature; a message that the rule requires (the argument of the _MSG macro, the message of assertRaisesMessage) is not empty. Unparseable output fails. Secondary: exact_match with the developer's name (B4), the size of the change (lines of the diff against the original unit), tokens and cost.

Trials: at most 1,920 per (pair, model): 8 conditions × (70 test tasks × 3 rounds + 30 development tasks × 1 round). For a B6 pair there are 7 conditions, so at most 1,680.

## 3. Hypotheses

| # | Hypothesis | Status |
|---|---|---|
| H1-S3 | For every (standard, benchmark) pair included by Section 3.2: selection > none in core_ok_s3 | confirmatory (the only one) |
| H2-S3 | selection is no more than 2 pp below fulldoc and below section, and higher than TF-IDF, BM25 and dense | secondary |
| H3-S3 | Applied to the repository, the outputs of selection pass the tests at least as often as those of none, within a margin of 5 pp (Django only) | secondary |
| H4-S3 | On the B4 renames made by developers, the name proposed under selection equals the developer's name more often than under none | descriptive (the pool is below the floor of Section 1.3) |
| H5-S3 | Inferring the kind from the code lowers core_ok_s3 by at most 5 pp relative to metadata (B4 and B5) | exploratory |

The gain of selection as a function of zero-shot compliance (H2 of Study 1) is reported for every pair as exploratory.

### 3.1 Decision criteria

Pairs that may enter H1-S3: B4 Godot; B5 .NET runtime, Mozilla and Django; B6 Godot, Mozilla, Odoo and Django. This gives at most 8 pairs × 5 models = 40 tests. The Odoo B5 pool is descriptive.

H1-S3: exact two-sided sign test on the task means of the three rounds, Holm-adjusted over all included pairs × five models, with a positive mean difference. With 40 tests, the smallest p must be below 0.05/40 = 0.00125, and an exact sign test then needs at least 11 tasks with a non-zero difference, all positive.
H2-S3 and H5-S3: 95% cluster-bootstrap intervals over source files, margins 2 pp and 5 pp; the verdict is given per cell and summarised as in HYPOTHESES_v2 Section 2.4. A result in the "clearly against" column is reported in the same way as a supported one.
H3-S3: as in Section 3.3. H4-S3: the share of exact matches is reported by condition and model, with counts, without a test.

### 3.2 Eligibility, decided before the freeze

A (standard, benchmark) pair is included in H1-S3 if its test part holds at least 20 tasks and the mean core_ok_s3 of condition none on its development tasks, over the five models, is below 90%. The decision is made on the development part before the freeze and is reported. The threshold, the metric and the benchmarks are not changed to reach eligibility. If no pair is included, H1-S3 is reported as not testable and the other hypotheses are still run.

### 3.3 Behaviour (H3-S3)

The test check is run on Django only, at the pinned commit with the SQLite backend. The tests that cover the lines of a unit are found with a coverage map built once at the pin, from one run of the Django test suite, on the confirmed task lists. The check is run on the tasks that have at least one covering test in the map and whose selected tests take at most 60 s in the map; the tasks left out are counted and reported by reason (no covering test, by kind; over the time cap). The rule and the cap were fixed after a trial of the map on the draft task lists (the map took about 8 minutes on two cores; 170 of 200 tasks had a covering test and 168 were within the cap). A naming output is applied with the rename tool of the study, which is published with the code and renames the identifier where it is a name of the same definition: a name inside a function in that function, a module-level function or class in its module, its imports, its uses and the modules that re-export it, and a class member in every definition and attribute access of the name in the repository (strings, comments and keyword arguments are not changed); a non-naming output replaces the unit. The selected tests are run before and after; a task passes when every test that passed before still passes, and an output that does not parse fails. Outputs that are the same for the same task are run once.
H3-S3 is judged per model by the lower limit of the 95% cluster-bootstrap interval (over source files) of the pass rate under selection minus the pass rate under none; the hypothesis is supported when the lower limit is above −5 pp. The pooled value over the models is descriptive. H3-S3 is not part of the Holm family of H1-S3. The margin was chosen after considering the sample size (at most 119 test tasks in the two Django pairs together on the draft lists, 57 for B5 and 62 for B6, so that 5 pp is about 6 tasks), and the full interval is reported so that a reader can compare it with another margin.

## 4. Rules that apply in every case

- HYPOTHESES_v2 Section 3 applies.
- The development round is the pilot. It checks that the procedure runs and decides eligibility; it does not tune a condition.
- Defects found in the development round may be fixed before the freeze. If a fix changes a task set, a core, a checker, a prompt or an ontology, the development round is repeated in full, both rounds are reported, and eligibility is decided on the repeated round.
- Nothing from Studies 1 and 2 is rerun or rescored.
- The ontologies, cores, checkers, benchmarks and pins of Study 3 are new files; no file frozen in Studies 1 and 2 is changed.

## 5. Analysis plan

As HYPOTHESES_v2 Section 4. The unit is the task (mean of core_ok_s3 over three rounds), paired with none on the same task; the cluster bootstrap resamples source files with the resamples and the seed of Study 1. Reported next to the results:

- the pool and task counts by standard, benchmark, kind and rule, the candidates that the builders dropped, by reason code (several violations in one unit, generated header, duplicate unit, exemption by rule), and the share of candidates the author rejected when confirming, by reason code;
- for Mozilla B5, the results by group of directories (dom/media, dom/xslt, parser/html and accessible/windows, which hold 57% of the pool before confirmation, against all others), as a sensitivity analysis;
- the age of the code of each task (Section 1.4);
- B4 for each model, with and without the commit that was applied by a tool;
- the counts at the pins of Mozilla and Django next to the counts first made at a later commit of each repository;
- trials that ended at the output limit, and the checkpoint field of the DeepSeek responses with the count of responses that differ from the pin;
- for H3-S3, the tests that were selected for each task, the outputs that were run, the tasks left out with the reason, and the results of the controls that use no model output (unit unchanged, body replaced by a raise, new name = old name + a suffix, only the definition renamed) with the tasks that failed and why.

## 6. Limitations

- The design of Study 3 was chosen after the results of Studies 1 and 2 and after an editorial assessment of them. The non-naming rules were chosen after counting candidate violations in the code, before any trial; this is a researcher degree of freedom and is reported.
- The Mozilla and Django pins were chosen after the pools had been counted at a later commit. The Mozilla field kind and the unit sizes of B4 and B5 were fixed after the counts were seen, and so was the exemption of class-valued variables for Django (it removed 76 of the 263 B5 candidates when these were counted as violations).
- One author wrote the human ontologies, made the decisions on the cores and the checkers, and confirmed the B6 tasks; no second person checked this work independently.
- The violations of G6 and M2 are in older code that the projects still accept; their documents state these rules for new code.
- In B6 for Godot and Mozilla a rewrite is not checked against the naming core, because the identifiers of that core are in the signature, which stays unchanged.
- A B6 task has exactly one violation of its rule; the functions in which a rule is violated more than once are not tasks.
- A B5 task is a unit with exactly one core naming violation. This thins the field kinds: 98% of the public-field candidates of the .NET runtime (1,347 of 1,378), 87% of its instance-field candidates (1,081 of 1,239) and 88% of the candidates for the private and protected members of Mozilla classes (118 of 134) are in a class or struct with more than one violation and are not tasks. The rule was fixed after these counts were seen. The alternative, one task per unit with its first violation, would give 881 (.NET runtime), 675 (Mozilla), 167 (Django) and 22 (Odoo) tasks at three per file; those pools are kept.
- B5 and B6 cannot be restricted to code written after the knowledge cutoff of the models.
- Godot has no B5 benchmark (14 tasks), the .NET runtime has no B4 benchmark, and the Odoo B5 pool is too small for a test. G1, O2 and J2 are reported for the pair only.
- Real convention renames are rare: B4 covers one standard, and more than four fifths of its tasks (115 of 139) come from one commit that applied a tool across the repository; the renames made by developers (24 tasks, 15 at the cap of three per file, 14 of these in the test part) are too few for a test of H4-S3, and 21 of the 24 come from one commit that changes p_ to r_ in script classes.
- In B4, 31 units in overloaded labels are left out because the unit after the commit cannot be told apart, and in a unit with several renamed parameters only the first is the target; the choice of the first rename was made after the counts were seen, and the alternative (only units with one rename: 93 tasks, 76 at the cap) is kept.
- The rename tool of H3-S3 was written for the study; no rename tool of the language was tried. It does not resolve types, so a class member is renamed wherever its name is a member or an attribute (a member of the standard library with the same name is renamed too), and it does not change strings, so a test that compares a name as a string or a call through `getattr` fails after a rename. On the draft lists the rename control (new name = old name + a suffix) passed in 75 of 82 tasks; 6 of the 7 failures are of this kind and one is the limit of the tool. A variable of a class or module body is not supported.
- The behaviour check covers Django only; it covers 2 of the 8 pairs. It covers only tasks that tests on the SQLite backend reach: on the draft lists 30 of 200 tasks have no covering test (PostgreSQL 11, GIS 9, code that runs only at import 4, Oracle 1, browser 1, other 4) and 2 more are over the time cap, so the tasks left out are not a random part of the pool. The map is not exact for lines whose value is cached by the first test that runs: two builds of the map gave a different attribution for 20 of 15,990 tests.
- The O1 checker is broader than pylint-odoo: 7 of the 69 one-hit O1 units of the pool (7 of the 68 selected tasks) are commits through forms of the call that pylint-odoo does not report. O2 and the other O1 units agree with pylint-odoo in every case except one line of another message kind.
- In B6 the selection condition shows the registered text of the rule of the construct kind, which has no severity, check or example, while the section condition and the retrieval conditions show passages of the standard, which may include examples; the comparisons of H2-S3 for B6 therefore partly compare a short rule text with passages. The human ontologies of the five standards hold no example nodes.
- Five standards in three languages; one to two non-naming rules per standard, and none for the .NET runtime.
- At the pinned commit, Godot enforces the casing of parameters and the prefix p_ with clang-tidy; the Godot naming tasks therefore test only the choice of r_, and the prefix tasks of Study 2 concern a rule that the project's own tool can apply.
- The Mozilla scan covers 15 directories, not the whole repository. It skips files that their name marks as generated; the B5 builder also leaves out the 13 files whose first 1,500 bytes carry a generated marker, lists them, and the author confirmed the list. Ten of the 13 are generated files (the header says that the file is generated and is not to be edited); three are hand-written files whose comments contain a word of the marker (accessible/base/IDSet.h, dom/bindings/DOMJSClass.h and xpcom/string/nsStringIterator.h), and their 4 candidates are left out with the rest.
- The B5 candidates of Mozilla are concentrated: four directories hold 57% of the pool before confirmation, mostly older code, code in the style of another project, or COM interfaces. The results are reported by group of directories.
- Qwen3.5-9B and Gemma 4 26B are served as hosted bf16 deployments, not as the 8-bit and 4-bit local models of Studies 1 and 2; the hosted deployments state no weight revision and can change, so their results are not directly comparable with the local runs of Studies 1 and 2.
- The panel has one large model (DeepSeek V4.1-Flash), whose checkpoint can change at the provider and whose knowledge cutoff is not documented; no model from the highest tier of a closed provider is tested.
- The vectors of the dense condition were computed on a CPU with the GGUF file and llama.cpp build of the embedding pin, not on the GPU machine used in the earlier studies, so small numerical differences in the vectors cannot be ruled out.
- The standards and repositories are public, so training-data leakage remains an alternative explanation.

## 7. Procedure

1. Record this file in version control before the freeze. The first plan was to do so before the benchmarks were confirmed; this was not done, and the first commit was made after the confirmation and after the development rounds.
2. Pin the documents, repositories and model endpoints; write the cores, the exemption files, the checkers and the ontology extensions; build B4 to B6 and the development and test parts.
3. The author confirms the B5 and B6 tasks and the B4 list; the labels and rejected candidates are kept. A task that the author removes carries one of five reason codes (external interface, extractor misread, generated file, duplicate unit, not a violation) and is not replaced; the size of each pair after confirmation is reported. Validate the benchmarks with the checkers (0 errors) and build the Django coverage map of Section 3.3 on the confirmed lists.
4. Run the development round for all conditions and models; decide eligibility (Section 3.2).
5. Freeze each (standard, benchmark, model, condition family) as in Studies 1 and 2.
6. Canary before the first test trial of each model; test runs with the frozen files; canary after the last test trial; apply the drift criteria.
7. Score, run H3-S3 on Django, and analyse. Analyses added after seeing the data are written as an ADDENDUM before they are scored.
8. Evidence kept: the frozen files and their ledgers, runs/, the pins, the Study 3 ontologies, cores and benchmarks, the author's confirmation labels, and this file.
