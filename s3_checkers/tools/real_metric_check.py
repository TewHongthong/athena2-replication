#!/usr/bin/env python3
"""Run the metric core_ok_nonnaming on real units with rewrites that are made by program, to see that the parse
check, the signature check and the other checks behave on real code.

  identity   the unit is its own rewrite: the only reason that may appear is rule_remains
  fix        a mechanical fix of the rule (G6: _MSG variant with a message; J3: assertRaisesMessage / assertWarnsMessage
             with a message): the metric must pass
  rename     the first parameter of the unit is renamed in the signature: signature_changed must be reported

  python3 -I real_metric_check.py --mode identity --hits godot_b6_hits.tsv --root <checkout> --rule G6 --n 40
"""
import argparse
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import s3_rules as R  # noqa: E402
from real_check import read_hits, choose  # noqa: E402


def fix_g6(text):
    """ERR_FAIL_X(args) -> ERR_FAIL_X_MSG(args, "Message."), for the macros that lack a message."""
    c = R._Cpp(text)
    out, last = [], 0
    for m in R.G_ERR.finditer(c.s):
        if not R._g6_missing_message(m.group(1)) or c.in_signature(m.start()):
            continue
        args = R._call_args(c.s, text, m.end() - 1)
        if args is None:
            return None
        close = m.end() - 1 + 1 + sum(len(x) for x in args) + (len(args) - 1)     # the position of ')'
        name_end = m.start() + len(m.group(1))
        out.append(text[last:name_end] + "_MSG" + text[name_end:close])
        out.append(', "Message."' if args and args[0].strip() else '"Message."')
        last = close
    out.append(text[last:])
    return "".join(out)


def fix_j3(text):
    """self.assertRaises(E, ...) -> self.assertRaisesMessage(E, 'message', ...) (and assertWarns); the argument list
    is split at its top-level commas."""
    out = text
    for m in reversed(list(re.finditer(r"self\.(assertRaises|assertWarns)\(", text))):
        open_pos = m.end() - 1
        args = R._call_args(text, text, open_pos)
        if args is None:
            return None
        close = open_pos + 1 + sum(len(a) for a in args) + (len(args) - 1)
        rest = "".join("," + a for a in args[1:])
        new_call = f"self.{m.group(1)}Message({args[0].rstrip()}, 'message'{rest}"
        out = out[:m.start()] + new_call + out[close:]
    return out


def rename_param(lang, text):
    """Rename the first parameter of the unit in its signature only."""
    if lang == "python":
        m = re.search(r"def\s+\w+\(\s*(?:self\s*,\s*|cls\s*,\s*)?(\w+)", text)
        if not m:
            return None
        return text[:m.start(1)] + m.group(1) + "_x" + text[m.end(1):]
    end = text.find("{")
    sig = text[:end] if end > 0 else text
    k = sig.find("(")
    if k < 0:
        return None
    depth, j = 0, k + 1
    while j < len(sig):
        ch = sig[j]
        if ch in "([{<":
            depth += 1
        elif ch in ")]}>":
            if depth == 0:
                break
            depth -= 1
        elif ch == "," and depth == 0:
            break
        j += 1
    ids = list(re.finditer(r"[A-Za-z_]\w*", sig[k + 1:j].split("=")[0]))
    if len(ids) < 2:
        return None
    last = ids[-1]
    a = k + 1 + last.start()
    return text[:a] + last.group(0) + "_x" + text[a + len(last.group(0)):]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", required=True, choices=["identity", "fix", "rename"])
    ap.add_argument("--hits", required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--rule", required=True)
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--curation")
    ap.add_argument("--exemptions")
    a = ap.parse_args()
    R.configure(a.curation, a.exemptions)
    rows = read_hits(a.hits)
    lang = R.RULE_LANG[a.rule]
    tally, examples = collections.Counter(), collections.defaultdict(list)
    for (path, s, e), _hits in choose(rows, a.rule, a.n):
        with open(os.path.join(a.root, path), encoding="utf-8", errors="replace") as fh:
            unit = "\n".join(fh.read().split("\n")[s - 1:e])
        scope = "tests" if path.startswith("tests/") else "src"
        if a.mode == "identity":
            new = unit
        elif a.mode == "fix":
            new = fix_g6(unit) if a.rule == "G6" else fix_j3(unit) if a.rule == "J3" else None
            if new is None:
                tally["no_fixer"] += 1
                continue
        else:
            new = rename_param(lang, unit)
            if new is None:
                tally["no_param"] += 1
                continue
        r = R.core_ok_nonnaming(a.rule, unit, new, scope)
        key = "ok" if r.ok else "+".join(r.reasons)
        tally[key] += 1
        if len(examples[key]) < 3:
            examples[key].append((path, s, e, r.detail))
    print(a.rule, a.mode, dict(tally))
    for k, v in examples.items():
        if (a.mode == "identity" and k != "rule_remains") or (a.mode == "fix" and k != "ok") or \
           (a.mode == "rename" and k not in ("signature_changed", "signature_changed+rule_remains")):
            for x in v:
                print("  ", k, x)


if __name__ == "__main__":
    main()
