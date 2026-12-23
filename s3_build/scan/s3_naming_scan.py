#!/usr/bin/env python3
"""Study 3 naming scan (read only).

Modes
  godot    candidate real violations of the p_ / r_ prefix rule of the method parameters of Godot (B5)
  mozilla  conformance of the identifiers of Mozilla C++ to the naming rules drafted for Study 3
  django   conformance of the identifiers of Django to the naming rules drafted for Study 3
  dotnet   conformance of the identifiers of the .NET runtime to the core naming rules of Study 2 (B5)
  odoo     conformance of the parameters of Odoo (addons/) to the core naming rule of Study 1 (B5)

Every non-conforming identifier is also marked unit_ok when it lies in a unit that the benchmark of Studies 1 and 2
would accept (6 to 40 lines, no parse error inside; class or struct units of up to 60 lines for the Study 2 field
kinds of the .NET runtime).

Nothing in the scanned tree is changed. The identifier extractors of the Athena curation package are used as
they are (`--curation` is the directory with lang_ts.py, lang_python.py, facets_s2.py, facts.py, tsbind.py and
libtsall.so).

  python3 -I s3_naming_scan.py godot   --root <godot checkout>   --out <dir> --curation <dir>
  python3 -I s3_naming_scan.py mozilla --root <firefox checkout> --out <dir> --curation <dir>
  python3 -I s3_naming_scan.py django  --root <django checkout>  --out <dir> --curation <dir>

Outputs in --out: <mode>_summary.json, <mode>_slots.tsv, <mode>_nonconforming.tsv (godot: <mode>_candidates.tsv).
"""
import argparse
import collections
import hashlib
import json
import multiprocessing
import os
import re
import subprocess
import sys
import time

CPP_EXT = {".cpp", ".cc", ".cxx", ".h", ".hpp", ".hh"}
SKIP_PARTS = {
    "godot": {"thirdparty", "tests", ".git"},
    "mozilla": {"test", "tests", "gtest", "gtests", "crashtests", "mochitest", "testing", "third_party",
                "thirdparty", ".git"},
    "django": {".git", "__pycache__"},
    "dotnet": {".git", "obj", "bin", "ref", "test", "tests", "testassets", "testdata", "artifacts"},
    "odoo": {".git", "__pycache__", "node_modules"},
}
SKIP_TOP = {"godot": {"misc"}, "mozilla": set(), "django": set(), "dotnet": set(), "odoo": set()}
ONLY_TOP = {"dotnet": {"src"}, "odoo": {"addons"}}      # the part of the checkout that is scanned
UNIT_LINES = {"cpp": (6, 40), "python": (6, 40), "csharp": (6, 40)}   # curate.py MIN_LINES, MAX_LINES
UNIT_LINES_TYPE = (6, 60)       # class and struct units of the Study 2 field kinds of the .NET runtime
MAX_BYTES = 1_500_000
MAX_NONOK_PER_SLOT = 30000

# ---------------------------------------------------------------------------------------------- labels

_ALLCAPS = re.compile(r"[A-Z][A-Z0-9_]*\Z")
_LOWER = re.compile(r"[a-z][a-z0-9]*\Z")
_SNAKE = re.compile(r"[a-z0-9]+(_[a-z0-9]+)+\Z")
_PREFIXED = re.compile(r"([a-z])([A-Z][A-Za-z0-9]*)\Z")
_LCAMEL = re.compile(r"[a-z]+[A-Z][A-Za-z0-9]*\Z")
_UCAMEL = re.compile(r"[A-Z][A-Za-z0-9]*\Z")


def shape(name, strip=False):
    """Coarse shape of a name: UpperCamel, lowerCamel, snake_case, lowercase, ALL_CAPS, <x>-Upper (one lower-case
    letter then an upper-case word, e.g. a-Upper for aCount), else other. Leading and trailing underscores
    are kept as a mark ('_' before, '_' after) unless `strip` is set."""
    core = name.strip("_")
    if not core:
        return "underscore"
    pre = "" if strip or not name.startswith("_") else "_"
    post = "" if strip or not name.endswith("_") else "_"
    if len(core) > 1 and _ALLCAPS.match(core) and not core.islower():
        s = "ALL_CAPS"
    elif _LOWER.match(core):
        s = "lowercase"
    elif _SNAKE.match(core):
        s = "snake_case"
    elif _PREFIXED.match(core):
        s = _PREFIXED.match(core).group(1) + "-Upper"
    elif _LCAMEL.match(core):
        s = "lowerCamel"
    elif _UCAMEL.match(core):
        s = "UpperCamel"
    else:
        s = "other"
    return pre + s + post


