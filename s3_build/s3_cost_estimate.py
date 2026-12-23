#!/usr/bin/env python3
"""Cost and run-time estimate of Study 3 for the task lists that the builders selected.

  python3 -I s3_cost_estimate.py --build-dir <dir with out_b4, out_b5, out_b6> [--out-dir DIR]

The number of trials per (pair, model) is the one of HYPOTHESES_v2_study3 Section 2:
8 conditions x (test tasks x 3 rounds + development tasks x 1 round). The task counts and the unit
lengths are read from the selection files of the builders (pair_selection.tsv, columns side and
unit_lines). Tokens are modelled, not measured for Study 3; every constant below that is not a
price is calibrated on the trials of Studies 1 and 2 (athena-sim/runs, mean prompt and completion
tokens of the panel models) and the source of each is named in the comment.

The cost formula (tokens x price) reproduces the recorded cost of the Study 2 test trials:
GPT-6 Luna 763 in, 181 out -> $0.000167 per trial (recorded 0.000167); Gemini 3.1 Flash-Lite 838 in,
125 out -> $0.000397 (recorded 0.000397).

Caching of the repeated document and batch prices are not modelled (upper bound). Qwen3.5-9B and
Gemma 4 26B are costed on OpenRouter (D50 = B). The two earlier local pins are listed as an alternative
(no API cost, only time: the sequential time of one request after another) and are not in the total.
"""
import argparse
import csv
import glob
import json
import math
import os
import statistics

CONDITIONS = ["none", "fulldoc", "section", "tfidf", "bm25", "dense", "sel_meta", "sel_infer"]
TEST_ROUNDS, DEV_ROUNDS, ALLOWANCE = 3, 1, 0.20        # allowance: canary, pilot, reruns (as in the plan of 19 Dec)

# Tokens of the pinned documents (prompt tokens of GPT-6 Luna). Godot, .NET runtime and Odoo: prompt tokens of
# condition fulldoc minus condition none in the Study 1/2 runs (godot 2,012-361, dotnet 2,128-389, odoo 11,835-410);
# the Godot page on common engine methods and macros (9,418 bytes), Mozilla (37,828 bytes) and Django (14,575 bytes)
# are bytes / 4.0 (the Study 2 prompts hold 4.1 characters per token).
DOC_TOKENS = {
    "godot": 1650 + 2350,
    "dotnet": 1740,
    "odoo": 11400,
    "mozilla": 9460,
    "django": 3640,
}
# Tokens that a condition adds to the prompt of condition none (Study 2, Luna: naming +140..270, chunk +185..350,
# bm25 +190..400, dense +120..200, graph +50..150; mid-points; non-naming tasks carry longer rule text).
ADD = {
    "naming": {"section": 200, "tfidf": 250, "bm25": 300, "dense": 170, "sel_meta": 100, "sel_infer": 100},
    "rewrite": {"section": 300, "tfidf": 250, "bm25": 300, "dense": 170, "sel_meta": 150, "sel_infer": 150},
}
TOKENS_PER_LINE = 10          # code, about 3.8 characters per token and 38 characters per line
OVERHEAD = {"naming": 250, "rewrite": 300}   # instruction, format, the named identifier or line

