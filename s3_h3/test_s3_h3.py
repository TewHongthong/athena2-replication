"""Tests of s3_h3_apply and of the helpers of s3_h3_run (Python 3.12 or later)."""
import json
import os
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s3_h3_apply as A  # noqa: E402
import s3_h3_run as R  # noqa: E402


def make_repo(files):
    root = tempfile.mkdtemp(prefix="h3test_")
    for rel, text in files.items():
        p = os.path.join(root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="") as fh:
            fh.write(textwrap.dedent(text))
    return A.Repo(root)


def row(path, unit_index, end, target_line, target_name):
    return {"path": path, "unit_index": str(unit_index), "end": str(end), "target_line": str(target_line), "target_name": target_name}


class LocalRename(unittest.TestCase):
    def test_variable_and_shadowing(self):
        repo = make_repo({"django/m.py": '''\
            def outer(a):
                x = 1
                y = [x for x in range(3)]
                z = [x + 1 for _ in range(2)]
                def inner(x):
                    return x
                def inner2():
                    return x
                f(x=x)
                obj.x = x
                print(f"{x} and {obj.x}")
                try:
                    pass
                except ValueError as e:
                    return e
                return x
            '''})
        r = row("django/m.py", 1, 16, 2, "x")
        out = A.apply_rename(repo, r, "count")["django/m.py"].split("\n")
        self.assertEqual(out[1], "    count = 1")
        self.assertEqual(out[2], "    y = [x for x in range(3)]")          # the comprehension binds its own x
        self.assertEqual(out[3], "    z = [count + 1 for _ in range(2)]")
        self.assertEqual(out[4], "    def inner(x):")                       # a parameter of the same name
        self.assertEqual(out[5], "        return x")
        self.assertEqual(out[7], "        return count")                    # a closure reads the variable
        self.assertEqual(out[8], "    f(x=count)")                          # the keyword is the callee's
        self.assertEqual(out[9], "    obj.x = count")                       # an attribute stays
        self.assertEqual(out[10], '    print(f"{count} and {obj.x}")')
        self.assertEqual(out[15], "    return count")

    def test_parameter_and_except_name(self):
        repo = make_repo({"django/m.py": '''\
            class C:
                @classmethod
                def go(cls, val):
                    try:
                        return val
                    except KeyError as err:
                        raise RuntimeError(err)
            '''})
        r = row("django/m.py", 2, 7, 6, "err")
        out = A.apply_rename(repo, r, "error")["django/m.py"]
        self.assertIn("except KeyError as error:", out)
        self.assertIn("RuntimeError(error)", out)
        self.assertIn("return val", out)

    def test_nested_class_in_function(self):
        repo = make_repo({"tests/t.py": '''\
            def test_it():
                class naive:
                    pass
                return naive()
            '''})
        r = row("tests/t.py", 1, 4, 2, "naive")
        out = A.apply_rename(repo, r, "Naive")["tests/t.py"]
        self.assertIn("class Naive:", out)
        self.assertIn("return Naive()", out)

    def test_class_variable_is_not_supported(self):
        repo = make_repo({"django/m.py": '''\
            class C:
                badName = 1
            '''})
        with self.assertRaises(A.ApplyError):
            A.apply_rename(repo, row("django/m.py", 1, 2, 2, "badName"), "good_name")

    def test_not_an_identifier(self):
        repo = make_repo({"django/m.py": "def f():\n    x = 1\n    return x\n"})
        for bad in ("x", "1x", "a b", "class"):
            with self.assertRaises(A.ApplyError):
                A.apply_rename(repo, row("django/m.py", 1, 3, 2, "x"), bad)


