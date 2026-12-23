#!/usr/bin/env python3
"""Study 3 checkers for the non-naming rules (B6) and the check of the core_ok_s3 metric for a non-naming task.

Rules (HYPOTHESES_v2_study3 Section 1.2)
  G1  Godot    no STL type of the restricted list (std::vector, string, map, ...)
  G6  Godot    an error macro is used in its variant with a message (_MSG, _EDMSG)
  M2  Mozilla  NS_ENSURE_* is not used
  O1  Odoo     cr.commit() is not called, unless the code created the cursor itself, and then with a comment
  O2  Odoo     _() takes a literal; variables are passed as arguments, not formatted inside or outside
  J2  Django   an f-string holds only plain variables or attribute chains
  J3  Django   tests use assertRaisesMessage / assertWarnsMessage, not assertRaises / assertWarns

The checkers work on the text of one unit (a function or a method). For C++ a violation in the signature (the part of
the unit before the opening brace of its body) is not counted, because the signature of a unit stays unchanged.
Comments never suppress a violation: a `pylint: disable` comment marks the violation as `suppressed` (the build of the
task list needs that) and the violation is still returned.

core_ok_nonnaming(task_rule, original, rewritten) answers the metric of Section 2: the rewritten unit parses (no parse
error that the original did not have), keeps its signature, has no violation of the rule of the task, has no violation
of another non-naming rule of the standard that the original did not have, has no empty message where the rule asks for
one, and has no violation of a core naming rule of the standard that the original did not have (Django: classes,
functions, methods, variables and fields; Odoo: parameters; C++: not checked, because the identifiers of the C++ core
are in the signature).

  python3 -I s3_rules.py check --rule G6 --original a.txt --rewritten b.txt [--scope src] [--curation DIR]
  python3 -I s3_rules.py violations --rule J3 --file unit.txt
"""
import argparse
import ast
import bisect
import io
import json
import os
import re
import sys
import textwrap
import threading
import tokenize
from dataclasses import dataclass, field

RULE_LANG = {"G1": "cpp", "G6": "cpp", "M2": "cpp", "O1": "python", "O2": "python", "J2": "python", "J3": "python"}
RULE_STANDARD = {"G1": "godot", "G6": "godot", "M2": "mozilla", "O1": "odoo", "O2": "odoo", "J2": "django", "J3": "django"}
STANDARD_RULES = {"godot": ("G1", "G6"), "mozilla": ("M2",), "odoo": ("O1", "O2"), "django": ("J2", "J3")}

# ------------------------------------------------------------------------------------------------ configuration

_CFG = {"curation": None, "ts": None, "lang_python": None, "django_exemptions": None}


def _find_curation():
    here = os.path.dirname(os.path.abspath(__file__))
    cands = [os.environ.get("ATHENA_CURATION"), here,
             os.path.join(here, "..", "athena2", "athena-corpus", "curation"),
             os.path.join(here, "..", "athena-corpus", "curation"),
             os.path.join(here, "..", "..", "athena2", "athena-corpus", "curation")]
    for c in cands:
        if c and os.path.exists(os.path.join(c, "tsbind.py")):
            return os.path.abspath(c)
    return None


def configure(curation=None, django_exemptions=None):
    """Point the module at the curation package (tsbind.py, lang_python.py, libtsall.so) and, for the naming check of
    Django, at core_exemptions.json. Called by the functions that need them when it was not called before."""
    cur = curation or _CFG["curation"] or _find_curation()
    if cur is None:
        raise RuntimeError("curation package not found: pass --curation or set ATHENA_CURATION")
    if cur not in sys.path:
        sys.path.insert(0, cur)
    _CFG["curation"] = cur
    if django_exemptions:
        _CFG["django_exemptions"] = django_exemptions
    _CFG["ts"] = None
    _CFG["lang_python"] = None


# one TSParser is shared by all threads of a run and is not thread-safe
_TS_LOCK = threading.Lock()


def _ts():
    if _CFG["ts"] is None:
        if _CFG["curation"] is None:
            configure()
        import tsbind
        _CFG["ts"] = tsbind.TreeSitter(tsbind.find_library(None))
    return _CFG["ts"]


