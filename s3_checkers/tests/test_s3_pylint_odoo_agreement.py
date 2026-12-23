"""Tests of s3_pylint_odoo_agreement.py with a fake checkout, a fake pylint and a stub of the scan's file lister.

  python3 -W error -m unittest test_s3_pylint_odoo_agreement          (from s3_checkers/tests)
"""
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKERS = os.environ.get("ATHENA_S3_CHECKERS") or os.path.dirname(HERE)
TOOL = os.path.join(CHECKERS, "tools", "s3_pylint_odoo_agreement.py")
spec = importlib.util.spec_from_file_location("agree", TOOL)
agree = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agree)

SRC_A = '''\
def f(self):
    self.env.cr.commit()
    return _("x %s") % 1


def g(self):
    with registry.cursor() as cr:
        # the reason for the commit
        cr.commit()
    return _("a")
'''
SRC_B = '''\
def h(self, x):
    return _("v %s" % x)


def k(self):
    return _("ok %s", 1)
'''
TEST_SRC = "def t(self):\n    self.env.cr.commit()\n"

HEAD = "path\trule\tsub\tscope\tline\tunit40_start\tunit40_end\tunit60_start\tunit60_end\tflag\n"
POOL = "path\tunit_index\tstratum\tend\thit_line\thit_sub\tscope\tunit_lines\tunit_sha256\n"

STUB_SCAN = '''\
import os
def list_files(mode, root):
    out = []
    for dp, dn, fn in os.walk(root):
        for f in sorted(fn):
            if f.endswith(".py"):
                out.append(os.path.relpath(os.path.join(dp, f), root).replace(os.sep, "/"))
    return sorted(out), 0, []
'''

FAKE_PYLINT = '''\
import json, sys
files = [a for a in sys.argv[1:] if not a.startswith("-")]
msgs = []
for f in files:
    if f.endswith("/a.py"):
        msgs += [{"path": f, "line": 2, "symbol": "invalid-commit"}, {"path": f, "line": 9, "symbol": "invalid-commit"},
                 {"path": f, "line": 3, "symbol": "translation-not-lazy"}]
    if f.endswith("/b.py"):
        msgs += [{"path": f, "line": 2, "symbol": "translation-not-lazy"}]
print(json.dumps({"messages": msgs, "statistics": {}}))
sys.exit(2 if msgs else 0)
'''