class GlobalRename(unittest.TestCase):
    def test_module_level_function(self):
        repo = make_repo({
            "django/pkg/__init__.py": "from .a import CASCADE\nfrom .b import *\n__all__ = ['CASCADE', 'other']\n",
            "django/pkg/a.py": "def CASCADE(x):\n    return x\n\n\nvalue = CASCADE(1)\n",
            "django/pkg/b.py": "import re\nflag = re.S\nCASCADE_NAME = 'ON DELETE CASCADE'\n",
            "django/user1.py": "from django.pkg import CASCADE\n\n\ndef f():\n    return CASCADE(2)\n",
            "django/user2.py": "from django import pkg\n\nx = pkg.CASCADE(3)\n",
            "django/user3.py": "from django.pkg.a import CASCADE as C2\n\nz = C2(4)\n",
            "django/user4.py": "def g(CASCADE):\n    return CASCADE\n",
            "django/user5.py": "import re\n\nm = re.S\n",
        })
        r = row("django/pkg/a.py", 1, 2, 1, "CASCADE")
        out = A.apply_rename(repo, r, "cascade")
        self.assertEqual(sorted(out), ["django/pkg/__init__.py", "django/pkg/a.py", "django/user1.py", "django/user2.py", "django/user3.py"])
        self.assertIn("from .a import cascade", out["django/pkg/__init__.py"])
        self.assertIn("__all__ = ['cascade', 'other']", out["django/pkg/__init__.py"])
        self.assertIn("def cascade(x)", out["django/pkg/a.py"])
        self.assertIn("value = cascade(1)", out["django/pkg/a.py"])
        self.assertIn("from django.pkg import cascade", out["django/user1.py"])
        self.assertIn("return cascade(2)", out["django/user1.py"])
        self.assertIn("x = pkg.cascade(3)", out["django/user2.py"])
        self.assertIn("from django.pkg.a import cascade as C2", out["django/user3.py"])
        self.assertIn("z = C2(4)", out["django/user3.py"])
        self.assertNotIn("django/user4.py", out)       # a parameter of the same name in a module that does not import it
        self.assertNotIn("django/user5.py", out)
        self.assertNotIn("django/pkg/b.py", out)       # the string and re.S stay

    def test_method_renamed_everywhere_but_not_on_external_modules(self):
        repo = make_repo({
            "django/base.py": "import re\n\n\nclass Base:\n    def S(self):\n        return 1\n\n    def go(self):\n        return self.S() + re.S\n",
            "django/sub.py": "from django.base import Base\n\n\nclass Sub(Base):\n    def S(self):\n        return 2\n\n    @property\n    def p(self):\n        return 3\n",
            "tests/t.py": "from django.sub import Sub\n\nv = Sub().S()\nw = getattr(Sub(), 'S')\n",
        })
        out = A.apply_rename(repo, row("django/base.py", 5, 6, 5, "S"), "s")
        self.assertIn("def s(self):", out["django/base.py"])
        self.assertIn("self.s() + re.S", out["django/base.py"])
        self.assertIn("def s(self):", out["django/sub.py"])
        self.assertIn("Sub().s()", out["tests/t.py"])
        self.assertIn("getattr(Sub(), 'S')", out["tests/t.py"])      # strings are not changed

    def test_decorated_method_in_class_unit(self):
        repo = make_repo({"tests/t.py": '''\
            @deco
            class T:
                def test_changelist_ForeignKey(self):
                    pass
            '''})
        r = row("tests/t.py", 1, 4, 3, "test_changelist_ForeignKey")
        kind, _ = A.classify_target(repo.text("tests/t.py"), r)
        self.assertEqual(kind, "member")
        out = A.apply_rename(repo, r, "test_changelist_foreign_key")["tests/t.py"]
        self.assertIn("def test_changelist_foreign_key(self):", out)

    def test_syntax_error_is_an_apply_error(self):
        with self.assertRaises(A.ApplyError):
            A.check_parses({"x.py": "def f(:\n"})


