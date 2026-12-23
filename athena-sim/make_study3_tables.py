#!/usr/bin/env python3
"""LaTeX tables and figures of Study 3, written from the analysis outputs; no number is typed by hand.

  python3 make_study3_tables.py --json ../analysis/study3.json --h3 ../analysis/s3_h3.json --age ../analysis/s3_a1.json \
      --h3failures ../analysis/s3_a2.json --failures ../analysis/s3_a3.json --out OUTDIR

Writes one .tex file per table and Fig6.pdf, Fig7.pdf. Values are those of the JSON files, rounded for print."""
import argparse, json, os
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ap = argparse.ArgumentParser()
ap.add_argument("--json", required=True); ap.add_argument("--h3"); ap.add_argument("--age"); ap.add_argument("--failures", help="s3_a3.json (S3-A3)"); ap.add_argument("--h3failures", help="s3_a2.json (S3-A2)"); ap.add_argument("--out", required=True)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
D = json.load(open(a.json, encoding="utf-8"))
PAIRS = [("godot-b4", "Godot B4"), ("dotnet-b5", ".NET runtime B5"), ("mozilla-b5", "Mozilla B5"), ("godot-b6", "Godot B6"),
         ("mozilla-b6", "Mozilla B6"), ("odoo-b6", "Odoo B6"), ("django-b6", "Django B6"), ("django-b5", "Django B5"), ("odoo-b5", "Odoo B5")]
MODELS = [("luna", "Luna", "o", "black"), ("gemini31fl", "Gemini", "s", "0.45"), ("qwen35_9b_or_s2", "Qwen", "^", "white"),
          ("gemma4_s3", "Gemma", "D", "white"), ("deepseek41f_s3", "DeepSeek", "v", "0.75")]
CONDS = [("none", "None"), ("fulldoc", "Whole"), ("section", "Section"), ("chunk", "TF-IDF"), ("bm25", "BM25"), ("dense", "Dense"),
         ("graph", "Selection"), ("graph[infer]", "Inferred")]
PN, MN = dict(PAIRS), {m[0]: m[1] for m in MODELS}
INC = [p for p, _ in PAIRS if p in D["included"]]
cell = {(c["pack"], c["model"], c["condition"]): c for c in D["cells"]}
h1 = {(r["pack"], r["model"]): r for r in D["h1"]["rows"]}
desc = {(r["pack"], r["model"]): r for r in D["descriptive"]}

pc = lambda x: "--" if x is None else "%.1f" % (100 * x)
sg = lambda x: ("$+$%.1f" % x if x > 0.05 else "$-$%.1f" % -x if x < -0.05 else "0.0")
ci = lambda r: "[%s, %s]" % (sg(r["ci_low_pp"]), sg(r["ci_high_pp"]))

def pv(p):
    if p is None: return "--"
    if p < 0.001: return "$<$0.001"
    return "%.3f" % p if p < 0.9995 else "1"

VS = {"non-inferior": "NI", "inconclusive": "I", "inferior": "W", "supported": "Yes", "clearly against": "Against"}

