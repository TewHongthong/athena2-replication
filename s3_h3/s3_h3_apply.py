"""Apply a Study 3 output to a Django checkout (H3-S3).

Two kinds of output:
  rewrite  B6: the whole rewritten unit replaces lines unit_index..end of the file.
  rename   B5: a new name for the identifier that the task names.  The rename is made with the rules below; the
           same rules apply to every output, so a failure that comes from the rules is the same for selection
           and none.

Rename rules (Python 3.12 or later: the positions of names inside f-strings are needed):
  * The target is found from the unit: if the identifier is declared at the first line of the unit, the target is
    the unit itself (a function, method or class); otherwise it is a name inside the unit.
  * A name inside the unit, and a function or class nested in another function, is local: only the name nodes of
    that scope are renamed (parameters, assignments, loads, nested definitions, except-handler names), and a
    nested scope that binds the same name again is left alone.
  * A module-level function or class is renamed in its module, in every `from M import name` of it (the name in
    the import, not an `as` alias) and every use of it in the importing module, through the modules that
    re-export it (explicit imports and `import *` of a module without a conflicting __all__), in every
    `module.name` access where the module is a module of the repository, and in the entries of __all__.
  * A member of a class (a method, or a class nested in a class) is renamed in every definition and every
    attribute access of that name in the repository, except an attribute of a module that is not in the
    repository (re.S stays). Strings, comments and keyword arguments of calls are not changed.
  * Every file that changes must still parse; otherwise the output fails (apply_error).
"""
import ast
import os
import re
import sys
from collections import defaultdict

ROOTS = ("django", "tests")
_SKIP_DIRS = {".git", "js_tests", "node_modules", "docs", "scripts", "extras", "__pycache__"}


class ApplyError(Exception):
    pass


# ---------------------------------------------------------------------------------------------- file access
class Repo:
    """A checkout; reads files once and keeps a list of the python files under django/ and tests/."""

    def __init__(self, root):
        self.root = os.path.realpath(root)
        self._text = {}
        self._files = None

    def files(self):
        if self._files is None:
            out = []
            for top in ROOTS:
                for dp, dn, fn in os.walk(os.path.join(self.root, top)):
                    dn[:] = sorted(d for d in dn if d not in _SKIP_DIRS)
                    for f in sorted(fn):
                        if f.endswith(".py"):
                            out.append(os.path.relpath(os.path.join(dp, f), self.root).replace(os.sep, "/"))
            self._files = out
        return self._files

    def text(self, rel):
        if rel not in self._text:
            with open(os.path.join(self.root, rel), encoding="utf-8", newline="") as fh:
                self._text[rel] = fh.read()
        return self._text[rel]

    def forget(self, rel):
        self._text.pop(rel, None)

    def module_name(self, rel):
        parts = rel[:-3].split("/")
        if parts[0] == "tests":
            parts = parts[1:]
        if parts and parts[-1] == "__init__":
            parts = parts[:-1]
        return ".".join(parts)


# ---------------------------------------------------------------------------------------------- edit helpers
def _line_starts(text):
    starts = [0]
    for m in re.finditer(r"\n", text):
        starts.append(m.end())
    return starts


class _Pos:
    """Converts (lineno, utf-8 byte column) of the ast into a character offset of the text."""

    def __init__(self, text):
        self.text = text
        self.starts = _line_starts(text)
        self.lines = text.split("\n")

    def off(self, lineno, byte_col):
        line = self.lines[lineno - 1]
        col = len(line.encode("utf-8")[:byte_col].decode("utf-8", "ignore"))
        return self.starts[lineno - 1] + col


def _apply_spans(text, spans, old, new):
    """spans: set of character offsets where `old` starts (inside text)."""
    out = []
    last = 0
    for o in sorted(spans):
        if text[o:o + len(old)] != old:
            raise ApplyError(f"position check failed at {o}")
        out.append(text[last:o])
        out.append(new)
        last = o + len(old)
    out.append(text[last:])
    return "".join(out)


def _find_after(text, pos, start, pattern):
    """Offset of the first group of `pattern` searched from start..end of the line of the node."""
    m = re.compile(pattern).search(text, start)
    if not m:
        return None
    return m.start(1)


