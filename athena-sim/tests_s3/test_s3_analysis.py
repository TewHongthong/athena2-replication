#!/usr/bin/env python3
"""The Study 3 analysis (analyse_study3.py) on synthetic trials.

  python3 -m unittest discover -s tests_s3       (from the athena-sim folder)
"""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.dirname(HERE)
sys.path.insert(0, SIM)

import analyse_study3 as A  # noqa: E402

B = 200   # bootstrap resamples in the tests


def trial(pair, unit, cond, pin, rep=0, ok=True, split="test", task="rename", ts="2026-01-01T00:00:00+00:00",
          error=None, file=None, path=None, stratum=None, injection=None, exact=None, finish="stop", model=None,
          reasons=None, hit=None, suggested=None):
    r = {"key": f"{pair}|{task}|{unit}|{cond}|{pin}|{rep}", "ts": ts, "pack": pair, "pair": pair, "task": task,
         "unit_id": unit, "split": split, "snippet_id": unit, "condition": cond, "backend": pin,
         "repeat": rep, "error": error, "pin": pin, "stratum": stratum or ("input_parameter" if task == "rename" else "G6"),
         "prompt_tokens": 100, "completion_tokens": 20, "cost_usd": 0.001, "finish": finish,
         "model": model or f"served-{pin}", "provider": "prov", "system_fingerprint": None,
         "retrieval": {"n_items": 1} if hit is None else {"n_items": 1, "core_hit": hit}}
    if file is not None:
        r["file"] = file
    if path is not None:
        r["path"] = path
    if injection is not None:
        r["injection"] = injection
    m = {"parse_ok": True, METRIC: bool(ok)}
    if task == "rename":
        m["suggested"] = suggested or ("p_x" if ok else "x")
        m["exact_match"] = bool(ok if exact is None else exact)
    else:
        m["reasons"] = reasons if reasons is not None else ([] if ok else ["rule_remains"])
        m["unchanged"] = not ok
    r["metrics"] = None if error else m
    return r


METRIC = A.METRIC


def write_run(root, name, trials, pin=None, no_oracle=False, ontology="human"):
    d = os.path.join(root, name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "config.json"), "w", encoding="utf-8") as f:
        json.dump({"run_id": name, "args": {"model_pin": pin, "no_oracle": no_oracle, "ontology_variant": ontology,
                                            "pack": trials[0]["pack"] if trials else None}}, f)
    with open(os.path.join(d, "trials.jsonl"), "w", encoding="utf-8") as f:
        for t in trials:
            f.write(json.dumps(t) + "\n")
    return d


def grid(pair, pin, units, conds_ok, split="test", reps=3, task="rename", **kw):
    """conds_ok: {condition: set of unit indexes that pass in every round, or a callable(unit_index, rep) -> bool}."""
    out = []
    for cond, spec in conds_ok.items():
        for i in range(units):
            for rep in range(reps):
                ok = spec(i, rep) if callable(spec) else (i in spec)
                out.append(trial(pair, f"{pair}-{split}-{i:03d}", cond, pin, rep, ok, split, task,
                                 file=kw.get("file", f"repo:f{i % 7}") if task == "rename" else None,
                                 path=f"d/f{i % 7}.py" if task != "rename" else f"d/f{i % 7}.cpp",
                                 **{k: v for k, v in kw.items() if k != "file"}))
    return out


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def analyse(self, trials, **kw):
        d = write_run(self.tmp, "run", trials, pin=None)
        recs, runs, err = A.read_runs([d])
        kw.setdefault("b", B)
        kw.setdefault("pins_path", None)
        return A.analyse(recs, runs, err, **kw)