def label_for(mode, slot, name):
    base = slot.split("|")[0]
    if mode == "mozilla":
        if base == "macro":
            return "MOZ_" if name.startswith("MOZ_") else ("NS_" if name.startswith("NS_") else shape(name))
        if base == "type" and re.match(r"ns[A-Z]", name):
            return "ns-Upper"
    if mode == "dotnet" and base in _CS_PREFIX:
        want = _CS_PREFIX[base]
        return want + "prefix" if name.startswith(want) and len(name) > len(want) else "no:" + shape(name)
    return shape(name, strip=(mode in ("django", "odoo")))


_CS_PREFIX = {"instance_field": "_", "static_field": "s_", "threadstatic_field": "t_"}


# allowed labels per slot (base name); "core" marks the slots of the drafted core of Study 3 (D19)
RULES = {
    "mozilla": {
        "method": ({"UpperCamel"}, True),
        "function": ({"UpperCamel"}, True),
        "param": ({"a-Upper"}, True),
        "field": ({"m-Upper"}, True),
        "static_field": ({"s-Upper"}, True),
        "constant": ({"k-Upper"}, False),
        "enum_member_unscoped": ({"e-Upper"}, False),
        "enum_member_scoped": ({"UpperCamel"}, False),
        "type": ({"UpperCamel", "ns-Upper"}, False),
        "macro": ({"MOZ_"}, False),
    },
    "django": {
        "function": ({"lowercase", "snake_case"}, True),
        "method": ({"lowercase", "snake_case"}, True),
        "variable": ({"lowercase", "snake_case"}, True),
        "class": ({"UpperCamel"}, True),
        "parameter": ({"lowercase", "snake_case"}, False),
        "field": ({"lowercase", "snake_case"}, False),
        "constant": ({"ALL_CAPS"}, False),
    },
    # core of Study 2 for the .NET runtime (packs/dotnet-runtime-s2/core_rules.json)
    "dotnet": {
        "method": ({"UpperCamel"}, True),
        "local_function": ({"UpperCamel"}, True),
        "instance_field": ({"_prefix"}, True),
        "static_field": ({"s_prefix"}, True),
        "threadstatic_field": ({"t_prefix"}, True),
        "public_field": ({"UpperCamel"}, True),
    },
    # core of Study 1 for Odoo that the extractor can see: parameter (a module or package is a file or directory
    # name; a constant is classified by its name, so a violating constant is never classified as one)
    "odoo": {
        "parameter": ({"lowercase", "snake_case"}, True),
    },
}
# sub-slots that are read as core slots next to the base slots (Mozilla: members of a class that are not public)
CORE_EXTRA = {"mozilla": {"field|class|private", "field|class|protected", "static_field|class|private",
                          "static_field|class|protected"}}
OVERRIDE_LIKE = re.compile(r"(setUp|tearDown)(Class|TestData|Module)?\Z|assert[A-Z]")


def is_ok(mode, slot, label):
    rule = RULES[mode].get(slot.split("|")[0].split("@")[0])
    return rule is not None and label in rule[0]


# ---------------------------------------------------------------------------------------------- worker state

_S = {}


def _init(cur, mode):
    sys.path.insert(0, cur)
    import lang_ts
    import lang_python
    import facets_s2
    import facts
    import tsbind
    _S.update(mode=mode, lang_ts=lang_ts, lang_python=lang_python, F=facets_s2, facts=facts,
              ts=tsbind.TreeSitter(tsbind.find_library(None)))


def _txt(src, n):
    return src[n.start:n.end].decode("utf-8", errors="replace")


def _unit_ranges(ff, lang, units=None, lines=None):
    """Byte ranges of the units that the benchmark accepts: line count within the limits and no parse error inside
    (the test of qualifying_units in facets_s2.py and of curate.py, without the test for a kind)."""
    lo, hi = lines or UNIT_LINES[lang]
    ls, out = ff.line_starts, []
    for u in (ff.units if units is None else units):
        n = u.end_line - u.start_line + 1
        if n < lo or n > hi:
            continue
        a = ls[u.start_line]
        b = ls[u.end_line + 1] - 1 if u.end_line + 1 < len(ls) else len(ff.src)
        if any(x < b and y > a for x, y in ff.error_spans):
            continue
        out.append((a, b))
    return out


