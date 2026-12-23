#!/usr/bin/env python3
"""A positive control for the rewrite grader of Study 3: mechanical fixes of the real tasks, written as a replay file.

  python tools/positive_control_s3.py --bench <folder with tasks.jsonl> --out answers.jsonl
  python athena3.py run --pack mozilla-b6 --backend replay:answers.jsonl --split dev --conditions none ...

For M2 (Mozilla: NS_ENSURE_* macros), J3 (Django: assertRaises / assertWarns in tests), G6 (Godot: an error macro
without a message) and O1 (Odoo: a line that holds only the commit of the cursor) it rewrites the violating call the
way the standard asks, with plain text processing (no model). A task of another rule, or one whose call it cannot read,
gets its code back unchanged (which the grader must fail). The run of the replay file answers one question: does
core_ok_s3 pass the tasks that are fixed? A fixed task that fails means a false negative of a checker (or a wrong fix); the
harness is not ready for a model run until each such case has been looked at. This tool is not part of the harness and a
freeze does not cover it.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

M2_RE = re.compile(r"NS_ENSURE_(SUCCESS|TRUE_VOID|TRUE|ARG_POINTER|ARG|STATE)\s*\(")
J3_RE = re.compile(r"self\.(assertRaises|assertWarns)\s*\(")


def call_end(text: str, open_idx: int):
    """Index of the parenthesis that closes the one at open_idx (strings and character literals are skipped)."""
    depth, i, n = 0, open_idx, len(text)
    while i < n:
        c = text[i]
        if c in "\"'":
            q = c
            i += 1
            while i < n and text[i] != q:
                i += 2 if text[i] == "\\" else 1
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return None


def split_args(s: str) -> list:
    out, depth, cur, i = [], 0, [], 0
    while i < len(s):
        c = s[i]
        if c in "\"'":
            q, j = c, i + 1
            while j < len(s) and s[j] != q:
                j += 2 if s[j] == "\\" else 1
            cur.append(s[i:j + 1])
            i = j + 1
            continue
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        if c == "," and depth == 0:
            out.append("".join(cur).strip())
            cur = []
        else:
            cur.append(c)
        i += 1
    out.append("".join(cur).strip())
    return out


def line_offsets(code: str) -> list:
    offs, pos = [], 0
    for ln in code.split("\n"):
        offs.append(pos)
        pos += len(ln) + 1
    return offs


def fix_m2(t: dict):
    code, ln = t["code"], t["line"]
    start = line_offsets(code)[ln - 1]
    m = M2_RE.search(code, start)
    if not m:
        return None
    end = call_end(code, m.end() - 1)
    if end is None:
        return None
    semi = end + 1
    while semi < len(code) and code[semi] in " \t":
        semi += 1
    if semi >= len(code) or code[semi] != ";":
        return None
    args = split_args(code[m.end():end])
    kind = m.group(1)
    cond = {"SUCCESS": lambda a: f"NS_FAILED({a[0]})", "TRUE": lambda a: f"!({a[0]})", "TRUE_VOID": lambda a: f"!({a[0]})",
            "ARG_POINTER": lambda a: f"!({a[0]})", "ARG": lambda a: f"!({a[0]})", "STATE": lambda a: f"!({a[0]})"}[kind](args)
    ret = {"SUCCESS": args[-1] if len(args) > 1 else None, "TRUE": args[-1] if len(args) > 1 else None, "TRUE_VOID": "",
           "ARG_POINTER": "NS_ERROR_INVALID_POINTER", "ARG": "NS_ERROR_INVALID_ARG", "STATE": "NS_ERROR_UNEXPECTED"}[kind]
    if ret is None:
        return None
    indent = re.match(r"[ \t]*", code[start:]).group(0)
    stmt = f"if (NS_WARN_IF({cond})) {{\n{indent}  return{(' ' + ret) if ret else ''};\n{indent}}}"
    body_start = start + len(indent)
    return code[:body_start] + stmt + code[semi + 1:]


def fix_j3(t: dict):
    code, ln = t["code"], t["line"]
    start = line_offsets(code)[ln - 1]
    m = J3_RE.search(code, start)
    if not m:
        return None
    end = call_end(code, m.end() - 1)
    if end is None:
        return None
    args = split_args(code[m.end():end])
    if not args or not args[0]:
        return None
    new = [args[0], '"message"'] + args[1:]
    return code[:m.start()] + f"self.{m.group(1)}Message(" + ", ".join(new) + ")" + code[end + 1:]


G6_RE = re.compile(r"\b((?:ERR_FAIL|ERR_CONTINUE|ERR_BREAK|CRASH_COND|CRASH_BAD_INDEX|CRASH_BAD_UNSIGNED_INDEX|CRASH_NOW)[A-Z_]*)\s*\(")
O1_RE = re.compile(r"^[ \t]*((?:self\.)?(?:env\.)?_?cr\.commit\(\))[ \t]*$")


def fix_g6(t: dict):
    """The macro without a message becomes its _MSG variant with a text as the last argument."""
    code, ln = t["code"], t["line"]
    start = line_offsets(code)[ln - 1]
    for m in G6_RE.finditer(code, start):
        name = m.group(1)
        if name.endswith("_MSG") or "_MSG_" in name or name.endswith("EDMSG"):
            continue
        end = call_end(code, m.end() - 1)
        if end is None:
            return None
        inner = code[m.end():end].strip()
        args = split_args(inner) if inner else []
        new_args = ", ".join(args + ['"Message."'])
        return code[:m.start()] + f"{name}_MSG({new_args})" + code[end + 1:]
    return None


def fix_o1(t: dict):
    """A line that holds only the commit of the cursor is replaced by `pass` (the block stays valid)."""
    code, ln = t["code"], t["line"]
    lines = code.split("\n")
    if not (1 <= ln <= len(lines)):
        return None
    m = O1_RE.match(lines[ln - 1])
    if not m:
        return None
    indent = re.match(r"[ \t]*", lines[ln - 1]).group(0)
    lines[ln - 1] = indent + "pass"
    return "\n".join(lines)


FIXERS = {"M2": fix_m2, "J3": fix_j3, "G6": fix_g6, "O1": fix_o1}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bench", required=True, help="folder with tasks.jsonl (a rewrite pair)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    done = skipped = 0
    with open(a.bench.rstrip("/") + "/tasks.jsonl", encoding="utf-8") as f, open(a.out, "w", encoding="utf-8", newline="\n") as o:
        for ln in f:
            if not ln.strip():
                continue
            t = json.loads(ln)
            fixer = FIXERS.get(t.get("rule"))
            new = fixer(t) if fixer else None
            if new is None:
                new, skipped = t["code"], skipped + 1
            else:
                done += 1
            o.write(json.dumps({"unit_id": t["task_id"], "response": f"Reasoning: mechanical fix.\n```{t['language']}\n{new}```"},
                               ensure_ascii=False) + "\n")
    print(f"{done} tasks rewritten, {skipped} returned unchanged", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