def _lang_python():
    if _CFG["lang_python"] is None:
        if _CFG["curation"] is None:
            configure()
        import lang_python
        _CFG["lang_python"] = lang_python
    return _CFG["lang_python"]


@dataclass(frozen=True)
class Violation:
    rule: str
    sub: str
    line: int                  # 1-based line in the text that was given
    detail: str = ""
    suppressed: bool = False   # a pylint-disable / noqa comment is on the line or the line above (O2); not a fix


@dataclass
class Result:
    ok: bool
    reasons: list = field(default_factory=list)
    detail: dict = field(default_factory=dict)


# ------------------------------------------------------------------------------------------------ c++ text

G1_NAMES = {"vector", "string", "wstring", "map", "unordered_map", "set", "unordered_set", "list", "deque",
            "array", "pair", "tuple", "optional", "variant", "function", "shared_ptr", "unique_ptr"}
G_ERR = re.compile(r"\b((?:ERR_FAIL|ERR_CONTINUE|ERR_BREAK|CRASH_COND|CRASH_BAD_INDEX|CRASH_BAD_UNSIGNED_INDEX|"
                   r"CRASH_NOW)[A-Z_]*)\s*\(")
M_ENSURE = re.compile(r"\b(NS_ENSURE_[A-Z_]+)\s*\(")


def strip_cpp(src):
    """Blank comments and string/char literals, keep newlines (same length as the source)."""
    out = []
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        nxt = src[i + 1] if i + 1 < n else ""
        if c == "/" and nxt == "/":
            j = src.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        elif c == "/" and nxt == "*":
            j = src.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append("".join(ch if ch == "\n" else " " for ch in src[i:j]))
            i = j
        elif c == "R" and nxt == '"':
            m = re.match(r'R"([^(\s]{0,16})\(', src[i:])
            if m:
                end = src.find(")" + m.group(1) + '"', i)
                j = n if end < 0 else end + len(m.group(1)) + 2
                out.append("".join(ch if ch == "\n" else " " for ch in src[i:j]))
                i = j
            else:
                out.append(c)
                i += 1
        elif c in "\"'":
            if c == "'" and i > 0 and src[i - 1].isalnum() and nxt.isalnum() and src[i - 1].isdigit():
                out.append(c)
                i += 1
                continue
            j = i + 1
            while j < n and src[j] != c and src[j] != "\n":
                j += 2 if src[j] == "\\" else 1
            j = min(j + 1, n)
            out.append("".join(ch if ch == "\n" else " " for ch in src[i:j]))
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)


def _strip_comments_only(src):
    """Blank comments only (string literals stay), keep newlines."""
    out, i, n = [], 0, len(src)
    while i < n:
        c, nxt = src[i], (src[i + 1] if i + 1 < n else "")
        if c == "/" and nxt == "/":
            j = src.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        elif c == "/" and nxt == "*":
            j = src.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append("".join(ch if ch == "\n" else " " for ch in src[i:j]))
            i = j
        elif c == '"':
            j = i + 1
            while j < n and src[j] != '"' and src[j] != "\n":
                j += 2 if src[j] == "\\" else 1
            j = min(j + 1, n)
            out.append(src[i:j])
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)


def _byte_to_char(text, off):
    return len(text.encode("utf-8")[:off].decode("utf-8", errors="replace"))


def _cpp_function(text):
    """(root, function_definition node, bytes) of the first function definition of the text, or (root, None, bytes)."""
    b = text.encode("utf-8")
    with _TS_LOCK:
        root, err = _ts().parse("cpp", b)
    for n in root.walk():
        if n.type == "function_definition":
            return root, n, b, err
    return root, None, b, err


def _body_start(text, stripped):
    """Character offset of the opening brace of the body of the first function definition; the first brace of the
    text without comments and literals when the text has no function definition."""
    try:
        _root, fn, _b, _err = _cpp_function(text)
    except Exception:
        fn = None
    if fn is not None:
        body = fn.child("body")
        if body is not None:
            return _byte_to_char(text, body.start)
    k = stripped.find("{")
    return k if k >= 0 else -1