# ---------------------------------------------------------------------------------------------- scope rules
def _binds(node_body, old, params):
    """True when a function-like scope binds `old` itself (parameter or assignment without global/nonlocal)."""
    if old in params:
        return True
    declared = False
    bound = False
    stack = list(node_body)
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.Global, ast.Nonlocal)) and old in n.names:
            declared = True
        elif isinstance(n, ast.Name) and n.id == old and isinstance(n.ctx, (ast.Store, ast.Del)):
            bound = True
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if n.name == old:
                bound = True
            stack.extend(n.decorator_list)
            continue  # do not look into nested scopes for assignments
        elif isinstance(n, ast.Lambda):
            continue
        elif isinstance(n, ast.ExceptHandler) and n.name == old:
            bound = True
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            for a in n.names:
                if (a.asname or a.name.split(".")[0]) == old:
                    bound = True
        stack.extend(ast.iter_child_nodes(n))
    return bound and not declared


def _all_params(args):
    out = [a.arg for a in args.posonlyargs + args.args + args.kwonlyargs]
    if args.vararg:
        out.append(args.vararg.arg)
    if args.kwarg:
        out.append(args.kwarg.arg)
    return set(out)


class _Local(ast.NodeVisitor):
    """Collects the places of `old` that belong to the scope that is visited (positions in the ast's terms)."""

    def __init__(self, old, text, pos):
        self.old = old
        self.text = text
        self.pos = pos
        self.found = set()

    def add_at(self, lineno, byte_col):
        self.found.add(self.pos.off(lineno, byte_col))

    def _def_name(self, node, kw):
        o = self.pos.off(node.lineno, node.col_offset)
        i = _find_after(self.text, self.pos, o, r"\b%s\s+(%s)\b" % (kw, re.escape(self.old)))
        if i is not None:
            self.found.add(i)

    def visit_Name(self, node):
        if node.id == self.old:
            self.add_at(node.lineno, node.col_offset)

    def visit_arg(self, node):
        if node.arg == self.old:
            self.add_at(node.lineno, node.col_offset)
        if node.annotation:
            self.visit(node.annotation)

    def visit_ExceptHandler(self, node):
        if node.type:
            self.visit(node.type)
        if node.name == self.old:
            o = self.pos.off(node.lineno, node.col_offset)
            m = re.compile(r"\bas\s+(%s)\b" % re.escape(self.old)).search(self.text, o)
            if m:
                self.found.add(m.start(1))
        for s in node.body:
            self.visit(s)

    def visit_Global(self, node):
        self._names_stmt(node)

    visit_Nonlocal = visit_Global

    def _names_stmt(self, node):
        if self.old in node.names:
            o = self.pos.off(node.lineno, node.col_offset)
            end = self.pos.off(node.end_lineno, node.end_col_offset)
            for m in re.finditer(r"\b%s\b" % re.escape(self.old), self.text[o:end]):
                self.found.add(o + m.start())

    def _function(self, node):
        for d in node.decorator_list:
            self.visit(d)
        a = node.args
        for d in a.defaults + [x for x in a.kw_defaults if x is not None]:
            self.visit(d)
        if node.returns:
            self.visit(node.returns)
        if node.name == self.old:
            self._def_name(node, "def")
        params = _all_params(a)
        if _binds(node.body, self.old, params):
            return
        for arg in a.posonlyargs + a.args + a.kwonlyargs + [x for x in (a.vararg, a.kwarg) if x]:
            self.visit_arg(arg)
        for s in node.body:
            self.visit(s)

    visit_FunctionDef = _function
    visit_AsyncFunctionDef = _function

    def visit_scope(self, node):
        """The scope in which the rename is made: its own binding is the one that is renamed."""
        if isinstance(node, ast.ClassDef):
            for b in node.bases:
                self.visit(b)
            for s in node.body:
                self.visit(s)
            return
        a = node.args
        for d in a.defaults + [x for x in a.kw_defaults if x is not None]:
            self.visit(d)
        for arg in a.posonlyargs + a.args + a.kwonlyargs + [x for x in (a.vararg, a.kwarg) if x]:
            self.visit_arg(arg)
        for s in node.body:
            self.visit(s)

    def visit_Lambda(self, node):
        a = node.args
        for d in a.defaults + [x for x in a.kw_defaults if x is not None]:
            self.visit(d)
        if self.old in _all_params(a):
            return
        self.visit(node.body)

    def visit_ClassDef(self, node):
        for d in node.decorator_list:
            self.visit(d)
        for b in node.bases:
            self.visit(b)
        for k in node.keywords:
            self.visit(k.value)
        if node.name == self.old:
            self._def_name(node, "class")
        if _binds(node.body, self.old, set()):
            return
        for s in node.body:
            self.visit(s)

    def _comp(self, node):
        targets = set()
        for g in node.generators:
            for n in ast.walk(g.target):
                if isinstance(n, ast.Name):
                    targets.add(n.id)
        self.visit(node.generators[0].iter)
        if self.old in targets:
            return
        for i, g in enumerate(node.generators):
            if i:
                self.visit(g.iter)
            self.visit(g.target)
            for c in g.ifs:
                self.visit(c)
        if isinstance(node, ast.DictComp):
            self.visit(node.key)
            self.visit(node.value)
        else:
            self.visit(node.elt)

    visit_ListComp = visit_SetComp = visit_GeneratorExp = visit_DictComp = _comp

    def visit_keyword(self, node):
        self.visit(node.value)

    def visit_Attribute(self, node):
        self.visit(node.value)


