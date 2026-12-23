#!/usr/bin/env python3
"""Tests of the Study 3 runner (athena3.py, athena_s3/*) on synthetic packs and benchmarks, with no model call.

  python3 -m unittest discover -s tests_s3          (from the athena-sim folder)

The tests that run the checkers of the non-naming rules need s3_rules.py (the folder s3_checkers, or $ATHENA_S3_CHECKERS) and
the curation package (athena-corpus/curation, or $ATHENA_CURATION); they are skipped when either is missing.
"""
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.dirname(HERE)
sys.path.insert(0, SIM)

import athena3  # noqa: E402  (installs the Study 3 parts)
from athena import evaluate as EV  # noqa: E402
from athena import prompts as P1  # noqa: E402
from athena_s3 import packs, report, retrieval, task  # noqa: E402
import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("make_pack_s3", os.path.join(SIM, "tools", "make_pack_s3.py"))
make_pack_s3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(make_pack_s3)

try:
    task.rules_module()
    HAVE_RULES = True
except Exception:              # no s3_rules.py or no curation package
    HAVE_RULES = False

ONTOLOGY = {
    "directed": True, "multigraph": False,
    "graph": {"name": "Test ontology for Study 3", "version": "3.0", "schemaRef": "ontology_schema.md"},
    "nodes": [
        {"id": "cpp", "type": "Language", "name": "C++", "fileExtensions": [".cpp"], "defaultStandardId": "mozilla"},
        {"id": "method", "type": "IdentifierKind", "name": "Method", "applicableLanguages": ["cpp"]},
        {"id": "mozilla", "type": "Standard", "name": "Test C++ style", "publisher": "x", "url": "https://example.org",
         "retrievedDate": "2026-12-21", "scopeLanguages": ["cpp"]},
        {"id": "MOZ-METHOD-CASE", "type": "NamingRule", "casing": "PascalCase", "prefix": None, "suffix": None,
         "minLength": None, "maxLength": None, "forbiddenPatterns": [], "description": "Method names use UpperCamelCase.",
         "rationale": None, "severity": "MUST", "sourceStandardId": "mozilla", "sourceSection": "Methods"},
        {"id": "error_check_macro", "type": "ConstructKind", "name": "Error check macro",
         "definition": "A macro invocation matching NS_ENSURE_*.", "applicableLanguages": ["cpp"]},
        {"id": "M2", "type": "CodeRule", "description": "NS_ENSURE_* is not used; use NS_WARN_IF and an early return",
         "constructKind": "error_check_macro", "sourceStandardId": "mozilla"},
    ],
    "links": [
        {"source": "MOZ-METHOD-CASE", "target": "cpp", "relation": "APPLIES_TO"},
        {"source": "MOZ-METHOD-CASE", "target": "method", "relation": "APPLIES_TO"},
        {"source": "MOZ-METHOD-CASE", "target": "mozilla", "relation": "DEFINED_IN"},
        {"source": "M2", "target": "cpp", "relation": "APPLIES_TO"},
        {"source": "M2", "target": "error_check_macro", "relation": "APPLIES_TO"},
        {"source": "M2", "target": "mozilla", "relation": "DEFINED_IN"},
    ],
}
CORE = {"schema": 1, "core": {"cpp": {"method": ["MOZ-METHOD-CASE"]}}, "excluded": {}}
DOC = """# Test C++ style

## Methods and functions

Method names use UpperCamelCase.

## Error handling

Do not use NS_ENSURE_* macros.

Report failures with NS_WARN_IF and return early.

## Layout

Lines are at most 80 columns wide.
"""
SECTION_MAP = {"schema": 1, "naming": {"documents": ["style"]},
               "rules": {"M2": {"document": "style", "headings": ["Test C++ style > Error handling"]}}}

M2_CODE = "nsresult A::F() {\n  NS_ENSURE_SUCCESS(rv, rv);\n  return NS_OK;\n}\n"
M2_FIXED = "nsresult A::F() {\n  if (NS_WARN_IF(NS_FAILED(rv))) {\n    return rv;\n  }\n  return NS_OK;\n}\n"
B5_CODE = "nsresult A::doThing(int aX) {\n  return NS_OK;\n}\n"