def _call_args(stripped, text, open_pos):
    """Raw text of the arguments of the call whose '(' is at open_pos, split at the top-level commas; None when the
    parentheses do not balance."""
    depth, start, args = 0, open_pos + 1, []
    for k in range(open_pos, len(stripped)):
        ch = stripped[k]
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
            if depth == 0:
                args.append(text[start:k])
                return args
        elif ch == "," and depth == 1:
            args.append(text[start:k])
            start = k + 1
    return None


_STR = re.compile(r'(?:u8|u|U|L)?"((?:\\.|[^"\\\n])*)"')
_WRAP = re.compile(r"(?:String|StringName|TTR|RTR|TTRC|DTR|TTRN|RTRN)\s*\((.*)\)\Z", re.S)


def empty_cpp_message(arg):
    """True when the message argument of an error macro is empty: nothing, an empty or blank string literal (also
    several joined), or String() / String("") / TTR("") around such a literal."""
    a = arg.strip()
    if not a:
        return True
    m = _WRAP.match(a)
    if m:
        inner = m.group(1).strip()
        if not inner:
            return True
        a = inner
    lits = _STR.findall(a)
    rest = _STR.sub("", a).strip()
    return bool(lits) and not rest and not "".join(lits).strip()


class _Cpp:
    def __init__(self, text):
        self.text = text
        self.s = strip_cpp(text)
        self.nl = [i for i, ch in enumerate(self.s) if ch == "\n"]
        self.sig_end = _body_start(text, self.s)

    def line(self, pos):
        return bisect.bisect_left(self.nl, pos) + 1

    def in_signature(self, pos):
        return self.sig_end >= 0 and pos < self.sig_end

    def raw_line(self, pos):
        a = self.text.rfind("\n", 0, pos) + 1
        b = self.text.find("\n", pos)
        return self.text[a:(len(self.text) if b < 0 else b)]


def _g6_missing_message(name):
    return not (name.endswith("_MSG") or "_MSG_" in name or name.endswith("EDMSG"))


def _g_msg_macro(name):
    return name.endswith("_MSG") or "_MSG_" in name or name.endswith("EDMSG")


def violations_cpp(rule, text):
    c = _Cpp(text)
    out = []
    if rule == "G1":
        for m in re.finditer(r"\bstd::(\w+)", c.s):
            if m.group(1) in G1_NAMES and not c.in_signature(m.start()):
                out.append(Violation("G1", m.group(1), c.line(m.start()), "std::" + m.group(1)))
    elif rule == "G6":
        for m in G_ERR.finditer(c.s):
            if _g6_missing_message(m.group(1)) and not c.in_signature(m.start()):
                out.append(Violation("G6", m.group(1), c.line(m.start()), m.group(1)))
    elif rule == "M2":
        for m in M_ENSURE.finditer(c.s):
            if re.match(r"\s*#\s*define", c.raw_line(m.start())):
                continue
            if not c.in_signature(m.start()):
                out.append(Violation("M2", m.group(1), c.line(m.start()), m.group(1)))
    else:
        raise ValueError(f"not a C++ rule: {rule}")
    return out


def message_problems_cpp(rule, text):
    """G6: the message argument (the last argument) of every _MSG / _EDMSG macro call must not be empty."""
    if rule != "G6":
        return []
    c = _Cpp(text)
    out = []
    for m in G_ERR.finditer(c.s):
        if not _g_msg_macro(m.group(1)):
            continue
        args = _call_args(c.s, text, m.end() - 1)
        if args is None:
            out.append(f"line {c.line(m.start())}: {m.group(1)}( is not closed")
        elif empty_cpp_message(args[-1]):
            out.append(f"line {c.line(m.start())}: {m.group(1)} has an empty message")
    return out


# ------------------------------------------------------------------------------------------------ python

