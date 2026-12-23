#!/usr/bin/env python3
"""Tests of s3_select.py and s3_build_b6.py on synthetic pools and a synthetic checkout.

  ATHENA_CURATION=<curation dir> python3 -I tests/test_s3_build.py
"""
import collections
import csv
import json
import os
import sys
import tempfile
import unittest


def slurp(path):
    with open(path, newline="") as fh:
        return fh.read()

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import s3_select as S  # noqa: E402
import s3_build_b6 as B  # noqa: E402
import s3_rules as R  # noqa: E402

CUR = os.environ.get("ATHENA_CURATION")
for cand in (CUR, os.path.join(HERE, "..", "..", "athena2", "athena-corpus", "curation")):
    if cand and os.path.exists(os.path.join(cand, "tools", "select_tasks.py")):
        CUR = os.path.abspath(cand)
        break
S.configure(CUR)
R.configure(CUR)


def pool(spec):
    """spec = {stratum: (n_files, units_per_file)}; paths are spread over both sides by their hash."""
    units = []
    for stratum, (nf, per) in spec.items():
        for f in range(nf):
            for i in range(per):
                units.append({"path": "%s/dir%03d/file.py" % (stratum, f), "unit_index": 10 + 20 * i, "stratum": stratum,
                              "extra": []})
    return units


class WaterFill(unittest.TestCase):
    def test_equal_shares(self):
        self.assertEqual(S.water_fill(30, {"a": 100, "b": 100}), {"a": 15, "b": 15})
        self.assertEqual(S.water_fill(70, {"a": 100, "b": 100}), {"a": 35, "b": 35})

    def test_small_stratum_gives_all_and_the_rest_goes_on(self):
        self.assertEqual(S.water_fill(30, {"a": 3, "b": 100}), {"a": 3, "b": 27})
        self.assertEqual(S.water_fill(70, {"a": 8, "b": 100, "c": 100}), {"a": 8, "b": 31, "c": 31})

    def test_odd_remainder_is_deterministic(self):
        q = S.water_fill(31, {"a": 100, "b": 100})
        self.assertEqual(sum(q.values()), 31)
        self.assertEqual(q, S.water_fill(31, {"b": 100, "a": 100}))

    def test_total_never_exceeds_supply(self):
        self.assertEqual(S.water_fill(30, {"a": 3, "b": 4}), {"a": 3, "b": 4})
        self.assertEqual(S.water_fill(0, {"a": 3}), {"a": 0})


class Select(unittest.TestCase):
    def test_target_mode(self):
        units = pool({"A": (60, 3), "B": (6, 2)})
        sel, rep = S.select(units, "p-b6")
        self.assertEqual(rep["mode"], "target")
        self.assertEqual(len(sel["dev"]), 30)
        self.assertEqual(len(sel["test"]), 70)
        for side in S.SIDES:
            self.assertLessEqual(rep["sides"][side]["max_per_file"], rep["sides"][side]["cap_used"])
            c = collections.Counter(u["stratum"] for u in sel[side])
            self.assertEqual(sum(c.values()), len(sel[side]))
        # the small stratum B gives what it has on a side when its share is larger than its supply
        total_b = sum(1 for side in S.SIDES for u in sel[side] if u["stratum"] == "B")
        self.assertGreater(total_b, 0)

    def test_sides_follow_the_hash(self):
        units = pool({"A": (80, 2)})
        sel, _ = S.select(units, "p-b6")
        st = S._st()
        for side in S.SIDES:
            for u in sel[side]:
                self.assertEqual(st.side_of(u["path"]), side)

    def test_deterministic_and_pair_dependent(self):
        units = pool({"A": (60, 3), "B": (30, 2)})
        a, _ = S.select(units, "p-b6")
        b, _ = S.select(list(reversed(units)), "p-b6")
        self.assertEqual([u["path"] for u in a["test"]], [u["path"] for u in b["test"]])
        c, _ = S.select(units, "q-b6")
        self.assertNotEqual([u["path"] for u in a["test"]], [u["path"] for u in c["test"]])

    def test_small_pool_is_used_whole_with_the_cap(self):
        units = pool({"A": (10, 5), "B": (10, 2)})          # 10*3 + 10*2 = 50 at cap 3 per stratum, fewer per file
        sel, rep = S.select(units, "p-b6")
        self.assertEqual(rep["mode"], "whole")
        total = len(sel["dev"]) + len(sel["test"])
        self.assertEqual(total, rep["pool_at_cap3"])
        self.assertLess(total, 100)
        per = collections.Counter(u["path"] for side in S.SIDES for u in sel[side])
        self.assertLessEqual(max(per.values()), 3)

    def test_cap_is_shared_by_the_strata(self):
        units = []
        for f in range(60):
            for s in ("A", "B"):
                for i in range(2):
                    units.append({"path": "d%03d/file.py" % f, "unit_index": 100 * (s == "B") + 10 * i, "stratum": s, "extra": []})
        sel, rep = S.select(units, "p-b6")
        for side in S.SIDES:
            per = collections.Counter(u["path"] for u in sel[side])
            self.assertLessEqual(max(per.values()), rep["sides"][side]["cap_used"])

    def test_write_and_read_back(self):
        units = pool({"A": (60, 3), "B": (6, 2)})
        extra, units2 = [], units
        sel, rep = S.select(units2, "p-b6")
        with tempfile.TemporaryDirectory() as d:
            p, r = S.write_outputs(d, "p-b6", extra, sel, rep)
            rows = list(csv.DictReader(slurp(p).splitlines(), delimiter="\t"))
            self.assertEqual(len(rows), 100)
            self.assertEqual(json.loads(slurp(r))["pair"], "p-b6")


