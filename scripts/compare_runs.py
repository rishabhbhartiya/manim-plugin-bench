"""Paired comparison of two scored runs on the same tasks.

    python scripts/compare_runs.py results/baselines/gemini-3.6-flash_open5 results/baselines/gemini-3.6-flash_open6

Prints pass counts, how many tasks flipped each way, and an exact two-sided sign-test p-value
(is the difference larger than run-to-run noise?). Files are the jsonl written by `score --out`.
"""
import json
import sys
from math import comb
from pathlib import Path


def load(p):
    p = Path(p)
    if not p.exists() and Path(str(p) + ".jsonl").exists():
        p = Path(str(p) + ".jsonl")
    return {r["id"]: bool(r["passed"]) for r in map(json.loads, p.read_text().splitlines()) if r.get("id")}


a, b = load(sys.argv[1]), load(sys.argv[2])
ids = sorted(set(a) & set(b))
up = [i for i in ids if not a[i] and b[i]]
down = [i for i in ids if a[i] and not b[i]]
n = len(up) + len(down)
k = min(len(up), len(down))
p = min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0
print(f"common tasks: {len(ids)}   A: {sum(a[i] for i in ids)} pass   B: {sum(b[i] for i in ids)} pass")
print(f"B fixes {len(up)} tasks, B breaks {len(down)} tasks   sign-test p = {p:.2f}")
print("fixed :", ", ".join(up) or "-")
print("broken:", ", ".join(down) or "-")
