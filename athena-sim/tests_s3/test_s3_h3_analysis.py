#!/usr/bin/env python3
"""The H3-S3 analysis (analyse_h3_s3.py) on synthetic trials, jobs and results.

  python3 -m unittest discover -s tests_s3       (from the athena-sim folder)
"""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from collections import defaultdict
from contextlib import redirect_stderr, redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.dirname(HERE)
sys.path.insert(0, SIM)

import analyse_h3_s3 as H  # noqa: E402
import analyse_study3 as A  # noqa: E402

B = 300          # bootstrap resamples in the tests
MODELS = ("luna", "gemini31fl")
REPS = 3


def tasks_of(split="test", n5=12, n6=12):
    """Task ids with a source file; a B5 and a B6 task share a file when their numbers are equal modulo 6."""
    out = []
    for i in range(1, n5 + 1):
        out.append((f"django-b5:{split}:{i}", "django-b5", f"django:f{i % 6}.py"))
    for i in range(1, n6 + 1):
        out.append((f"django-b6:{split}:{i}", "django-b6", f"django:f{i % 6}.py"))
    return out


def trial(tid, pair, file, model, cond, rep, split="test", core_ok=True, ts="2026-01-01T00:00:00+00:00"):
    return {"key": f"{tid}|{model}|{cond}|{rep}", "ts": ts, "pack": pair, "pair": pair, "unit_id": tid, "split": split,
            "task": "rename" if pair.endswith("b5") else "rewrite", "condition": cond, "backend": model, "pin": model,
            "repeat": rep, "error": None, "file": file, "unit_sha256": f"sha-{tid}",
            "metrics": {"parse_ok": True, A.METRIC: core_ok}}


class World:
    """Trials of every model, condition and round for a list of tasks, with a job per distinct output and a result
    per job. `outcome(tid, model, cond, rep)` returns the result string of that trial's output; trials with the same
    (tid, result, model) share a job when `share` is set (identical outputs run once)."""

    def __init__(self, root, outcome, split="test", tasks=None, models=MODELS, share=False, family_no_oracle=False,
                 left_out=(), skip_jobs=(), skip_results=()):
        self.root = root
        self.tasks = tasks or tasks_of(split)
        self.split = split
        self.trials, self.jobs, self.results = [], defaultdict(list), {}
        for tid, pair, file in self.tasks:
            for m in models:
                for cond in H.CONDS:
                    for rep in range(REPS):
                        t = trial(tid, pair, file, m, cond, rep, split)
                        self.trials.append(t)
                        if tid in left_out:
                            continue
                        res = outcome(tid, m, cond, rep)
                        key = f"{m}|{res}" if share else f"{m}|{cond}|{rep}"
                        if tid in skip_jobs:
                            continue
                        self.jobs[(tid, key)].append(t["key"])
                        if tid not in skip_results:
                            self.results[(tid, key)] = {"task": tid, "key": key, "kind": "x", "result": res,
                                                        "failing": [{"test": f"t.{tid}", "status": "fail"}] if res == "fail" else []}
        self.left_out = {t: "no_covering_test" for t in left_out}
        self.dirs = []
        for m in models:
            d = os.path.join(root, f"run_{m}")
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, "config.json"), "w", encoding="utf-8") as f:
                json.dump({"args": {"model_pin": m, "no_oracle": family_no_oracle, "ontology_variant": "human"}}, f)
            with open(os.path.join(d, "trials.jsonl"), "w", encoding="utf-8") as f:
                for t in self.trials:
                    if t["pin"] == m:
                        f.write(json.dumps(t) + "\n")
            self.dirs.append(d)
        self.dir = self.dirs[0]
        self.jobs_path = os.path.join(root, "jobs.jsonl")
        with open(self.jobs_path, "w", encoding="utf-8") as f:
            for (tid, key), ks in sorted(self.jobs.items()):
                f.write(json.dumps({"task": tid, "key": key, "kind": "x", "trials": ks, "control": None}) + "\n")
        self.results_path = os.path.join(root, "results.jsonl")
        with open(self.results_path, "w", encoding="utf-8") as f:
            for r in self.results.values():
                f.write(json.dumps(r) + "\n")
        self.tasks_path = os.path.join(root, "tasks.json")
        with open(self.tasks_path, "w", encoding="utf-8") as f:
            json.dump({"eligible": len(self.tasks) - len(left_out), "left_out": self.left_out, "time_cap": 60.0}, f)
        self.sel_path = os.path.join(root, "sel.tsv")
        with open(self.sel_path, "w", encoding="utf-8") as f:
            f.write("pair\tside\trank\tunit_sha256\n")
            for tid, pair, _file in self.tasks:
                _p, side, rank = tid.split(":")
                f.write(f"{pair}\t{side}\t{rank}\tsha-{tid}\n")

    def run(self, **kw):
        kw.setdefault("split", self.split)
        kw.setdefault("b", B)
        return H.run(self.dirs, [self.jobs_path], [self.results_path], tasks=[self.tasks_path], selection=[self.sel_path], **kw)