def _in_units(ranges, pos):
    return any(a <= pos < b for a, b in ranges)


# ---------------------------------------------------------------------------------------------- godot

_PRIM = re.compile(r"(bool|char|signed char|unsigned char|short|unsigned short|int|unsigned|unsigned int|long|"
                   r"unsigned long|long long|unsigned long long|float|double|real_t|size_t|ssize_t|ptrdiff_t|"
                   r"char16_t|char32_t|wchar_t|u?int(8|16|32|64)_t|uint|u?intptr_t)\Z")

MUT = {"push_back", "push_front", "append", "append_array", "clear", "resize", "set", "insert", "erase", "remove_at",
       "remove", "sort", "sort_custom", "reverse", "fill", "shuffle", "pop_back", "pop_front", "set_size",
       "ordered_insert", "replace", "merge", "add_child", "reserve", "swap", "write", "memdelete"}


def _root_of(n):
    steps = []
    while n is not None:
        t = n.type
        if t == "identifier":
            return n, steps
        if t == "pointer_expression":
            steps.append("deref")
            n = n.child("argument")
        elif t == "field_expression":
            steps.append("member")
            n = n.child("argument")
        elif t == "subscript_expression":
            steps.append("index")
            n = n.child("argument")
        elif t == "parenthesized_expression":
            nc = n.named_children()
            n = nc[0] if nc else None
        else:
            return None, steps
    return None, steps


def _signals(body, src, name, ind):
    """WD whole write, WM write of a part or call of a known mutating method, FW passed on as an argument."""
    sig, wd_line, plain = set(), None, 0
    for n in body.walk():
        if n.type in ("assignment_expression", "update_expression"):
            tgt = n.child("left") if n.type == "assignment_expression" else n.child("argument")
            r, steps = _root_of(tgt)
            if r is not None and _txt(src, r) == name:
                if (steps == [] and ind == "lref") or (steps == ["deref"] and ind == "ptr"):
                    sig.add("WD")
                    if wd_line is None:
                        wd_line = src.count(b"\n", 0, n.start) + 1
                    rhs = n.child("right")
                    if n.type == "assignment_expression" and rhs is not None and \
                            src[tgt.end:rhs.start].decode("utf-8", "replace").strip() == "=":
                        plain += 1
                elif steps:
                    sig.add("WM")
        elif n.type == "call_expression":
            fn = n.child("function")
            if fn is not None and fn.type == "field_expression":
                r, _ = _root_of(fn.child("argument"))
                m = fn.child("field")
                if r is not None and _txt(src, r) == name and m is not None and _txt(src, m) in MUT:
                    sig.add("WM")
            al = n.child("arguments")
            if al is not None:
                for a in al.named_children():
                    x = a
                    if x.type == "pointer_expression" and x.children and _txt(src, x.children[0]) == "&":
                        x = x.child("argument")
                    if x is not None and x.type == "identifier" and _txt(src, x) == name:
                        sig.add("FW")
    reads = None
    if "WD" in sig:
        occ = sum(1 for n in body.walk() if n.type == "identifier" and _txt(src, n) == name)
        reads = occ - plain          # uses of the name that are not the target of a plain whole write
    return sig, wd_line, reads


