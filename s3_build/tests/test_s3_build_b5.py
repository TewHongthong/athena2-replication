#!/usr/bin/env python3
"""Tests of s3_build_b5.py on small synthetic checkouts (Python, C++ and C# files) and synthetic scan rows.

  ATHENA_CURATION=<curation dir> python3 -I tests/test_s3_build_b5.py
"""
import collections
import csv
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import s3_build_b5 as B  # noqa: E402
import s3_rules as R  # noqa: E402

CUR = os.environ.get("ATHENA_CURATION")
for cand in (CUR, os.path.join(HERE, "..", "..", "athena2", "athena-corpus", "curation")):
    if cand and os.path.exists(os.path.join(cand, "tools", "select_tasks.py")):
        CUR = os.path.abspath(cand)
        break

EXEMPTIONS = {"schema": 1, "standard": "django", "language": "python", "by_structure": [],
              "by_name": [{"name": "setUp", "kind": "method", "note": "hook"}],
              "by_pattern": [{"kind": "function", "pattern": "name begins with assert", "scope": "test files",
                              "note": ""}],
              "by_construct": [{"kind": "variable", "construct": "an InitialCaps name assigned from a call",
                                "how": "checked on the AST"}],
              "removed_by_author_at_confirmation": None}

PY_ONE = """import os


def first_func(a):
    myVar = a + 1
    other_var = myVar * 2
    result = other_var - 1
    value = result + 1
    return value


def second_func(a):
    firstVar = a + 1
    secondVar = firstVar * 2
    third_var = secondVar - 1
    value = third_var + 1
    return value


def alias_func(a):
    Model = get_model(a)
    other_var = Model.x * 2
    result = other_var - 1
    value = result + 1
    return value
"""

PY_COPY = """def first_func(a):
    myVar = a + 1
    other_var = myVar * 2
    result = other_var - 1
    value = result + 1
    return value
"""

ODOO = """class Thing(models.Model):
    def compute(self, fooBar, other):
        total = fooBar + other
        total += 1
        total += 2
        return total
"""

CPP_METHOD = """nsresult Foo::getValue(int aX) {
  int a = aX;
  int b = a + 1;
  int c = b + 2;
  return c;
}
"""

CPP_GENERATED = "// THIS IS A GENERATED FILE. PLEASE DO NOT EDIT.\n" + CPP_METHOD

CPP_CLASS_ONE = """class Foo {
 public:
  void Method();
  int Other();
 private:
  int mCount;
  int badName;
  int mOther;
};
"""

CPP_CLASS_TWO = """class Bar {
 public:
  void Method();
  int Other();
 private:
  int mCount;
  int badName;
  int worseName;
};
"""

CS_METHOD = """namespace N
{
    public class C
    {
        public int doThing(int a)
        {
            int b = a + 1;
            int c = b + 2;
            return c;
        }
    }
}
"""

CS_FIELDS = """namespace N
{
    public class One
    {
        public int badField;
        public int GoodField;
        public int MoreOk;
        public int AlsoOk;
        public int StillOk;
    }

    public class Two
    {
        public int badOne;
        public int badTwo;
        public int GoodField;
        public int MoreOk;
        public int AlsoOk;
    }
}
"""


def row(path, line, slot, name, label, note, ok="1"):
    return {"path": path, "line": str(line), "slot": slot, "kind": slot, "name": name, "label": label, "note": note,
            "unit_ok": ok}


def line_of(text, needle):
    for i, ln in enumerate(text.split("\n"), 1):
        if needle in ln:
            return i
    raise KeyError(needle)


class Repo:
    def __init__(self, files):
        self.dir = tempfile.mkdtemp(prefix="s3b5-")
        for rel, text in files.items():
            p = os.path.join(self.dir, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="") as fh:
                fh.write(text)

    def close(self):
        shutil.rmtree(self.dir, ignore_errors=True)


def reasons(dropped):
    return collections.Counter((d[4], d[3]) for d in dropped)