def _parse_span(text_lines, a, b):
    """Parse lines a..b (1-based, inclusive) that may be indented; returns (tree, wrapped text, line offset)."""
    seg = "".join(text_lines[a - 1:b])
    if seg[:1] in (" ", "\t"):
        src = "if 1:\n" + seg
        off = 1
    else:
        src = seg
        off = 0
    return ast.parse(src), src, off


def rename_local_in_lines(file_text, a, b, old, new):
    """Rename the local name `old` inside lines a..b (1-based) of file_text; returns the new file text."""
    lines = file_text.splitlines(keepends=True)
    tree, src, off = _parse_span(lines, a, b)
    pos = _Pos(src)
    v = _Local(old, src, pos)
    stmts = tree.body[0].body if off else tree.body
    for s in stmts:
        if s is stmts[0] and isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            v.visit_scope(s)
        else:
            v.visit(s)
    if not v.found:
        raise ApplyError("name not found in its unit")
    new_src = _apply_spans(src, v.found, old, new)
    if off:
        new_src = new_src[len("if 1:\n"):]
    seg_old = "".join(lines[a - 1:b])
    if seg_old[:1] not in (" ", "\t") and off:
        raise ApplyError("indent mismatch")
    return "".join(lines[:a - 1]) + new_src + "".join(lines[b:])


# ---------------------------------------------------------------------------------------------- module level names
def _resolve_from(modname, is_pkg, node):
    """Absolute dotted name of the module of an ImportFrom."""
    if node.level == 0:
        return node.module or ""
    base = modname.split(".") if modname else []
    if not is_pkg:
        base = base[:-1]
    if node.level > 1:
        base = base[:len(base) - (node.level - 1)]
    return ".".join(base + ([node.module] if node.module else []))


def _top_level_all(tree):
    """The strings of a top-level __all__ list or tuple, or None."""
    out = None
    for n in tree.body:
        if isinstance(n, (ast.Assign, ast.AugAssign)):
            tg = n.targets if isinstance(n, ast.Assign) else [n.target]
            if any(isinstance(t, ast.Name) and t.id == "__all__" for t in tg) and isinstance(n.value, (ast.List, ast.Tuple)):
                out = (out or []) + [e.value for e in n.value.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)]
    return out


def _entity_modules(repo, def_module, old, candidates):
    """Modules in which the name `old` of def_module is visible as the same object (re-exports)."""
    mods = {def_module}
    trees = {}
    infos = {}
    for rel in candidates:
        try:
            trees[rel] = ast.parse(repo.text(rel))
        except SyntaxError:
            continue
        infos[rel] = (repo.module_name(rel), rel.endswith("__init__.py"))
    changed = True
    while changed:
        changed = False
        for rel, tree in trees.items():
            mn, is_pkg = infos[rel]
            if mn in mods:
                continue
            for n in tree.body:
                if isinstance(n, ast.ImportFrom):
                    src = _resolve_from(mn, is_pkg, n)
                    if src not in mods:
                        continue
                    for a in n.names:
                        if a.name == old and a.asname is None:
                            mods.add(mn)
                            changed = True
                        elif a.name == "*":
                            allv = None
                            # public names of the source module: __all__ if it has one
                            for r2, t2 in trees.items():
                                if infos[r2][0] == src:
                                    allv = _top_level_all(t2)
                            if allv is None or old in allv:
                                mods.add(mn)
                                changed = True
    return mods


def _dotted(node):
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return ".".join(reversed(parts))
    return None


def _module_aliases(tree, modname, is_pkg, repo_modules):
    """alias name -> dotted module for the imports of a file that name modules of the repository."""
    out = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.asname:
                    out[a.asname] = a.name
                else:
                    out[a.name.split(".")[0]] = a.name.split(".")[0]
                    out[a.name] = a.name
        elif isinstance(n, ast.ImportFrom):
            src = _resolve_from(modname, is_pkg, n)
            for a in n.names:
                if a.name == "*":
                    continue
                full = (src + "." if src else "") + a.name
                if full in repo_modules:
                    out[a.asname or a.name] = full
    return out