def scan_godot(rel, content):
    F, lang_ts, ts = _S["F"], _S["lang_ts"], _S["ts"]
    root, _ = ts.parse(lang_ts.grammar_for("cpp", rel), content)
    groups = collections.Counter()
    cands = []
    for fdn in root.walk():
        if fdn.type != "function_definition":
            continue
        body = fdn.child("body")
        d = fdn.child("declarator")
        while d is not None and d.type in F._CPP_RETURN_WRAPPERS:
            d = d.child("declarator") or (d.named_children()[-1] if d.named_children() else None)
        if body is None or d is None or d.type != "function_declarator":
            continue
        owner, _via = F.cpp_owner(d)
        if owner != "method":
            continue
        plist = d.child("parameters")
        if plist is None:
            continue
        fname = _txt(content, d.child("declarator")) if d.child("declarator") is not None else "?"
        for pd in plist.children:
            if pd.type not in F.CPP_PARAM_NODES:
                continue
            nm, ind, pconst = F.cpp_param_type(content, pd)
            if nm is None:
                continue
            name = _txt(content, nm)
            pre = name[:2]
            if pre not in ("p_", "r_"):
                continue
            ptxt = " ".join(_txt(content, pd).split())
            tnode = pd.child("type")
            ttxt = " ".join(_txt(content, tnode).split()) if tnode is not None else ""
            is_array = "[" in ptxt
            nonconst = ind in ("lref", "ptr", "rref") and not pconst
            sig, wd_line, reads = set(), None, None
            if is_array:
                group = "array"
            elif nonconst:
                sig, wd_line, reads = _signals(body, content, name, ind)
                group = "nonconst_WD" if "WD" in sig else "nonconst_other"
            elif ind is not None:
                group = "const"
            elif _PRIM.match(ttxt.replace("const ", "").strip()):
                group = "value_primitive"
            else:
                group = "value_other"
            groups[(pre, group)] += 1
            cls = None
            if pre == "p_" and group == "nonconst_WD":
                cls = "p_on_certain_output"
            elif pre == "r_" and group in ("const", "value_primitive"):
                cls = "r_on_certain_input"
            if cls:
                inout = "" if reads is None else ("inout" if reads > 0 else "pure_out")
                cands.append((rel, content.count(b"\n", 0, nm.start) + 1, cls, fname, name, ptxt[:120],
                              "+".join(sorted(sig)) or "-", wd_line or "", inout, group, nm.start))
    if cands:                                   # unit_ok: the parameter lies in a unit that the benchmark accepts
        ff = lang_ts.extract("cpp", rel, content, ts)
        elig = _unit_ranges(ff, "cpp")
        cands = [c[:-1] + (int(_in_units(elig, c[-1])),) for c in cands]
    return {"groups": groups, "cands": cands}


# ---------------------------------------------------------------------------------------------- cpp (mozilla)

def _class_spans(root):
    spans = []
    for n in root.walk():
        if n.type in ("class_specifier", "struct_specifier", "union_specifier"):
            b = n.child("body")
            if b is not None:
                spans.append((b.start, b.end, n.type.split("_")[0]))
    return spans


def _class_fits(spans, pos, src, error_spans):
    """A field lies in no function unit; as for the field kinds of the .NET runtime, its unit is the class (or
    struct) that declares it: 6 to 60 lines, no parse error inside."""
    best = None
    for s, e, k in spans:
        if s <= pos < e and (best is None or s >= best[0]):
            best = (s, e, k)
    if best is None:
        return False
    n = src.count(b"\n", best[0], best[1]) + 1
    lo, hi = UNIT_LINES_TYPE
    return lo <= n <= hi and not any(x < best[1] and y > best[0] for x, y in error_spans)


def _owner(spans, pos):
    best = None
    for s, e, k in spans:
        if s <= pos < e and (best is None or s >= best[0]):
            best = (s, e, k)
    return best[2] if best else "?"


_SPLIT_KEYS = {"method", "param", "field|class|private", "field|class|protected", "static_field|class|private"}
_NOT_MACRO_SLOTS = {"method", "function", "param", "field", "static_field"}
_DEBRIS = {"private", "public", "protected", "virtual", "static", "const", "inline", "mozilla", "override", "final",
           "explicit", "constexpr", "volatile", "unsigned", "signed"}


