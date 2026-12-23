#!/usr/bin/env python3
"""Confirmation of the Study 3 task lists by the author (HYPOTHESES_v2_study3 Section 7, step 3).

The selection files of the builders (<pair>_selection.tsv) are drafts. The author reads every task and either keeps it
or removes it with a reason code. This tool makes the sheets, checks the filled sheets, counts the removals per reason
code and writes the confirmed lists in the same layout as the draft lists, so that s3_export_bench.py reads them with
--build-dir.

  python3 -I s3_confirm.py make  --build-dir DIR --bench BENCH --out-dir SHEETS [--pairs a,b] [--o1-list o1_flagged_list.tsv]
  python3 -I s3_confirm.py check --build-dir DIR --sheets SHEETS [--pairs a,b] [--report FILE.md] [--json FILE.json]
  python3 -I s3_confirm.py apply --build-dir DIR --sheets SHEETS --out-dir CONFIRMED [--pairs a,b] [--report ...] [--json ...]

DIR holds out_b4/, out_b5/ and out_b6/ with <pair>_selection.tsv and <pair>_dropped.tsv. BENCH holds <pair>/tasks.jsonl
(s3_export_bench.py).

make writes, for each pair, <pair>_confirm.tsv (the blank sheet; no code) and <pair>_confirm.html (one page that shows the
unit of each task with the target line marked, takes keep or remove and a reason code, and saves the sheet as
<pair>_confirm_filled.tsv with its Export button). The page holds code of the repositories: it is for local use and is
neither committed nor distributed. The TSV holds paths, names and line numbers only.

check reads <pair>_confirm_filled.tsv (or, when it does not exist, <pair>_confirm.tsv), compares every fixed column with the
selection file, and reports the counts: decided and undecided tasks, removals per reason code, the tasks per side and
stratum that remain, and the candidates that the builder dropped, by reason code. Exit code 2 on any error.

apply does the same checks, refuses to write when a task is undecided, and then writes for every pair
CONFIRMED/out_bN/<pair>_selection.tsv (the kept rows, with the draft columns and ranks), CONFIRMED/confirmation/<pair>_labels.tsv
(every row of the sheet: the labels), CONFIRMED/confirmation/<pair>_rejected.tsv (the removed rows of the draft list, with
reason and note) and CONFIRMED/confirmation/confirmation_summary.json (counts, hashes of the sheets and the draft lists).
Nothing is replaced for a removed task; the size of a pair after confirmation is reported.
"""
import argparse
import collections
import csv
import hashlib
import json
import os
import sys

VERSION = "1"

# pair -> (folder of the selection files, benchmark)
PAIRS = {
    "godot-b4": ("out_b4", "B4"),
    "dotnet-b5": ("out_b5", "B5"),
    "mozilla-b5": ("out_b5", "B5"),
    "django-b5": ("out_b5", "B5"),
    "odoo-b5": ("out_b5", "B5"),
    "godot-b6": ("out_b6", "B6"),
    "mozilla-b6": ("out_b6", "B6"),
    "odoo-b6": ("out_b6", "B6"),
    "django-b6": ("out_b6", "B6"),
}

CODES = [
    ("external_interface", "a name forced by an external interface (COM, STL style, a web-service field, code taken from another project)"),
    ("extractor_misread", "the extractor took something that is not an identifier of the kind, or the wrong line"),
    ("generated_file", "the file is generated or is marked as generated"),
    ("duplicate_unit", "the unit repeats another unit of the list"),
    ("not_a_violation", "B5 and B6: the code follows the standard or the rule does not apply there; B4: the change is not a convention rename"),
]
CODE_NAMES = [c for c, _ in CODES]

HELP = {
    "B4": "Keep the task if the change is a rename of a parameter to follow the convention. Remove it otherwise.",
    "B5": "Keep the task if the identifier shown breaks the rule of its kind and the name is free to change. Remove it if an external interface forces the name, the extractor misread it, or the file is generated.",
    "B6": "Keep the task only if the line shown is a real violation of the rule as the standard states it and the unit has exactly one such violation.",
}

