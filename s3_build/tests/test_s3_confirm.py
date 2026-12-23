"""Tests of s3_confirm.py on synthetic selection files and synthetic benchmark folders.

    python3 -I -W error tests/test_s3_confirm.py
"""
import csv
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import s3_confirm as C  # noqa: E402

B4_HEAD = ["pair", "side", "rank", "stratum", "path", "unit_index", "end", "unit_kind", "target_line", "target_name",
           "developer_name", "change", "commit", "parent", "day", "origin", "label", "n_renames", "unit_lines", "unit_sha256"]
B5_HEAD = ["pair", "side", "rank", "stratum", "path", "unit_index", "end", "unit_kind", "target_line", "target_name", "slot",
           "label", "note", "n_violations", "unit_lines", "unit_sha256"]
B6_HEAD = ["pair", "side", "rank", "stratum", "path", "unit_index", "end", "hit_line", "hit_sub", "scope", "unit_lines",
           "unit_sha256"]


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class World:
    """A build folder with three pairs (B4, B5, B6), a bench folder and the matching tasks.jsonl files."""

    def __init__(self, root):
        self.root = root
        self.build = os.path.join(root, "build")
        self.bench = os.path.join(root, "bench")
        self.sheets = os.path.join(root, "sheets")
        self.pairs = {}
        for pair, n in (("godot-b4", 4), ("mozilla-b5", 5), ("odoo-b6", 4)):
            self.make_pair(pair, n)

    def make_pair(self, pair, n):
        folder, bench = C.PAIRS[pair]
        head = {"B4": B4_HEAD, "B5": B5_HEAD, "B6": B6_HEAD}[bench]
        rows, tasks = [], []
        for i in range(1, n + 1):
            lines = ["line %d of %s" % (k, i) for k in range(1, 8)]
            lines[2] = "  int x%d = 1; // comment" % i if i == 1 else "  int x%d = 1;" % i
            code = "\n".join(lines)
            if pair == "mozilla-b5" and i == 3:  # a duplicate of unit 2 in another file
                code = tasks[1]["code"]
            start = 10 * i
            s = sha(code)
            row = dict.fromkeys(head, "")
            row.update(pair=pair, side="dev" if i <= 1 else "test", rank=str(i), path="dir/f%d.cpp" % i, unit_index=str(start),
                       end=str(start + 6), unit_sha256=s, unit_lines="7")
            if bench == "B4":
                row.update(stratum="input_parameter", unit_kind="function", target_line=str(start + 2), target_name="a%d" % i,
                           developer_name="p_a%d" % i, change="added_p", commit="c" * 40, parent="d" * 40, day="2026-07-13",
                           origin="tool" if i == 1 else "developer", label="method M::f", n_renames="1")
            elif bench == "B5":
                row.update(stratum="method" if i != 4 else "field_nonpublic", unit_kind="class", target_line=str(start + 2),
                           target_name="get" if i == 2 else "Name%d" % i, slot="method", label="UpperCamelCase", note="",
                           n_violations="1")
            else:
                row.update(stratum="O1", hit_line=str(start + 2), hit_sub="foreign_cursor", scope="src")
            rows.append(row)
            tid = C.task_id(pair, row)
            t = {"task_id": tid, "pair": pair, "benchmark": bench, "language": "cpp" if bench != "B6" else "python",
                 "unit_sha256": s, "unit_start": start, "unit_end": start + 6, "unit_lines": 7, "line": 3, "line_text": lines[2],
                 "code": code}
            if bench == "B4":
                t.update(name="a%d" % i, developer_name="p_a%d" % i, change="added_p", origin=row["origin"], n_renames=1,
                         commit="c" * 40, label="method M::f")
            elif bench == "B5":
                t.update(kind="method", name=row["target_name"], label="UpperCamelCase")
            else:
                t.update(rule="O1", hit_sub="foreign_cursor", scope="src")
            tasks.append(t)
        d = os.path.join(self.build, folder)
        os.makedirs(d, exist_ok=True)
        C.write_tsv(os.path.join(d, pair + "_selection.tsv"), head, rows)
        C.write_tsv(os.path.join(d, pair + "_dropped.tsv"), ["stratum", "path", "line", "name", "reason", "note"],
                    [{"stratum": "x", "path": "p", "line": "1", "name": "n", "reason": "several_hits", "note": ""},
                     {"stratum": "x", "path": "p", "line": "2", "name": "n", "reason": "several_hits", "note": ""},
                     {"stratum": "x", "path": "p", "line": "3", "name": "n", "reason": "duplicate_unit", "note": ""}])
        bd = os.path.join(self.bench, pair)
        os.makedirs(bd, exist_ok=True)
        with open(os.path.join(bd, "tasks.jsonl"), "w", encoding="utf-8") as fh:
            for t in tasks:
                fh.write(json.dumps(t) + "\n")
        self.pairs[pair] = (rows, tasks)

    def make(self, o1=None):
        args = ["make", "--build-dir", self.build, "--bench", self.bench, "--out-dir", self.sheets,
                "--pairs", ",".join(self.pairs)]
        if o1:
            args += ["--o1-list", o1]
        return C.main(args)

    def read_sheet(self, pair):
        return C.read_tsv(os.path.join(self.sheets, pair + "_confirm.tsv"))[1]

    def fill(self, pair, decisions):
        """decisions: list of (decision, reason, note) in row order; written as <pair>_confirm_filled.tsv."""
        rows = self.read_sheet(pair)
        for r, (d, rs, n) in zip(rows, decisions):
            r["decision"], r["reason"], r["note"] = d, rs, n
        C.write_tsv(os.path.join(self.sheets, pair + "_confirm_filled.tsv"), C.COLUMNS, rows)
        return rows

    def fill_all(self):
        self.fill("godot-b4", [("keep", "", ""), ("keep", "", ""), ("remove", "extractor_misread", "x"), ("keep", "", "")])
        self.fill("mozilla-b5", [("keep", "", ""), ("remove", "external_interface", "STL"), ("remove", "duplicate_unit", ""),
                                 ("keep", "", ""), ("keep", "", "")])
        self.fill("odoo-b6", [("keep", "", ""), ("keep", "", ""), ("remove", "not_a_violation", "ok by the standard"),
                              ("keep", "", "")])


class ConfirmTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.w = World(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def run_cmd(self, *args):
        return C.main(list(args))

    def check(self, pairs=None, **kw):
        return C.run_check(self.w.build, self.w.sheets, pairs or list(self.w.pairs), **kw)

    # ------------------------------------------------------------ make
    def test_make_writes_sheet_and_page(self):
        rc = C.main(["make", "--build-dir", self.w.build, "--bench", self.w.bench, "--out-dir", self.w.sheets,
                     "--pairs", "godot-b4,mozilla-b5,odoo-b6"])
        self.assertEqual(rc, 0)
        for pair, (rows, _) in self.w.pairs.items():
            sheet = self.w.read_sheet(pair)
            self.assertEqual(len(sheet), len(rows))
            self.assertEqual([r["task_id"] for r in sheet], [C.task_id(pair, r) for r in rows])
            self.assertTrue(all(r["decision"] == "" and r["reason"] == "" for r in sheet))
            with open(os.path.join(self.w.sheets, pair + "_confirm.tsv"), encoding="utf-8") as fh:
                self.assertEqual(fh.readline().rstrip("\n").split("\t"), C.COLUMNS)
            with open(os.path.join(self.w.sheets, pair + "_confirm.html"), encoding="utf-8") as fh:
                page = fh.read()
            m = re.search(r'<script type="application/json" id="data">(.*?)</script>', page, re.S)
            data = json.loads(m.group(1))
            self.assertEqual(data["pair"], pair)
            self.assertEqual(len(data["tasks"]), len(rows))
            self.assertEqual([c[0] for c in data["codes"]], C.CODE_NAMES)
            self.assertNotIn("__DATA__", page)

    def test_sheet_has_no_code(self):
        self.w.make()
        for pair, (_, tasks) in self.w.pairs.items():
            with open(os.path.join(self.w.sheets, pair + "_confirm.tsv"), encoding="utf-8") as fh:
                body = fh.read()
            for t in tasks:
                self.assertNotIn(t["code"].split("\n")[0], body)

    def test_page_survives_script_end_tag_in_code(self):
        rows, tasks = self.w.pairs["odoo-b6"]
        tasks[0]["code"] = tasks[0]["code"] + '\n  s = "</script><!-- x -->"'
        with open(os.path.join(self.w.bench, "odoo-b6", "tasks.jsonl"), "w", encoding="utf-8") as fh:
            for t in tasks:
                fh.write(json.dumps(t) + "\n")
        self.w.make()
        with open(os.path.join(self.w.sheets, "odoo-b6_confirm.html"), encoding="utf-8") as fh:
            page = fh.read()
        self.assertEqual(page.count("</script>"), 2)
        data = json.loads(re.search(r'id="data">(.*?)</script>', page, re.S).group(1))
        self.assertIn("</script><!-- x -->", data["tasks"][0]["code"])

    def test_flags(self):
        o1 = os.path.join(self.tmp, "o1.tsv")
        rows, _ = self.w.pairs["odoo-b6"]
        C.write_tsv(o1, ["path", "line", "sub", "flagged"],
                    [{"path": rows[1]["path"], "line": rows[1]["hit_line"], "sub": "plain", "flagged": "0"},
                     {"path": rows[0]["path"], "line": rows[0]["hit_line"], "sub": "plain", "flagged": "1"}])
        self.w.make(o1=o1)
        flags = {pair: [r["flags"] for r in self.w.read_sheet(pair)] for pair in self.w.pairs}
        self.assertEqual(flags["odoo-b6"][1], "not_flagged_by_pylint_odoo")
        self.assertNotIn("not_flagged_by_pylint_odoo", flags["odoo-b6"][0])
        self.assertIn("tool_origin", flags["godot-b4"][0])
        self.assertNotIn("tool_origin", flags["godot-b4"][1])
        self.assertIn("comment_on_line", flags["godot-b4"][0])
        self.assertIn("stl_style_name", flags["mozilla-b5"][1])
        self.assertIn("duplicate_unit", flags["mozilla-b5"][1])
        self.assertIn("duplicate_unit", flags["mozilla-b5"][2])
        self.assertNotIn("duplicate_unit", flags["mozilla-b5"][0])

    def test_make_refuses_a_bench_that_differs(self):
        rows, tasks = self.w.pairs["mozilla-b5"]
        with open(os.path.join(self.w.bench, "mozilla-b5", "tasks.jsonl"), "w", encoding="utf-8") as fh:
            for t in tasks[:-1]:
                fh.write(json.dumps(t) + "\n")
        self.assertEqual(C.main(["make", "--build-dir", self.w.build, "--bench", self.w.bench, "--out-dir", self.w.sheets,
                                 "--pairs", "mozilla-b5"]), 2)
        extra = dict(tasks[0], task_id="mozilla-b5-zzzzzzzzzz-000000")
        with open(os.path.join(self.w.bench, "mozilla-b5", "tasks.jsonl"), "w", encoding="utf-8") as fh:
            for t in tasks + [extra]:
                fh.write(json.dumps(t) + "\n")
        self.assertEqual(C.main(["make", "--build-dir", self.w.build, "--bench", self.w.bench, "--out-dir", self.w.sheets,
                                 "--pairs", "mozilla-b5"]), 2)

    # ------------------------------------------------------------ check
    def test_blank_sheet_is_all_undecided(self):
        self.w.make()
        text, errors, summaries = self.check()
        self.assertEqual(errors, [])
        self.assertEqual([s["undecided"] for s in summaries], [4, 5, 4])
        self.assertEqual([s["keep"] + s["remove"] for s in summaries], [0, 0, 0])

    def test_counts(self):
        self.w.make()
        self.w.fill_all()
        text, errors, summaries = self.check()
        self.assertEqual(errors, [])
        by = {s["pair"]: s for s in summaries}
        self.assertEqual((by["godot-b4"]["keep"], by["godot-b4"]["remove"]), (3, 1))
        self.assertEqual(by["godot-b4"]["reasons"], {"extractor_misread": 1})
        self.assertEqual(by["mozilla-b5"]["reasons"], {"external_interface": 1, "duplicate_unit": 1})
        self.assertEqual((by["mozilla-b5"]["dev_after"], by["mozilla-b5"]["test_after"]), (1, 2))
        self.assertEqual(by["mozilla-b5"]["flagged_removed"], 2)
        self.assertEqual(by["odoo-b6"]["builder_dropped"], {"several_hits": 2, "duplicate_unit": 1})
        self.assertEqual(by["odoo-b6"]["by_stratum"]["test/O1"], {"before": 3, "after": 2})
        self.assertIn("(< 20)", text)
        self.assertIn("`not_a_violation`", text)

    def test_filled_sheet_wins_over_the_blank_one(self):
        self.w.make()
        self.w.fill("godot-b4", [("keep", "", "")] * 4)
        _, errors, summaries = self.check(["godot-b4"])
        self.assertEqual(errors, [])
        self.assertEqual(summaries[0]["keep"], 4)

    def test_errors(self):
        self.w.make()
        self.w.fill_all()
        path = os.path.join(self.w.sheets, "godot-b4_confirm_filled.tsv")
        head, rows = C.read_tsv(path)

        def errs(mutate):
            _, rs = C.read_tsv(path)
            mutate(rs)
            C.write_tsv(path, head, rs)
            try:
                return self.check(["godot-b4"])[1]
            finally:
                C.write_tsv(path, head, rows)

        def unknown(rs):
            rs[0]["task_id"] = "godot-b4-0000000000-000000"
        e = errs(unknown)
        self.assertTrue(any("unknown task" in x for x in e) and any("missing" in x for x in e))

        def twice(rs):
            rs[1]["task_id"] = rs[0]["task_id"]
        self.assertTrue(any("twice" in x for x in errs(twice)))

        def bad_decision(rs):
            rs[0]["decision"] = "maybe"
        self.assertTrue(any("not keep or remove" in x for x in errs(bad_decision)))

        def no_reason(rs):
            rs[2]["reason"] = ""
        self.assertTrue(any("needs one of the reason codes" in x for x in errs(no_reason)))

        def wrong_reason(rs):
            rs[2]["reason"] = "because"
        self.assertTrue(any("needs one of the reason codes" in x for x in errs(wrong_reason)))

        def keep_with_reason(rs):
            rs[0]["reason"] = "duplicate_unit"
        self.assertTrue(any("a kept task has the reason" in x for x in errs(keep_with_reason)))

        def reason_only(rs):
            rs[0]["decision"], rs[0]["reason"] = "", "duplicate_unit"
        self.assertTrue(any("without a decision" in x for x in errs(reason_only)))

        def moved(rs):
            rs[0]["side"] = "test"
            rs[1]["path"] = "other.cpp"
            rs[2]["line"] = "999"
            rs[3]["rank"] = "77"
        e = errs(moved)
        for k in ("side", "path", "line", "rank"):
            self.assertTrue(any(" %s is " % k in x for x in e), k)

    def test_wrong_columns_stop_the_check(self):
        self.w.make()
        path = os.path.join(self.w.sheets, "godot-b4_confirm.tsv")
        head, rows = C.read_tsv(path)
        C.write_tsv(path, head[:-1], rows)
        self.assertEqual(C.main(["check", "--build-dir", self.w.build, "--sheets", self.w.sheets, "--pairs", "godot-b4"]), 2)

    def test_missing_sheet(self):
        self.assertEqual(C.main(["check", "--build-dir", self.w.build, "--sheets", self.w.sheets, "--pairs", "godot-b4"]), 2)

    def test_report_and_json(self):
        self.w.make()
        self.w.fill_all()
        rep, js = os.path.join(self.tmp, "r.md"), os.path.join(self.tmp, "r.json")
        rc = C.main(["check", "--build-dir", self.w.build, "--sheets", self.w.sheets, "--report", rep, "--json", js,
                     "--pairs", "godot-b4,mozilla-b5,odoo-b6"])
        self.assertEqual(rc, 0)
        with open(rep, encoding="utf-8") as fh:
            self.assertIn("Removals by reason code", fh.read())
        with open(js, encoding="utf-8") as fh:
            d = json.load(fh)
        self.assertEqual([p["pair"] for p in d["pairs"]], ["godot-b4", "mozilla-b5", "odoo-b6"])
        self.assertEqual(d["errors"], [])
        self.assertNotIn("kept_rows", d["pairs"][0])

    # ------------------------------------------------------------ apply
    def test_apply_writes_the_confirmed_lists(self):
        self.w.make()
        self.w.fill_all()
        out = os.path.join(self.tmp, "confirmed")
        rc = C.main(["apply", "--build-dir", self.w.build, "--sheets", self.w.sheets, "--out-dir", out,
                     "--pairs", "godot-b4,mozilla-b5,odoo-b6"])
        self.assertEqual(rc, 0)
        for pair, (rows, _) in self.w.pairs.items():
            folder = C.PAIRS[pair][0]
            head, kept = C.read_tsv(os.path.join(out, folder, pair + "_selection.tsv"))
            dhead, draft = C.read_tsv(os.path.join(self.w.build, folder, pair + "_selection.tsv"))
            self.assertEqual(head, dhead)
            sheet = {r["task_id"]: r for r in C.read_tsv(os.path.join(out, "confirmation", pair + "_labels.tsv"))[1]}
            want = [r for r in draft if sheet[C.task_id(pair, r)]["decision"] == "keep"]
            self.assertEqual(kept, want)
            self.assertEqual(len(sheet), len(draft))
            rhead, rej = C.read_tsv(os.path.join(out, "confirmation", pair + "_rejected.tsv"))
            self.assertEqual(rhead[:3], ["task_id", "reason", "note"])
            self.assertEqual(len(rej) + len(kept), len(draft))
            self.assertTrue(all(r["reason"] in C.CODE_NAMES for r in rej))
        with open(os.path.join(out, "confirmation", "confirmation_summary.json"), encoding="utf-8") as fh:
            summary = json.load(fh)
        self.assertEqual(summary["pairs"]["mozilla-b5"]["remove"], 2)
        self.assertEqual(summary["pairs"]["mozilla-b5"]["draft_selection_sha256"],
                         C.sha256_file(C.selection_path(self.w.build, "mozilla-b5")))
        self.assertEqual(summary["pairs"]["godot-b4"]["sheet_sha256"],
                         C.sha256_file(os.path.join(self.w.sheets, "godot-b4_confirm_filled.tsv")))

    def test_apply_refuses_undecided_tasks_and_writes_nothing(self):
        self.w.make()
        self.w.fill_all()
        self.w.fill("odoo-b6", [("keep", "", ""), ("", "", ""), ("keep", "", ""), ("keep", "", "")])
        out = os.path.join(self.tmp, "confirmed")
        rc = C.main(["apply", "--build-dir", self.w.build, "--sheets", self.w.sheets, "--out-dir", out,
                     "--pairs", "godot-b4,mozilla-b5,odoo-b6"])
        self.assertEqual(rc, 2)
        self.assertFalse(os.path.exists(out))

    def test_apply_refuses_errors_and_writes_nothing(self):
        self.w.make()
        self.w.fill_all()
        path = os.path.join(self.w.sheets, "godot-b4_confirm_filled.tsv")
        head, rows = C.read_tsv(path)
        rows[2]["reason"] = ""
        C.write_tsv(path, head, rows)
        out = os.path.join(self.tmp, "confirmed")
        self.assertEqual(C.main(["apply", "--build-dir", self.w.build, "--sheets", self.w.sheets, "--out-dir", out,
                                 "--pairs", "godot-b4,mozilla-b5,odoo-b6"]), 2)
        self.assertFalse(os.path.exists(out))

    def test_confirmed_lists_keep_the_task_ids(self):
        self.w.make()
        self.w.fill_all()
        out = os.path.join(self.tmp, "confirmed")
        C.main(["apply", "--build-dir", self.w.build, "--sheets", self.w.sheets, "--out-dir", out,
                "--pairs", "godot-b4,mozilla-b5,odoo-b6"])
        _, kept = C.read_tsv(os.path.join(out, "out_b5", "mozilla-b5_selection.tsv"))
        _, tasks = self.w.pairs["mozilla-b5"]
        ids = {t["task_id"] for t in tasks}
        self.assertTrue({C.task_id("mozilla-b5", r) for r in kept} <= ids)
        self.assertEqual([r["rank"] for r in kept], ["1", "4", "5"])

    def test_note_with_tab_and_quote_is_cleaned(self):
        self.w.make()
        rows = self.w.read_sheet("godot-b4")
        rows[0].update(decision="keep", note='a\tb "c"\nd')
        C.write_tsv(os.path.join(self.w.sheets, "godot-b4_confirm_filled.tsv"), C.COLUMNS, rows)
        _, errors, _ = self.check(["godot-b4"])
        self.assertEqual(errors, [])
        _, back = C.read_tsv(os.path.join(self.w.sheets, "godot-b4_confirm_filled.tsv"))
        self.assertEqual(back[0]["note"], "a b  c  d")


if __name__ == "__main__":
    unittest.main()