def scan_mozilla(rel, content):
    lang_ts, ts, facts = _S["lang_ts"], _S["ts"], _S["facts"]
    ff = lang_ts.extract("cpp", rel, content, ts)
    decls = ff.decls
    scoped = {}
    for d in decls:
        if d.extra.get("cpp_kind") in ("enum", "enum_class"):
            scoped[d.name] = bool(d.extra.get("scoped"))
    spans = None
    if any(d.extra.get("cpp_kind") == "field" for d in decls):
        root, _ = ts.parse(lang_ts.grammar_for("cpp", rel), content)
        spans = _class_spans(root)
    counts = collections.Counter()
    nonok = []
    elig = _unit_ranges(ff, "cpp")
    for d in decls:
        x = d.extra
        ck = x.get("cpp_kind")
        keys = []
        if ck == "method" and not x.get("proto"):
            keys = ["method"]
        elif ck == "free_function" and not x.get("proto"):
            keys = ["function"]
        elif ck == "param" and not x.get("proto") and d.exempt is None:
            keys = ["param"]
        elif ck == "field":
            own = _owner(spans, d.start) if spans is not None else "?"
            acc = x.get("access") or "?"
            if x.get("static"):
                keys = ["static_field", f"static_field|{own}", f"static_field|{own}|{acc}"]
            else:
                keys = ["field", f"field|{own}", f"field|{own}|{acc}"]
        elif ck == "static_const_field":
            keys = ["constant", "constant|member"]
        elif ck == "local_const":
            keys = ["constant", "constant|local"]
        elif ck == "enum_member":
            sc = scoped.get(x.get("enum"), False)
            keys = ["enum_member_scoped" if sc else "enum_member_unscoped"]
        elif ck in ("class", "struct", "union", "enum", "enum_class", "type_alias"):
            keys = ["type", f"type|{ck}"]
        elif ck == "macro":
            keys = ["macro"]
        if not keys:
            continue
        lab = label_for("mozilla", keys[0], d.name)
        if keys[0] in _NOT_MACRO_SLOTS and (lab == "ALL_CAPS" or d.name in _DEBRIS):
            counts[("excluded|" + keys[0], "macro_like" if lab == "ALL_CAPS" else "debris")] += 1
            continue
        line = facts.line_of(ff.line_starts, d.start) + 1
        for k in keys:
            counts[(k, lab)] += 1
            if k in _SPLIT_KEYS:                       # the same slot split by files with and without parse errors
                counts[(k + ("@err" if ff.error_spans else "@clean"), lab)] += 1
        if not is_ok("mozilla", keys[0], lab):
            uok = _in_units(elig, d.start) or (ck == "field" and spans is not None
                                               and _class_fits(spans, d.start, content, ff.error_spans))
            nonok.append((rel, line, keys[0], ck, d.name, lab, ";".join(keys[1:]), int(uok)))
    return {"counts": counts, "nonok": nonok, "err": 1 if ff.error_spans else 0}


# ---------------------------------------------------------------------------------------------- python (django)

PY_KINDS = {"django": ("function", "method", "variable", "parameter", "class", "constant", "field"),
            "odoo": ("parameter",)}


def scan_python(mode, rel, content):
    lang_python, facts = _S["lang_python"], _S["facts"]
    ff = lang_python.extract(content)
    if not ff.parse_ok:
        return {"counts": collections.Counter(), "nonok": [], "err": 1, "skip": ff.skip_reason}
    parts = rel.split("/")
    if mode == "django":
        scope = "src" if parts[0] == "django" else ("tests" if parts[0] == "tests" else "other")
    else:                                                       # odoo: a module of a test directory is a test
        scope = "tests" if ("tests" in parts[:-1] or "test" in parts[:-1]) else "src"
    counts = collections.Counter()
    nonok = []
    elig = _unit_ranges(ff, "python")
    for d in ff.decls:
        if d.exempt is not None or d.kind not in PY_KINDS[mode]:
            continue
        slot = d.kind
        keys = [slot, f"{slot}|{scope}"]
        lab = label_for(mode, slot, d.name)
        line = facts.line_of(ff.line_starts, d.start) + 1
        for k in keys:
            counts[(k, lab)] += 1
        if not is_ok(mode, slot, lab):
            ov = "override_like" if mode == "django" and slot == "method" and OVERRIDE_LIKE.match(d.name) else ""
            if ov:
                counts[(slot + "|override_like", lab)] += 1
            nonok.append((rel, line, slot, d.kind, d.name, lab, ";".join(keys[1:] + ([ov] if ov else [])),
                          int(_in_units(elig, d.start))))
    return {"counts": counts, "nonok": nonok, "err": 0}


# ---------------------------------------------------------------------------------------------- c# (dotnet)

_GEN_PATH = re.compile(r"(\.gen\.|\.generated\.|\.g\.cs\Z|\.Designer\.cs\Z|/gen/)", re.I)
_GEN_HEAD = re.compile(rb"auto-generated|generated by|do not edit|@generated", re.I)
CS_FIELD_KINDS = {"instance_field", "static_field", "threadstatic_field"}