class Base(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)


class TestStatistics(Base):
    def outcome_a(self, tid, m, cond, rep):
        """none passes everywhere; selection fails the tasks whose number is divisible by 4 in every round (luna) and
        by 6 (the other model); one B6 task of luna is 'unchanged' in selection."""
        n = int(tid.rsplit(":", 1)[1])
        if cond == "none":
            return "pass"
        if m == "luna" and n % 4 == 0:
            return "fail" if rep != 1 else "apply_error"
        if m != "luna" and n % 6 == 0:
            return "timeout"
        if m == "luna" and tid == "django-b6:test:1":
            return "unchanged"
        return "pass"

    def test_difference_matches_plain_computation(self):
        w = World(self.root, self.outcome_a)
        res, md = w.run()
        self.assertTrue(res["complete"])
        by = {r["model"]: r for r in res["h3"]}
        self.assertEqual(set(by), set(MODELS))
        # luna: 24 tasks, tasks with n % 4 == 0 (3 per pair) fail: 6 of 24 fail under selection, none passes all
        self.assertAlmostEqual(by["luna"]["none"], 1.0)
        self.assertAlmostEqual(by["luna"]["selection"], 18 / 24)
        self.assertAlmostEqual(by["luna"]["mean_diff_pp"], -25.0)
        self.assertEqual((by["luna"]["up"], by["luna"]["down"], by["luna"]["tie"]), (0, 6, 18))
        # the other model: n % 6 == 0 -> 2 per pair -> 4 of 24
        self.assertAlmostEqual(by["gemini31fl"]["mean_diff_pp"], -100 * 4 / 24)
        for r in res["h3"]:
            self.assertEqual(r["units"], 24)
            self.assertLessEqual(r["ci_low_pp"], r["mean_diff_pp"])
            self.assertGreaterEqual(r["ci_high_pp"], r["mean_diff_pp"])
        self.assertIn("H3-S3", md)

    def test_clusters_are_files_across_the_two_pairs(self):
        w = World(self.root, self.outcome_a)
        res, _ = w.run()
        # 6 distinct files shared by the B5 and B6 tasks: the two pairs together have 6 clusters, each pair 6 too
        self.assertTrue(all(r["clusters"] == 6 for r in res["h3"]))
        self.assertTrue(all(r["clusters"] == 6 for r in res["by_pair"]))
        self.assertEqual({r["pack"] for r in res["by_pair"]}, {"django-b5", "django-b6"})

    def test_pooled_over_models_has_one_record_per_model_and_task(self):
        w = World(self.root, self.outcome_a)
        res, _ = w.run()
        p = res["pooled"][0]
        self.assertEqual(p["units"], 48)
        self.assertAlmostEqual(p["mean_diff_pp"], (-25.0 - 100 * 4 / 24) / 2)

    def test_unchanged_passes_and_other_results_fail(self):
        w = World(self.root, self.outcome_a)
        res, _ = w.run()
        rows = {(r["model"], r["condition"]): r for r in res["results"]}
        r = rows[("luna", "graph")]
        self.assertEqual(r["unchanged"], REPS)          # django-b6:test:1 in three rounds
        self.assertEqual(r["fail"], 6 * 2)               # 6 tasks x rounds 0 and 2
        self.assertEqual(r["apply_error"], 6)            # round 1
        self.assertEqual(r["trials"], 24 * REPS)
        self.assertEqual(rows[("gemini31fl", "graph")]["timeout"], 4 * REPS)

    def test_identical_outputs_run_once(self):
        w = World(self.root, self.outcome_a, share=True)
        res, _ = w.run()
        rows = {(r["model"], r["condition"]): r for r in res["results"]}
        # luna selection: per task the outputs are {pass}, or {fail, apply_error}, or {unchanged}: fewer jobs than trials
        self.assertLess(rows[("luna", "graph")]["outputs_run"], rows[("luna", "graph")]["trials"])
        by = {r["model"]: r for r in res["h3"]}
        self.assertAlmostEqual(by["luna"]["mean_diff_pp"], -25.0)

    def test_verdicts(self):
        def never_worse(tid, m, cond, rep):
            return "pass"

        def much_worse(tid, m, cond, rep):
            return "pass" if cond == "none" or int(tid.rsplit(":", 1)[1]) % 2 else "fail"

        w = World(self.root, never_worse)
        res, _ = w.run()
        self.assertEqual([r["cell"] for r in res["h3"]], ["supported", "supported"])
        self.assertEqual(res["summary"], "supported")
        self.assertEqual(res["supported"], 2)
        os.makedirs(os.path.join(self.root, "w2"))
        w = World(os.path.join(self.root, "w2"), much_worse)
        res, _ = w.run()
        self.assertEqual([r["cell"] for r in res["h3"]], ["clearly against", "clearly against"])
        self.assertEqual(res["summary"], "not supported")

    def test_margin_is_the_lower_limit_above_minus_5_pp(self):
        """The cell follows the limits of the interval, whatever the scenario: supported iff the lower limit is above
        -5 pp, clearly against iff the upper limit is below -5 pp, else inconclusive."""
        scenarios = {
            "one_worse": lambda tid, m, cond, rep: "fail" if (cond == "graph" and tid == "django-b5:test:3") else "pass",
            "two_files_worse": lambda tid, m, cond, rep: "fail" if (cond == "graph" and tid.endswith((":1", ":2"))) else "pass",
            "better": lambda tid, m, cond, rep: "pass" if cond == "graph" else ("fail" if tid.endswith(":4") else "pass"),
        }
        seen = set()
        for name, fn in scenarios.items():
            sub = os.path.join(self.root, name)
            os.makedirs(sub)
            res, _ = World(sub, fn).run()
            for r in res["h3"]:
                lo, hi = r["ci_low_pp"], r["ci_high_pp"]
                want = "supported" if lo > -5.0 else ("clearly against" if hi < -5.0 else "inconclusive")
                self.assertEqual(r["cell"], want, (name, r["model"], lo, hi))
                seen.add(r["cell"])
        self.assertIn("inconclusive", seen)
        self.assertIn("supported", seen)

    def test_same_seed_same_interval(self):
        w = World(self.root, self.outcome_a)
        a, _ = w.run()
        b, _ = w.run()
        self.assertEqual([(r["ci_low_pp"], r["ci_high_pp"]) for r in a["h3"]], [(r["ci_low_pp"], r["ci_high_pp"]) for r in b["h3"]])