class TestRecords(Base):
    def test_duplicates_errors_corrupt_and_family(self):
        t1 = trial("godot-b4", "u1", "none", "luna", ts="2026-01-01T00:00:01+00:00", ok=False)
        t2 = trial("godot-b4", "u1", "none", "luna", ts="2026-01-01T00:00:09+00:00", ok=True)
        te = trial("godot-b4", "u2", "none", "luna", error="timeout")
        d = write_run(self.tmp, "a", [t2, t1, te], pin="luna")
        with open(os.path.join(d, "trials.jsonl"), "a", encoding="utf-8") as f:
            f.write("{not json\n\n")
        recs, runs, err = A.read_runs([d])
        self.assertEqual(len(recs), 1)
        self.assertFalse(A.metrics(recs[0])[METRIC])                  # the first by time stamp
        self.assertEqual(recs[0]["pin"], "luna")
        self.assertEqual(err, [te["key"]])
        self.assertEqual((runs[0]["corrupt"], runs[0]["duplicates_not_used"], runs[0]["error_records"]), (1, 1, 1))
        recs, _runs, _err = A.read_runs([d], keep="last")
        self.assertTrue(A.metrics(recs[0])[METRIC])
        with self.assertRaises(ValueError):
            A.read_runs([d], keep="middle")

    def test_infer_family_gets_its_own_condition(self):
        meta = write_run(self.tmp, "m", [trial("godot-b4", "u1", "graph", "luna")], pin="luna")
        inf = write_run(self.tmp, "i", [trial("godot-b4", "u1", "graph", "luna")], pin="luna", no_oracle=True)
        recs, runs, _err = A.read_runs([meta, inf])
        self.assertEqual(sorted(r["condition"] for r in recs), ["graph", "graph[infer]"])
        self.assertEqual({r["family"] for r in recs}, {"meta", "infer"})

    def test_other_ontology_is_refused(self):
        d = write_run(self.tmp, "x", [trial("godot-b4", "u1", "none", "luna")], ontology="llm")
        with self.assertRaises(ValueError):
            A.read_runs([d])

    def test_index_uses_both_task_kinds_and_clusters_by_file_then_path(self):
        rn = trial("godot-b4", "u1", "none", "luna", file="repo:a.cpp", path="a.cpp")
        rw = trial("odoo-b6", "u2", "none", "luna", task="rewrite", path="addons/x.py")
        none = trial("odoo-b6", "u3", "none", "luna", task="rewrite", path="addons/y.py")
        none["metrics"] = {"parse_ok": True}                       # no core_ok_s3: not counted
        idx, clusters = A.build_index([dict(r, pin="luna") for r in (rn, rw, none)])
        self.assertEqual(set(idx), {("test", "godot-b4", "luna", "none"), ("test", "odoo-b6", "luna", "none")})
        self.assertEqual(clusters[("godot-b4", "u1")], "repo:a.cpp")
        self.assertEqual(clusters[("odoo-b6", "u2")], "addons/x.py")
        self.assertNotIn(("odoo-b6", "u3"), clusters)