# in_scale: prompt tokens of the model relative to Luna (Study 2, condition none: Flash-Lite 462/415, Gemma 475/415,
# Qwen 445/415; DeepSeek assumed 1.0). out_naming: mean completion tokens of a naming trial (Study 2 test runs; DeepSeek
# with reasoning off is assumed equal to Flash-Lite). out_extra_rewrite: reasoning tokens that a model adds when it
# rewrites a unit (Luna, reasoning effort medium; assumed 100). rate: output tokens per second and prefill tokens per second
# of the local models (Study 2 latency: Qwen 9.5 s for 186 tokens, Gemma 3.4 s for 141; fulldoc +1,700 tokens: +2.2 s and +1.1 s).
MODELS = {
    "luna":        {"name": "GPT-6 Luna", "in": 0.10, "out": 0.50, "in_scale": 1.00, "out_naming": 181, "out_extra_rewrite": 100},
    "gemini31fl":  {"name": "Gemini 3.1 Flash-Lite", "in": 0.25, "out": 1.50, "in_scale": 1.11, "out_naming": 125, "out_extra_rewrite": 0},
    "deepseek41f": {"name": "DeepSeek V4.1-Flash", "in": 0.30, "out": 1.20, "in_scale": 1.00, "out_naming": 125, "out_extra_rewrite": 0},
    "qwen35_9b":   {"name": "Qwen3.5-9B (local)", "in": 0.0, "out": 0.0, "in_scale": 1.07, "out_naming": 186, "out_extra_rewrite": 0,
                    "rate": 19.6, "prefill": 770, "optional": True},
    "gemma4_local": {"name": "Gemma 4 26B (local)", "in": 0.0, "out": 0.0, "in_scale": 1.14, "out_naming": 141, "out_extra_rewrite": 0,
                     "rate": 41.0, "prefill": 1650, "optional": True},
    # The two open-weight models on OpenRouter (D50 = B: the Qwen pin is that of Study 2, models/model_pins_s2_or.json,
    # DeepInfra bf16 at 0.10/0.15; the Gemma pin is `gemma4` of models/model_pins.json, CoreWeave bf16 at 0.10/0.30).
    # The two local entries above are the alternative of the earlier pins and are not in the API total.
    "qwen35_9b_hosted": {"name": "Qwen3.5-9B (hosted, DeepInfra)", "in": 0.10, "out": 0.15, "in_scale": 1.07, "out_naming": 232,
                         "out_extra_rewrite": 0},
    "gemma4_hosted": {"name": "Gemma 4 26B (hosted, CoreWeave)", "in": 0.10, "out": 0.30, "in_scale": 1.14, "out_naming": 141,
                      "out_extra_rewrite": 0},
}

PAIRS = [  # (pair file name, standard key, family)
    ("godot-b4", "godot", "naming"), ("dotnet-b5", "dotnet", "naming"), ("mozilla-b5", "mozilla", "naming"),
    ("django-b5", "django", "naming"), ("odoo-b5", "odoo", "naming"),
    ("godot-b6", "godot", "rewrite"), ("mozilla-b6", "mozilla", "rewrite"), ("odoo-b6", "odoo", "rewrite"),
    ("django-b6", "django", "rewrite"),
]