def rename_module_level(repo, rel, unit_index, old, new, node_kind):
    """Edits {path: text} for the rename of a module-level function or class."""
    def_module = repo.module_name(rel)
    word = re.compile(r"\b%s\b" % re.escape(old))
    cands = [f for f in repo.files() if word.search(repo.text(f)) and f != rel]
    cands.insert(0, rel)
    mods = _entity_modules(repo, def_module, old, cands)
    repo_modules = {repo.module_name(f) for f in repo.files()}
    edits = {}
    for f in cands:
        text = repo.text(f)
        try:
            tree = ast.parse(text)
        except SyntaxError:
            continue
        mn = repo.module_name(f)
        is_pkg = f.endswith("__init__.py")
        pos = _Pos(text)
        found = set()
        # names visible as the entity in this module
        in_scope = mn in mods
        # imports of the name from a module of the entity (also when the file does not re-export it)
        imported_here = False
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom):
                src = _resolve_from(mn, is_pkg, n)
                if src in mods:
                    for a in n.names:
                        if a.name == old:
                            o = pos.off(n.lineno, n.col_offset)
                            end = pos.off(n.end_lineno, n.end_col_offset)
                            stmt = text[o:end]
                            k = stmt.find("import")
                            m = re.compile(r"\b%s\b" % re.escape(old)).search(stmt, k)
                            if m:
                                found.add(o + m.start())
                            if a.asname is None:
                                imported_here = True
        if in_scope or imported_here:
            v = _Local(old, text, pos)
            for s in tree.body:
                # top-level definitions of the entity itself
                if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and s.name == old and (f != rel or s.lineno == unit_index):
                    v.visit(s)
                elif isinstance(s, (ast.Import, ast.ImportFrom)):
                    continue
                else:
                    if _binds([s], old, set()) and f != rel and not imported_here:
                        continue
                    v.visit(s)
            found |= v.found
            # re-fix imports: the import statement was found above by regex; remove duplicates by set
        # module.name accesses
        aliases = _module_aliases(tree, mn, is_pkg, repo_modules)
        for n in ast.walk(tree):
            if isinstance(n, ast.Attribute) and n.attr == old:
                d = _dotted(n.value)
                if d is None:
                    continue
                first = d.split(".")[0]
                target = aliases.get(first)
                if target is None:
                    continue
                full = target + d[len(first):] if d != first else target
                if full in mods:
                    found.add(pos.off(n.end_lineno, n.end_col_offset) - len(old))
        # __all__ entries
        if in_scope:
            for s in tree.body:
                if isinstance(s, (ast.Assign, ast.AugAssign)):
                    tg = s.targets if isinstance(s, ast.Assign) else [s.target]
                    if any(isinstance(t, ast.Name) and t.id == "__all__" for t in tg) and isinstance(s.value, (ast.List, ast.Tuple)):
                        for e in s.value.elts:
                            if isinstance(e, ast.Constant) and e.value == old:
                                found.add(pos.off(e.lineno, e.col_offset) + 1)
        if found:
            edits[f] = _apply_spans(text, found, old, new)
    if rel not in edits:
        raise ApplyError("definition not found")
    return edits


# ---------------------------------------------------------------------------------------------- class members
def rename_member(repo, rel, unit_index, old, new):
    """Rename a class member in every definition and attribute access of that name in the repository."""
    word = re.compile(r"\b%s\b" % re.escape(old))
    repo_modules = {repo.module_name(f) for f in repo.files()}
    edits = {}
    defined = False
    for f in repo.files():
        text = repo.text(f)
        if not word.search(text):
            continue
        try:
            tree = ast.parse(text)
        except SyntaxError:
            continue
        mn = repo.module_name(f)
        is_pkg = f.endswith("__init__.py")
        pos = _Pos(text)
        found = set()
        aliases = _module_aliases(tree, mn, is_pkg, repo_modules)
        # names that are modules imported from outside the repository
        ext = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                for a in n.names:
                    top = a.name.split(".")[0]
                    if top not in {"django"} and a.name not in repo_modules:
                        ext.add(a.asname or top)
            elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
                if n.module.split(".")[0] != "django" and n.module not in repo_modules:
                    for a in n.names:
                        full = n.module + "." + a.name
                        if full not in repo_modules and a.name[:1].islower() and a.name.isidentifier():
                            # a module imported from a package outside the repository (os.path, xml.dom ...)
                            if n.module.split(".")[0] in sys.stdlib_module_names:
                                ext.add(a.asname or a.name)
        for n in ast.walk(tree):
            if isinstance(n, ast.Attribute) and n.attr == old:
                d = _dotted(n.value)
                if d is not None and d.split(".")[0] in ext:
                    continue
                found.add(pos.off(n.end_lineno, n.end_col_offset) - len(old))
            elif isinstance(n, ast.ClassDef):
                for s in n.body:
                    if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and s.name == old:
                        o = pos.off(s.lineno, s.col_offset)
                        i = _find_after(text, pos, o, r"\b(?:def|class)\s+(%s)\b" % re.escape(old))
                        if i is not None:
                            found.add(i)
                            if f == rel and s.lineno == unit_index:
                                defined = True
                    elif isinstance(s, (ast.Assign, ast.AnnAssign)):
                        tg = s.targets if isinstance(s, ast.Assign) else [s.target]
                        for t in tg:
                            if isinstance(t, ast.Name) and t.id == old:
                                found.add(pos.off(t.lineno, t.col_offset))
                # names inside the class body that refer to a member defined there (decorators such as @old.setter)
                members = {s.name for s in n.body if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and s.name == old}
                if members:
                    for s in n.body:
                        for dec in getattr(s, "decorator_list", []):
                            for m in ast.walk(dec):
                                if isinstance(m, ast.Name) and m.id == old:
                                    found.add(pos.off(m.lineno, m.col_offset))
        if found:
            edits[f] = _apply_spans(text, found, old, new)
    if not defined:
        raise ApplyError("definition not found")
    return edits