def scan_dotnet(rel, content):
    """Core kinds of Study 2: method, local function, and the field kinds. Generated files are left out with the
    filter that the corpus pins describe (path pattern, or a marker in the first 1,500 bytes)."""
    F, ts, facts = _S["F"], _S["ts"], _S["facts"]
    if _GEN_PATH.search(rel) or _GEN_HEAD.search(content[:1500]):
        return {"counts": collections.Counter(), "nonok": [], "err": 0, "gen": 1}
    ff = F.extract_s2("csharp", rel, content, ts, collections.Counter())
    elig = _unit_ranges(ff, "csharp")
    elig_t = _unit_ranges(ff, "csharp", units=ff.units_s2, lines=UNIT_LINES_TYPE)
    counts = collections.Counter()
    nonok = []
    for d in ff.decls:
        if d.kind == "method":
            slot = "method" if d.exempt is None else ("local_function" if d.exempt == "local_function" else None)
        elif d.kind in CS_FIELD_KINDS | {"public_field"} and d.exempt is None:
            slot = d.kind
        else:
            slot = None
        if slot is None:
            if d.kind == "method":
                counts[("excluded|method", d.exempt or "?")] += 1
            continue
        lab = label_for("dotnet", slot, d.name)
        keys = [slot]
        line = facts.line_of(ff.line_starts, d.start) + 1
        for k in keys:
            counts[(k, lab)] += 1
        if not is_ok("dotnet", slot, lab):
            uok = _in_units(elig_t if slot in CS_FIELD_KINDS else elig, d.start)
            nonok.append((rel, line, slot, d.kind, d.name, lab, "", int(uok)))
    return {"counts": counts, "nonok": nonok, "err": 1 if ff.error_spans else 0}


# ---------------------------------------------------------------------------------------------- driver

def work(args):
    mode, root_dir, rel = args
    try:
        with open(os.path.join(root_dir, rel), "rb") as fh:
            content = fh.read()
        if mode == "godot":
            r = scan_godot(rel, content)
        elif mode == "mozilla":
            r = scan_mozilla(rel, content)
        elif mode == "dotnet":
            r = scan_dotnet(rel, content)
        else:
            r = scan_python(mode, rel, content)
        r["rel"] = rel
        return r
    except Exception as e:  # keep going; the failure is reported
        return {"rel": rel, "fail": f"{type(e).__name__}: {e}"[:200]}


def _skip_dir(mode, d):
    if mode == "dotnet":
        lo = d.lower()
        return lo in SKIP_PARTS[mode] or lo.endswith(".tests") or lo.endswith(".test")
    return d in SKIP_PARTS[mode]


def list_files(mode, root_dir):
    exts = {".py"} if mode in ("django", "odoo") else ({".cs"} if mode == "dotnet" else CPP_EXT)
    out, skipped_big = [], 0
    vendored = []
    for dp, dn, fn in os.walk(root_dir):
        rel_dir = os.path.relpath(dp, root_dir).replace(os.sep, "/")
        parts = [] if rel_dir == "." else rel_dir.split("/")
        if mode == "mozilla" and "moz.yaml" in fn:      # a directory with a moz.yaml holds vendored code
            vendored.append(rel_dir)
            dn[:] = []
            continue
        dn[:] = sorted(d for d in dn if not _skip_dir(mode, d) and not (not parts and d in SKIP_TOP[mode])
                       and not (not parts and mode in ONLY_TOP and d not in ONLY_TOP[mode]))
        if not parts and mode in ONLY_TOP:                  # files at the top of the checkout are not scanned
            fn = []
        for f in sorted(fn):
            if os.path.splitext(f)[1].lower() not in exts:
                continue
            if mode == "mozilla" and (".generated" in f or ".pb." in f):
                continue
            p = os.path.join(dp, f)
            if os.path.islink(p):
                continue
            if os.path.getsize(p) > MAX_BYTES:
                skipped_big += 1
                continue
            out.append("/".join(parts + [f]))
    return out, skipped_big, sorted(vendored)


def pool_stratum(mode, rec):
    """Stratum of a non-conforming identifier in the B5 pool of its standard, or None when it is not in the pool.
    rec = (path, line, slot, kind, name, label, note, unit_ok)."""
    slot, note = rec[2], rec[6]
    if mode == "mozilla":                        # D20: method, and the members of a class that are not public
        if slot == "method":
            return "method"
        if slot == "field" and ("field|class|private" in note or "field|class|protected" in note):
            return "field_nonpublic"
    elif mode == "django":                       # D19; the names that unittest itself fixes are not in the pool
        if "override_like" not in note and slot in ("class", "function", "method", "variable"):
            return slot
    elif mode in ("dotnet", "odoo"):
        return slot
    return None


def _pool_stats(items):
    """items = [(path, stratum)]: violations, files, and the largest number of tasks at three per source file (at most
    three tasks per file in all strata together, and also within each stratum)."""
    per_file = collections.Counter(p for p, _ in items)
    out = {"violations": len(items), "files": len(per_file),
           "max_tasks_cap3": sum(min(3, n) for n in per_file.values()), "strata": {}}
    for s in sorted({s for _, s in items}):
        pf = collections.Counter(p for p, st in items if st == s)
        out["strata"][s] = {"violations": sum(pf.values()), "files": len(pf),
                            "max_tasks_cap3": sum(min(3, n) for n in pf.values())}
    return out


