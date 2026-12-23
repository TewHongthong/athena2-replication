#!/usr/bin/env python3
"""Selection of the tasks of one (standard, benchmark) pair of Study 3 (HYPOTHESES_v2_study3 Section 1.3, D22).

The procedure of tools/select_tasks.py of Study 1 (split by the hash of the path, seeded shuffle, cap per file) with
strata added:

  split      SHA-256 of the UTF-8 path, mod 100 < 30 is development, the rest is test (select_tasks.side_of).
  pool       the units of the pair; one unit is one task; a stratum is the rule (B6) or the kind (B4, B5).
  whole      if the pool has fewer than 100 tasks at a cap of 3 per file, every task is used, with the cap, and the
             development/test sides are what the hash gives.
  target     otherwise 30 development and 70 test tasks. A side that cannot reach its target at a cap of 3 uses 4 and
             then 5 (as in Study 1); if it still cannot, the pair size is reduced as in Study 1 (select_tasks.plan).
  strata     on each side the strata receive equal shares of the target; a stratum with fewer tasks than its share
             gives all it has and the remainder goes to the other strata (water-filling). The shares are fixed
             before any task is drawn; a stratum is drawn in its own seeded order.
  cap        at most `cap` tasks per file on a side, counted over all strata.

Seed: the seed of Study 1 (select_tasks.SEED, "athena2-b1-v1"), with the stratum added to the key:
random.Random("<seed>:<pair>:<stratum>:<side>"). The whole-pool draw uses the stratum name "all".

Input is a pool TSV with the columns path, unit_index, stratum; every other column is copied to the output.
Outputs in --out-dir: <pair>_selection.tsv and <pair>_selection_report.json.

  python3 -I s3_select.py --pair godot-b6 --pool godot-b6_pool.tsv --out-dir selection/ [--curation DIR]
"""
import argparse
import collections
import csv
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SIDES = ("dev", "test")
WHOLE_BELOW = 100          # a pool of fewer tasks than this is used whole


class SelectionError(Exception):
    pass


def _import_select_tasks(curation=None):
    cands = [curation, os.environ.get("ATHENA_CURATION"),
             os.path.join(HERE, "..", "athena2", "athena-corpus", "curation"),
             os.path.join(HERE, "..", "..", "athena2", "athena-corpus", "curation")]
    for c in cands:
        if c and os.path.exists(os.path.join(c, "tools", "select_tasks.py")):
            sys.path.insert(0, os.path.join(os.path.abspath(c), "tools"))
            import select_tasks
            return select_tasks
    raise SelectionError("tools/select_tasks.py of the curation package not found: pass --curation or set ATHENA_CURATION")


ST = None


def configure(curation=None):
    global ST
    ST = _import_select_tasks(curation)
    return ST


def _st():
    return ST or configure()


def load_pool(path):
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        fields = reader.fieldnames or []
        for col in ("path", "unit_index", "stratum"):
            if col not in fields:
                raise SelectionError("pool file has no column %r" % col)
        extra = [c for c in fields if c not in ("path", "unit_index", "stratum")]
        units, seen = [], set()
        for n, row in enumerate(reader, start=2):
            key = (row["path"], int(row["unit_index"]))
            if key in seen:
                raise SelectionError("line %d: duplicate unit %r" % (n, key))
            seen.add(key)
            units.append({"path": row["path"], "unit_index": int(row["unit_index"]), "stratum": row["stratum"],
                          "extra": [row[c] for c in extra]})
    return extra, units


def water_fill(target, supplies):
    """Equal shares with redistribution. supplies = {stratum: tasks available}. Returns {stratum: quota}; the quotas
    add up to min(target, sum of supplies). Deterministic: strata are taken by (supply, name); the remainder of an
    integer division goes to the first of the strata that are not capped, by name."""
    quota = {s: 0 for s in supplies}
    left = target
    order = sorted(supplies, key=lambda s: (supplies[s], s))
    for i, s in enumerate(order):
        m = len(order) - i
        share = left // m
        if supplies[s] <= share:
            quota[s] = supplies[s]
            left -= supplies[s]
            continue
        # this stratum and every later one (larger supply) can take at least `share`
        rest = order[i:]
        base, extra = divmod(left, len(rest))
        for j, r in enumerate(sorted(rest)):
            quota[r] = min(supplies[r], base + (1 if j < extra else 0))
        left -= sum(quota[r] for r in rest)
        break
    # a quota that was cut by its supply leaves tasks that go to the strata that still have some
    while left > 0:
        room = [s for s in sorted(supplies) if quota[s] < supplies[s]]
        if not room:
            break
        for s in room:
            if left == 0:
                break
            quota[s] += 1
            left -= 1
    return quota


def _order(units, pair, stratum, side):
    ordered = sorted(units, key=lambda u: (u["path"], u["unit_index"]))
    random.Random("%s:%s:%s:%s" % (_st().SEED, pair, stratum, side)).shuffle(ordered)
    return ordered


