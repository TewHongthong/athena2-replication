#!/usr/bin/env python3
"""Write the watch file of the coverage map from the selection lists of the two Django pairs.

  python3 s3_covmap_watch.py out_b5/django-b5_selection.tsv out_b6/django-b6_selection.tsv > watch.json

Task id = <pair>:<side>:<rank>. The range of a task is unit_index..end of its row (the unit, 1-based lines).
"""
import csv
import json
import sys


def main():
    watch = {}
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                tid = f"{r['pair']}:{r['side']}:{r['rank']}"
                watch.setdefault(r["path"], []).append([int(r["unit_index"]), int(r["end"]), tid])
    json.dump(watch, sys.stdout, indent=0, sort_keys=True)
    print()


if __name__ == "__main__":
    main()
