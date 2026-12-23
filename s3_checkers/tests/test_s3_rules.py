#!/usr/bin/env python3
"""Tests of s3_rules.py on small synthetic units.

  python3 -I tests/test_s3_rules.py            (from the directory of s3_rules.py; needs the curation package)
Set ATHENA_CURATION to the curation directory when it is not found next to this tree.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import s3_rules as R  # noqa: E402

DJANGO_EX = None
for cand in (os.environ.get("DJANGO_EXEMPTIONS"),
             os.path.join(HERE, "..", "..", "s3_ontology", "django", "core_exemptions.json"),
             os.path.join(HERE, "..", "..", "athena2", "athena-corpus", "pins", "django", "core_exemptions.json"),
             os.path.join(HERE, "..", "..", "athena-sim", "packs", "django-s3", "core_exemptions.json")):
    if cand and os.path.exists(cand):
        DJANGO_EX = os.path.abspath(cand)
        break
R.configure(django_exemptions=DJANGO_EX)


def subs(rule, text):
    return [(v.sub, v.line) for v in R.violations(rule, text)]


class G1(unittest.TestCase):
    def test_body_hit(self):
        t = "void A::f(int p_x) {\n\tstd::vector<int> v;\n\tstd::move(v);\n}\n"
        self.assertEqual(subs("G1", t), [("vector", 2)])

    def test_signature_not_counted(self):
        t = "void A::f(const std::vector<int> &p_v) {\n\tint x = 1;\n}\n"
        self.assertEqual(subs("G1", t), [])

    def test_comment_and_string_not_counted(self):
        t = 'void A::f() {\n\t// std::vector here\n\tconst char *s = "std::map";\n\t/* std::set */\n}\n'
        self.assertEqual(subs("G1", t), [])

    def test_types_outside_the_list(self):
        t = "void A::f() {\n\tstd::atomic<int> a;\n\tauto x = std::forward<int>(y);\n}\n"
        self.assertEqual(subs("G1", t), [])


class G6(unittest.TestCase):
    def test_variants(self):
        t = ("int A::f(int p_x) {\n\tERR_FAIL_COND_V(p_x < 0, 0);\n\tERR_FAIL_COND_V_MSG(p_x > 9, 0, \"too big\");\n"
             "\tERR_FAIL_INDEX_V_EDMSG(p_x, 3, 0, \"bad\");\n\tCRASH_COND(p_x == 5);\n\tERR_FAIL_NULL(p);\n\treturn 1;\n}\n")
        self.assertEqual(subs("G6", t), [("ERR_FAIL_COND_V", 2), ("CRASH_COND", 5), ("ERR_FAIL_NULL", 6)])

    def test_other_macros_not_counted(self):
        t = 'void A::f() {\n\tERR_PRINT("x");\n\tWARN_PRINT("y");\n\tMY_ERR_FAIL_COND(x);\n}\n'
        self.assertEqual(subs("G6", t), [])

    def test_empty_message(self):
        t = ('void A::f(int p_x) {\n\tERR_FAIL_COND_MSG(p_x < 0, "");\n\tERR_FAIL_COND_V_MSG(p_x, 0, String());\n'
             '\tERR_FAIL_COND_MSG(p_x > 3, "a "\n\t\t"b");\n\tERR_FAIL_COND_MSG(p_x > 4, vformat("n %d", p_x));\n}\n')
        probs = R.message_problems("G6", t)
        self.assertEqual(len(probs), 2)
        self.assertIn("line 2", probs[0])
        self.assertIn("line 3", probs[1])

    def test_message_with_comma_in_string_and_call(self):
        t = 'void A::f() {\n\tERR_FAIL_COND_V_MSG(a == b, Foo(1, 2), "x, y");\n}\n'
        self.assertEqual(R.message_problems("G6", t), [])


class M2(unittest.TestCase):
    def test_hits(self):
        t = ("nsresult A::F() {\n  NS_ENSURE_SUCCESS(rv, rv);\n  NS_ENSURE_TRUE(p, NS_ERROR_FAILURE);\n"
             "  // NS_ENSURE_ARG(x)\n  if (NS_WARN_IF(NS_FAILED(rv))) { return rv; }\n  return NS_OK;\n}\n")
        self.assertEqual(subs("M2", t), [("NS_ENSURE_SUCCESS", 2), ("NS_ENSURE_TRUE", 3)])

    def test_define_not_counted(self):
        t = "#define NS_ENSURE_X(x) NS_ENSURE_TRUE(x, NS_ERROR_FAILURE)\nvoid A::F() {\n  Run();\n}\n"
        self.assertEqual(subs("M2", t), [])


class CppSignatureAndParse(unittest.TestCase):
    A = "void A::f(int p_x, const Vector<int> &r_y) const {\n\tint z = p_x;\n}\n"

    def test_layout_is_free(self):
        b = "void  A::f(int p_x,\n\tconst Vector<int>& r_y) const\n{\n\tint z = 2;\n}\n"
        self.assertEqual(R.signature("cpp", self.A), R.signature("cpp", b.replace("& r_y", " &r_y")))

    def test_changes(self):
        for b in ("void A::f(int p_y, const Vector<int> &r_y) const {\n}\n",
                  "void A::f(int p_x, const Vector<int> &r_y) {\n}\n",
                  "int A::f(int p_x, const Vector<int> &r_y) const {\n}\n"):
            self.assertNotEqual(R.signature("cpp", self.A), R.signature("cpp", b))

    def test_template_header_is_part_of_the_signature(self):
        a = "template <typename T>\nvoid f(T p_x) {\n\tint y = 1;\n}\n"
        b = "template <class T>\nvoid f(T p_x) {\n\tint y = 1;\n}\n"
        self.assertNotEqual(R.signature("cpp", a), R.signature("cpp", b))

    def test_parse(self):
        self.assertIsNone(R.parse_errors("cpp", self.A))
        self.assertIsNotNone(R.parse_errors("cpp", "void A::f( {\n\tint x = ;\n"))
        self.assertIsNotNone(R.parse_errors("cpp", "int x = 1;\n"))


class O1(unittest.TestCase):
    def test_foreign_cursor(self):
        t = "def f(self):\n    self.env.cr.commit()\n    self._cr.commit()\n    cr.commit()\n"
        self.assertEqual([v.sub for v in R.violations("O1", t)], ["foreign_cursor"] * 3)

    def test_own_cursor_needs_a_comment(self):
        t = ("def f(self):\n    with self.pool.cursor() as new_cr:\n        new_cr.execute('x')\n"
             "        new_cr.commit()\n")
        self.assertEqual([v.sub for v in R.violations("O1", t)], ["own_cursor_no_comment"])
        t2 = ("def f(self):\n    with self.pool.cursor() as new_cr:\n        new_cr.execute('x')\n"
              "        # own cursor: the data must be visible to the other worker\n        new_cr.commit()\n")
        self.assertEqual(R.violations("O1", t2), [])
        t3 = ("def f(self):\n    cr = registry.cursor()\n    cr.execute('x')\n    cr.commit()  # own cursor\n")
        self.assertEqual(R.violations("O1", t3), [])

    def test_comment_far_away_does_not_count(self):
        t = ("def f(self):\n    with self.pool.cursor() as new_cr:\n        # old\n        a = 1\n        b = 2\n"
             "        new_cr.commit()\n")
        self.assertEqual([v.sub for v in R.violations("O1", t)], ["own_cursor_no_comment"])

    def test_foreign_cursor_with_comment_is_still_a_violation(self):
        t = "def f(self):\n    # commit because of the mail\n    self.env.cr.commit()\n"
        self.assertEqual([v.sub for v in R.violations("O1", t)], ["foreign_cursor"])


class O2(unittest.TestCase):
    def test_hits(self):
        t = ('def f(self, name):\n    a = _("Hi %s" % name)\n    b = _("Hi {}".format(name))\n    c = _(f"Hi {name}")\n'
             '    d = _(name)\n    e = _("Hi %s") % name\n    g = _("Hi {}").format(name)\n    h = _("Hi %s", name)\n'
             '    i = self.env._("ok")\n    j = _("a" + name)\n')
        self.assertEqual(sorted(subs("O2", t)), sorted([
            ("format_concat_inside", 2), ("format_inside", 3), ("fstring_inside", 4), ("non_literal", 5),
            ("percent_outside", 6), ("format_outside", 7), ("format_concat_inside", 10)]))

    def test_disable_comment_is_a_flag_not_a_fix(self):
        t = "def f(self, name):\n    # pylint: disable=translation-contains-variable\n    return _(name)\n"
        v = R.violations("O2", t)
        self.assertEqual([(x.sub, x.suppressed) for x in v], [("non_literal", True)])

    def test_a_variable_named_underscore_is_not_a_call(self):
        t = "def f(self):\n    for _ in range(3):\n        pass\n    a, _ = 1, 2\n"
        self.assertEqual(subs("O2", t), [])


class J2(unittest.TestCase):
    def test_hits(self):
        t = ('def f(a, x):\n    p = f"{a.b.c} {a}"\n    q = f"{a()}"\n    r = f"{x[0]}"\n    s = f"{a + 1}"\n'
             '    t = f"{x!r:>{a.w}}"\n    u = f"{a.b():x}"\n')
        self.assertEqual(sorted(s for s, _ in subs("J2", t)), ["BinOp", "Call", "Call", "Subscript"])


class J3(unittest.TestCase):
    def test_hits(self):
        t = ("def test_a(self):\n    with self.assertRaises(ValueError):\n        f()\n"
             "    with self.assertRaisesMessage(ValueError, 'bad'):\n        f()\n"
             "    with self.assertWarns(UserWarning) as cm:\n        g()\n    other.assertRaises(KeyError)\n")
        self.assertEqual(subs("J3", t), [("assertRaises", 2), ("assertWarns", 6)])

    def test_empty_message(self):
        t = ("def test_a(self):\n    with self.assertRaisesMessage(ValueError, ''):\n        f()\n"
             "    with self.assertWarnsMessage(UserWarning, msg):\n        f()\n"
             "    with self.assertRaisesMessage(ValueError, expected_message='x'):\n        f()\n")
        probs = R.message_problems("J3", t)
        self.assertEqual(len(probs), 1)
        self.assertIn("line 2", probs[0])


class PythonSignature(unittest.TestCase):
    A = "    @staticmethod\n    def f(a, b=1, *, c: int = 2) -> int:\n        return a\n"

    def test_indentation_and_body_are_free(self):
        b = "@staticmethod\ndef f(a, b=1, *, c: int = 2) -> int:\n    '''doc'''\n    return b\n"
        self.assertEqual(R.signature("python", self.A), R.signature("python", b))

    def test_changes(self):
        for b in ("def f(a, b=1, *, c: int = 2) -> int:\n    return a\n",
                  "@staticmethod\ndef f(a, b=2, *, c: int = 2) -> int:\n    return a\n",
                  "@staticmethod\ndef g(a, b=1, *, c: int = 2) -> int:\n    return a\n",
                  "@staticmethod\ndef f(a, b=1, *, c: int = 2):\n    return a\n"):
            self.assertNotEqual(R.signature("python", self.A), R.signature("python", b))

    def test_comment_at_column_zero_inside_an_indented_unit(self):
        t = "    def f(self):\n# old\n        return 1\n"
        self.assertIsNone(R.parse_errors("python", t))


@unittest.skipUnless(DJANGO_EX, "core_exemptions.json of Django not found")
class Naming(unittest.TestCase):
    def test_django_variable(self):
        t = "def f(a):\n    FooBar = a + 1\n    ok_name = 2\n    _private = 3\n    Alias = make_class(a)\n    return 1\n"
        self.assertEqual([(k, n) for k, n, _l in R.naming_violations("django", t)], [("variable", "FooBar")])

    def test_django_nested_function_and_class(self):
        t = "def f(a):\n    def innerHelper(x):\n        return x\n    class lowercase_cls:\n        pass\n    return 1\n"
        got = sorted((k, n) for k, n, _l in R.naming_violations("django", t))
        self.assertEqual(got, [("class", "lowercase_cls"), ("function", "innerHelper")])

    def test_django_exemptions(self):
        t = "def assertSomething(self, a):\n    return a\n"
        self.assertEqual(len(R.naming_violations("django", t, "src")), 1)
        self.assertEqual(R.naming_violations("django", t, "tests"), [])
        t2 = "def setUp(self):\n    return 1\n"
        self.assertEqual(R.naming_violations("django", t2, "src"), [])

    def test_method_unit_reads_self_attributes_as_fields(self):
        t = "def test_a(self):\n    self.maxDiff = None\n    self.good_name = 1\n"
        self.assertEqual(R.naming_violations("django", t, "tests"), [("field", "maxDiff", 2)])

    def test_odoo_parameter(self):
        t = "def f(self, name):\n    g = lambda someArg: someArg\n    def inner(otherArg):\n        return 1\n    return 1\n"
        got = sorted(n for _k, n, _l in R.naming_violations("odoo", t))
        self.assertEqual(got, ["otherArg"])        # a lambda parameter is exempt in the extractor

    def test_cpp_is_not_checked(self):
        self.assertEqual(R.naming_violations("godot", "void f() {}\n"), [])


class Metric(unittest.TestCase):
    G6_ORIG = ("int A::f(int p_x) {\n\tERR_FAIL_COND_V(p_x < 0, 0);\n\treturn p_x;\n}\n")

    def ok(self, rule, orig, new, **kw):
        return R.core_ok_nonnaming(rule, orig, new, **kw)

    def test_g6_fixed(self):
        new = "int A::f(int p_x) {\n\tERR_FAIL_COND_V_MSG(p_x < 0, 0, \"p_x must not be negative.\");\n\treturn p_x;\n}\n"
        self.assertTrue(self.ok("G6", self.G6_ORIG, new).ok)

    def test_g6_failures(self):
        r = self.ok("G6", self.G6_ORIG, self.G6_ORIG)
        self.assertEqual(r.reasons, ["rule_remains"])
        r = self.ok("G6", self.G6_ORIG,
                    "int A::f(int p_x) {\n\tERR_FAIL_COND_V_MSG(p_x < 0, 0, \"\");\n\treturn p_x;\n}\n")
        self.assertEqual(r.reasons, ["empty_message"])
        r = self.ok("G6", self.G6_ORIG,
                    "int A::f(int p_y) {\n\tERR_FAIL_COND_V_MSG(p_y < 0, 0, \"m\");\n\treturn p_y;\n}\n")
        self.assertEqual(r.reasons, ["signature_changed"])
        r = self.ok("G6", self.G6_ORIG, "int A::f(int p_x) {\n\tERR_FAIL_COND_V_MSG(p_x < 0, 0, \"m\")\n\treturn p_x;\n")
        self.assertEqual(r.reasons, ["parse_error"])

    def test_g6_new_g1_violation(self):
        new = ("int A::f(int p_x) {\n\tstd::vector<int> v;\n\tERR_FAIL_COND_V_MSG(p_x < 0, 0, \"m\");\n"
               "\treturn p_x;\n}\n")
        self.assertEqual(self.ok("G6", self.G6_ORIG, new).reasons, ["new_violation:G1"])
        orig = "int A::f(int p_x) {\n\tstd::vector<int> v;\n\tERR_FAIL_COND_V(p_x < 0, 0);\n\treturn p_x;\n}\n"
        self.assertTrue(self.ok("G6", orig, new).ok)

    def test_g1_signature_kept_with_std_in_it(self):
        orig = "void A::f(const std::vector<int> &p_v) {\n\tstd::map<int, int> m;\n\tm[1] = 2;\n}\n"
        new = "void A::f(const std::vector<int> &p_v) {\n\tHashMap<int, int> m;\n\tm[1] = 2;\n}\n"
        self.assertTrue(self.ok("G1", orig, new).ok)

    def test_m2(self):
        orig = "nsresult A::F() {\n  NS_ENSURE_SUCCESS(rv, rv);\n  return NS_OK;\n}\n"
        new = "nsresult A::F() {\n  if (NS_WARN_IF(NS_FAILED(rv))) {\n    return rv;\n  }\n  return NS_OK;\n}\n"
        self.assertTrue(self.ok("M2", orig, new).ok)

    def test_o1_and_o2(self):
        orig = "    def f(self):\n        self.env.cr.commit()\n        return _(\"a %s\" % 1)\n"
        new = "def f(self):\n    return _(\"a %s\", 1)\n"
        self.assertEqual(self.ok("O1", orig, new).reasons, [])
        # the O1 fix leaves the O2 violation of the original in place: allowed, the original had it too
        self.assertEqual(self.ok("O1", orig, "def f(self):\n    return _(\"a %s\" % 1)\n").reasons, [])
        # a fix of O2 that adds a commit on a foreign cursor is a new O1 violation
        orig2 = "def f(self):\n    return _(\"a %s\" % 1)\n"
        new2 = "def f(self):\n    self.env.cr.commit()\n    return _(\"a %s\", 1)\n"
        self.assertEqual(self.ok("O2", orig2, new2).reasons, ["new_violation:O1"])

    @unittest.skipUnless(DJANGO_EX, "core_exemptions.json of Django not found")
    def test_j2_and_naming(self):
        orig = "    def f(self, a):\n        return f\"{a.get()}\"\n"
        good = "def f(self, a):\n    value = a.get()\n    return f\"{value}\"\n"
        bad = "def f(self, a):\n    Value = 1\n    value = a.get()\n    return f\"{value}\"\n"
        self.assertTrue(self.ok("J2", orig, good).ok)
        self.assertEqual(self.ok("J2", orig, bad).reasons, ["new_naming_violation"])

    @unittest.skipUnless(DJANGO_EX, "core_exemptions.json of Django not found")
    def test_naming_violation_present_in_the_original_is_not_new(self):
        orig = "def f(self, a):\n    def helperA(x):\n        return x\n    return f\"{a.get()}\"\n"
        kept = "def f(self, a):\n    def helperA(x):\n        return x\n    v = a.get()\n    return f\"{v}\"\n"
        added = ("def f(self, a):\n    def helperA(x):\n        return x\n    def helperB(x):\n        return x\n"
                 "    v = a.get()\n    return f\"{v}\"\n")
        self.assertTrue(self.ok("J2", orig, kept).ok)
        self.assertEqual(self.ok("J2", orig, added).reasons, ["new_naming_violation"])

    def test_a_class_unit_is_not_a_task_unit(self):
        cls = "class A:\n    def f(self):\n        return _(\"a %s\" % 1)\n"
        self.assertEqual(self.ok("O2", cls, cls).reasons, ["original_not_a_function_unit"])

    def test_j3(self):
        orig = "def test_a(self):\n    with self.assertRaises(ValueError):\n        f()\n"
        good = "def test_a(self):\n    with self.assertRaisesMessage(ValueError, 'bad value'):\n        f()\n"
        empty = "def test_a(self):\n    with self.assertRaisesMessage(ValueError, ''):\n        f()\n"
        self.assertTrue(self.ok("J3", orig, good).ok)
        self.assertEqual(self.ok("J3", orig, empty).reasons, ["empty_message"])
        self.assertEqual(self.ok("J3", orig, "def test_a(self):\n    with self.assertRaises(ValueError:\n").reasons,
                         ["parse_error"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
