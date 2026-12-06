"""Leaderboard that averages several samples per (model, docs version).

    python scripts/leaderboard_runs.py results/baselines > leaderboard/baselines.md

Run files are results/baselines/<model>_<tag>.jsonl (one json per task: {"id", "passed", ...}).
Runs with fewer tasks than the largest run of the same split are skipped (incomplete).
Tags: openN / v5-<plain|errata>-sK are dev runs; v5-<plain|errata>-test-sK are test runs.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

GROUPS = [          # (regex on the tag, docs label)
    (r"open4$", "v3 docs"),
    (r"open5$", "v4 docs"),
    (r"(open6|open6b|v5-plain(-test)?-s\d+)$", "v5 docs"),
    (r"(open6e|v5-errata(-test)?-s\d+)$", "v5 docs + known bugs"),
]
d = Path(sys.argv[1] if len(sys.argv) > 1 else "results/baselines")
runs = {}
for f in sorted(d.glob("*.jsonl")):
    m = re.match(r"(?P<model>.+?)_(?P<tag>open\d+[a-z]?|v5-(?:plain|errata)(?:-test)?-s\d+)\.jsonl$", f.name)
    if not m:
        continue
    res = [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
    runs[f.name] = (m["model"], m["tag"], {r["id"]: bool(r["passed"]) for r in res})
full = defaultdict(int)
split_of = lambda tag: "test" if "-test-" in tag else "dev"
for model, tag, res in runs.values():
    full[split_of(tag)] = max(full[split_of(tag)], len(res))

cells = defaultdict(list)
skipped = []
for name, (model, tag, res) in runs.items():
    label = next((lab for pat, lab in GROUPS if re.fullmatch(pat, tag)), None)
    sp = split_of(tag)
    if label is None:
        continue
    if len(res) < full[sp]:
        skipped.append(f"{name} ({len(res)}/{full[sp]} tasks)")
        continue
    cells[(sp, model, label)].append(sum(res.values()) / len(res))

order = {lab: i for i, (_, lab) in enumerate(GROUPS)}
for sp, title in (("test", "Test split (266 tasks, reference solutions hidden)"), ("dev", "Dev split (84 tasks)")):
    rows = [(k, v) for k, v in cells.items() if k[0] == sp]
    if not rows:
        continue
    print(f"## {title}, pass@1 (mean over samples)\n")
    print("| model | docs | samples | mean | min-max |")
    print("|---|---|---|---|---|")
    for (_, model, label), v in sorted(rows, key=lambda kv: (kv[0][1], order[kv[0][2]])):
        print(f"| {model} | {label} | {len(v)} | {sum(v)/len(v):.1%} | {min(v):.1%}-{max(v):.1%} |")
    print()
print("One sample moves by about 5 points on the dev split; compare rows with several samples.")
if skipped:
    print("skipped (incomplete): " + ", ".join(skipped), file=sys.stderr)