COLUMNS = ["task_id", "pair", "side", "rank", "stratum", "path", "line", "item", "flags", "decision", "reason", "note"]
FIXED = ["task_id", "pair", "side", "rank", "stratum", "path", "line"]
STL_NAMES = {"get", "begin", "end", "size"}
SMALL_TEST = 20


class ConfirmError(Exception):
    pass


# ---------------------------------------------------------------- files

def read_tsv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rd = csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)
        rows = list(rd)
    if not rows:
        raise ConfirmError("%s is empty" % path)
    head = rows[0]
    out = []
    for i, r in enumerate(rows[1:], 2):
        if not r:
            continue
        if len(r) != len(head):
            raise ConfirmError("%s line %d has %d fields, the header has %d" % (path, i, len(r), len(head)))
        out.append(dict(zip(head, r)))
    return head, out


def write_tsv(path, head, rows):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        fh.write("\t".join(head) + "\n")
        for r in rows:
            fh.write("\t".join(clean(r.get(h, "")) for h in head) + "\n")


def clean(v):
    return str(v).replace("\t", " ").replace("\r", " ").replace("\n", " ").replace('"', " ")


def sha256_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def pair_list(arg):
    if not arg:
        return list(PAIRS)
    out = [p.strip() for p in arg.split(",") if p.strip()]
    for p in out:
        if p not in PAIRS:
            raise ConfirmError("unknown pair %s" % p)
    return out


def selection_path(build_dir, pair):
    return os.path.join(build_dir, PAIRS[pair][0], pair + "_selection.tsv")


def read_selection(build_dir, pair):
    path = selection_path(build_dir, pair)
    if not os.path.exists(path):
        raise ConfirmError("%s does not exist" % path)
    return read_tsv(path)


def task_id(pair, row):
    return "%s-%s-%s" % (pair, row["unit_sha256"][:10],
                         hashlib.sha256(("%s:%d" % (row["path"], int(row["unit_index"]))).encode("utf-8")).hexdigest()[:6])


def target_line(pair, row):
    return int(row["target_line"] if PAIRS[pair][1] in ("B4", "B5") else row["hit_line"])


def item_of(pair, row):
    return row["target_name"] if PAIRS[pair][1] in ("B4", "B5") else row.get("hit_sub", "")


# ---------------------------------------------------------------- flags

def read_o1(path):
    if not path:
        return {}
    _, rows = read_tsv(path)
    return {(r["path"], int(r["line"])): int(r["flagged"]) for r in rows}


def flags_for(pair, row, rows, line_text, o1, task):
    """Hints for the author. They never decide anything."""
    out = []
    n = sum(1 for r in rows if r["unit_sha256"] == row["unit_sha256"])
    if n > 1:
        out.append("duplicate_unit")
    lang = task.get("language", "") if task else ""
    text = line_text or ""
    if lang == "python" and "#" in text:
        out.append("comment_on_line")
    elif lang in ("cpp", "csharp") and ("//" in text or "/*" in text):
        out.append("comment_on_line")
    if pair == "odoo-b6" and row["stratum"] == "O1" and o1.get((row["path"], target_line(pair, row))) == 0:
        out.append("not_flagged_by_pylint_odoo")
    if PAIRS[pair][1] == "B4" and row.get("origin") == "tool":
        out.append("tool_origin")
    if pair == "mozilla-b5" and row["stratum"] == "method" and row["target_name"].lower() in STL_NAMES:
        out.append("stl_style_name")
    return out


# ---------------------------------------------------------------- make

def read_bench(bench, pair):
    path = os.path.join(bench, pair, "tasks.jsonl")
    if not os.path.exists(path):
        raise ConfirmError("%s does not exist (run s3_export_bench.py first)" % path)
    out = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                t = json.loads(line)
                out[t["task_id"]] = t
    return out