# ---------------------------------------------------------------------------------------------- the entry points
def _parents(tree):
    par = {}
    for n in ast.walk(tree):
        for c in ast.iter_child_nodes(n):
            par[c] = n
    return par


def _innermost_function(tree, line, par):
    best = None
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.lineno <= line <= (n.end_lineno or n.lineno):
            if best is None or n.lineno >= best.lineno:
                best = n
    return best


def classify_target(text, row):
    """What the identifier of a B5 task is: ('module', node), ('member', node), ('local', function node)."""
    tree = ast.parse(text)
    par = _parents(tree)
    old = row["target_name"]
    t = int(row["target_line"])
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == old and n.lineno == t:
            p = par.get(n)
            if isinstance(p, ast.Module):
                return "module", n
            if isinstance(p, ast.ClassDef):
                return "member", n
            fn = _innermost_function(tree, t, par)
            # the nested definition lives in the nearest enclosing function (not the definition itself)
            q = p
            while q is not None and not isinstance(q, (ast.FunctionDef, ast.AsyncFunctionDef)):
                q = par.get(q)
            if q is None:
                raise ApplyError("scope not found")
            return "local", q
    fn = _innermost_function(tree, t, par)
    if fn is None:
        raise ApplyError("name is not in a function (class or module variable): not supported")
    return "local", fn


def apply_rename(repo, row, new):
    """row: a selection row of B5 (path, unit_index, end, target_line, target_name).  Returns {path: new text}."""
    import keyword
    rel = row["path"]
    old = row["target_name"]
    if not new.isidentifier() or new == old or keyword.iskeyword(new):
        raise ApplyError("not a new identifier")
    text = repo.text(rel)
    kind, node = classify_target(text, row)
    if kind == "module":
        return rename_module_level(repo, rel, node.lineno, old, new, type(node).__name__)
    if kind == "member":
        return rename_member(repo, rel, node.lineno, old, new)
    return {rel: rename_local_in_lines(text, node.lineno, node.end_lineno, old, new)}


def _indent(line):
    return line[:len(line) - len(line.lstrip(" \t"))]


def normalize_code(code, original_first_line):
    """The code of a rewrite with the indentation of the first line of the original unit."""
    code = code.replace("\r\n", "\n")
    lines = code.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    first = next((l for l in lines if l.strip()), "")
    d = len(_indent(original_first_line).expandtabs(4)) - len(_indent(first).expandtabs(4))
    out = []
    for l in lines:
        if not l.strip():
            out.append("")
        elif d > 0:
            out.append(" " * d + l)
        elif d < 0:
            k = min(-d, len(_indent(l)))
            out.append(l[k:])
        else:
            out.append(l)
    return "\n".join(out) + "\n"


def apply_rewrite(repo, row, code):
    rel = row["path"]
    a, b = int(row["unit_index"]), int(row["end"])
    text = repo.text(rel)
    lines = text.splitlines(keepends=True)
    new_code = normalize_code(code, lines[a - 1])
    if "\r\n" in text:
        new_code = new_code.replace("\n", "\r\n")
    return {rel: "".join(lines[:a - 1]) + new_code + "".join(lines[b:])}


def check_parses(edits):
    for rel, t in edits.items():
        try:
            ast.parse(t)
        except SyntaxError as e:
            raise ApplyError(f"{rel}: {e.msg} (line {e.lineno})")