def _take(order, quota, cap, taken, chosen):
    n = 0
    for u in order:
        if n >= quota:
            break
        if taken[u["path"]] >= cap or u in chosen:
            continue
        taken[u["path"]] += 1
        chosen.append(u)
        n += 1
    return n


def select(units, pair, s_target=100):
    """Select the tasks of one pair. Returns (selected per side, report)."""
    st = _st()
    by_side = {side: [] for side in SIDES}
    for u in units:
        by_side[st.side_of(u["path"])].append(u)
    strata = sorted({u["stratum"] for u in units})
    pool3 = sum(st.capacity(by_side[side], 3) for side in SIDES)
    report = {"pair": pair, "seed": st.SEED, "strata": strata, "pool_units": len(units),
              "pool_at_cap3": pool3, "sides": {}}
    selected = {}
    if pool3 < WHOLE_BELOW:
        report["mode"] = "whole"
        for side in SIDES:
            order = _order(by_side[side], pair, "all", side)
            chosen, taken = [], collections.Counter()
            _take(order, len(order), 3, taken, chosen)
            selected[side] = chosen
            report["sides"][side] = _side_report(by_side[side], chosen, 3, None, strata)
        return selected, report
    s_used, t, caps, cap_tables = st.plan(by_side, s_target)
    report.update({"mode": "target", "s_target": s_target, "s_used": s_used, "reduced": s_used < s_target})
    for side in SIDES:
        cap = caps[side]
        by_stratum = {s: [u for u in by_side[side] if u["stratum"] == s] for s in strata}
        supply = {s: st.capacity(by_stratum[s], cap) for s in strata}
        quota = water_fill(t[side], supply)
        chosen, taken = [], collections.Counter()
        orders = {s: _order(by_stratum[s], pair, s, side) for s in strata}
        got = {}
        for s in sorted(strata, key=lambda s: (supply[s], s)):          # the scarce strata first
            got[s] = _take(orders[s], quota[s], cap, taken, chosen)
        # the cap shared by the strata can leave a stratum short of its quota: the shortfall goes to the others
        short = t[side] - len(chosen)
        while short > 0:
            room = [s for s in sorted(strata) if any(u not in chosen and taken[u["path"]] < cap for u in orders[s])]
            if not room:
                break
            for s in sorted(room, key=lambda s: (got[s], s)):
                if short == 0:
                    break
                n = _take_one(orders[s], cap, taken, chosen)
                got[s] += n
                short -= n
        if len(chosen) != t[side]:
            raise SelectionError("%s side of %s drew %d of %d" % (side, pair, len(chosen), t[side]))
        selected[side] = chosen
        report["sides"][side] = _side_report(by_side[side], chosen, cap, {"supply": supply, "quota": quota}, strata)
    return selected, report


def _take_one(order, cap, taken, chosen):
    for u in order:
        if taken[u["path"]] < cap and u not in chosen:
            taken[u["path"]] += 1
            chosen.append(u)
            return 1
    return 0


def _side_report(side_units, chosen, cap, extra, strata):
    per_file = collections.Counter(u["path"] for u in chosen)
    r = {"cap_used": cap, "pool_units": len(side_units), "pool_files": len({u["path"] for u in side_units}),
         "selected": len(chosen), "selected_files": len(per_file), "max_per_file": max(per_file.values()) if per_file else 0,
         "pool_by_stratum": {s: sum(1 for u in side_units if u["stratum"] == s) for s in strata},
         "selected_by_stratum": {s: sum(1 for u in chosen if u["stratum"] == s) for s in strata}}
    if extra:
        r.update(extra)
    return r


def write_outputs(out_dir, pair, extra_cols, selected, report):
    os.makedirs(out_dir, exist_ok=True)
    sel = os.path.join(out_dir, "%s_selection.tsv" % pair)
    with open(sel, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["pair", "side", "rank", "stratum", "path", "unit_index"] + extra_cols)
        for side in SIDES:
            for rank, u in enumerate(selected[side], start=1):
                w.writerow([pair, side, rank, u["stratum"], u["path"], u["unit_index"]] + u["extra"])
    rep = os.path.join(out_dir, "%s_selection_report.json" % pair)
    with open(rep, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, sort_keys=True)
        fh.write("\n")
    return sel, rep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pair", required=True)
    ap.add_argument("--pool", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--size", type=int, default=100)
    ap.add_argument("--curation")
    a = ap.parse_args(argv)
    configure(a.curation)
    try:
        extra, units = load_pool(a.pool)
        selected, report = select(units, a.pair, a.size)
    except SelectionError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    sel, rep = write_outputs(a.out_dir, a.pair, extra, selected, report)
    for side in SIDES:
        r = report["sides"][side]
        print("%s %-4s selected %3d  cap %d  by stratum %s" % (a.pair, side, r["selected"], r["cap_used"],
                                                               r["selected_by_stratum"]))
    print("mode %s, pool %d units, %d at cap 3; wrote %s and %s" % (report["mode"], report["pool_units"],
                                                                     report["pool_at_cap3"], sel, rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