def build_tasks(pair, rows, bench_tasks, o1):
    tasks = []
    ids = set()
    for r in rows:
        tid = task_id(pair, r)
        if tid in ids:
            raise ConfirmError("%s: two rows give the task id %s" % (pair, tid))
        ids.add(tid)
        t = bench_tasks.get(tid)
        if t is None:
            raise ConfirmError("%s: the task %s of the selection is not in tasks.jsonl" % (pair, tid))
        if t["unit_sha256"] != r["unit_sha256"]:
            raise ConfirmError("%s: the unit of %s differs from the selection (unit_sha256)" % (pair, tid))
        line = target_line(pair, r)
        flags = flags_for(pair, r, rows, t.get("line_text", ""), o1, t)
        tasks.append({"id": tid, "side": r["side"], "rank": int(r["rank"]), "stratum": r["stratum"], "path": r["path"],
                      "abs_line": line, "item": item_of(pair, r), "flags": flags, "unit_start": int(t["unit_start"]),
                      "line": int(t["line"]), "code": t["code"], "info": info_of(pair, r, t)})
    extra = set(bench_tasks) - ids
    if extra:
        raise ConfirmError("%s: tasks.jsonl has %d task(s) that the selection does not have" % (pair, len(extra)))
    return tasks


def info_of(pair, row, t):
    b = PAIRS[pair][1]
    if b == "B4":
        items = [("old name", t.get("name", "")), ("developer's name", t.get("developer_name", "")), ("change", t.get("change", "")),
                 ("origin", t.get("origin", "")), ("renames in the unit", t.get("n_renames", "")),
                 ("commit", str(t.get("commit", ""))[:10]), ("unit", t.get("label", ""))]
    elif b == "B5":
        items = [("kind", t.get("kind", "")), ("name", t.get("name", "")), ("rule label", t.get("label", ""))]
        if row.get("note"):
            items.append(("note of the builder", row["note"]))
    else:
        items = [("rule", t.get("rule", "")), ("construct at the line", t.get("hit_sub", "")), ("scope", t.get("scope", ""))]
    items.append(("lines of the unit", t.get("unit_lines", "")))
    return [[k, str(v)] for k, v in items]


def sheet_rows(pair, tasks):
    return [{"task_id": t["id"], "pair": pair, "side": t["side"], "rank": t["rank"], "stratum": t["stratum"],
             "path": t["path"], "line": t["abs_line"], "item": t["item"], "flags": ";".join(t["flags"]),
             "decision": "", "reason": "", "note": ""} for t in tasks]