def _dedent(text):
    """Remove the indentation of the first line from every line that has it (a comment or a line of a string that
    is less indented stays as it is). Line numbers do not change."""
    lines = text.split("\n")
    margin = ""
    for ln in lines:
        if ln.strip():
            margin = ln[: len(ln) - len(ln.lstrip(" \t"))]
            break
    if not margin:
        return text
    return "\n".join(ln[len(margin):] if ln.startswith(margin) else ln for ln in lines)


def _parse_py(text):
    """(tree, dedented text). Raises SyntaxError / ValueError when the text does not parse."""
    t = _dedent(text)
    try:
        return ast.parse(t), t
    except SyntaxError:
        t = textwrap.dedent(text)
        return ast.parse(t), t


def _comment_lines(src):
    out = set()
    try:
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            if tok.type == tokenize.COMMENT:
                out.add(tok.start[0])
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass
    return out


def _is_cr(node):
    if isinstance(node, ast.Name):
        return node.id in ("cr", "_cr", "new_cr")
    if isinstance(node, ast.Attribute):
        return node.attr in ("cr", "_cr")
    return False


def _is_translate(func):
    if isinstance(func, ast.Name) and func.id in ("_", "_lt"):
        return True
    return (isinstance(func, ast.Attribute) and func.attr == "_" and isinstance(func.value, ast.Attribute)
            and func.value.attr == "env")


def _simple_ref(node):
    while isinstance(node, ast.Attribute):
        node = node.value
    return isinstance(node, ast.Name)


def _creates_cursor(node):
    """A call such as registry.cursor(), self.pool.cursor(), odoo.registry(db).cursor()."""
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "cursor"


def _own_cursor_names(tree):
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.With, ast.AsyncWith)):
            for it in node.items:
                if _creates_cursor(it.context_expr) and isinstance(it.optional_vars, ast.Name):
                    names.add(it.optional_vars.id)
        elif isinstance(node, ast.Assign) and _creates_cursor(node.value):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    names.add(t.id)
    return names


def violations_py(rule, text):
    tree, src = _parse_py(text)
    lines = src.split("\n")
    out = []
    if rule == "O1":
        own = _own_cursor_names(tree)
        comments = _comment_lines(src)
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "commit" and _is_cr(node.func.value)):
                continue
            ln = node.lineno
            recv = node.func.value
            if isinstance(recv, ast.Name) and recv.id in own:
                if not any(k in comments for k in (ln, ln - 1, ln - 2)):
                    out.append(Violation("O1", "own_cursor_no_comment", ln, "cursor created in the unit, no comment"))
            else:
                out.append(Violation("O1", "foreign_cursor", ln, "commit on a cursor the unit did not create"))
    elif rule == "O2":
        parent = {}
        for node in ast.walk(tree):
            for ch in ast.iter_child_nodes(node):
                parent[ch] = node
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and _is_translate(node.func) and node.args):
                continue
            ln = node.lineno
            a = node.args[0]
            near = " ".join(lines[max(0, ln - 2): ln])
            dis = bool(re.search(r"pylint:\s*disable|noqa", near))
            sub = None
            if isinstance(a, ast.JoinedStr):
                sub = "fstring_inside"
            elif isinstance(a, ast.BinOp) and isinstance(a.op, (ast.Mod, ast.Add)):
                sub = "format_concat_inside"
            elif isinstance(a, ast.Call) and isinstance(a.func, ast.Attribute) and a.func.attr == "format":
                sub = "format_inside"
            elif not isinstance(a, ast.Constant):
                sub = "non_literal"
            if sub:
                out.append(Violation("O2", sub, ln, "", dis))
            par = parent.get(node)
            if isinstance(par, ast.BinOp) and isinstance(par.op, ast.Mod) and par.left is node:
                out.append(Violation("O2", "percent_outside", ln, "", dis))
            if isinstance(par, ast.Attribute) and par.attr == "format":
                out.append(Violation("O2", "format_outside", ln, "", dis))
    elif rule == "J2":
        for node in ast.walk(tree):
            if isinstance(node, ast.JoinedStr):
                for v in node.values:
                    if isinstance(v, ast.FormattedValue) and not _simple_ref(v.value):
                        out.append(Violation("J2", type(v.value).__name__, v.value.lineno,
                                             "f-string holds a " + type(v.value).__name__))
    elif rule == "J3":
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and isinstance(node.func.value, ast.Name) and node.func.value.id == "self"
                    and node.func.attr in ("assertRaises", "assertWarns")):
                out.append(Violation("J3", node.func.attr, node.lineno, "self." + node.func.attr))
    else:
        raise ValueError(f"not a Python rule: {rule}")
    return out