class PythonPairs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exfile = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
        json.dump(EXEMPTIONS, cls.exfile)
        cls.exfile.close()
        R.configure(CUR, cls.exfile.name)

    @classmethod
    def tearDownClass(cls):
        os.unlink(cls.exfile.name)

    def rows(self):
        return [row("django/a.py", line_of(PY_ONE, "myVar = a"), "variable", "myVar", "lowerCamel", "variable|src"),
                row("django/a.py", line_of(PY_ONE, "firstVar = a"), "variable", "firstVar", "lowerCamel", "variable|src"),
                row("django/a.py", line_of(PY_ONE, "secondVar = f"), "variable", "secondVar", "lowerCamel",
                    "variable|src"),
                row("django/a.py", line_of(PY_ONE, "Model = get_model"), "variable", "Model", "UpperCamel",
                    "variable|src")]

    def test_one_violation_per_unit_and_the_exemption(self):
        repo = Repo({"django/a.py": PY_ONE})
        try:
            pool, dropped, counts = B.build("django", self.rows(), repo.dir, "one")
        finally:
            repo.close()
        self.assertEqual([(p["target_name"], p["unit_kind"], p["n_violations"]) for p in pool],
                         [("myVar", "function", 1)])
        r = reasons(dropped)
        self.assertEqual(r[("several_violations", "firstVar")], 1)
        self.assertEqual(r[("several_violations", "secondVar")], 1)
        self.assertEqual(r[("exempt_by_rule", "Model")], 1)
        self.assertEqual(counts["variable"]["kept"], 1)

    def test_first_mode_keeps_the_first_violation_of_a_unit(self):
        repo = Repo({"django/a.py": PY_ONE})
        try:
            pool, dropped, _ = B.build("django", self.rows(), repo.dir, "first")
        finally:
            repo.close()
        self.assertEqual(sorted(p["target_name"] for p in pool), ["firstVar", "myVar"])
        self.assertEqual(reasons(dropped)[("not_first_in_unit", "secondVar")], 1)
        self.assertEqual({p["target_name"]: p["n_violations"] for p in pool}, {"myVar": 1, "firstVar": 2})

    def test_a_row_without_a_unit_is_not_a_task(self):
        repo = Repo({"django/a.py": PY_ONE})
        try:
            rows = [row("django/a.py", 2, "variable", "myVar", "lowerCamel", "variable|src", ok="0")]
            pool, dropped, _ = B.build("django", rows, repo.dir, "one")
        finally:
            repo.close()
        self.assertEqual((pool, dropped), ([], []))

    def test_identical_units_in_two_files_count_once(self):
        repo = Repo({"django/a.py": PY_COPY, "django/b.py": PY_COPY})
        try:
            rows = [row(p, 2, "variable", "myVar", "lowerCamel", "variable|src") for p in ("django/a.py", "django/b.py")]
            pool, dropped, _ = B.build("django", rows, repo.dir, "one")
        finally:
            repo.close()
        self.assertEqual([p["path"] for p in pool], ["django/a.py"])
        self.assertEqual(reasons(dropped)[("duplicate_unit", "myVar")], 1)

    def test_odoo_scope_and_parameter(self):
        repo = Repo({"addons/m/models/a.py": ODOO})
        try:
            rows = [row("addons/m/models/a.py", 2, "parameter", "fooBar", "lowerCamel", "parameter|src"),
                    row("addons/m/tests/test_a.py", 2, "parameter", "other", "lowerCamel", "parameter|tests")]
            pool, dropped, _ = B.build("odoo", rows, repo.dir, "one")
        finally:
            repo.close()
        self.assertEqual([(p["target_name"], p["stratum"]) for p in pool], [("fooBar", "parameter")])
        self.assertEqual(reasons(dropped)[("tests_scope", "other")], 1)

    def test_missing_file_is_reported(self):
        repo = Repo({"django/a.py": PY_ONE})
        try:
            pool, dropped, _ = B.build("django", [row("django/gone.py", 3, "variable", "x", "lowerCamel", "variable|src")],
                                       repo.dir, "one")
        finally:
            repo.close()
        self.assertEqual((pool, reasons(dropped)[("missing_file", "x")]), ([], 1))