class TestEligibilityAndH1(Base):
    def data(self, pair, n_test, dev_ok, pins=("luna", "gemini31fl"), task="rename", sel_wins=True):
        out = []
        for pin in pins:
            # dev: none passes the first `dev_ok` of 20 dev tasks
            out += grid(pair, pin, 20, {"none": set(range(dev_ok))}, split="dev", reps=1, task=task)
            ok_none = set(range(n_test // 2))
            ok_sel = set(range(n_test)) if sel_wins else ok_none
            out += grid(pair, pin, n_test, {"none": ok_none, "graph": ok_sel}, task=task)
        return out

    def test_rule_threshold_floor_and_descriptive(self):
        tr = (self.data("godot-b6", 20, 17, task="rewrite")          # 85% < 90%: in
              + self.data("mozilla-b6", 20, 18, task="rewrite")      # exactly 90%: not below, out
              + self.data("django-b6", 19, 10, task="rewrite")       # 19 test tasks: out
              + self.data("odoo-b5", 30, 10)                         # descriptive: out
              + [t for t in self.data("dotnet-b5", 30, 10) if t["split"] == "test"])   # no dev data
        res = self.analyse(tr, pairs=A.PAIRS)
        e = {x["pair"]: x for x in res["eligibility"]}
        self.assertTrue(e["godot-b6"]["included"])
        self.assertAlmostEqual(e["godot-b6"]["value"], 0.85)
        self.assertFalse(e["mozilla-b6"]["included"])
        self.assertIn("not below", e["mozilla-b6"]["reasons"][0])
        self.assertIn("19 test tasks", " ".join(e["django-b6"]["reasons"]))
        self.assertIn("descriptive pair", e["odoo-b5"]["reasons"])
        self.assertIn("no dev data", e["dotnet-b5"]["reasons"])
        self.assertEqual(res["included"], ["godot-b6"])
        self.assertEqual({r["pack"] for r in res["h1"]["rows"]}, {"godot-b6"})
        # pairs outside H1 are described, not tested
        self.assertIn("mozilla-b6", {r["pack"] for r in res["descriptive"]})
        self.assertNotIn("godot-b6", {r["pack"] for r in res["descriptive"]})

    def test_h1_holm_and_minimum_tasks(self):
        tr = self.data("godot-b6", 14, 10, task="rewrite")
        res = self.analyse(tr, pairs=("godot-b6",), min_test=10, models=["luna", "gemini31fl"])
        h = res["h1"]
        self.assertEqual((h["tests"], h["expected_tests"], h["missing_cells"]), (2, 2, []))
        for r in h["rows"]:
            self.assertEqual((r["up"], r["down"], r["tie"]), (7, 0, 7))   # tasks 0..6 pass in both, 7..13 gained
            self.assertAlmostEqual(r["p"], 2 / 2 ** 7)
            self.assertAlmostEqual(r["p_holm"], 2 * 2 / 2 ** 7)
            self.assertTrue(r["supports"])
        self.assertEqual(h["supporting"], 2)
        self.assertEqual(res["h1_status"], "testable")

    def test_h1_cells_without_data_stay_in_the_family(self):
        # five panel models are registered, two have data: the missing three count as p = 1 in the Holm family
        res = self.analyse(self.data("godot-b6", 14, 10, task="rewrite"), pairs=("godot-b6",), min_test=10)
        h = res["h1"]
        self.assertEqual((h["tests"], h["expected_tests"], len(h["missing_cells"])), (2, 5, 3))
        for r in h["rows"]:
            self.assertAlmostEqual(r["p_holm"], 5 * 2 / 2 ** 7)          # 0.078: no longer below 0.05
            self.assertFalse(r["supports"])
        self.assertEqual(h["supporting"], 0)
        self.assertIn("a cell without data counts as p = 1", A.render(res))

    def test_minimum_tasks_for_the_registered_family(self):
        self.assertEqual(A.min_tasks_all_positive(40), 11)             # HYPOTHESES Section 3.1
        self.assertEqual(A.min_tasks_all_positive(1), 6)
        self.assertIsNone(A.min_tasks_all_positive(0))

    def test_not_testable_when_nothing_is_eligible(self):
        res = self.analyse(self.data("godot-b6", 20, 19, task="rewrite"), pairs=("godot-b6",))
        self.assertEqual(res["h1_status"], "not_testable")
        self.assertEqual(res["h1"]["rows"], [])
        self.assertIn("not testable", A.render(res))

    def test_included_override_is_reported(self):
        res = self.analyse(self.data("godot-b6", 20, 19, task="rewrite"), pairs=("godot-b6",), included=["godot-b6"])
        self.assertEqual(res["included"], ["godot-b6"])
        e = res["eligibility"][0]
        self.assertTrue(e["included"])
        self.assertFalse(e["included_by_rule"])
        self.assertIn("--included", A.render(res))

    def test_no_data_at_all(self):
        res = self.analyse([], pairs=A.PAIRS)
        self.assertEqual(res["h1_status"], "no_dev_data")
        self.assertIn("cannot be assessed", A.render(res))


class TestH2AndH5(Base):
    def test_cells_summary_and_infer(self):
        pair = "godot-b6"
        tr = []
        n = 10
        for pin in ("luna", "gemini31fl"):
            same = set(range(5))
            win = set(range(n))
            tr += grid(pair, pin, n, {"none": set(), "fulldoc": same, "section": same, "chunk": set(), "bm25": set(),
                                      "dense": set(), "graph": same | ({5, 6, 7, 8, 9} if pin == "luna" else set())},
                       task="rewrite")
        # luna: selection passes all 10 tasks, fulldoc and section 5, the retrieval conditions none;
        # gemini: selection equals fulldoc and section (5) and beats retrieval on only 5 tasks
        inf = write_run(self.tmp, "inf", grid(pair, "luna", n, {"graph": set(range(2))}, task="rewrite"),
                        pin="luna", no_oracle=True)
        d = write_run(self.tmp, "run", tr, pin=None)
        recs, runs, err = A.read_runs([d, inf])
        res = A.analyse(recs, runs, err, pairs=(pair,), included=[pair], b=B, pins_path=None)
        h = res["h2"]
        cells = {c["model"]: c for c in h["cells"]}
        self.assertEqual(cells["luna"]["fulldoc"], "non-inferior")
        self.assertEqual(cells["luna"]["section"], "non-inferior")
        self.assertTrue(cells["luna"]["higher_than_all_retrieval"])
        self.assertEqual(cells["luna"]["cell"], "supported")
        self.assertEqual(cells["gemini31fl"]["cell"], "inconclusive")   # 5 tasks better than retrieval: not enough
        self.assertEqual(h["summary"], "inconclusive")
        # H5: infer (2 of 10) vs meta (10 of 10) for luna: 80 pp below, margin 5 pp
        rows = res["h5"]["rows"]
        self.assertEqual(len(rows), 1)
        self.assertAlmostEqual(rows[0]["mean_diff_pp"], -80.0)
        self.assertEqual(rows[0]["cell"], "clearly against")
        self.assertEqual(res["h5"]["summary"], "not supported")

    def test_inferior_to_fulldoc_is_clearly_against(self):
        pair = "godot-b6"
        tr = grid(pair, "luna", 10, {"none": set(), "fulldoc": set(range(10)), "section": set(range(10)),
                                     "graph": set(range(5))}, task="rewrite")
        res = self.analyse(tr, pairs=(pair,), included=[pair])
        self.assertEqual(res["h2"]["cells"][0]["cell"], "clearly against")
        self.assertEqual(res["h2"]["summary"], "not supported")
        self.assertEqual(res["h2"]["summary_included"], "not supported")

    def test_no_infer_data(self):
        res = self.analyse(grid("godot-b6", "luna", 10, {"none": set(), "graph": {1}}, task="rewrite"),
                           pairs=("godot-b6",), included=["godot-b6"])
        self.assertEqual(res["h5"]["rows"], [])
        self.assertIn("No infer trials", A.render(res))


class TestReports(Base):
    def test_b4_exact_match_by_origin(self):
        pair = "godot-b4"
        tr = []
        for pin in ("luna",):
            for i in range(8):
                origin = "developer" if i < 3 else "tool"
                for cond, wins in (("none", {0, 3, 4}), ("graph", {0, 1, 3, 4, 5})):
                    for rep in range(3):
                        tr.append(trial(pair, f"u{i}", cond, pin, rep, ok=i in wins, file=f"f{i}", injection=origin,
                                        exact=(i in wins)))
        res = self.analyse(tr, pairs=(pair,), included=[pair])
        b4 = res["b4"]
        self.assertEqual(b4["units_by_group"], {"all": 8, "developer": 3, "tool": 5})
        ex = {(e["condition"], e["group"]): e for e in b4["exact"]}
        self.assertAlmostEqual(ex[("none", "all")]["exact_match"], 3 / 8)
        self.assertAlmostEqual(ex[("graph", "developer")]["exact_match"], 2 / 3)
        self.assertAlmostEqual(ex[("graph", "tool")]["exact_match"], 3 / 5)
        org = {(o["group"], o["model"]): o for o in b4["origin"]}
        self.assertEqual((org[("developer", "luna")]["units"], org[("developer", "luna")]["up"]), (3, 1))
        self.assertEqual((org[("tool", "luna")]["units"], org[("tool", "luna")]["up"]), (5, 1))

    def test_mozilla_groups_and_pair_level_only_rules(self):
        tr = []
        paths = ["dom/media/a.cpp", "parser/html/b.cpp", "layout/c.cpp", "widget/d.cpp"]
        for i, p in enumerate(paths):
            for cond, ok in (("none", False), ("graph", i % 2 == 0)):
                tr.append(trial("mozilla-b5", f"m{i}", cond, "luna", ok=ok, file=f"firefox:{p}", path=p))
        for i, rule in enumerate(("G1", "G6", "G6")):
            for cond, ok in (("none", False), ("graph", True)):
                tr.append(trial("godot-b6", f"g{i}", cond, "luna", ok=ok, task="rewrite", path=f"x{i}.cpp", stratum=rule))
        res = self.analyse(tr, pairs=("mozilla-b5", "godot-b6"), included=[])
        mg = res["mozilla_groups"]
        self.assertEqual(mg["groups"], {"four directories": 2, "all others": 2})
        by = {r["group"]: r for r in mg["rows"]}
        self.assertEqual(by["four directories"]["up"], 1)               # dom/media wins, parser/html does not
        self.assertEqual(by["all others"]["up"], 1)                     # layout wins, widget does not
        st = {(r["pack"], r["stratum"]): r for r in res["strata"]}
        self.assertTrue(st[("godot-b6", "G1")]["pair_level_only"])
        self.assertIsNone(st[("godot-b6", "G1")]["graph"])
        self.assertFalse(st[("godot-b6", "G6")]["pair_level_only"])
        self.assertEqual(st[("godot-b6", "G6")]["graph"], 1.0)
        self.assertIn("pair level only", A.render(res))

    def test_cells_reasons_coverage_and_limit(self):
        tr = []
        for i in range(4):
            tr.append(trial("odoo-b6", f"o{i}", "none", "luna", ok=False, task="rewrite", path="a.py", stratum="O1",
                            finish="length" if i == 0 else "stop", reasons=["rule_remains", "new_violation:O2"]))
            if i < 3:
                tr.append(trial("odoo-b6", f"o{i}", "graph", "luna", ok=True, task="rewrite", path="a.py", stratum="O1",
                                hit=True))
        res = self.analyse(tr, pairs=("odoo-b6",), included=[])
        cells = {(c["model"], c["condition"]): c for c in res["cells"]}
        self.assertEqual(cells[("luna", "none")]["at_limit"], 1)
        self.assertEqual(cells[("luna", "graph")]["retrieval_hit"], 1.0)
        self.assertAlmostEqual(cells[("luna", "none")]["cost_usd"], 0.004)
        self.assertEqual(res["coverage"], [{"pack": "odoo-b6", "model": "luna", "condition": "graph", "tasks": 3, "of": 4}])
        rs = {r["condition"]: r for r in res["reasons"]}
        self.assertEqual(rs["none"]["reasons"], {"new_violation": 4, "rule_remains": 4})
        self.assertEqual(rs["none"]["unchanged"], 4)

    def test_identity_check_and_dropped_counts(self):
        pins = os.path.join(self.tmp, "pins.json")
        with open(pins, "w", encoding="utf-8") as f:
            json.dump({"models": {"deepseek41f_s3": {"identity": {"dated_snapshot": "ds-1214"}},
                                  "luna": {"identity": {"dated_snapshot": None}}}}, f)
        tr = [trial("godot-b4", f"u{i}", "none", "deepseek41f_s3", model="ds-1214" if i < 3 else "ds-1017") for i in range(5)]
        tr += [trial("godot-b4", "u0", "none", "luna", model="gpt-6-luna")]
        dd = os.path.join(self.tmp, "out_b4")
        os.makedirs(dd)
        with open(os.path.join(dd, "godot-b4_dropped.tsv"), "w", encoding="utf-8") as f:
            f.write("commit\tpath\told_name\tnew_name\treason\tnote\n" + "a\tp\to\tn\toverloaded_label\t\n" * 3
                    + "a\tp\to\tn\tother\t\n")
        res = self.analyse(tr, pairs=("godot-b4",), included=[], pins_path=pins, dropped_dirs=[dd])
        ids = {r["model"]: r for r in res["identity"]["models"]}
        self.assertEqual((ids["deepseek41f_s3"]["trials"], ids["deepseek41f_s3"]["different"]), (5, 2))
        self.assertIsNone(ids["luna"]["different"])
        self.assertEqual(res["dropped"], [{"pack": "godot-b4", "source": "out_b4", "reason": "other", "candidates": 1},
                                          {"pack": "godot-b4", "source": "out_b4", "reason": "overloaded_label",
                                           "candidates": 3}])
        text = A.render(res)
        self.assertIn("ds-1214", text)
        self.assertIn("overloaded_label", text)
        with self.assertRaises(ValueError):
            A.dropped_counts([os.path.join(self.tmp, "missing")])

    def test_drift_flags_a_changed_identity_and_a_McNemar_difference(self):
        units = 12
        before = [trial("godot-b4", f"u{i}", "none", "luna", split="dev", ok=True, ts="2026-01-01T00:00:00+00:00")
                  for i in range(units)]
        after = [trial("godot-b4", f"u{i}", "none", "luna", split="dev", ok=i >= 10, ts="2026-02-01T00:00:00+00:00")
                 for i in range(units)]
        before += [trial("godot-b4", f"u{i}", "none", "gemini31fl", split="dev", ok=True) for i in range(units)]
        after += [trial("godot-b4", f"u{i}", "none", "gemini31fl", split="dev", ok=True, ts="2026-02-01T00:00:00+00:00")
                  for i in range(units)]
        cb = write_run(self.tmp, "s3canary_before_luna", before, pin=None)
        ca = write_run(self.tmp, "s3canary_after_luna", after, pin=None)
        main = [trial("godot-b4", "t1", "none", "luna", ts="2026-03-01T00:00:00+00:00", model="served-luna-v2"),
                trial("godot-b4", "t1", "graph", "luna", ts="2026-03-01T00:00:01+00:00", model="served-luna-v2")]
        res = A.analyse(main, [], [], pairs=("godot-b4",), included=["godot-b4"], b=B, pins_path=None,
                        canary=A.read_canary([cb, ca]))
        d = {r["model"]: r for r in res["drift"]["models"]}
        self.assertEqual((d["luna"]["down"], d["luna"]["up"]), (10, 0))
        self.assertLess(d["luna"]["mcnemar_p"], 0.05)
        self.assertTrue(d["luna"]["flagged"])
        self.assertFalse(d["gemini31fl"]["flagged"])
        self.assertEqual(res["drift"]["flagged"], ["luna"])
        self.assertIsNotNone(res["sensitivity"])
        self.assertEqual(res["sensitivity"]["without"], ["luna"])
        self.assertTrue(d["luna"]["identity_changed"])
        self.assertFalse(d["gemini31fl"]["identity_changed"])

    def test_canary_folder_names_are_checked(self):
        d = write_run(self.tmp, "plain", [trial("godot-b4", "u", "none", "luna")], pin="luna")
        with self.assertRaises(ValueError):
            A.read_canary([d])


class TestCli(Base):
    def test_end_to_end_report_and_json(self):
        pair = "godot-b6"
        tr = []
        for pin in ("luna", "gemini31fl"):
            tr += grid(pair, pin, 20, {"none": set(range(10))}, split="dev", reps=1, task="rewrite")
            tr += grid(pair, pin, 20, {"none": set(range(8)), "graph": set(range(18)), "fulldoc": set(range(15)),
                                       "section": set(range(15)), "chunk": set(range(9)), "bm25": set(range(9)),
                                       "dense": set(range(9))}, task="rewrite")
        d = write_run(self.tmp, "s3run", tr, pin=None)
        out, js = os.path.join(self.tmp, "r.md"), os.path.join(self.tmp, "r.json")
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = A.main([d, "--pairs", pair, "--bootstrap", "100", "--pins", os.path.join(self.tmp, "none.json"),
                           "--out", out, "--json", js])
        self.assertEqual(code, 0)
        with open(out, encoding="utf-8") as f:
            text = f.read()
        for head in ("# Study 3 analysis", "## Eligibility for H1-S3", "## H1-S3 (confirmatory)", "## H2-S3",
                     "## H5-S3 (exploratory)", "## Tasks by pair and stratum", "## Results by condition"):
            self.assertIn(head, text)
        with open(js, encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["included"], [pair])
        self.assertEqual(data["h1"]["tests"], 2)
        self.assertEqual(data["settings"]["bootstrap_seed"], A.C.BOOT_SEED)
        self.assertNotIn("**Comparisons on the", text)
        # a missing folder and a dev check
        with redirect_stdout(io.StringIO()):
            self.assertEqual(A.main([os.path.join(self.tmp, "nope")]), 2)
            self.assertEqual(A.main([d, "--pairs", pair, "--bootstrap", "50", "--compare-split", "dev", "--included", pair,
                                     "--pins", os.path.join(self.tmp, "none.json")]), 0)

    def test_models_filter(self):
        pair = "godot-b6"
        tr = []
        for pin in ("luna", "gemini31fl"):
            tr += grid(pair, pin, 12, {"none": set(), "graph": set(range(12))}, task="rewrite")
        res = self.analyse(tr, pairs=(pair,), included=[pair], models=["luna"])
        self.assertEqual({r["model"] for r in res["h1"]["rows"]}, {"luna"})
        with self.assertRaises(ValueError):
            self.analyse(tr, pairs=(pair,), models=["nothing"])


if __name__ == "__main__":
    unittest.main()
