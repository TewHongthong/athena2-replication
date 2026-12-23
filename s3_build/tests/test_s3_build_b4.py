#!/usr/bin/env python3
"""Tests of s3_build_b4.py on small synthetic git histories (C++ files).

  ATHENA_CURATION=<curation dir> python3 -I tests/test_s3_build_b4.py
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import s3_build_b4 as B  # noqa: E402
import s3_rules as R  # noqa: E402

CUR = os.environ.get("ATHENA_CURATION")
for cand in (CUR, os.path.join(HERE, "..", "..", "athena2", "athena-corpus", "curation")):
    if cand and os.path.exists(os.path.join(cand, "tools", "select_tasks.py")):
        CUR = os.path.abspath(cand)
        break

TWO = """int Foo::bar(int count, bool &err) {
	int total = 0;
	for (int i = 0; i < count; i++) {
		total += i;
	}
	err = false;
	return total;
}
"""
TWO_AFTER = TWO.replace("count", "p_count").replace("err", "r_err")

ONE = """int Foo::baz(int size) {
	int total = 0;
	for (int i = 0; i < size; i++) {
		total += i;
	}
	return total;
}
"""
ONE_AFTER = ONE.replace("size", "p_size")

LONG_BODY = "".join("\tx += %d;\n" % i for i in range(45))
LONG = "int Foo::big(int size) {\n\tint x = 0;\n" + LONG_BODY + "\treturn x;\n}\n"
LONG_AFTER = LONG.replace("size", "p_size")

OVERLOADS = """int Foo::set(int value) {
	int total = 0;
	for (int i = 0; i < value; i++) {
		total += i;
	}
	return total;
}