def sha(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def task_line(pair, i, split, code, **kw):
    sh = sha(code)
    t = {"task_id": f"{pair}-{sh[:10]}-{i:06x}", "pair": pair, "benchmark": pair.split("-")[1].upper(),
         "standard_id": "mozilla", "language": "cpp", "split": split, "rank": i, "stratum": kw.pop("stratum"),
         "path": "a/b.cpp", "file": "firefox:a/b.cpp", "unit_start": 10, "unit_end": 10 + code.count("\n"),
         "unit_lines": code.count("\n"), "unit_kind": "function", "unit_sha256": sh, "code": code}
    t.update(kw)
    return json.dumps(t)


def write_bench(root):
    b6 = [task_line("mozilla-b6", 1, "dev", M2_CODE, stratum="M2", task="rewrite", rule="M2", hit_sub="NS_ENSURE_SUCCESS",
                    scope="src", line=2, line_text="  NS_ENSURE_SUCCESS(rv, rv);"),
          task_line("mozilla-b6", 2, "dev", M2_CODE.replace("rv", "res"), stratum="M2", task="rewrite", rule="M2",
                    hit_sub="NS_ENSURE_SUCCESS", scope="src", line=2, line_text="  NS_ENSURE_SUCCESS(res, res);"),
          task_line("mozilla-b6", 3, "test", M2_CODE.replace("rv", "st"), stratum="M2", task="rewrite", rule="M2",
                    hit_sub="NS_ENSURE_SUCCESS", scope="src", line=2, line_text="  NS_ENSURE_SUCCESS(st, st);")]
    b5 = [task_line("mozilla-b5", 1, "dev", B5_CODE, stratum="method", task="rename", kind="method", name="doThing",
                    label="method A::doThing", line=1, line_text="nsresult A::doThing(int aX) {"),
          task_line("mozilla-b5", 2, "test", B5_CODE.replace("doThing", "other_thing"), stratum="method", task="rename",
                    kind="method", name="other_thing", label="method A::other_thing", line=1,
                    line_text="nsresult A::other_thing(int aX) {")]
    for pair, lines in (("mozilla-b6", b6), ("mozilla-b5", b5)):
        os.makedirs(os.path.join(root, pair))
        with open(os.path.join(root, pair, "tasks.jsonl"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")


def write_pack(root, tmp):
    src = os.path.join(tmp, "src")
    os.makedirs(src)
    paths = {}
    for name, data in (("onto.json", ONTOLOGY), ("core.json", CORE), ("secmap.json", SECTION_MAP)):
        paths[name] = os.path.join(src, name)
        with open(paths[name], "w", encoding="utf-8") as f:
            json.dump(data, f)
    paths["doc"] = os.path.join(src, "style.md")
    with open(paths["doc"], "w", encoding="utf-8", newline="\n") as f:
        f.write(DOC)
    rc = make_pack_s3.main(["--standard", "mozilla", "--ontology", paths["onto.json"], "--core", paths["core.json"],
                            "--section-map", paths["secmap.json"], "--doc", "style", paths["doc"], "md", "Test C++ style",
                            "--out", root])
    assert rc == 0


class Env(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="s3test-")
        self.packs_root, self.bench = os.path.join(self.tmp, "packs"), os.path.join(self.tmp, "bench")
        os.makedirs(self.bench)
        with redirect_stdout(io.StringIO()):
            write_pack(self.packs_root, self.tmp)
        write_bench(self.bench)
        self._env = {k: os.environ.get(k) for k in (packs.PACKS_ENV, packs.BENCH_ENV)}
        os.environ[packs.PACKS_ENV], os.environ[packs.BENCH_ENV] = self.packs_root, self.bench

    def tearDown(self):
        for k, v in self._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(self.tmp, ignore_errors=True)

    def cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                rc = athena3.main(list(argv))
            except SystemExit as e:
                rc = e.code
        return rc, out.getvalue(), err.getvalue()

    def trials(self, run_dir):
        with open(os.path.join(run_dir, "trials.jsonl"), encoding="utf-8") as f:
            return [json.loads(x) for x in f if x.strip()]


class Parsing(unittest.TestCase):
    def test_first_complete_block_is_the_code(self):
        p = task.parse_rewrite("Reasoning: I applied M2.\n```cpp\nint f() {\n  return 1;\n}\n```\n")
        self.assertTrue(p.ok)
        self.assertEqual(p.data["code"], "int f() {\n  return 1;\n}\n")
        self.assertEqual(p.data["reasoning"], "I applied M2.")

    def test_think_block_and_crlf(self):
        p = task.parse_rewrite("<think>```x```</think>Reasoning: r\r\n```python\r\ndef f():\r\n    pass\r\n```")
        self.assertTrue(p.ok)
        self.assertEqual(p.data["code"], "def f():\n    pass\n")

    def test_failures(self):
        for text, why in (("no code here", "no code block"), ("Reasoning: x\n```cpp\nint f() {\n", "code block is not closed"),
                          ("Reasoning: x\n```cpp\n\n```", "empty code block"), ("", "no code block")):
            p = task.parse_rewrite(text)
            self.assertFalse(p.ok)
            self.assertEqual(p.errors, [why], text)

    def test_two_blocks_the_first_wins(self):
        p = task.parse_rewrite("```cpp\nint a;\n```\nand\n```cpp\nint b;\n```")
        self.assertEqual(p.data["code"], "int a;\n")

    def test_tilde_fence_and_longer_fence(self):
        p = task.parse_rewrite("````cpp\nint a = 1;\n```\n````\n")
        self.assertEqual(p.data["code"], "int a = 1;\n```\n")
        self.assertEqual(task.parse_rewrite("~~~\nint a;\n~~~").data["code"], "int a;\n")

    def test_rename_answers_use_the_study1_parser(self):
        text = 'Reasoning: x\nFINAL ANSWER:\n{"original_name": "a", "suggested_name": "B", "rule_ids_applied": [], "reasoning": "r"}'
        self.assertEqual(task.parse_completion("rename", text).data["suggested_name"], "B")


class Prompts(unittest.TestCase):
    def test_rename_prompt_is_the_study1_prompt(self):
        a = task.build_prompt("rename", language="cpp", kind="method", name="doThing", code="x", context="ctx")
        b = P1.build_prompt("rename", language="cpp", kind="method", name="doThing", code="x", context="ctx")
        self.assertEqual(a, b)

    def test_rewrite_prompt(self):
        a = task.build_prompt("rewrite", language="cpp", kind="", name="", code="CODE", context="CTX", line=2,
                              line_text="  NS_ENSURE_SUCCESS(rv, rv);")
        self.assertIn("at line 2 of the code: `NS_ENSURE_SUCCESS(rv, rv);`", a)
        self.assertIn("CODING STANDARD\nCTX\n", a)
        self.assertIn("```cpp\nCODE\n```", a)
        self.assertIn("ONE code block", a)

    def test_the_naming_pattern_is_that_of_study2(self):
        from athena_s2 import retrieval as R2
        self.assertEqual(retrieval.NAMING_RE.pattern, R2.NAMING_RE.pattern)
        self.assertEqual(retrieval.NAMING_RE.flags, R2.NAMING_RE.flags)


class PackAndRetrieval(Env):
    def test_units_and_split(self):
        pk = packs.load_pack("mozilla-b6")
        us = pk.units()
        self.assertEqual([(u.split, u.rule_id, u.kind, u.line) for u in us],
                         [("dev", "M2", "error_check_macro", 2)] * 2 + [("test", "M2", "error_check_macro", 2)])
        self.assertEqual(us[0].name, "NS_ENSURE_SUCCESS(rv, rv);")
        pk5 = packs.load_pack("mozilla-b5")
        u = pk5.units()[0]
        self.assertEqual((u.kind, u.name, u.rule_id, u.injected, u.original), ("method", "doThing", "MOZ-METHOD-CASE", "doThing", ""))

    def test_a_task_of_another_pair_is_refused(self):
        shutil.copy(os.path.join(self.bench, "mozilla-b5", "tasks.jsonl"), os.path.join(self.bench, "mozilla-b6", "tasks.jsonl"))
        with self.assertRaises(packs.PackError):
            packs.load_pack("mozilla-b6").units()

    def test_document_is_checked_against_its_pin(self):
        path = os.path.join(self.packs_root, "mozilla-s3", "documents", "style.md")
        with open(path, "a", encoding="utf-8") as f:
            f.write("\nchanged\n")
        with self.assertRaises(packs.PackError):
            packs.load_pack("mozilla-b6").documents()

    def test_fingerprint_changes_with_each_part(self):
        base = packs.load_pack("mozilla-b6").fingerprint()
        self.assertEqual(base["benchmark"], "B6")
        with open(os.path.join(self.bench, "mozilla-b6", "tasks.jsonl"), "a", encoding="utf-8") as f:
            f.write("\n")
        self.assertNotEqual(base["tasks_sha256"], packs.load_pack("mozilla-b6").fingerprint()["tasks_sha256"])
        sm = os.path.join(self.packs_root, "mozilla-s3", "section_map.json")
        with open(sm, "a", encoding="utf-8") as f:
            f.write("\n")
        self.assertNotEqual(base["section_map_sha256"], packs.load_pack("mozilla-b6").fingerprint()["section_map_sha256"])

    def retriever(self, pair):
        return retrieval.RetrieverS3(packs.load_pack(pair), chunk_k=3, top_k=None, n_examples=2, embedder=None)

    def test_section_rewrite_takes_the_rule_section_only(self):
        pk = packs.load_pack("mozilla-b6")
        u = pk.units()[0]
        ctx = self.retriever("mozilla-b6").context("section", task="rewrite", standard_id="mozilla", language="cpp",
                                                   kind=u.kind, name=u.name, code=u.code, rule_id=u.rule_id)
        self.assertEqual(ctx.meta["n_items"], 2)
        self.assertIn("NS_WARN_IF", ctx.text)
        self.assertNotIn("UpperCamelCase", ctx.text)
        self.assertNotIn("80 columns", ctx.text)

    def test_section_naming_takes_the_passages_about_naming(self):
        ctx = self.retriever("mozilla-b5").context("section", task="rename", standard_id="mozilla", language="cpp",
                                                   kind="method", name="doThing", code=B5_CODE)
        self.assertIn("UpperCamelCase", ctx.text)
        self.assertNotIn("NS_WARN_IF", ctx.text)

    def test_section_naming_can_be_limited_to_headings(self):
        sm = os.path.join(self.packs_root, "mozilla-s3", "section_map.json")
        with open(sm, "w", encoding="utf-8") as f:
            json.dump({"naming": {"documents": ["style"], "headings": ["Test C++ style > Methods and functions"]},
                       "rules": {}}, f)
        ctx = self.retriever("mozilla-b5").context("section", task="rename", standard_id="mozilla", language="cpp",
                                                   kind="method", name="doThing", code=B5_CODE)
        self.assertIn("UpperCamelCase", ctx.text)
        self.assertEqual(ctx.meta["n_items"], 1)
        with open(sm, "w", encoding="utf-8") as f:
            json.dump({"naming": {"documents": ["style"], "headings": ["Test C++ style > Layout"]}, "rules": {}}, f)
        ctx = self.retriever("mozilla-b5").context("section", task="rename", standard_id="mozilla", language="cpp",
                                                   kind="method", name="doThing", code=B5_CODE)
        self.assertEqual(ctx.meta["n_items"], 0)
        self.assertNotIn("UpperCamelCase", ctx.text)

    def test_naming_headings_that_match_nothing_are_an_error(self):
        sm = os.path.join(self.packs_root, "mozilla-s3", "section_map.json")
        with open(sm, "w", encoding="utf-8") as f:
            json.dump({"naming": {"documents": ["style"], "headings": ["Nope"]}, "rules": {}}, f)
        with self.assertRaises(ValueError):
            self.retriever("mozilla-b5").context("section", task="rename", standard_id="mozilla", language="cpp",
                                                 kind="method", name="doThing", code=B5_CODE)

    def test_section_with_a_missing_heading_is_an_error(self):
        sm = os.path.join(self.packs_root, "mozilla-s3", "section_map.json")
        with open(sm, "w", encoding="utf-8") as f:
            json.dump({"naming": {"documents": ["style"]}, "rules": {"M2": {"document": "style", "headings": ["Nope"]}}}, f)
        with self.assertRaises(ValueError):
            self.retriever("mozilla-b6").context("section", task="rewrite", standard_id="mozilla", language="cpp",
                                                 kind="error_check_macro", name="x", code="x", rule_id="M2")

    def test_graph_rewrite_shows_the_code_rule(self):
        u = packs.load_pack("mozilla-b6").units()[0]
        ctx = self.retriever("mozilla-b6").context("graph", task="rewrite", standard_id="mozilla", language="cpp",
                                                   kind=u.kind, name=u.name, code=u.code, rule_id=u.rule_id)
        self.assertEqual(ctx.meta["retrieved_ids"], ["M2"])
        self.assertIn("M2: NS_ENSURE_* is not used", ctx.text)

    def test_graph_naming_is_study1(self):
        ctx = self.retriever("mozilla-b5").context("graph", task="rename", standard_id="mozilla", language="cpp",
                                                   kind="method", name="doThing", code=B5_CODE)
        self.assertEqual(ctx.meta["retrieved_ids"], ["MOZ-METHOD-CASE"])
        self.assertIn("[MUST] MOZ-METHOD-CASE", ctx.text)

    def test_lexical_conditions_and_fulldoc_use_the_whole_document(self):
        u = packs.load_pack("mozilla-b6").units()[0]
        r = self.retriever("mozilla-b6")
        for cond in ("none", "fulldoc", "chunk", "bm25"):
            ctx = r.context(cond, task="rewrite", standard_id="mozilla", language="cpp", kind=u.kind, name=u.name,
                            code=u.code, rule_id=u.rule_id)
            self.assertTrue(ctx.text, cond)
        full = r.context("fulldoc", task="rewrite", standard_id="mozilla", language="cpp", kind="k", name="n", code="c")
        self.assertIn("80 columns", full.text)


class Runs(Env):
    ARGS = ["--backend", "mock:echo", "--split", "all", "--conditions", "none,fulldoc,section,chunk,bm25,graph"]

    def run_cli(self, pair, extra=(), backend=None):
        out = os.path.join(self.tmp, "runs")
        args = ["run", "--pack", pair, *self.ARGS, "--out", out, "--run-id", "r1", *extra]
        if backend:
            args[args.index("--backend") + 1] = backend
        rc, so, se = self.cli(*args)
        return rc, so, se, os.path.join(out, "r1")

    def test_a_task_carries_the_standard_id_of_the_ontology_node(self):
        path = os.path.join(self.bench, "mozilla-b6", "tasks.jsonl")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text.replace('"standard_id": "mozilla"', '"standard_id": "mozilla-repo"'))
        self.assertEqual({u.standard_id for u in packs.load_pack("mozilla-b6").units()}, {"mozilla"})
        out = os.path.join(self.tmp, "runs")
        rc, _, se = self.cli("run", "--pack", "mozilla-b6", "--backend", "mock:echo", "--split", "all",
                             "--conditions", "graph", "--out", out, "--run-id", "sid")
        self.assertEqual(rc, 0, se)
        for tr in self.trials(os.path.join(out, "sid")):
            self.assertEqual(tr["retrieval"]["n_items"], 1)
            self.assertTrue(tr["retrieval"]["hit"])

    def test_task_is_taken_from_the_pack(self):
        rc, _, se = self.cli("run", "--pack", "mozilla-b6", "--task", "rename", "--backend", "mock:echo")
        self.assertEqual(rc, 2)
        self.assertIn("holds rewrite tasks", se)

    def test_other_packs_are_not_choices(self):
        rc, _, se = self.cli("run", "--pack", "godot-s2", "--backend", "mock:echo")
        self.assertEqual(rc, 2)

    def test_no_oracle_is_refused_for_a_rewrite_pair(self):
        rc, _, se = self.cli("run", "--pack", "mozilla-b6", "--backend", "mock:echo", "--split", "all",
                             "--conditions", "graph", "--no-oracle", "--out", os.path.join(self.tmp, "runs"),
                             "--run-id", "nb6")
        self.assertEqual(rc, 2)
        self.assertIn("construct kind", se)

    @unittest.skipUnless(HAVE_RULES, "s3_rules.py or the curation package not found")
    def test_no_oracle_infers_the_kind_of_a_naming_task(self):
        rc, _, se, run = self.run_cli("mozilla-b5", ["--conditions", "graph", "--no-oracle"])
        self.assertEqual(rc, 0, se)
        ts = self.trials(run)
        self.assertEqual(len(ts), 2)
        for t in ts:
            self.assertIsNone(t["error"], t)
            self.assertEqual(t["kind"], "method")                       # the label of the benchmark is kept
            self.assertIn(t["kind_status"], ("ok", "ambiguous"), t)
            self.assertIn(f"{t['kind_used']}", t["prompt"])             # the inferred kind is the one shown
        with open(os.path.join(run, "config.json"), encoding="utf-8") as f:
            cfg = json.load(f)
        self.assertTrue(cfg["args"]["no_oracle"])
        self.assertIn("kind_infer_s2.py", cfg["oracle_free"]["curation_sha256"])

    def test_naming_run_with_the_mock_fixers(self):
        for mode, expect in (("mock:echo", False), ("mock:autofix", True), ("mock:oracle", True)):
            rc, so, se, _ = self.run_cli("mozilla-b5", backend=mode, extra=["--run-id", "r1" + mode[5:]])
            self.assertEqual(rc, 0, se)
            run = os.path.join(self.tmp, "runs", "r1" + mode[5:])
            ts = self.trials(run)
            self.assertEqual(len(ts), 2 * 6)
            for t in ts:
                self.assertIsNone(t["error"], t)
                m = t["metrics"]
                self.assertEqual(m["core_ok_s3"], expect, (mode, m))
                self.assertIsNone(m["exact_match"])
                self.assertEqual((t["pair"], t["benchmark"], t["stratum"]), ("mozilla-b5", "B5", "method"))
            g = [t for t in ts if t["condition"] == "graph"][0]
            self.assertTrue(g["retrieval"]["core_hit"])
            self.assertTrue(os.path.exists(os.path.join(run, "summary.md")))

    @unittest.skipUnless(HAVE_RULES, "s3_rules.py or the curation package not found")
    def test_rewrite_run_with_echo_fails_every_task(self):
        rc, so, se, run = self.run_cli("mozilla-b6")
        self.assertEqual(rc, 0, se)
        ts = self.trials(run)
        self.assertEqual(len(ts), 3 * 6)
        for t in ts:
            self.assertIsNone(t["error"], t)
            m = t["metrics"]
            self.assertTrue(m["parse_ok"])
            self.assertFalse(m["core_ok_s3"])
            self.assertEqual(m["reasons"], ["rule_remains"])
            self.assertTrue(m["unchanged"])
            self.assertEqual((t["rule"], t["construct_kind"], t["unit_scope"], t["unit_sha256"] == sha(
                t["prompt"].split("CODE\n```cpp\n")[1].split("\n```")[0] + "\n")), ("M2", "error_check_macro", "src", True))
        g = [t for t in ts if t["condition"] == "graph"][0]
        self.assertTrue(g["retrieval"]["hit"])
        with open(os.path.join(run, "summary.md"), encoding="utf-8") as f:
            md = f.read()
        self.assertIn("rule remains", md)
        self.assertIn("core_ok_s3 [95% CI]", md)

    @unittest.skipUnless(HAVE_RULES, "s3_rules.py or the curation package not found")
    def test_replayed_fix_passes_and_a_broken_answer_fails(self):
        pk = packs.load_pack("mozilla-b6")
        u0, u1 = pk.units("cpp")[:2]
        replay = os.path.join(self.tmp, "answers.jsonl")
        with open(replay, "w", encoding="utf-8") as f:
            f.write(json.dumps({"unit_id": u0.unit_id, "response": "Reasoning: M2.\n```cpp\n" + M2_FIXED + "```"}) + "\n")
            f.write(json.dumps({"unit_id": u1.unit_id, "response": "Reasoning: M2.\n```cpp\nnsresult A::F() {\n  if (x\n"
                                "```"}) + "\n")
        out = os.path.join(self.tmp, "runs")
        rc, so, se = self.cli("run", "--pack", "mozilla-b6", "--backend", f"replay:{replay}", "--split", "dev",
                              "--conditions", "none", "--out", out, "--run-id", "rp")
        self.assertEqual(rc, 0, se)
        by = {t["unit_id"]: t for t in self.trials(os.path.join(out, "rp"))}
        self.assertTrue(by[u0.unit_id]["metrics"]["core_ok_s3"], by[u0.unit_id]["metrics"])
        self.assertFalse(by[u1.unit_id]["metrics"]["core_ok_s3"])
        self.assertIn("parse_error", by[u1.unit_id]["metrics"]["reasons"])

    def test_an_answer_without_code_is_a_failed_parse_not_an_error(self):
        pk = packs.load_pack("mozilla-b6")
        u0 = pk.units()[0]
        replay = os.path.join(self.tmp, "answers.jsonl")
        with open(replay, "w", encoding="utf-8") as f:
            for u in pk.units():
                f.write(json.dumps({"unit_id": u.unit_id, "response": "I cannot do that."}) + "\n")
        out = os.path.join(self.tmp, "runs")
        rc, _, se = self.cli("run", "--pack", "mozilla-b6", "--backend", f"replay:{replay}", "--split", "dev",
                             "--conditions", "none", "--out", out, "--run-id", "nc")
        self.assertEqual(rc, 0, se)
        for t in self.trials(os.path.join(out, "nc")):
            self.assertIsNone(t["error"])
            self.assertEqual(t["metrics"]["reasons"], ["no_code"])
            self.assertFalse(t["metrics"]["core_ok_s3"])

    def test_test_split_needs_a_freeze_for_a_real_model_and_the_freeze_covers_the_tasks(self):
        replay = os.path.join(self.tmp, "answers.jsonl")
        open(replay, "w").close()
        rc, _, se = self.cli("run", "--pack", "mozilla-b5", "--backend", f"replay:{replay}", "--split", "test",
                             "--conditions", "none", "--out", os.path.join(self.tmp, "runs"))
        self.assertEqual(rc, 2)
        self.assertIn("frozen", se)

    @unittest.skipUnless(HAVE_RULES, "s3_rules.py or the curation package not found")
    def test_freeze_records_and_verifies_the_study3_parts(self):
        fz = os.path.join(self.tmp, "frozen.json")
        replay = os.path.join(self.tmp, "answers.jsonl")
        pk = packs.load_pack("mozilla-b6")
        with open(replay, "w", encoding="utf-8") as f:
            for u in pk.units():
                f.write(json.dumps({"unit_id": u.unit_id, "response": "Reasoning: M2.\n```cpp\n" + M2_FIXED + "```"}) + "\n")
        opts = ["--pack", "mozilla-b6", "--backend", f"replay:{replay}", "--conditions", "none,section"]
        rc, so, se = self.cli("freeze", *opts, "--out-file", fz)
        self.assertEqual(rc, 0, se)
        with open(fz, encoding="utf-8") as f:
            fp = json.load(f)
        for k in ("harness_s3_version", "hypotheses_s3_sha256", "checkers_sha256", "checker_curation_sha256"):
            self.assertIn(k, fp)
        self.assertEqual(fp["settings"]["task"], "rewrite")
        self.assertIn("athena_s3/task.py", fp["code_sha256"])
        self.assertIn("athena3.py", fp["code_sha256"])
        self.assertEqual(fp["pack"]["benchmark"], "B6")
        out = os.path.join(self.tmp, "runs")
        rc, so, se = self.cli("run", *opts, "--split", "test", "--frozen", fz, "--out", out, "--run-id", "t1")
        self.assertEqual(rc, 0, se)
        # a change of the section table after the freeze is refused
        sm = os.path.join(self.packs_root, "mozilla-s3", "section_map.json")
        with open(sm, "a", encoding="utf-8") as f:
            f.write("\n")
        rc, so, se = self.cli("run", *opts, "--split", "test", "--frozen", fz, "--out", out, "--run-id", "t2")
        self.assertEqual(rc, 2)
        self.assertIn("section_map_sha256", se)

    def test_report_baseline_and_csv(self):
        rc, so, se, run = self.run_cli("mozilla-b5", backend="mock:autofix")
        self.assertEqual(rc, 0, se)
        rc, so, se = self.cli("report", run, "--baseline", "none")
        self.assertEqual(rc, 0, se)
        self.assertIn("Paired against `none`", so)
        self.assertTrue(os.path.exists(os.path.join(run, "trials.csv")))


class Grading(unittest.TestCase):
    @unittest.skipUnless(HAVE_RULES, "s3_rules.py or the curation package not found")
    def test_metric_fields(self):
        class U:                    # the fields grade_rewrite reads
            rule_id, scope, code = "M2", "src", M2_CODE

        class Pk:
            def exemptions(self):
                return None
        ok = task.grade_rewrite(U, task.parse_rewrite("```cpp\n" + M2_FIXED + "```"), Pk())
        self.assertTrue(ok["core_ok_s3"])
        self.assertEqual(ok["reasons"], [])
        self.assertFalse(ok["unchanged"])
        self.assertGreater(ok["lines_changed"], 0)
        bad = task.grade_rewrite(U, task.parse_rewrite("```cpp\n" + M2_CODE.replace("rv", "x") + "```"), Pk())
        self.assertIn("rule_remains", bad["reasons"])
        self.assertFalse(bad["core_ok_s3"])
        self.assertTrue(bad["rule_remains"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