def message_problems_py(rule, text):
    """J3: the message of every assertRaisesMessage / assertWarnsMessage must not be an empty literal."""
    if rule != "J3":
        return []
    tree, _src = _parse_py(text)
    out = []
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr in ("assertRaisesMessage", "assertWarnsMessage")):
            msg = node.args[1] if len(node.args) > 1 else None
            for kw in node.keywords:
                if kw.arg == "expected_message":
                    msg = kw.value
            if msg is None:
                out.append(f"line {node.lineno}: {node.func.attr} has no message")
            elif isinstance(msg, ast.Constant) and isinstance(msg.value, str) and not msg.value.strip():
                out.append(f"line {node.lineno}: {node.func.attr} has an empty message")
    return out


# ------------------------------------------------------------------------------------------------ public checks

def violations(rule, text):
    """The violations of one rule in the text of a unit, in source order."""
    if rule not in RULE_LANG:
        raise ValueError(f"unknown rule {rule!r}")
    vs = violations_cpp(rule, text) if RULE_LANG[rule] == "cpp" else violations_py(rule, text)
    return sorted(vs, key=lambda v: (v.line, v.sub))


def message_problems(rule, text):
    return message_problems_cpp(rule, text) if RULE_LANG[rule] == "cpp" else message_problems_py(rule, text)


def parse_errors(lang, text):
    """None when the text parses; otherwise a short description of the problem."""
    if lang == "python":
        try:
            _parse_py(text)
            return None
        except (SyntaxError, ValueError, RecursionError) as e:
            return type(e).__name__ + ": " + str(e)[:80]
    _root, fn, _b, err = _cpp_function(text)
    if err:
        return "tree-sitter reports a syntax error"
    if fn is None:
        return "no function definition"
    return None


_TOK = re.compile(r"[A-Za-z_]\w*|\d+(?:\.\d+)?|::|->|&&|\|\||==|!=|<=|>=|<<|>>|\"(?:\\.|[^\"\\])*\"|\S")


def signature(lang, text):
    """A form of the signature that does not depend on layout: a token list for C++ (from the first token of the
    definition, with its template header, to before the body), a dump of the arguments, returns and decorators for
    Python (the first function of the text). None when the text has no function."""
    if lang == "python":
        tree, _src = _parse_py(text)
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                return json.dumps([type(node).__name__, node.name, ast.dump(node.args), ast.dump(node.returns)
                                   if node.returns else "", [ast.dump(d) for d in node.decorator_list]])
        return None
    _root, fn, b, _err = _cpp_function(text)
    if fn is None or fn.child("body") is None:
        return None
    top = fn
    while top.parent is not None and top.parent.type == "template_declaration":
        top = top.parent
    sig = b[top.start:fn.child("body").start].decode("utf-8", errors="replace")
    return json.dumps(_TOK.findall(_strip_comments_only(sig)))


# ------------------------------------------------------------------------------------------------ naming (python)

_ALLCAPS = re.compile(r"[A-Z][A-Z0-9_]*\Z")
_LOWER = re.compile(r"[a-z][a-z0-9]*\Z")
_SNAKE = re.compile(r"[a-z0-9]+(_[a-z0-9]+)+\Z")
_UCAMEL = re.compile(r"[A-Z][A-Za-z0-9]*\Z")
_PREFIXED = re.compile(r"([a-z])([A-Z][A-Za-z0-9]*)\Z")
_LCAMEL = re.compile(r"[a-z]+[A-Z][A-Za-z0-9]*\Z")