def rd(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def jl(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.t = self.tmp.name
        self.root = os.path.join(self.t, "odoo")
        w(os.path.join(self.root, "addons/m/models/a.py"), SRC_A)
        w(os.path.join(self.root, "addons/m/models/b.py"), SRC_B)
        w(os.path.join(self.root, "addons/m/tests/test_a.py"), TEST_SRC)
        self.hits = os.path.join(self.t, "hits.tsv")
        w(self.hits, HEAD
          + "addons/m/models/a.py\tO1\tplain\tsrc\t2\t1\t3\t1\t3\t\n"
          + "addons/m/models/a.py\tO1\tcommented\tsrc\t9\t6\t10\t6\t10\t\n"
          + "addons/m/models/a.py\tO2\tpercent_outside\tsrc\t3\t1\t3\t1\t3\t\n"
          + "addons/m/models/b.py\tO2\tformat_inside\tsrc\t2\t1\t2\t1\t2\t\n"
          + "addons/m/tests/test_a.py\tO1\tplain\ttests\t2\t1\t2\t1\t2\t\n")
        self.pool = os.path.join(self.t, "pool.tsv")
        w(self.pool, POOL
          + "addons/m/models/a.py\t1\tO1\t3\t2\tplain\tsrc\t3\tx\n"
          + "addons/m/models/a.py\t6\tO1\t10\t9\tcommented\tsrc\t5\tx\n"
          + "addons/m/models/b.py\t1\tO2\t2\t2\tformat_inside\tsrc\t2\tx\n")
        self.stub = os.path.join(self.t, "stub_scan.py")
        w(self.stub, STUB_SCAN)
        self.fake = os.path.join(self.t, "fake_pylint.py")
        w(self.fake, FAKE_PYLINT)
        self.out = os.path.join(self.t, "out")

    def tearDown(self):
        self.tmp.cleanup()

    def run_tool(self, argv):
        buf, err = io.StringIO(), io.StringIO()
        with redirect_stdout(buf), redirect_stderr(err):
            agree.main(argv)
        return buf.getvalue()

    def do_run(self, scope="hits", chunk=500):
        cmd = f'{sys.executable} {self.fake}'
        return self.run_tool(["run", "--root", self.root, "--out", self.out, "--hits", self.hits, "--scope", scope,
                              "--expect", "", "--pylint-cmd", cmd, "--naming-scan", self.stub,
                              "--chunk", str(chunk)])

    def do_compare(self, *extra):
        return self.run_tool(["compare", "--root", self.root, "--pylint", self.out, "--hits", self.hits,
                              "--pool", self.pool, "--out", os.path.join(self.t, "rep"), "--checkers", CHECKERS,
                              *extra])


class RunTests(Base):
    def test_scope_hits_checks_only_the_source_files_with_candidates(self):
        self.do_run("hits")
        files = rd(os.path.join(self.out, "pylint_files.txt")).split()
        self.assertEqual(files, ["addons/m/models/a.py", "addons/m/models/b.py"])

    def test_scope_src_leaves_test_directories_out_and_all_keeps_them(self):
        self.do_run("src")
        src = rd(os.path.join(self.out, "pylint_files.txt")).split()
        self.assertNotIn("addons/m/tests/test_a.py", src)
        self.do_run("all")
        every = rd(os.path.join(self.out, "pylint_files.txt")).split()
        self.assertIn("addons/m/tests/test_a.py", every)

    def test_chunks_are_written_and_run_info_records_the_command(self):
        self.do_run("all", chunk=1)
        names = sorted(n for n in os.listdir(self.out) if n.startswith("pylint_chunk_") and n.endswith(".json"))
        self.assertEqual(len(names), 3)
        info = jl(os.path.join(self.out, "run_info.json"))
        self.assertEqual(info["files"], 3)
        self.assertIn("--enable=" + ",".join(agree.ENABLE), info["command"])
        self.assertIn("--valid-odoo-versions=20.0", info["command"])
        self.assertEqual(info["symbols"]["invalid-commit"], 2)

    def test_a_checkout_at_another_commit_is_refused(self):
        with self.assertRaises(SystemExit):
            self.run_tool(["run", "--root", self.root, "--out", self.out, "--hits", self.hits,
                           "--expect", "0" * 40, "--naming-scan", self.stub])


class CompareTests(Base):
    def setUp(self):
        super().setUp()
        self.do_run("hits")
        self.do_compare()
        self.s = jl(os.path.join(self.t, "rep", "agreement_summary.json"))

    def test_o1_scan_candidates_agree_with_pylint_on_both_commit_lines(self):
        v = self.s["file_level"]["O1"]["scan_candidates_vs_pylint"]
        self.assertEqual((v["ours"], v["pylint"], v["exact"]), (2, 2, 2))

    def test_o1_checker_does_not_count_the_commit_of_an_own_cursor_with_a_comment(self):
        v = self.s["file_level"]["O1"]["checker_vs_pylint"]
        self.assertEqual((v["ours"], v["pylint"], v["exact"], v["pylint_only_exact"]), (1, 2, 1, 1))

    def test_o2_percent_outside_is_matched_and_a_pylint_only_line_is_counted(self):
        v = self.s["file_level"]["O2"]["checker_vs_pylint"]
        self.assertEqual(v["pylint"], 2)
        self.assertEqual(v["exact"], 2)                      # a.py:3 and b.py:2 (format inside via %)
        self.assertEqual(self.s["file_level"]["O2"]["by_checker_sub"]["percent_outside"]["exact"], 1)

    def test_pool_rows_are_checked_per_task(self):
        p = self.s["pool"]
        self.assertEqual(p["O1|ALL"]["tasks"], 2)
        self.assertEqual(p["O1|ALL"]["pylint_exact"], 2)
        self.assertEqual(p["O2|ALL"]["pylint_exact"], 1)
        # the checker sees one violation at the hit line of the plain commit and the b.py task,
        # and none for the commit of the own cursor with its comment
        self.assertEqual(p["O1|plain"]["checker_one_violation_at_hit_line"], 1)
        self.assertEqual(p["O1|commented"]["checker_one_violation_at_hit_line"], 0)
        self.assertEqual(p["O2|format_inside"]["checker_one_violation_at_hit_line"], 1)

    def test_no_code_is_written_unless_asked_for(self):
        names = os.listdir(os.path.join(self.t, "rep"))
        self.assertNotIn("agreement_lines_code.LOCAL_ONLY.tsv", names)
        self.do_compare("--with-excerpt")
        text = rd(os.path.join(self.t, "rep", "agreement_lines_code.LOCAL_ONLY.tsv"))
        self.assertIn("pylint_only", text)
        agreement_lines = rd(os.path.join(self.t, "rep", "agreement_lines.tsv"))
        self.assertNotIn("commit()", agreement_lines)

    def test_a_window_counts_a_message_on_a_neighbouring_line(self):
        # move the pylint message of a.py:3 to line 4: not exact, but within the default window of 3
        chunk = os.path.join(self.out, "pylint_chunk_000.json")
        data = jl(chunk)
        for m in data["messages"]:
            if m["symbol"] == "translation-not-lazy" and m["path"].endswith("a.py"):
                m["line"] = 4
        with open(chunk, "w", encoding="utf-8") as fh:
            json.dump(data, fh)
        self.do_compare()
        s = jl(os.path.join(self.t, "rep", "agreement_summary.json"))
        v = s["file_level"]["O2"]["checker_vs_pylint"]
        self.assertEqual(v["exact"], 1)
        self.assertEqual(v["ours_matched_within_3"], 2)


if __name__ == "__main__":
    unittest.main()