class TestCompleteness(Base):
    def passing(self, tid, m, cond, rep):
        return "pass"

    def test_left_out_tasks_are_told_apart_from_missing_jobs(self):
        w = World(self.root, self.passing, left_out=("django-b5:test:2", "django-b6:test:5"))
        res, md = w.run()
        self.assertTrue(res["complete"])
        self.assertEqual(res["tasks_left_out_in_trials"], 2)
        self.assertEqual(res["tasks"]["left_out"], 2)
        self.assertEqual(res["tasks"]["by_reason"], {"no_covering_test": 2})
        self.assertEqual(res["tasks"]["per_pair"][0]["left_out"], {"no_covering_test": 1})
        by = {r["model"]: r for r in res["h3"]}
        self.assertEqual(by["luna"]["units"], 22)
        self.assertIn("Tasks left out", md)

    def test_trial_without_job_or_result_makes_the_report_incomplete(self):
        w = World(self.root, self.passing, skip_jobs=("django-b5:test:2",), skip_results=("django-b6:test:5",))
        res, md = w.run()
        self.assertFalse(res["complete"])
        c = {r["model"]: r for r in res["completeness"]}["luna"]
        self.assertEqual(c["no_job"], 2 * REPS)
        self.assertEqual(c["no_result"], 2 * REPS)
        self.assertIn("Not complete", md)

    def test_no_baseline_tasks_are_left_out_and_counted(self):
        def outcome(tid, m, cond, rep):
            return "no_baseline" if tid == "django-b6:test:7" else "pass"
        w = World(self.root, outcome)
        res, md = w.run()
        self.assertEqual(res["tasks_no_baseline"], 1)
        self.assertTrue(all(r["units"] == 23 for r in res["h3"]))
        self.assertIn("no_baseline", md)
        self.assertTrue(res["complete"])

    def test_tool_error_stops_the_analysis(self):
        def outcome(tid, m, cond, rep):
            return "tool_error" if tid == "django-b6:test:7" and rep == 0 else "pass"
        w = World(self.root, outcome)
        with self.assertRaises(ValueError) as cm:
            w.run()
        self.assertIn("tool_error", str(cm.exception))

    def test_unknown_result_stops_the_analysis(self):
        w = World(self.root, lambda t, m, c, r: "maybe")
        with self.assertRaises(ValueError):
            w.run()

    def test_a_trial_in_two_jobs_is_an_error(self):
        p = os.path.join(self.root, "jobs2.jsonl")
        with open(p, "w", encoding="utf-8") as f:
            f.write(json.dumps({"task": "a", "key": "k1", "trials": ["t1"]}) + "\n")
            f.write(json.dumps({"task": "a", "key": "k2", "trials": ["t1"]}) + "\n")
        with self.assertRaises(ValueError):
            H.read_jobs([p])

    def test_infer_family_and_other_pairs_are_not_used(self):
        w = World(self.root, self.passing, family_no_oracle=True)
        res, _ = w.run()
        self.assertEqual(res["n_trials"], 0)
        self.assertEqual(res["h3"], [])

    def test_dev_split_is_separate(self):
        w = World(self.root, self.passing, split="dev")
        res, md = w.run()
        self.assertEqual(res["n_ok"] > 0, True)
        self.assertIn("check of the procedure", md)
        res_test, _ = w.run(split="test")
        self.assertEqual(res_test["n_trials"], 0)

    def test_report_without_a_results_file_for_some_trials(self):
        # a model with trials of one condition only has no paired tasks and no row
        w = World(self.root, self.passing)
        d = [x for x in w.dirs if x.endswith("gemini31fl")][0]
        with open(os.path.join(d, "trials.jsonl"), encoding="utf-8") as f:
            trials = [json.loads(line) for line in f]
        with open(os.path.join(d, "trials.jsonl"), "w", encoding="utf-8") as f:
            for t in trials:
                if t["condition"] != "none":
                    f.write(json.dumps(t) + "\n")
        res, _ = w.run()
        self.assertEqual([r["model"] for r in res["h3"]], ["luna"])