int Foo::set(float value) {
	float total = 0;
	for (int i = 0; i < 3; i++) {
		total += value;
	}
	return (int)total;
}
"""
# both overloads are renamed
OVERLOADS_AFTER = OVERLOADS.replace("value", "p_value")
# only the first overload is renamed: the old name is still declared under the label, so the pair is not confirmed
OVERLOADS_PART = OVERLOADS.replace("int value", "int p_value", 1).replace("i < value", "i < p_value")


class Repo:
    def __init__(self):
        self.dir = tempfile.mkdtemp(prefix="s3b4-")
        self.git("init", "-q")
        self.git("config", "user.email", "t@example.org")
        self.git("config", "user.name", "t")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.dir] + list(args), capture_output=True, text=True, check=True).stdout.strip()

    def commit(self, files, msg="c"):
        for rel, text in files.items():
            p = os.path.join(self.dir, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="") as fh:
                fh.write(text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", msg)
        return self.git("rev-parse", "HEAD")

    def close(self):
        shutil.rmtree(self.dir, ignore_errors=True)


def row(sha, path, old, new, sub=None):
    sub = sub or ("param_prefix_added:r_" if new.startswith("r_") else "param_prefix_added:p_")
    return {"sha": sha, "file": path, "old": old, "new": new, "subkind": sub, "day": "2026-07-03",
            "bin": "from_cutoff", "bulk": "0"}


class B4(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        R.configure(CUR)

    def setUp(self):
        self.repo = Repo()

    def tearDown(self):
        self.repo.close()

    def history(self, before, after, path="core/a.cpp"):
        self.repo.commit({path: before}, "before")
        sha = self.repo.commit({path: after}, "rename")
        return sha

    def test_first_mode_keeps_the_first_renamed_parameter(self):
        sha = self.history(TWO, TWO_AFTER)
        rows = [row(sha, "core/a.cpp", "err", "r_err"), row(sha, "core/a.cpp", "count", "p_count")]
        pool, dropped, counts = B.build(rows, self.repo.dir, 40, "first", ())
        self.assertEqual(len(pool), 1)
        t = pool[0]
        self.assertEqual((t["target_name"], t["developer_name"], t["stratum"], t["n_renames"]),
                         ("count", "p_count", "input_parameter", 2))
        self.assertEqual((t["unit_index"], t["end"], t["target_line"], t["unit_kind"]), (1, 8, 1, "function"))
        self.assertEqual(t["origin"], "developer")
        self.assertEqual(counts["confirmed_recomputed"], 2)

    def test_one_mode_drops_a_unit_with_several_renames(self):
        sha = self.history(TWO, TWO_AFTER)
        rows = [row(sha, "core/a.cpp", "count", "p_count"), row(sha, "core/a.cpp", "err", "r_err")]
        pool, dropped, counts = B.build(rows, self.repo.dir, 40, "one", ())
        self.assertEqual(pool, [])
        self.assertEqual(sorted(d[4] for d in dropped), ["several_renames", "several_renames"])

    def test_output_parameter_tool_origin_and_the_text_before_the_commit(self):
        before = ONE.replace("int size", "int &size")
        sha = self.history(before, before.replace("size", "r_size"))
        pool, _, _ = B.build([row(sha, "core/a.cpp", "size", "r_size")], self.repo.dir, 40, "first", (sha[:10],))
        self.assertEqual(len(pool), 1)
        t = pool[0]
        self.assertEqual((t["stratum"], t["origin"], t["change"]), ("output_parameter", "tool", "added_r"))
        self.assertEqual(t["unit_sha256"], hashlib.sha256(before.encode("utf-8")).hexdigest())
        self.assertEqual(t["parent"], self.repo.git("rev-parse", sha + "^"))

    def test_p_to_r_change(self):
        before = ONE.replace("size", "p_size")
        sha = self.history(before, before.replace("p_size", "r_size"))
        pool, _, _ = B.build([row(sha, "core/a.cpp", "p_size", "r_size", "p_to_r_prefix")], self.repo.dir, 40, "first", ())
        self.assertEqual([(t["change"], t["stratum"]) for t in pool], [("p_to_r", "output_parameter")])

    def test_unit_length_follows_the_cap(self):
        sha = self.history(LONG, LONG_AFTER)
        rows = [row(sha, "core/a.cpp", "size", "p_size")]
        self.assertEqual(B.build(rows, self.repo.dir, 40, "first", ())[0], [])
        pool, _, _ = B.build(rows, self.repo.dir, 60, "first", ())
        self.assertEqual(len(pool), 1)
        self.assertEqual(pool[0]["unit_lines"], 49)

    def test_a_name_that_is_not_declared_after_the_commit_is_not_a_task(self):
        sha = self.history(ONE, ONE_AFTER)
        pool, _, counts = B.build([row(sha, "core/a.cpp", "size", "p_other")], self.repo.dir, 40, "first", ())
        self.assertEqual((pool, counts["confirmed_recomputed"]), ([], 0))

    def test_overloads_with_the_same_label_are_ambiguous(self):
        sha = self.history(OVERLOADS, OVERLOADS_AFTER)
        pool, dropped, counts = B.build([row(sha, "core/a.cpp", "value", "p_value")], self.repo.dir, 40, "first", ())
        self.assertEqual(pool, [])
        self.assertEqual([d[4] for d in dropped], ["ambiguous_unit"])
        self.assertEqual(counts["ambiguous_unit"], 2)

    def test_a_pair_renamed_in_one_overload_only_is_not_confirmed(self):
        sha = self.history(OVERLOADS, OVERLOADS_PART)
        pool, dropped, counts = B.build([row(sha, "core/a.cpp", "value", "p_value")], self.repo.dir, 40, "first", ())
        self.assertEqual((pool, dropped, counts["confirmed_recomputed"]), ([], [], 0))

    def test_a_pair_that_holds_in_two_functions_gives_two_tasks(self):
        two_fns = ONE + "\n" + ONE.replace("baz", "qux")
        sha = self.history(two_fns, two_fns.replace("size", "p_size"))
        pool, _, counts = B.build([row(sha, "core/a.cpp", "size", "p_size")], self.repo.dir, 40, "first", ())
        self.assertEqual(sorted((t["unit_index"], t["label"]) for t in pool),
                         [(1, "method Foo::baz"), (9, "method Foo::qux")])
        self.assertEqual(counts["confirmed_recomputed"], 1)

    def test_two_files_give_two_tasks_and_equal_units_one(self):
        self.repo.commit({"core/a.cpp": ONE, "core/b.cpp": ONE, "core/c.cpp": TWO}, "before")
        sha = self.repo.commit({"core/a.cpp": ONE_AFTER, "core/b.cpp": ONE_AFTER, "core/c.cpp": TWO_AFTER}, "rename")
        rows = [row(sha, "core/a.cpp", "size", "p_size"), row(sha, "core/b.cpp", "size", "p_size"),
                row(sha, "core/c.cpp", "count", "p_count")]
        pool, dropped, _ = B.build(rows, self.repo.dir, 40, "first", ())
        self.assertEqual(sorted(t["path"] for t in pool), ["core/a.cpp", "core/c.cpp"])
        self.assertEqual([d[4] for d in dropped], ["duplicate_unit"])

    def test_the_same_function_in_two_commits_keeps_the_developer_commit(self):
        self.repo.commit({"core/a.cpp": ONE}, "start")
        tool = self.repo.commit({"core/a.cpp": ONE_AFTER}, "sweep")
        dev = self.repo.commit({"core/a.cpp": ONE_AFTER.replace("p_size", "r_size")}, "developer")
        rows = [row(tool, "core/a.cpp", "size", "p_size"), row(dev, "core/a.cpp", "p_size", "r_size", "p_to_r_prefix")]
        pool, dropped, _ = B.build(rows, self.repo.dir, 40, "first", (tool[:10],))
        self.assertEqual([(t["commit"], t["origin"]) for t in pool], [(dev, "developer")])
        self.assertEqual([d[4] for d in dropped], ["same_path_and_line"])

    def test_history_check(self):
        sha = self.history(ONE, ONE_AFTER)
        self.assertIsNone(B.check_history(self.repo.dir, sha, {sha}))
        self.assertIn("not an ancestor", B.check_history(self.repo.dir, self.repo.git("rev-parse", sha + "^"), {sha}))
        self.assertIn("does not hold", B.check_history(self.repo.dir, "0" * 40, {sha}))

    def test_pool_file_holds_no_code(self):
        sha = self.history(ONE, ONE_AFTER)
        pool, dropped, counts = B.build([row(sha, "core/a.cpp", "size", "p_size")], self.repo.dir, 40, "first", ())
        out = tempfile.mkdtemp(prefix="s3b4out-")
        try:
            pp, dp, sp, summary = B.write(out, pool, dropped, counts, {"pair": "godot-b4"})
            with open(pp, encoding="utf-8") as fh:
                text = fh.read()
            self.assertNotIn("total", text)
            self.assertNotIn("for (", text)
            head = text.split("\n")[0].split("\t")
            for col in ("path", "unit_index", "stratum", "target_name", "developer_name", "commit", "parent", "unit_sha256"):
                self.assertIn(col, head)
            self.assertEqual(summary["tasks_at_cap3"], 1)
            self.assertEqual(summary["by_stratum"], {"input_parameter": 1})
        finally:
            shutil.rmtree(out, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