class CppAndCSharp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        R.configure(CUR)

    def test_mozilla_method_generated_keyword_and_class(self):
        repo = Repo({"dom/a.cpp": CPP_METHOD, "dom/gen.cpp": CPP_GENERATED, "dom/c1.h": CPP_CLASS_ONE,
                     "dom/c2.h": CPP_CLASS_TWO})
        try:
            note = "field|class;field|class|private"
            rows = [row("dom/a.cpp", 1, "method", "getValue", "lowerCamel", ""),
                    row("dom/a.cpp", 1, "method", "if", "lowercase", ""),
                    row("dom/gen.cpp", 2, "method", "getValue", "lowerCamel", ""),
                    row("dom/c1.h", line_of(CPP_CLASS_ONE, "badName"), "field", "badName", "lowerCamel", note),
                    row("dom/c2.h", line_of(CPP_CLASS_TWO, "badName"), "field", "badName", "lowerCamel", note),
                    row("dom/c2.h", line_of(CPP_CLASS_TWO, "worseName"), "field", "worseName", "lowerCamel", note)]
            pool, dropped, _ = B.build("mozilla", rows, repo.dir, "one")
        finally:
            repo.close()
        got = sorted((p["path"], p["target_name"], p["unit_kind"], p["stratum"]) for p in pool)
        self.assertEqual(got, [("dom/a.cpp", "getValue", "function", "method"),
                               ("dom/c1.h", "badName", "class", "field_nonpublic")])
        r = reasons(dropped)
        self.assertEqual(r[("keyword_name", "if")], 1)
        self.assertEqual(r[("generated_header", "getValue")], 1)
        self.assertEqual(r[("several_violations", "badName")], 1)
        self.assertEqual(r[("several_violations", "worseName")], 1)

    def test_a_violating_method_inside_a_class_counts_against_the_class(self):
        text = """class Foo {
 public:
  int getThing();
  void Method();
 private:
  int mCount;
  int badName;
};

int Foo::getThing() {
  return 1;
}
"""
        cls_inline = text.split("\n\n")[0] + "\n"
        inline = cls_inline.replace("int getThing();", "int getThing() { return mCount + 1; }")
        repo = Repo({"dom/c.h": inline})
        try:
            note = "field|class;field|class|private"
            rows = [row("dom/c.h", line_of(inline, "badName"), "field", "badName", "lowerCamel", note),
                    row("dom/c.h", line_of(inline, "getThing"), "method", "getThing", "lowerCamel", "", ok="0")]
            pool, dropped, _ = B.build("mozilla", rows, repo.dir, "one")
        finally:
            repo.close()
        self.assertEqual(pool, [])
        self.assertEqual(reasons(dropped)[("several_violations", "badName")], 1)

    def test_dotnet_method_fields_and_interop(self):
        repo = Repo({"src/libraries/X/C.cs": CS_METHOD, "src/libraries/X/F.cs": CS_FIELDS,
                     "src/libraries/Common/src/Interop/I.cs": CS_METHOD})
        try:
            rows = [row("src/libraries/X/C.cs", line_of(CS_METHOD, "doThing"), "method", "doThing", "lowerCamel", ""),
                    row("src/libraries/X/F.cs", line_of(CS_FIELDS, "badField"), "public_field", "badField",
                        "lowerCamel", ""),
                    row("src/libraries/X/F.cs", line_of(CS_FIELDS, "badOne"), "public_field", "badOne", "lowerCamel", ""),
                    row("src/libraries/X/F.cs", line_of(CS_FIELDS, "badTwo"), "public_field", "badTwo", "lowerCamel", ""),
                    row("src/libraries/Common/src/Interop/I.cs", line_of(CS_METHOD, "doThing"), "method", "doThing",
                        "lowerCamel", "")]
            pool, dropped, _ = B.build("dotnet", rows, repo.dir, "one")
        finally:
            repo.close()
        got = sorted((p["target_name"], p["unit_kind"], p["stratum"]) for p in pool)
        self.assertEqual(got, [("badField", "type", "public_field"), ("doThing", "function", "method")])
        r = reasons(dropped)
        self.assertEqual(r[("interop_path", "doThing")], 1)
        self.assertEqual(r[("several_violations", "badOne")], 1)
        self.assertEqual(r[("several_violations", "badTwo")], 1)

    def test_interop_rule_is_a_directory_named_interop_or_a_file_name(self):
        self.assertTrue(B.is_interop("src/a/Interop/b.cs"))
        self.assertTrue(B.is_interop("src/a/b/Interop.Foo.cs"))
        self.assertFalse(B.is_interop("src/a/InteropServices/b.cs"))
        self.assertFalse(B.is_interop("src/a/b/Foo.cs"))


class Outputs(unittest.TestCase):
    def test_pool_file_has_no_code_and_the_columns_of_the_selection(self):
        R.configure(CUR)
        repo = Repo({"addons/m/models/a.py": ODOO})
        out = tempfile.mkdtemp(prefix="s3b5out-")
        try:
            pool, dropped, counts = B.build("odoo", [row("addons/m/models/a.py", 2, "parameter", "fooBar", "lowerCamel",
                                                         "parameter|src")], repo.dir, "one")
            pp, dp, sp, summary = B.write(out, "odoo", pool, dropped, counts, {"pair": "odoo"})
            with open(pp, newline="", encoding="utf-8") as fh:
                text = fh.read()
            self.assertNotIn("def compute", text)
            self.assertNotIn("total", text)
            head = text.split("\n")[0].split("\t")
            for col in ("path", "unit_index", "stratum", "target_line", "target_name", "unit_sha256"):
                self.assertIn(col, head)
            self.assertEqual(summary["tasks_at_cap3"]["pair"], 1)
            self.assertEqual(summary["unit_kinds"], {"class": 1})
        finally:
            repo.close()
            shutil.rmtree(out, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