class TestControlsAndTasks(Base):
    def write(self, name, rows):
        p = os.path.join(self.root, name)
        with open(p, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        return p

    def test_controls_report(self):
        rows = [{"task": f"django-b6:test:{i}", "key": "identity", "result": "pass"} for i in range(1, 4)]
        rows += [{"task": f"django-b6:test:{i}", "key": "break_body", "result": "fail" if i != 2 else "pass"} for i in range(1, 4)]
        rows += [{"task": "django-b5:test:1", "key": "rename_suffix", "result": "pass"},
                 {"task": "django-b5:test:2", "key": "rename_suffix", "result": "fail",
                  "failing": [{"test": "x.test_S_format", "status": "error"}]},
                 {"task": "django-b5:test:3", "key": "rename_suffix", "result": "apply_error", "detail": "no"},
                 {"task": "django-b5:test:1", "key": "def_only", "result": "fail"},
                 {"task": "django-b5:test:2", "key": "def_only", "result": "pass"}]
        notes = os.path.join(self.root, "notes.tsv")
        with open(notes, "w", encoding="utf-8") as f:
            f.write("task\tkey\treason\ndjango-b5:test:2\trename_suffix\tcalled by letter with getattr\n")
        res, md = H.run([], [], [], controls=[self.write("c.jsonl", rows)], notes=notes)
        keys = {r["key"]: r for r in res["controls"]["keys"]}
        self.assertEqual(keys["identity"]["pass"], 3)
        self.assertEqual(keys["identity"]["unexpected"], 0)
        self.assertEqual(keys["break_body"]["unexpected"], 1)
        self.assertEqual(keys["rename_suffix"]["unexpected"], 2)
        self.assertEqual(keys["def_only"]["expected"], "-")
        self.assertEqual(keys["def_only"]["unexpected"], 0)
        bad = {(u["task"], u["key"]): u for u in res["controls"]["unexpected"]}
        self.assertEqual(bad[("django-b5:test:2", "rename_suffix")]["note"], "called by letter with getattr")
        self.assertEqual(bad[("django-b5:test:2", "rename_suffix")]["failing"], ["x.test_S_format"])
        self.assertIn("called by letter with getattr", md)
        self.assertIn("Controls that use no model output", md)

    def test_tasks_report_by_kind_baseline_and_pair(self):
        tasks = os.path.join(self.root, "tasks.json")
        with open(tasks, "w", encoding="utf-8") as f:
            json.dump({"eligible": 4, "left_out": {"django-b5:test:2": "no_covering_test", "django-b6:dev:1": "over_time_cap"},
                       "time_cap": 60.0}, f)
        sel = os.path.join(self.root, "s.tsv")
        with open(sel, "w", encoding="utf-8") as f:
            f.write("pair\tside\trank\tunit_sha256\n")
            for p, s, r in (("django-b5", "test", 1), ("django-b5", "test", 2), ("django-b6", "dev", 1), ("django-b6", "test", 1)):
                f.write(f"{p}\t{s}\t{r}\tsha{r}\n")
        base = os.path.join(self.root, "b.json")
        with open(base, "w", encoding="utf-8") as f:
            json.dump({"django-b5:test:1": ["a", "b", "c"], "django-b6:test:1": ["a"], "django-b6:dev:2": []}, f)
        notes = os.path.join(self.root, "n.tsv")
        with open(notes, "w", encoding="utf-8") as f:
            f.write("task\tkey\treason\ndjango-b5:test:2\tleft_out\tPostgreSQL\n")
        res, md = H.run([], [], [], tasks=[tasks], selection=[sel], baseline=[base], notes=notes)
        t = res["tasks"]
        self.assertEqual(t["by_reason"], {"no_covering_test": 1, "over_time_cap": 1})
        self.assertEqual(t["no_covering_test_by_kind"], {"PostgreSQL": 1})
        pp = {(r["pair"], r["side"]): r for r in t["per_pair"]}
        self.assertEqual(pp[("django-b5", "test")]["eligible"], 1)
        self.assertEqual(pp[("django-b6", "dev")]["left_out"], {"over_time_cap": 1})
        self.assertEqual(t["baseline"], {"tasks": 3, "without": 1, "tests": 4, "median": 2.0, "max": 3})
        self.assertIn("PostgreSQL 1", md)


class TestCore(Base):
    def test_behaviour_by_core_ok(self):
        def outcome(tid, m, cond, rep):
            return "pass" if int(tid.rsplit(":", 1)[1]) % 2 else "fail"
        w = World(self.root, outcome)
        for d in w.dirs:
            with open(os.path.join(d, "trials.jsonl"), encoding="utf-8") as f:
                trials = [json.loads(line) for line in f]
            with open(os.path.join(d, "trials.jsonl"), "w", encoding="utf-8") as f:
                for t in trials:
                    t["metrics"][A.METRIC] = int(t["unit_id"].rsplit(":", 1)[1]) % 3 != 0
                    f.write(json.dumps(t) + "\n")
        res, _ = w.run()
        rows = {(r["condition"], r["core"]): r for r in res["core"]}
        self.assertEqual(rows[("graph", "core_ok_s3")]["trials"] + rows[("graph", "not core_ok_s3")]["trials"], 24 * 2 * REPS)
        self.assertTrue(res["failures"])
        self.assertEqual(res["failures"][0]["failing"][0].startswith("t.django-b"), True)


class TestCli(Base):
    def test_cli_writes_report_and_json(self):
        w = World(self.root, lambda t, m, c, r: "pass")
        out, js = os.path.join(self.root, "h3.md"), os.path.join(self.root, "h3.json")
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = H.main([*w.dirs, "--jobs", w.jobs_path, "--results", w.results_path, "--tasks", w.tasks_path,
                           "--selection", w.sel_path, "--bootstrap", str(B), "--out", out, "--json", js])
        self.assertEqual(code, 0)
        with open(out, encoding="utf-8") as f:
            self.assertIn("H3-S3", f.read())
        with open(js, encoding="utf-8") as f:
            self.assertEqual(json.load(f)["summary"], "supported")

    def test_cli_errors(self):
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(H.main([]), 2)
            self.assertEqual(H.main([self.root, "--jobs", "x", "--results", "y"]), 2)
            self.assertEqual(H.main([self.root]), 2)
        w = World(self.root, lambda t, m, c, r: "tool_error")
        with redirect_stderr(err):
            self.assertEqual(H.main([*w.dirs, "--jobs", w.jobs_path, "--results", w.results_path]), 2)
        self.assertIn("tool_error", err.getvalue())


if __name__ == "__main__":
    unittest.main()