def python_unit_kind(text):
    """What a Python unit is: "function" (a function or method, decorators allowed), "class" or "other". A unit that
    does not parse raises SyntaxError."""
    tree, _src = _parse_py(text)
    node = tree.body[0] if tree.body else None
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return "function"
    if isinstance(node, ast.ClassDef):
        return "class"
    return "other"


def shape(name):
    """Coarse shape of a name with leading and trailing underscores removed (as in the naming scan of the pool)."""
    core = name.strip("_")
    if not core:
        return "underscore"
    if len(core) > 1 and _ALLCAPS.match(core) and not core.islower():
        return "ALL_CAPS"
    if _LOWER.match(core):
        return "lowercase"
    if _SNAKE.match(core):
        return "snake_case"
    if _PREFIXED.match(core):
        return _PREFIXED.match(core).group(1) + "-Upper"
    if _LCAMEL.match(core):
        return "lowerCamel"
    if _UCAMEL.match(core):
        return "UpperCamel"
    return "other"


# core naming kinds of the Python standards and the shapes their rule allows (core_rules.json of Study 3)
PY_CORE = {
    "django": {"function": {"lowercase", "snake_case"}, "method": {"lowercase", "snake_case"},
               "variable": {"lowercase", "snake_case"}, "class": {"UpperCamel"}, "field": {"lowercase", "snake_case"}},
    "odoo": {"parameter": {"lowercase", "snake_case"}},
}
# the rule pattern texts of core_exemptions.json that this module knows how to apply
EXEMPT_PATTERNS = {"name begins with assert": re.compile(r"assert"), "name begins with skip": re.compile(r"skip")}


def _load_exemptions(path=None):
    path = path or _CFG["django_exemptions"]
    if not path:
        return None
    with open(path, encoding="utf-8") as fh:
        d = json.load(fh)
    for e in d.get("by_pattern", []):
        if e["pattern"] not in EXEMPT_PATTERNS:
            raise ValueError(f"unknown exemption pattern {e['pattern']!r}: add its expression to EXEMPT_PATTERNS")
    return d


def _call_assigned_names(tree):
    """Names assigned from a call (X = Foo(...), X: T = Foo(...)): the alias of a class made by a factory."""
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    names.add(t.id)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.value, ast.Call) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
    return names


def naming_violations(standard, text, scope="src", exemptions=None):
    """Core naming violations in the declarations of a unit: [(kind, name, line)]. Only the Python standards that have
    a naming core inside a unit body are checked (django, odoo); other standards return []."""
    kinds = PY_CORE.get(standard)
    if kinds is None:
        return []
    tree, src = _parse_py(text)
    # a method that stands alone is wrapped in a class, so that the extractor reads it as in the file (a method kind,
    # the attributes assigned through `self` as fields); the wrapper adds one line
    shift = 0
    node = tree.body[0] if tree.body else None
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.args.args \
            and node.args.args[0].arg in ("self", "cls"):
        src = "class _Unit:\n" + "\n".join(("    " + ln if ln.strip() else ln) for ln in src.split("\n"))
        shift = 1
    lp = _lang_python()
    ff = lp.extract(src.encode("utf-8"))
    if not ff.parse_ok:
        raise SyntaxError("the extractor of the curation package cannot read the unit: " + str(ff.skip_reason))
    ex = exemptions if exemptions is not None else (_load_exemptions() if standard == "django" else None)
    alias = _call_assigned_names(tree)
    out = []
    ls = ff.line_starts
    for d in ff.decls:
        if d.exempt is not None or d.kind not in kinds or d.name == "_Unit":
            continue
        lab = shape(d.name)
        if lab in kinds[d.kind]:
            continue
        if ex:
            # a method of the unit is read as a function when the unit stands alone, so the kind of a name entry
            # (method or function) is matched against either
            if d.kind in ("method", "function") and any(
                    e["name"] == d.name and e["kind"] in ("method", "function") for e in ex.get("by_name", [])):
                continue
            if scope == "tests" and d.kind in ("function", "method") and any(
                    EXEMPT_PATTERNS[e["pattern"]].match(d.name) for e in ex.get("by_pattern", [])):
                continue
            if d.kind == "variable" and lab == "UpperCamel" and d.name in alias and ex.get("by_construct"):
                continue
        out.append((d.kind, d.name, bisect.bisect_right(ls, d.start) - shift))
    return out