def _odoo_paths(files):
    """Module and package names (Odoo core: lowercase or snake_case) from the paths of the scanned files."""
    bad = re.compile(r"[A-Z]")
    mod_names = [(f, os.path.splitext(f.split("/")[-1])[0]) for f in sorted(files)]
    mod_names = [(f, n) for f, n in mod_names if not (n.startswith("__") and n.endswith("__"))]
    dirs = sorted({"/".join(f.split("/")[:i + 1]) for f in files for i in range(len(f.split("/")) - 1)})
    return {"module_files": len(mod_names),
            "module_with_uppercase": [f for f, n in mod_names if bad.search(n)][:50],
            "package_dirs": len(dirs),
            "package_with_uppercase": [d for d in dirs if bad.search(d.split("/")[-1])][:50]}


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()[:16]


def head_of(root_dir):
    try:
        return subprocess.run(["git", "-C", root_dir, "rev-parse", "HEAD"], capture_output=True, text=True,
                              timeout=30).stdout.strip() or None
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["godot", "mozilla", "django", "dotnet", "odoo"])
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--curation", required=True)
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--limit", type=int, default=0, help="scan only the first N files (smoke test)")
    ap.add_argument("--max-lines", type=int, default=40,
                    help="longest unit that counts as unit_ok (Studies 1 and 2: 40; the class units of the Study 2 "
                         "field kinds of the .NET runtime keep 60)")
    a = ap.parse_args()
    for k in UNIT_LINES:
        UNIT_LINES[k] = (UNIT_LINES[k][0], a.max_lines)
    mode, root_dir = a.mode, os.path.abspath(a.root)
    if not os.path.isdir(root_dir):
        sys.exit(f"--root is not a directory: {root_dir}")
    os.makedirs(a.out, exist_ok=True)
    files, big, vendored = list_files(mode, root_dir)
    if a.limit:
        files = files[:a.limit]
    t0 = time.time()
    counts = collections.Counter()
    groups = collections.Counter()
    nonok, cands, fails = [], [], []
    names = collections.defaultdict(collections.Counter)
    bydir = collections.defaultdict(collections.Counter)
    err_files = n_done = n_gen = 0
    with multiprocessing.Pool(a.jobs, initializer=_init, initargs=(os.path.abspath(a.curation), mode)) as pool:
        for r in pool.imap_unordered(work, [(mode, root_dir, f) for f in files], chunksize=8):
            n_done += 1
            if "fail" in r:
                fails.append((r["rel"], r["fail"]))
                continue
            err_files += r.get("err", 0)
            n_gen += r.get("gen", 0)
            if mode == "godot":
                groups.update(r["groups"])
                cands.extend(r["cands"])
            else:
                counts.update(r["counts"])
                parts = r["rel"].split("/")
                top = "/".join(parts[:2]) if mode in ("mozilla", "dotnet", "odoo") and len(parts) > 2 else parts[0]
                for (slot, lab), n in r["counts"].items():
                    if not slot.startswith("excluded|"):
                        bydir[(slot, top)][is_ok(mode, slot, lab)] += n
                for rec in r["nonok"]:
                    names[rec[2]][rec[4]] += 1
                nonok.extend(r["nonok"])
            if n_done % 2000 == 0:
                print(f"  {n_done}/{len(files)} files, {time.time() - t0:.0f}s", file=sys.stderr, flush=True)

    meta = {"mode": mode, "root": root_dir, "head": head_of(root_dir), "files_scanned": len(files),
            "files_over_size_limit": big, "files_failed": len(fails), "files_with_parse_errors": err_files,
            "seconds": round(time.time() - t0, 1), "script_sha256_16": sha16(os.path.abspath(__file__)),
            "libtsall_sha256_16": sha16(os.path.join(a.curation, "libtsall.so")), "python": sys.version.split()[0],
            "vendored_dirs_skipped": vendored, "generated_files_skipped": n_gen,
            "unit_lines": list(UNIT_LINES["cpp"])}
    summary = {"meta": meta, "failures": fails[:50]}

    if mode == "godot":
        cands.sort()
        with open(os.path.join(a.out, "godot_candidates.tsv"), "w", encoding="utf-8") as fh:
            fh.write("path\tline\tclass\tfunction\tparam\tparam_text\tsignals\tfirst_whole_write_line\tuse\tgroup"
                     "\tunit_ok\n")
            for c in cands:
                fh.write("\t".join(str(x) for x in c) + "\n")
        summary["groups"] = {f"{p}|{g}": n for (p, g), n in sorted(groups.items())}
        summary["candidates"] = dict(collections.Counter(c[2] for c in cands))
        summary["candidate_files"] = len({c[0] for c in cands})
        summary["candidates_by_use"] = {f"{k[0]}|{k[1]}": v for k, v in
                                        collections.Counter((c[2], c[8] or c[9]) for c in cands).items()}
        # D21: the strict pool is p_ on a parameter that is only written (pure_out) and r_ on a certain input
        strict = [c for c in cands if (c[2] == "p_on_certain_output" and c[8] == "pure_out")
                  or c[2] == "r_on_certain_input"]
        summary["pool_strict_all"] = _pool_stats([(c[0], c[2]) for c in strict])
        summary["pool_strict_in_eligible_unit"] = _pool_stats([(c[0], c[2]) for c in strict if c[10]])
        summary["pool_broad_in_eligible_unit"] = _pool_stats([(c[0], c[2]) for c in cands if c[10]])
    else:
        slots = sorted({s for s, _ in counts})
        rows = []
        for s in slots:
            labs = {l: n for (ss, l), n in counts.items() if ss == s}
            total = sum(labs.values())
            ok = sum(n for l, n in labs.items() if is_ok(mode, s, l))
            base = s.split("|")[0]
            core = (RULES[mode].get(base, (None, False))[1] and "|" not in s) or s in CORE_EXTRA.get(mode, set())
            skip_rate = s.endswith("|override_like") or base == "excluded"
            rows.append({"slot": s, "core": core, "n": total, "ok": ok,
                         "rate": None if skip_rate else (round(ok / total, 4) if total else None),
                         "labels": dict(sorted(labs.items(), key=lambda kv: -kv[1])[:8]),
                         "top_nonconforming_names": names[base].most_common(25) if "|" not in s else []})
        summary["slots"] = rows
        summary["below_90_core"] = [r["slot"] for r in rows if r["core"] and r["rate"] is not None and r["rate"] < 0.9]
        with open(os.path.join(a.out, f"{mode}_slots.tsv"), "w", encoding="utf-8") as fh:
            fh.write("slot\tcore\tn\tok\trate\ttop_labels\n")
            for r in rows:
                fh.write(f"{r['slot']}\t{int(r['core'])}\t{r['n']}\t{r['ok']}\t{r['rate']}\t"
                         f"{json.dumps(r['labels'], ensure_ascii=False)}\n")
        per_slot = collections.Counter()
        with open(os.path.join(a.out, f"{mode}_nonconforming.tsv"), "w", encoding="utf-8") as fh:
            fh.write("path\tline\tslot\tkind\tname\tlabel\tnote\tunit_ok\n")
            for rec in sorted(nonok):
                per_slot[rec[2]] += 1
                if per_slot[rec[2]] <= MAX_NONOK_PER_SLOT:
                    fh.write("\t".join(str(x) for x in rec) + "\n")
        summary["nonconforming_rows_capped_at"] = MAX_NONOK_PER_SLOT
        # pool of the B5 benchmark: the violations of the core slots that lie in a unit the benchmark accepts
        pool = [(r[0], pool_stratum(mode, r), r[5], r[7]) for r in nonok]
        pool = [p for p in pool if p[1]]
        summary["pool_all"] = _pool_stats([(p[0], p[1]) for p in pool])
        summary["pool_in_eligible_unit"] = _pool_stats([(p[0], p[1]) for p in pool if p[3]])
        summary["pool_labels_in_eligible_unit"] = {
            s: dict(collections.Counter(p[2] for p in pool if p[1] == s and p[3]).most_common(6))
            for s in sorted({p[1] for p in pool})}
        if mode == "odoo":
            summary["odoo_paths"] = _odoo_paths(files)
        summary["by_top_dir"] = {f"{s}|{d}": {"n": c[True] + c[False], "ok": c[True]}
                                 for (s, d), c in sorted(bydir.items()) if "|" not in s and
                                 RULES[mode].get(s, (None, False))[1] and (c[True] + c[False]) >= 300}
    with open(os.path.join(a.out, f"{mode}_summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1, ensure_ascii=False)
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