class Build(unittest.TestCase):
    J3_ONE = ("def test_a(self):\n    x = 1\n    y = 2\n    z = 3\n    with self.assertRaises(ValueError):\n        f(x)\n"
              "    return y + z\n")
    J3_TWO = ("def test_b(self):\n    x = 1\n    y = 2\n    with self.assertRaises(ValueError):\n        f(x)\n"
              "    with self.assertRaises(KeyError):\n        g(y)\n")
    J3_CLASS = ("class T:\n    def a(self):\n        x = 1\n        y = 2\n        with self.assertRaises(ValueError):\n"
                "            f(x)\n        return y\n")
    J3_OK = ("def test_c(self):\n    x = 1\n    y = 2\n    z = 3\n    with self.assertRaisesMessage(ValueError, 'm'):\n"
             "        f(x)\n    return y + z\n")

    def make(self, d):
        src = os.path.join(d, "repo")
        os.makedirs(os.path.join(src, "tests"))
        text, hits, line = "", [], 1
        for body, kind in ((self.J3_ONE, "one"), (self.J3_TWO, "two"), (self.J3_CLASS, "cls"), (self.J3_OK, "ok")):
            n = body.count("\n")
            start, end = line, line + n - 1
            text += body + "\n"
            if kind in ("one", "two", "cls", "ok"):
                for i, ln in enumerate(body.split("\n")):
                    if "assertRaises(" in ln:
                        hits.append((start + i, start, end))
            line += n + 1
        with open(os.path.join(src, "tests", "test_x.py"), "w") as fh:
            fh.write(text)
        tsv = os.path.join(d, "hits.tsv")
        with open(tsv, "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            w.writerow("path rule sub scope line unit40_start unit40_end unit60_start unit60_end flag".split())
            for ln, s, e in hits:
                w.writerow(["tests/test_x.py", "J3", "assertRaises", "tests", ln, s, e, s, e, ""])
        return src, tsv

    def test_filters(self):
        with tempfile.TemporaryDirectory() as d:
            src, tsv = self.make(d)
            pool_, dropped, counts = B.build("django", B.read_hits(tsv), src)
            self.assertEqual([u["hit_line"] for u in pool_], [5])
            reasons = collections.Counter(r[4] for r in dropped)
            self.assertEqual(reasons, collections.Counter({"several_hits": 1, "not_a_function_unit": 1}))
            self.assertEqual(counts["J3"]["kept"], 1)
            self.assertEqual(pool_[0]["unit_lines"], 7)

    def test_line_mismatch_is_dropped(self):
        with tempfile.TemporaryDirectory() as d:
            src, tsv = self.make(d)
            hits = B.read_hits(tsv)
            for h in hits:
                if h["line"] == "5":
                    h["line"] = "6"
            pool_, dropped, _ = B.build("django", hits, src)
            self.assertEqual(pool_, [])
            self.assertIn("checker_line", {r[4] for r in dropped})

    def test_scope_filter_of_odoo(self):
        hits = [{"path": "a.py", "rule": "O1", "sub": "x", "scope": "tests", "line": "3", "unit40_start": "1", "unit40_end": "9",
                 "unit60_start": "1", "unit60_end": "9", "flag": ""}]
        with tempfile.TemporaryDirectory() as d:
            pool_, dropped, counts = B.build("odoo", hits, d)
            self.assertEqual((pool_, dropped, dict(counts)), ([], [], {}))

    def test_write_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            src, tsv = self.make(d)
            pool_, dropped, counts = B.build("django", B.read_hits(tsv), src)
            pp, dp, sp, summary = B.write(os.path.join(d, "out"), "django", pool_, dropped, counts, {"pair": "django"})
            self.assertEqual(summary["tasks_at_cap3"]["J3"], 1)
            self.assertEqual(len(list(csv.DictReader(slurp(pp).splitlines(), delimiter="\t"))), 1)
            self.assertNotIn("assertRaises(", slurp(pp))          # no code in the pool


if __name__ == "__main__":
    unittest.main(verbosity=1)