class Rewrite(unittest.TestCase):
    def test_indentation_is_restored(self):
        repo = make_repo({"tests/t.py": "class T:\n    def a(self):\n        return 1\n\n    def b(self):\n        return 2\n"})
        r = {"path": "tests/t.py", "unit_index": "2", "end": "3"}
        out = A.apply_rewrite(repo, r, "def a(self):\n    return 10\n")["tests/t.py"]
        self.assertEqual(out, "class T:\n    def a(self):\n        return 10\n\n    def b(self):\n        return 2\n")
        out = A.apply_rewrite(repo, r, "        def a(self):\n            return 10\n")["tests/t.py"]
        self.assertEqual(out, "class T:\n    def a(self):\n        return 10\n\n    def b(self):\n        return 2\n")
        out = A.apply_rewrite(repo, r, "    def a(self):\n        return 10")["tests/t.py"]
        self.assertTrue(out.endswith("        return 2\n") and "return 10\n\n    def b" in out)


class Helpers(unittest.TestCase):
    def test_translate(self):
        self.assertEqual(R.translate("a.b.Old.test_x", "Old", "New"), "a.b.New.test_x")
        self.assertEqual(R.translate("a.b.Old.test_x", "Old", None), "a.b.Old.test_x")

    def test_eligible(self):
        rows = {"p:test:1": {}, "p:test:2": {}, "p:test:3": {}}
        cov = {"p:test:1": {"tests": [["a", 1.0, 3]]}, "p:test:2": {"tests": []}, "p:test:3": {"tests": [["b", 70.0, 3]]}}
        ok, left = R.eligible_tasks(rows, cov, 60)
        self.assertEqual(sorted(ok), ["p:test:1"])
        self.assertEqual(left, {"p:test:2": "no_covering_test", "p:test:3": "over_time_cap"})

    def test_break_body_and_def_only(self):
        repo = make_repo({"tests/t.py": "class T:\n    @deco\n    def a(self):\n        x = 1\n        return x\n"})
        r = {"path": "tests/t.py", "unit_index": "2", "end": "5", "target_line": "3", "target_name": "a"}
        out = R.break_body(repo, r)["tests/t.py"]
        self.assertEqual(out, 'class T:\n    @deco\n    def a(self):\n        raise RuntimeError("s3 control")\n')
        out = R.def_only_rename(repo, r, "b")["tests/t.py"]
        self.assertIn("    def b(self):", out)

    def test_break_body_with_a_decorated_first_statement(self):
        repo = make_repo({"tests/t.py": "class T:\n    def a(self):\n        @deco\n        def inner():\n            pass\n\n        return inner\n"})
        r = {"path": "tests/t.py", "unit_index": "2", "end": "7", "target_line": "2", "target_name": "a"}
        out = R.break_body(repo, r)["tests/t.py"]
        self.assertEqual(out, 'class T:\n    def a(self):\n        raise RuntimeError("s3 control")\n')

    def test_jobs_from_trials(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "trials.jsonl")
        rows = {"django-b5:test:1": {"pair": "django-b5", "unit_sha256": "aa", "side": "test"}}
        ok = {"django-b5:test:1": {"tests": ["t"], "seconds": 0.1}}
        recs = [
            {"key": "k1", "task": "rename", "pair": "django-b5", "unit_sha256": "aa", "condition": "none", "metrics": {"parse_ok": True}, "parsed": {"suggested_name": "foo"}},
            {"key": "k2", "task": "rename", "pair": "django-b5", "unit_sha256": "aa", "condition": "graph", "metrics": {"parse_ok": True}, "parsed": {"suggested_name": "foo"}},
            {"key": "k3", "task": "rename", "pair": "django-b5", "unit_sha256": "aa", "condition": "none", "metrics": {"parse_ok": False}, "parsed": {}},
            {"key": "k4", "task": "rename", "pair": "django-b5", "unit_sha256": "aa", "condition": "bm25", "metrics": {"parse_ok": True}, "parsed": {"suggested_name": "bar"}},
        ]
        with open(p, "w") as fh:
            for r in recs:
                fh.write(json.dumps(r) + "\n")
        jobs = R.jobs_from_trials([p], rows, ok, {"none", "graph"}, "")
        self.assertEqual(len(jobs), 2)                       # foo (two trials) and the failed parse
        foo = [j for (t, k), j in jobs.items() if j["parse_ok"]][0]
        self.assertEqual(sorted(foo["trials"]), ["k1", "k2"])


if __name__ == "__main__":
    unittest.main()