def table(name, label, caption, spec, head, rows, note=None, tight=False):
    out = ["\\begin{table}[!htbp]", "\\footnotesize" + ("\\setlength{\\tabcolsep}{3pt}" if tight else ""), "\\caption{%s}\\label{%s}%%" % (caption, label), "\\begin{tabularx}{\\textwidth}{@{}%s@{}}" % spec, "\\toprule",
           " & ".join("\\textit{%s}" % h if h else "" for h in head) + "\\\\", "\\midrule"]
    out += ["\\midrule" if r is None else " & ".join(map(str, r)) + "\\\\" for r in rows]
    out += ["\\botrule", "\\end{tabularx}"]
    if note: out.append("\\footnotetext{%s}" % note)
    out.append("\\end{table}")
    open(os.path.join(a.out, name + ".tex"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")

def by_pair(rowf, pairs=None):
    out = []
    for p, pn in PAIRS:
        if pairs and p not in pairs: continue
        got = [(m, rowf(p, m[0])) for m in MODELS]
        got = [(m, r) for m, r in got if r is not None]
        if out and got: out.append(None)
        for i, (m, r) in enumerate(got):
            out.append([pn if i == 0 else "", m[1]] + r)
    return out

# main: H1-S3 matrix
rows = []
for p, pn in PAIRS:
    if p == "django-b5": rows.append(None)
    r = [pn]
    for m, *_ in MODELS:
        x = h1.get((p, m)) or desc.get((p, m))
        n, s = cell[(p, m, "none")]["core_ok_s3"], cell[(p, m, "graph")]["core_ok_s3"]
        t = "%s\\,/\\,%s" % (pc(n), pc(s))
        if p in INC:
            if x["supports"]: t = "\\textbf{%s}" % t
            elif x["p_holm"] < 0.05: t += "$^{-}$"
        r.append(t)
    rows.append(r)
table("main_h1", "tab:S3h1", "Compliance (\\%) without a standard / under rule selection, test tasks of Study 3", "l" + "Y" * 5,
      ["Pair"] + [m[1] for m in MODELS], rows,
      "Bold: selection higher, Holm-adjusted $p<0.05$ over the 35 tests of H1-S3; $^{-}$: selection lower, adjusted $p<0.05$. The two pairs below the line are outside H1-S3.")

# ESM: H1 in full
def f(p, m):
    x = h1.get((p, m)) or desc.get((p, m))
    return [x["units"], pc(cell[(p, m, "none")]["core_ok_s3"]), pc(cell[(p, m, "graph")]["core_ok_s3"]), "%d/%d/%d" % (x["up"], x["down"], x["tie"]),
            sg(x["mean_diff_pp"]), pv(x["p"]), pv(x.get("p_holm")), ("Yes" if x["supports"] else "No") if p in INC else "--"]
table("esm_h1", "tab:S3full-h1", "Study 3, selection against no standard (H1-S3), test tasks", "llrrrrrrrY",
      ["Pair", "Model", "Tasks", "None", "Selection", "B/W/T", "Diff.", "$p$", "$p$ (Holm)", "Supports"], by_pair(f),
      "None, Selection in \\%; B/W/T: tasks better, worse, and tied; Diff.\\ in pp. The two last pairs are outside H1-S3; their $p$ is not adjusted.", tight=True)

# ESM: H2
fd = {(r["pack"], r["model"]): r for r in D["h2"]["fulldoc"]}; se = {(r["pack"], r["model"]): r for r in D["h2"]["section"]}
hc = {(r["pack"], r["model"]): r for r in D["h2"]["cells"]}
def f(p, m):
    if (p, m) not in fd: return None
    x, y = fd[(p, m)], se[(p, m)]
    return [sg(x["mean_diff_pp"]), ci(x), VS[x["verdict"]], sg(y["mean_diff_pp"]), ci(y), VS[y["verdict"]], VS[hc[(p, m)]["cell"]]]
table("esm_h2", "tab:S3full-h2", "Study 3, selection against the whole standard and against its section (H2-S3), differences in pp", "llrrlrrlY",
      ["Pair", "Model", "Whole", "95\\% CI", "Verdict", "Section", "95\\% CI", "Verdict", "Cell"], by_pair(f), "NI: non-inferior at the 2 pp margin; W: inferior; I: inconclusive. Cell: Yes, H2-S3 holds in the cell; Against, clearly against it.", tight=True)
cnt = defaultdict(lambda: defaultdict(int))
for w, dd in (("fulldoc", fd), ("section", se)):
    for (p, m), r in dd.items(): cnt[p][w, r["verdict"]] += 1
for (p, m), r in hc.items(): cnt[p]["cell", r["cell"]] += 1
json.dump({p: {"%s: %s" % k: v for k, v in c.items()} for p, c in cnt.items()}, open(os.path.join(a.out, "h2_counts.json"), "w"), indent=1)

# ESM: compliance by condition; mark of the retrieval comparisons
rt = {(r["pack"], r["model"], r["baseline"]): r for r in D["h2"]["retrieval"]}
def f(p, m):
    out = []
    for c, _ in CONDS:
        x = cell.get((p, m, c)); t = pc(x["core_ok_s3"]) if x else "--"
        y = rt.get((p, m, c))
        if y and y["higher"]: t += "$^{+}$"
        elif y and y["p_holm"] < 0.05 and y["mean_diff_pp"] < 0: t += "$^{-}$"
        out.append(t)
    return out
table("esm_cells", "tab:S3full-cells", "Study 3, compliance (\\%) by condition, test tasks", "ll" + "R" * 8, ["Pair", "Model"] + ["Select." if c[0] == "graph" else c[1] for c in CONDS], by_pair(f),
      "$^{+}$ ($^{-}$): selection higher (lower) than this retrieval condition, Holm-adjusted $p<0.05$ over the retrieval comparisons. Inferred: selection with the kind inferred from the code.", tight=True)

# main: tokens and cost by condition; pooled over the pairs present for all conditions
rows = []; summ = {}
for c, cn in CONDS:
    xs = [x for x in D["cells"] if x["condition"] == c]
    n = sum(x["trials"] for x in xs)
    r = {"pt": sum(x["prompt_tokens"] * x["trials"] for x in xs) / n, "ct": sum(x["completion_tokens"] * x["trials"] for x in xs) / n,
         "cost": 1000 * sum(x["cost_usd"] for x in xs) / n, "trials": n, "lim": sum(x["at_limit"] for x in xs)}
    summ[c] = r
    k = [x for x in xs if x["pack"] in ("godot-b4", "dotnet-b5", "mozilla-b5", "django-b5", "odoo-b5")]; b6 = [x for x in xs if x not in k]
    mt = lambda ys: "%.1f" % (100 * sum(y["core_ok_s3"] * y["tasks"] for y in ys) / sum(y["tasks"] for y in ys)) if ys else "--"
    rows.append([cn, mt(k), mt(b6), "{:,.0f}".format(r["pt"]), "{:,.0f}".format(r["ct"]), "%.2f" % r["cost"]])
    summ[c].update(naming=mt(k), beyond=mt(b6))
json.dump(summ, open(os.path.join(a.out, "condition_summary.json"), "w"), indent=1)
table("main_conditions", "tab:S3cond", "Compliance, tokens, and cost by condition in Study 3, pooled over the models", "l" + "R" * 5,
      ["Condition", "Naming (\\%)", "Beyond naming (\\%)", "Prompt tokens", "Output tokens", "USD per 1,000 trials"], rows,
      "Means over test tasks and models. Inferred: selection with the kind inferred from the code, run on the naming pairs only, so its tokens and cost are not comparable with the other rows.")

# main: H4-S3
ex = {(r["group"], r["condition"], r["model"]): r for r in D["b4"]["exact"]}
for g in D["b4"]["units_by_group"]:
    table("h4_" + g, "tab:S3h4" + ("" if g == "all" else "-" + g), "Names equal to the developer's (\\%%), Godot B4%s, %d tasks" % ("" if g == "all" else " (%s renames)" % g, D["b4"]["units_by_group"][g]),
          "l" + "R" * 5, ["Condition"] + [m[1] for m in MODELS], [[cn] + [pc(ex[(g, c, m[0])]["exact_match"]) for m in MODELS] for c, cn in CONDS])

# ESM: H5-S3
h5 = {(r["pack"], r["model"]): r for r in D["h5"]["rows"]}
def f(p, m):
    r = h5.get((p, m))
    return r and [r["units"], pc(cell[(p, m, "graph")]["core_ok_s3"]), pc(cell[(p, m, "graph[infer]")]["core_ok_s3"]), sg(r["mean_diff_pp"]), ci(r), r["cell"].capitalize()]
table("esm_h5", "tab:S3full-h5", "Study 3, kind inferred from the code against the given kind (H5-S3)", "llrrrrrY",
      ["Pair", "Model", "Tasks", "Given (\\%)", "Inferred (\\%)", "Diff.\\ (pp)", "95\\% CI", "Verdict"], by_pair(f), None, tight=True)

# ESM: strata, reasons, groups
esc = lambda s: str(s).replace("_", "\\_")
table("esm_strata", "tab:S3full-strata", "Study 3, compliance (\\%) by identifier kind or rule, mean over the models", "llrrrY", ["Pair", "Kind or rule", "Tasks", "None", "Selection", "Note"],
      [[PN[r["pack"]], esc(r["stratum"]), r["tasks"], pc(r["none"]), pc(r["graph"]), "Pair level only" if r["pair_level_only"] else ""] for r in sorted(D["strata"], key=lambda r: [p for p, _ in PAIRS].index(r["pack"]))])
keys = sorted({k for r in D["reasons"] for k in r["reasons"]})
CN = dict(CONDS)
table("esm_reasons", "tab:S3full-reasons", "Study 3, why rewrites failed, trials of all models", "llr" + "R" * (len(keys) + 1), ["Pair", "Condition", "Trials"] + [esc(k).replace("\\_", " ").replace("signature", "sig\\-na\\-ture") for k in keys] + ["un\\-changed"],
      [[PN[r["pack"]], CN[r["condition"]], r["trials"]] + [r["reasons"].get(k, 0) for k in keys] + [r["unchanged"]] for r in D["reasons"]], "A trial can have several reasons.", tight=True)
rows = []
for title, rr in (("Godot B4", D["b4"]["origin"]), ("Mozilla B5", D["mozilla_groups"]["rows"])):
    for g in dict.fromkeys(r["group"] for r in rr):
        if rows: rows.append(None)
        for i, m in enumerate(MODELS):
            for r in rr:
                if r["group"] == g and r["model"] == m[0]:
                    rows.append([title if i == 0 else "", g if i == 0 else "", m[1], r["units"], pc(r["none"]), pc(r["selection"]), sg(r["mean_diff_pp"])])
table("esm_groups", "tab:S3full-groups", "Study 3, sensitivity: Godot B4 by origin of the rename and Mozilla B5 by directory", "llYrrrr", ["Pair", "Group", "Model", "Tasks", "None (\\%)", "Selection (\\%)", "Diff.\\ (pp)"], rows, None, tight=True)
if D["drift"]["available"]:
    dr = {r["model"]: r for r in D["drift"]["models"]}
    table("esm_drift", "tab:S3full-drift", "Study 3, canary tasks before and after the test runs", "lrrrrrY", ["Model", "Tasks", "Before (\\%)", "After (\\%)", "Lost/gained", "$p$ (McNemar)", "Same output (\\%)"],
          [[m[1], r["units"], pc(r["before"]), pc(r["after"]), "%d/%d" % (r["down"], r["up"]), pv(r["mcnemar_p"]), pc(r["same_output"])] for m in MODELS for r in [dr[m[0]]]])
if a.age:
    G = json.load(open(a.age, encoding="utf-8")); rows = []
    for p, pn in PAIRS:
        if p not in G: continue
        if rows: rows.append(None)
        r = G[p]
        for i, m in enumerate(MODELS):
            row = [pn if i == 0 else "", m[1]]
            for g in ("before", "after"):
                x = [y for y in r["results"][g] if y["model"] == m[0]]
                row += [x[0]["units"], pc(x[0]["none"]), pc(x[0]["selection"])] if x else ["0", "--", "--"]
            rows.append(row)
    table("esm_age", "tab:S3full-age", "Study 3, compliance (\\%) by the last change of the unit, before and on or after 1 June 2026", "llrrrrrR",
          ["Pair", "Model", "Before: tasks", "None", "Selection", "After: tasks", "None", "Selection"], rows, "Groups with fewer than 10 tasks are small.", tight=True)

plt.rcParams.update({"font.family": "serif", "font.serif": ["DejaVu Serif", "Times New Roman"], "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "grid.linewidth": 0.4, "grid.color": "0.85", "savefig.bbox": "tight", "savefig.pad_inches": 0.02, "pdf.fonttype": 42})
handles = [Line2D([], [], marker=m[2], ms=4, mfc=m[3], mec="black", mew=0.7, ls="none", label=m[1]) for m in MODELS]
# Fig 6: gain against zero-shot, naming pairs and the other rules side by side
fig, axes = plt.subplots(1, 2, figsize=(5.2, 2.7), sharey=True)
zs = D["zero_shot"]["pooled"]["cells"]
for ax, title, sel in ((axes[0], "Naming rules (B4, B5)", lambda p: not p.endswith("b6")), (axes[1], "Rules beyond naming (B6)", lambda p: p.endswith("b6"))):
    for c in zs:
        if sel(c["pack"]):
            m = next(x for x in MODELS if x[0] == c["model"])
            ax.plot([100 * c["zero_shot"]], [c["effect_pp"]], marker=m[2], ms=4, mfc=m[3], mec="black", mew=0.7, ls="none", zorder=3)
    ax.plot([0, 100], [100, 0], color="0.6", lw=0.6, ls=(0, (3, 2)), zorder=1); ax.axhline(0, color="0.55", lw=0.6, zorder=1)
    ax.set_xlim(-3, 103); ax.set_title(title); ax.grid(True); ax.set_axisbelow(True)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
lo = min(c["effect_pp"] for c in zs)
axes[0].set_ylim(min(-8, lo - 6), 103)
axes[0].set_ylabel("Selection \u2212 none (pp)")
fig.supxlabel("Compliance without a standard (%), test tasks", fontsize=8, y=0.09)
fig.legend(handles=handles, loc="lower center", ncol=5, frameon=False, bbox_to_anchor=(0.5, -0.05))
fig.subplots_adjust(wspace=0.08, bottom=0.22); fig.savefig(os.path.join(a.out, "Fig6.pdf")); fig.savefig(os.path.join(a.out, "Fig6.png"), dpi=170); plt.close(fig)
# Fig 7: H2-S3 intervals
fig, axes = plt.subplots(1, 2, figsize=(5.2, 4.6), sharey=True); pk = [p for p, _ in PAIRS if (p, "luna") in fd]
for ax, dd, title in ((axes[0], fd, "Selection \u2212 whole standard"), (axes[1], se, "Selection \u2212 section")):
    for i, p in enumerate(pk):
        if i: ax.axhline(-i + 0.5, color="0.88", lw=0.4, zorder=0)
        for j, m in enumerate(MODELS):
            r = dd[(p, m[0])]; y = -i + 0.32 - 0.16 * j
            ax.plot([r["ci_low_pp"], r["ci_high_pp"]], [y, y], color="black", lw=0.7, zorder=1)
            ax.plot([r["mean_diff_pp"]], [y], marker=m[2], ms=3.6, mfc=m[3], mec="black", mew=0.7, ls="none", zorder=2)
    ax.axvline(0, color="0.55", lw=0.6, zorder=0); ax.axvline(-D["h2"]["margin_pp"], color="black", lw=0.7, ls=(0, (3, 2)), zorder=0)
    ax.set_title(title); ax.grid(axis="x"); ax.set_axisbelow(True); ax.set_ylim(-len(pk) + 0.5, 0.5)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
axes[0].set_yticks([-i for i in range(len(pk))]); axes[0].set_yticklabels([PN[p] for p in pk])
fig.supxlabel("Difference in compliance (pp) with 95% interval", fontsize=8, y=0.04)
fig.legend(handles=handles, loc="lower center", ncol=5, frameon=False, bbox_to_anchor=(0.5, -0.01))
fig.subplots_adjust(wspace=0.08, bottom=0.12); fig.savefig(os.path.join(a.out, "Fig7.pdf")); fig.savefig(os.path.join(a.out, "Fig7.png"), dpi=170)

if a.h3:
    H = json.load(open(a.h3, encoding="utf-8")); hm = {r["model"]: r for r in H["h3"]}
    row = lambda r: [r["units"], pc(r["none"]), pc(r["selection"]), "%d/%d/%d" % (r["up"], r["down"], r["tie"]), sg(r["mean_diff_pp"]), ci(r)]
    table("main_h3", "tab:S3h3", "Django tasks whose tests still pass after the repair (H3-S3), test tasks", "lrrrrrrY",
          ["Model", "Tasks", "None (\\%)", "Selection (\\%)", "B/W/T", "Diff.\\ (pp)", "95\\% CI", "Verdict"],
          [[m[1]] + row(hm[m[0]]) + [hm[m[0]]["cell"].capitalize()] for m in MODELS if m[0] in hm],
          "B/W/T: tasks better, worse, and tied under selection. Margin $-5$ pp.", tight=True)
    bp = {(r["pack"].replace("_meta", ""), r["model"]): r for r in H["by_pair"]}
    table("esm_h3_pairs", "tab:S3full-h3p", "Study 3, tests of Django after the repair by pair, test tasks", "llrrrrrY",
          ["Pair", "Model", "Tasks", "None (\\%)", "Selection (\\%)", "B/W/T", "Diff.\\ (pp)", "95\\% CI"], by_pair(lambda p, m: bp.get((p, m)) and row(bp[(p, m)])), None, tight=True)
    rk = [k for k in H["results"][0] if k not in ("model", "condition", "trials", "outputs_run")]; rk = sorted(k for k in rk if any(r[k] for r in H["results"]))
    table("esm_h3_results", "tab:S3full-h3r", "Study 3, results of the test runs of Django, trials", "llr" + "R" * len(rk), ["Model", "Condition", "Trials"] + [esc(k).replace("\\_", " ") for k in rk],
          [[MN[r["model"]], CN[r["condition"]], r["trials"]] + [r[k] for k in rk] for r in H["results"]], None, tight=True)
    table("esm_h3_core", "tab:S3full-h3c", "Study 3, tests of Django by compliance of the output, trials of all models", "lYrrr", ["Condition", "Output", "Trials", "Passed", "Passed (\\%)"],
          [[CN[r["condition"]], {"core_ok_s3": "Compliant", "not core_ok_s3": "Not compliant"}.get(r["core"], r["core"]), r["trials"], r["passed"], pc(r["passed"] / r["trials"])] for r in H["core"]])
if a.failures:
    F = {(r["rule"], r["model"], r["condition"]): r for r in json.load(open(a.failures, encoding="utf-8"))}
    def bad(rule, k): return [["" if i else rule, m[1]] + [F[(rule, m[0], c)]["kinds"].get(k, 0) for c, _ in CONDS[:-1]] for i, m in enumerate(MODELS)]
    table("esm_a3", "tab:S3full-a3", "Study 3, trials on O1 that keep the call and add a comment (126 per cell) and trials on G6 that add a text but keep the name of the macro (183 per cell)", "ll" + "R" * 7,
          ["Rule", "Model"] + ["Select." if c == "graph" else n for c, n in CONDS[:-1]], bad("O1", "call kept, comment added") + [None] + bad("G6", "text added, name of the macro kept"), None, tight=True)
if a.h3failures:
    F = json.load(open(a.h3failures, encoding="utf-8"))["rows"]
    table("esm_a2", "tab:S3full-a2", "Study 3, failed trials of Django B6 in the tests of the project, all models", "llYrrr", ["Rule", "Condition", "Output", "Trials", "Failed", "Only the rewritten test fails"],
          [[r["rule"], CN[r["condition"]], "Compliant" if r["core_ok"] else "Not compliant", r["trials"], r["failed"], r["message"]] for r in F],
          "Last column: failed trials of J3 whose output calls assertRaisesMessage or assertWarnsMessage and in which only the rewritten test fails.")
print("\n".join(sorted(os.listdir(a.out))))