# ------------------------------------------------------------------------------------------------ the metric

def core_ok_nonnaming(task_rule, original, rewritten, scope="src", exemptions=None):
    """core_ok_s3 of a non-naming task. `original` and `rewritten` are the texts of the unit before and after."""
    lang, std = RULE_LANG[task_rule], RULE_STANDARD[task_rule]
    reasons, detail = [], {}
    # 1. parse: no error that the original did not have
    e_new, e_old = parse_errors(lang, rewritten), parse_errors(lang, original)
    if e_new and not e_old:
        return Result(False, ["parse_error"], {"parse": e_new})
    if e_new:                                      # both fail: the original was not a valid unit
        detail["original_parse_error"] = e_old
    # 2. signature
    try:
        s_new, s_old = signature(lang, rewritten), signature(lang, original)
    except (SyntaxError, ValueError):
        s_new = s_old = None
    if s_old is None and not e_old:
        return Result(False, ["original_not_a_function_unit"], {})
    if s_new is None or s_new != s_old:
        reasons.append("signature_changed")
    # 3. the rule of the task
    left = violations(task_rule, rewritten)
    if left:
        reasons.append("rule_remains")
        detail["remaining"] = [(v.sub, v.line) for v in left]
    # 4. other non-naming rules of the standard: a rule that the original did not violate
    for other in STANDARD_RULES[std]:
        if other == task_rule:
            continue
        n_new, n_old = len(violations(other, rewritten)), len(violations(other, original))
        if n_new and not n_old:
            reasons.append("new_violation:" + other)
        elif n_new > n_old:
            detail.setdefault("more_violations_of_existing_rule", []).append(other)
    # 5. messages that the rule requires
    probs = message_problems(task_rule, rewritten)
    if probs:
        reasons.append("empty_message")
        detail["messages"] = probs
    # 6. core naming rules that can occur inside the body
    if std in PY_CORE:
        new = naming_violations(std, rewritten, scope, exemptions)
        old = naming_violations(std, original, scope, exemptions)
        old_names = {(k, n) for k, n, _l in old}
        fresh = [(k, n, ln) for k, n, ln in new if (k, n) not in old_names]
        if fresh:
            reasons.append("new_naming_violation")
            detail["naming"] = fresh
        elif len(new) > len(old):
            detail.setdefault("more_violations_of_existing_rule", []).append("naming")
    else:
        detail["naming"] = "not checked: the identifiers of the C++ core are in the signature"
    return Result(not reasons, reasons, detail)


# ------------------------------------------------------------------------------------------------ command line

def _read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--rule", required=True, choices=sorted(RULE_LANG))
    c.add_argument("--original", required=True)
    c.add_argument("--rewritten", required=True)
    c.add_argument("--scope", default="src", choices=["src", "tests"])
    c.add_argument("--curation")
    c.add_argument("--exemptions", help="core_exemptions.json of Django")
    v = sub.add_parser("violations")
    v.add_argument("--rule", required=True, choices=sorted(RULE_LANG))
    v.add_argument("--file", required=True)
    v.add_argument("--curation")
    a = ap.parse_args()
    configure(a.curation, getattr(a, "exemptions", None))
    if a.cmd == "check":
        r = core_ok_nonnaming(a.rule, _read(a.original), _read(a.rewritten), a.scope)
        print(json.dumps({"ok": r.ok, "reasons": r.reasons, "detail": r.detail, "python": sys.version.split()[0]},
                         indent=1, default=str))
        sys.exit(0 if r.ok else 1)
    for x in violations(a.rule, _read(a.file)):
        print(f"{x.rule}\t{x.sub}\t{x.line}\t{int(x.suppressed)}\t{x.detail}")


if __name__ == "__main__":
    main()