def read_pair(build_dir, pair):
    hits = glob.glob(os.path.join(build_dir, "out_b*", pair + "_selection.tsv"))
    hits = [h for h in hits if not os.sep + "out_b4_one" + os.sep in h and not os.sep + "out_b5_first" + os.sep in h]
    if len(hits) != 1:
        raise SystemExit("selection of %s: %d files found" % (pair, len(hits)))
    with open(hits[0], encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    return rows


def estimate_pair(rows, std, family, model):
    dev = [int(r["unit_lines"]) for r in rows if r["side"] == "dev"]
    test = [int(r["unit_lines"]) for r in rows if r["side"] == "test"]
    trials_per_cond = len(test) * TEST_ROUNDS + len(dev) * DEV_ROUNDS
    weighted_lines = (sum(test) * TEST_ROUNDS + sum(dev) * DEV_ROUNDS) / max(trials_per_cond, 1)
    base = OVERHEAD[family] + TOKENS_PER_LINE * weighted_lines
    tin = 0.0
    for cond in CONDITIONS:
        add = DOC_TOKENS[std] if cond == "fulldoc" else ADD[family].get(cond, 0)
        tin += (base + add) * model["in_scale"]
    tin_per_trial = tin / len(CONDITIONS)
    if family == "naming":
        tout = model["out_naming"]
    else:
        tout = TOKENS_PER_LINE * weighted_lines + 80 + model["out_extra_rewrite"]
    trials = trials_per_cond * len(CONDITIONS)
    cost = trials * (tin_per_trial * model["in"] + tout * model["out"]) / 1e6
    seconds = 0.0
    if "rate" in model:
        seconds = trials * (tout / model["rate"] + tin_per_trial / model["prefill"] + 0.5)
    return {"trials": trials, "test": len(test), "dev": len(dev), "mean_lines_weighted": round(weighted_lines, 1),
            "in_per_trial": round(tin_per_trial), "out_per_trial": round(tout), "cost": cost, "seconds": seconds}


def round_floats(x, digits=6):
    if isinstance(x, float):
        return round(x, digits)
    if isinstance(x, dict):
        return {k: round_floats(v, digits) for k, v in x.items()}
    if isinstance(x, list):
        return [round_floats(v, digits) for v in x]
    return x


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--build-dir", required=True)
    ap.add_argument("--out-dir")
    args = ap.parse_args()
    result = {"pairs": {}, "models": {}}
    pair_rows = {p: read_pair(args.build_dir, p) for p, _, _ in PAIRS}
    for key, model in MODELS.items():
        result["models"][key] = {"name": model["name"], "pairs": {}}
        for pair, std, family in PAIRS:
            result["models"][key]["pairs"][pair] = estimate_pair(pair_rows[pair], std, family, model)
        es = list(result["models"][key]["pairs"].values())
        # math.fsum: the same digits on every Python version (the built-in sum of floats changed in 3.12)
        tot = {"trials": sum(e["trials"] for e in es), "cost": math.fsum(e["cost"] for e in es),
               "seconds": math.fsum(e["seconds"] for e in es)}
        tot["cost_with_allowance"] = tot["cost"] * (1 + ALLOWANCE)
        tot["hours_with_allowance"] = tot["seconds"] * (1 + ALLOWANCE) / 3600
        result["models"][key]["total"] = tot
    api = math.fsum(m["total"]["cost"] for k, m in result["models"].items() if not MODELS[k].get("optional"))
    result["api_total"] = api
    result["api_total_with_allowance"] = api * (1 + ALLOWANCE)
    result = round_floats(result)
    # printed table
    print("trials per pair and model:", {p: result["models"]["luna"]["pairs"][p]["trials"] for p, _, _ in PAIRS})
    print("%-22s %8s %10s %12s %10s" % ("model", "trials", "cost $", "cost +20% $", "hours +20%"))
    for key, m in result["models"].items():
        t = m["total"]
        print("%-22s %8d %10.2f %12.2f %10.1f%s" % (m["name"], t["trials"], t["cost"], t["cost_with_allowance"], t["hours_with_allowance"],
                                                    "   (alternative, not in the total)" if MODELS[key].get("optional") else ""))
    print("API total of the five models on OpenRouter %.2f, with allowance %.2f" % (api, api * (1 + ALLOWANCE)))
    print()
    print("%-12s %5s %5s %6s %8s %8s | cost $ by model: luna, gemini31fl, deepseek41f" % ("pair", "test", "dev", "lines", "in/trial", "out/trial"))
    for pair, std, family in PAIRS:
        l = result["models"]["luna"]["pairs"][pair]
        print("%-12s %5d %5d %6.1f %8d %8d | %.2f, %.2f, %.2f" % (
            pair, l["test"], l["dev"], l["mean_lines_weighted"], l["in_per_trial"], l["out_per_trial"],
            l["cost"], result["models"]["gemini31fl"]["pairs"][pair]["cost"], result["models"]["deepseek41f"]["pairs"][pair]["cost"]))
    if args.out_dir:
        os.makedirs(args.out_dir, exist_ok=True)
        with open(os.path.join(args.out_dir, "s3_cost_estimate.json"), "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=1, sort_keys=True)
            fh.write("\n")


if __name__ == "__main__":
    main()