def make_pair(pair, build_dir, bench, out_dir, o1):
    _, rows = read_selection(build_dir, pair)
    tasks = build_tasks(pair, rows, read_bench(bench, pair), o1)
    sel_sha = sha256_file(selection_path(build_dir, pair))
    write_tsv(os.path.join(out_dir, pair + "_confirm.tsv"), COLUMNS, sheet_rows(pair, tasks))
    data = {"pair": pair, "benchmark": PAIRS[pair][1], "help": HELP[PAIRS[pair][1]], "sheet_id": sel_sha[:16],
            "columns": COLUMNS, "codes": CODES, "tasks": tasks}
    page = HTML.replace("__DATA__", json.dumps(data, ensure_ascii=True).replace("<", "\\u003c")) \
               .replace("__TITLE__", pair)
    with open(os.path.join(out_dir, pair + "_confirm.html"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(page)
    return len(tasks), sum(1 for t in tasks if t["flags"])


# ---------------------------------------------------------------- check

def sheet_path(sheets, pair):
    for name in (pair + "_confirm_filled.tsv", pair + "_confirm.tsv"):
        p = os.path.join(sheets, name)
        if os.path.exists(p):
            return p
    raise ConfirmError("no sheet for %s in %s" % (pair, sheets))


def check_pair(pair, build_dir, sheets):
    """Return (result, errors). The result holds the rows with their decisions."""
    errors = []
    head, sel = read_selection(build_dir, pair)
    path = sheet_path(sheets, pair)
    shead, srows = read_tsv(path)
    if shead != COLUMNS:
        raise ConfirmError("%s: the columns are not %s" % (os.path.basename(path), ",".join(COLUMNS)))
    expected = {}
    for r in sel:
        expected[task_id(pair, r)] = r
    seen = {}
    for i, s in enumerate(srows, 2):
        tid = s["task_id"]
        if tid not in expected:
            errors.append("%s line %d: unknown task %s" % (os.path.basename(path), i, tid))
            continue
        if tid in seen:
            errors.append("%s line %d: task %s appears twice" % (os.path.basename(path), i, tid))
            continue
        seen[tid] = s
        r = expected[tid]
        want = {"pair": pair, "side": r["side"], "rank": r["rank"], "stratum": r["stratum"], "path": r["path"],
                "line": str(target_line(pair, r))}
        for k, v in want.items():
            if s[k] != v:
                errors.append("%s line %d: %s is %r, the selection has %r" % (os.path.basename(path), i, k, s[k], v))
        d, rs = s["decision"].strip(), s["reason"].strip()
        if d not in ("", "keep", "remove"):
            errors.append("%s line %d: decision %r is not keep or remove" % (os.path.basename(path), i, d))
        elif d == "remove" and rs not in CODE_NAMES:
            errors.append("%s line %d: a removed task needs one of the reason codes (%s), not %r"
                          % (os.path.basename(path), i, ", ".join(CODE_NAMES), rs))
        elif d == "keep" and rs:
            errors.append("%s line %d: a kept task has the reason %r" % (os.path.basename(path), i, rs))
        elif d == "" and rs:
            errors.append("%s line %d: a reason without a decision" % (os.path.basename(path), i))
    for tid in expected:
        if tid not in seen:
            errors.append("%s: the task %s of the selection is missing" % (os.path.basename(path), tid))
    res = {"pair": pair, "sheet": path, "sheet_sha256": sha256_file(path),
           "selection_sha256": sha256_file(selection_path(build_dir, pair)), "selection_head": head, "selection": sel,
           "expected": expected, "sheet_rows": seen}
    return res, errors


def counts_of(pair, build_dir, res):
    sel, seen = res["selection"], res["sheet_rows"]
    c = collections.Counter()
    reasons = collections.Counter()
    kept = []
    removed = []
    undecided = 0
    flagged_removed = flagged_kept = 0
    for r in sel:
        s = seen.get(task_id(pair, r))
        if s is None:
            continue
        d = s["decision"].strip()
        fl = bool(s["flags"].strip())
        if d == "keep":
            kept.append(r)
            flagged_kept += fl
        elif d == "remove":
            removed.append((r, s))
            reasons[s["reason"].strip()] += 1
            flagged_removed += fl
        else:
            undecided += 1
    after = collections.Counter((r["side"], r["stratum"]) for r in kept)
    before = collections.Counter((r["side"], r["stratum"]) for r in sel)
    builder = collections.Counter()
    dpath = os.path.join(build_dir, PAIRS[pair][0], pair + "_dropped.tsv")
    if os.path.exists(dpath):
        _, drows = read_tsv(dpath)
        builder.update(r["reason"] for r in drows)
    return {"pair": pair, "tasks": len(sel), "keep": len(kept), "remove": len(removed), "undecided": undecided,
            "reasons": dict(reasons), "flagged_kept": flagged_kept, "flagged_removed": flagged_removed,
            "dev_after": sum(v for (s, _), v in after.items() if s == "dev"),
            "test_after": sum(v for (s, _), v in after.items() if s == "test"),
            "dev_before": sum(v for (s, _), v in before.items() if s == "dev"),
            "test_before": sum(v for (s, _), v in before.items() if s == "test"),
            "by_stratum": {"%s/%s" % k: {"before": before[k], "after": after.get(k, 0)} for k in sorted(before)},
            "builder_dropped": dict(builder), "kept_rows": kept, "removed_rows": removed}


def render(results):
    out = ["# Confirmation of the Study 3 task lists", "",
           "Reason codes: " + "; ".join("`%s` (%s)" % (c, d) for c, d in CODES), ""]
    out += ["| Pair | Tasks | Kept | Removed | Undecided | Dev after | Test after | Removed with a flag | Kept with a flag |",
            "|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        small = " (< %d)" % SMALL_TEST if r["test_after"] < SMALL_TEST else ""
        out.append("| %s | %d | %d | %d | %d | %d | %d%s | %d | %d |" % (
            r["pair"], r["tasks"], r["keep"], r["remove"], r["undecided"], r["dev_after"], r["test_after"], small,
            r["flagged_removed"], r["flagged_kept"]))
    out += ["", "## Removals by reason code", "", "| Pair | " + " | ".join(CODE_NAMES) + " |",
            "|---|" + "---|" * len(CODE_NAMES)]
    for r in results:
        out.append("| %s | %s |" % (r["pair"], " | ".join(str(r["reasons"].get(c, 0)) for c in CODE_NAMES)))
    out += ["", "## Tasks by side and stratum (draft list, after confirmation)", "", "| Pair | Side/stratum | Draft | After |", "|---|---|---|---|"]
    for r in results:
        for k, v in r["by_stratum"].items():
            out.append("| %s | %s | %d | %d |" % (r["pair"], k, v["before"], v["after"]))
    out += ["", "## Candidates that the builder dropped, by reason code", "", "| Pair | Reason | Candidates |", "|---|---|---|"]
    for r in results:
        for k, v in sorted(r["builder_dropped"].items()):
            out.append("| %s | %s | %d |" % (r["pair"], k, v))
    out.append("")
    return "\n".join(out)


def run_check(build_dir, sheets, pairs, apply_dir=None, report=None, json_out=None):
    results, errors = [], []
    for p in pairs:
        res, errs = check_pair(p, build_dir, sheets)
        errors += errs
        if not errs:
            results.append((res, counts_of(p, build_dir, res)))
    summaries = [c for _, c in results]
    text = render(summaries) if summaries else ""
    if errors:
        text = "# Errors\n\n" + "\n".join("- " + e for e in errors) + "\n\n" + text
    if report:
        with open(report, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    if json_out:
        slim = [{k: v for k, v in c.items() if k not in ("kept_rows", "removed_rows")} for c in summaries]
        with open(json_out, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"tool": "s3_confirm", "tool_version": VERSION, "codes": dict(CODES), "pairs": slim, "errors": errors},
                      fh, indent=2, sort_keys=True)
            fh.write("\n")
    if apply_dir and not errors:
        open_rows = [c["pair"] for _, c in results if c["undecided"]]
        if open_rows:
            errors.append("not written: undecided tasks in " + ", ".join(open_rows))
        else:
            write_confirmed(apply_dir, results)
    return text, errors, summaries


def write_confirmed(apply_dir, results):
    summary = {"tool": "s3_confirm", "tool_version": VERSION, "codes": dict(CODES), "pairs": {}}
    for res, c in results:
        pair = res["pair"]
        folder = PAIRS[pair][0]
        head = res["selection_head"]
        write_tsv(os.path.join(apply_dir, folder, pair + "_selection.tsv"), head, c["kept_rows"])
        labels = [res["sheet_rows"][task_id(pair, r)] for r in res["selection"]]
        write_tsv(os.path.join(apply_dir, "confirmation", pair + "_labels.tsv"), COLUMNS, labels)
        rej = []
        for r, s in c["removed_rows"]:
            d = dict(r)
            d.update(task_id=s["task_id"], reason=s["reason"], note=s["note"])
            rej.append(d)
        write_tsv(os.path.join(apply_dir, "confirmation", pair + "_rejected.tsv"),
                  ["task_id", "reason", "note"] + head, rej)
        summary["pairs"][pair] = {"tasks": c["tasks"], "keep": c["keep"], "remove": c["remove"], "reasons": c["reasons"],
                                  "dev_after": c["dev_after"], "test_after": c["test_after"],
                                  "sheet_sha256": res["sheet_sha256"], "draft_selection_sha256": res["selection_sha256"]}
    with open(os.path.join(apply_dir, "confirmation", "confirmation_summary.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(summary, fh, indent=2, sort_keys=True)
        fh.write("\n")


# ---------------------------------------------------------------- the page

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Confirmation __TITLE__</title>
<style>
body{font-family:system-ui,Segoe UI,Arial,sans-serif;margin:0;background:#f4f4f2;color:#1b1b1b}
header{position:sticky;top:0;background:#fff;border-bottom:1px solid #c9c9c4;padding:8px 14px;z-index:5}
header h1{font-size:16px;margin:0 0 4px 0}
.bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;font-size:13px}
.warn{color:#8a3b00;font-size:12px}
main{max-width:1100px;margin:10px auto;padding:0 14px}
.card{background:#fff;border:1px solid #c9c9c4;border-radius:6px;padding:10px 14px}
table.info{border-collapse:collapse;font-size:13px;margin-bottom:8px}
table.info td{padding:1px 14px 1px 0;vertical-align:top}
table.info td.k{color:#555}
.flags span{display:inline-block;background:#fff1c9;border:1px solid #d9b95b;border-radius:10px;padding:0 8px;margin-right:6px;font-size:12px}
pre.code{background:#fbfbfa;border:1px solid #dcdcd6;padding:6px 0;overflow:auto;font-size:13px;line-height:1.35;tab-size:4;margin:8px 0;white-space:pre}
.ln{display:block;padding:0 10px 0 0}
.ln .no{display:inline-block;width:52px;text-align:right;color:#888;padding-right:10px;user-select:none}
.ln.hit{background:#ffe08a}
button{font-size:14px;padding:5px 12px;margin:2px;border:1px solid #888;border-radius:5px;background:#f0f0ee;cursor:pointer}
button.on{background:#2b6cb0;color:#fff;border-color:#2b6cb0}
button.rm.on{background:#b03a2e;border-color:#b03a2e}
.row{margin:6px 0}
.small{font-size:12px;color:#555}
input.note{width:70%;font-size:13px;padding:3px}
.help{font-size:13px;margin:4px 0 8px 0}
</style></head><body>
<header>
<h1 id="title"></h1>
<div class="bar">
<span id="stats"></span>
<label>Show <select id="filter"><option value="all">all</option><option value="undecided">undecided</option>
<option value="flagged">flagged</option><option value="kept">kept</option><option value="removed">removed</option></select></label>
<button id="export">Export TSV</button>
<label>Load sheet <input type="file" id="load" accept=".tsv,.txt"></label>
</div>
<div class="warn">This page holds code of the repositories: local use only. The decisions are kept in this browser; use Export TSV often and keep the file.</div>
</header>
<main>
<div class="help" id="help"></div>
<div class="card" id="card"></div>
<p class="small">Keys: K keep, R remove, 1-5 reason (sets remove), C clear, left and right arrows move, N next undecided.</p>
<div class="small" id="legend"></div>
</main>
<script type="application/json" id="data">__DATA__</script>
<script>
(function(){
var D=JSON.parse(document.getElementById('data').textContent);
var T=D.tasks, CODES=D.codes, st={}, filter='all', view=[], pos=0;
T.forEach(function(t){st[t.id]={d:'',r:'',n:''};});
var KEY='s3confirm:'+D.pair+':'+D.sheet_id;
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
function clean(s){return String(s).replace(/[\t\r\n"]/g,' ');}
function loadLocal(){try{var s=window.localStorage.getItem(KEY);if(s){var o=JSON.parse(s);for(var k in o){if(st[k]){st[k]=o[k];}}}}catch(e){}}
function saveLocal(){try{window.localStorage.setItem(KEY,JSON.stringify(st));}catch(e){}}
function matches(t){var s=st[t.id];
 if(filter==='undecided')return !s.d; if(filter==='flagged')return t.flags.length>0;
 if(filter==='kept')return s.d==='keep'; if(filter==='removed')return s.d==='remove'; return true;}
function rebuild(){view=T.filter(matches);if(pos>=view.length)pos=Math.max(0,view.length-1);}
function stats(){var k=0,r=0;T.forEach(function(t){var d=st[t.id].d;if(d==='keep')k++;else if(d==='remove')r++;});
 document.getElementById('stats').textContent='decided '+(k+r)+' / '+T.length+' (keep '+k+', remove '+r+', undecided '+(T.length-k-r)+')';}
function render(){
 stats();
 var card=document.getElementById('card'), t=view[pos];
 if(!t){card.innerHTML='<p>No task in this view.</p>';return;}
 var s=st[t.id], h='';
 h+='<div class="small">'+(pos+1)+' of '+view.length+' in this view &middot; '+esc(t.side)+' #'+t.rank+' &middot; '+esc(t.stratum)+'</div>';
 h+='<table class="info"><tr><td class="k">file</td><td>'+esc(t.path)+':'+t.abs_line+'</td></tr>';
 t.info.forEach(function(p){h+='<tr><td class="k">'+esc(p[0])+'</td><td>'+esc(p[1])+'</td></tr>';});
 h+='</table>';
 if(t.flags.length){h+='<div class="flags">';t.flags.forEach(function(f){h+='<span>'+esc(f)+'</span>';});h+='</div>';}
 var lines=t.code.split('\n');
 h+='<pre class="code">';
 lines.forEach(function(l,i){h+='<span class="ln'+((i+1)===t.line?' hit':'')+'"><span class="no">'+(t.unit_start+i)+'</span>'+esc(l)+'</span>';});
 h+='</pre>';
 h+='<div class="row"><button id="bk" class="'+(s.d==='keep'?'on':'')+'">Keep (K)</button>'+
    '<button id="br" class="rm '+(s.d==='remove'?'on':'')+'">Remove (R)</button><button id="bc">Clear (C)</button></div>';
 if(s.d==='remove'){h+='<div class="row">Reason: ';CODES.forEach(function(c,i){
   h+='<button class="rc '+(s.r===c[0]?'on':'')+'" data-c="'+c[0]+'" title="'+esc(c[1])+'">'+(i+1)+' '+esc(c[0])+'</button>';});h+='</div>';}
 h+='<div class="row">Note <input class="note" id="note" value="'+esc(s.n)+'"></div>';
 h+='<div class="row"><button id="bp">&larr; Prev</button><button id="bn">Next &rarr;</button><button id="bu">Next undecided (N)</button></div>';
 card.innerHTML=h;
 document.getElementById('bk').onclick=function(){set('keep');};
 document.getElementById('br').onclick=function(){set('remove');};
 document.getElementById('bc').onclick=function(){set('');};
 document.getElementById('bp').onclick=function(){move(-1);};
 document.getElementById('bn').onclick=function(){move(1);};
 document.getElementById('bu').onclick=nextUndecided;
 document.getElementById('note').oninput=function(e){st[t.id].n=clean(e.target.value);saveLocal();};
 Array.prototype.forEach.call(card.querySelectorAll('button.rc'),function(b){b.onclick=function(){setReason(b.getAttribute('data-c'));};});
}
function cur(){return view[pos];}
function set(d){var t=cur();if(!t)return;st[t.id].d=d;if(d!=='remove')st[t.id].r='';saveLocal();render();}
function setReason(c){var t=cur();if(!t)return;st[t.id].d='remove';st[t.id].r=c;saveLocal();render();}
function move(n){var p=pos+n;if(p>=0&&p<view.length){pos=p;render();window.scrollTo(0,0);}}
function nextUndecided(){for(var i=1;i<=view.length;i++){var p=(pos+i)%view.length;if(!st[view[p].id].d){pos=p;render();window.scrollTo(0,0);return;}}}
function tsv(){var out=[D.columns.join('\t')];
 T.forEach(function(t){var s=st[t.id];
  out.push([t.id,D.pair,t.side,t.rank,t.stratum,t.path,t.abs_line,clean(t.item),t.flags.join(';'),s.d,(s.d==='remove'?s.r:''),clean(s.n)].join('\t'));});
 return out.join('\n')+'\n';}
document.getElementById('export').onclick=function(){
 var blob=new Blob([tsv()],{type:'text/tab-separated-values'});var a=document.createElement('a');
 a.href=URL.createObjectURL(blob);a.download=D.pair+'_confirm_filled.tsv';document.body.appendChild(a);a.click();document.body.removeChild(a);};
document.getElementById('load').onchange=function(e){var f=e.target.files[0];if(!f)return;var rd=new FileReader();
 rd.onload=function(){var lines=String(rd.result).split(/\r?\n/);var head=lines[0].split('\t');
  var ix={};head.forEach(function(h,i){ix[h]=i;});
  if(ix.task_id===undefined||ix.decision===undefined){alert('This file is not a sheet of this tool.');return;}
  var n=0,miss=0;for(var i=1;i<lines.length;i++){if(!lines[i])continue;var c=lines[i].split('\t');var id=c[ix.task_id];
   if(!st[id]){miss++;continue;}st[id]={d:c[ix.decision]||'',r:c[ix.reason]||'',n:c[ix.note]||''};n++;}
  saveLocal();rebuild();render();alert(n+' rows loaded, '+miss+' rows of other tasks ignored.');};
 rd.readAsText(f);};
document.getElementById('filter').onchange=function(e){filter=e.target.value;pos=0;rebuild();render();};
document.addEventListener('keydown',function(e){
 var tg=(e.target&&e.target.tagName)||'';if(tg==='INPUT'||tg==='TEXTAREA'||tg==='SELECT')return;
 var k=e.key;
 if(k==='k'||k==='K')set('keep');else if(k==='r'||k==='R')set('remove');else if(k==='c'||k==='C')set('');
 else if(k>='1'&&k<=String(CODES.length))setReason(CODES[parseInt(k,10)-1][0]);
 else if(k==='ArrowLeft')move(-1);else if(k==='ArrowRight')move(1);else if(k==='n'||k==='N')nextUndecided();});
document.getElementById('title').textContent='Confirmation of '+D.pair+' ('+D.benchmark+')';
document.getElementById('help').textContent=D.help;
document.getElementById('legend').innerHTML='Reason codes: '+CODES.map(function(c,i){return (i+1)+' <b>'+esc(c[0])+'</b> '+esc(c[1]);}).join('; ');
loadLocal();rebuild();render();
})();
</script></body></html>
"""


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("--build-dir", required=True)
    m.add_argument("--bench", required=True)
    m.add_argument("--out-dir", required=True)
    m.add_argument("--pairs")
    m.add_argument("--o1-list")
    for name in ("check", "apply"):
        c = sub.add_parser(name)
        c.add_argument("--build-dir", required=True)
        c.add_argument("--sheets", required=True)
        c.add_argument("--pairs")
        c.add_argument("--report")
        c.add_argument("--json")
        if name == "apply":
            c.add_argument("--out-dir", required=True)
    a = ap.parse_args(argv)
    try:
        pairs = pair_list(a.pairs)
        if a.cmd == "make":
            os.makedirs(a.out_dir, exist_ok=True)
            o1 = read_o1(a.o1_list)
            for p in pairs:
                n, f = make_pair(p, a.build_dir, a.bench, a.out_dir, o1)
                print("%s: %d tasks, %d with a flag" % (p, n, f))
            return 0
        text, errors, _ = run_check(a.build_dir, a.sheets, pairs, apply_dir=getattr(a, "out_dir", None) if a.cmd == "apply" else None,
                                    report=a.report, json_out=a.json)
        print(text)
        if errors:
            for e in errors:
                print("ERROR:", e, file=sys.stderr)
            return 2
        return 0
    except ConfirmError as e:
        print("ERROR:", e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
