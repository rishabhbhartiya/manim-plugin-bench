"""List tasks that most models fail, with their errors, to find documentation traps.

    python scripts/common_failures.py results/baselines _open3 [min_failing_models]

Reads <dir>/*<suffix>.jsonl (output of `harness.evaluate score`). A task is listed when at least
`min_failing_models` of the models fail it (default: all but one). Paste the output to the maintainer
(or read it yourself) and add corrections to api_docs/quirks.json where the DOCS were at fault.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

d = Path(sys.argv[1])
suffix = sys.argv[2] if len(sys.argv) > 2 else ""
files = sorted(d.glob(f"*{suffix}.jsonl"))
files = [f for f in files if not f.name.endswith(".summary.json")]
if not files:
    sys.exit(f"no *{suffix}.jsonl in {d}")
res = defaultdict(dict)       # id -> model -> record
for f in files:
    model = f.name[: -len(".jsonl")].removesuffix(suffix)
    for line in f.read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            res[r["id"]][model] = r
n_models = len(files)
need = int(sys.argv[3]) if len(sys.argv) > 3 else max(n_models - 1, 1)
print(f"{n_models} models, {len(res)} tasks; listing tasks failed by >= {need} models\n")
rows = []
for tid, per in sorted(res.items()):
    bad = {m: r for m, r in per.items() if not r["passed"]}
    if len(bad) >= need:
        rows.append((tid, per, bad))
passed = sum(1 for per in res.values() for r in per.values() if r["passed"])
total = sum(len(per) for per in res.values())
print(f"overall pass rate: {passed}/{total} = {passed / max(total, 1):.1%}\n")
for tid, per, bad in rows:
    print(f"### {tid}  ({len(bad)}/{len(per)} failed)")
    for m, r in sorted(bad.items()):
        rend = r.get("render") or {}
        why = rend.get("error_type") or ("plugin not used" if not r["checks"].get("uses_plugin", True) else "check failed")
        msg = (rend.get("error_message") or "").replace("\n", " ")[:160]
        print(f"  - {m}: {why}: {msg}")
print(f"\n{len(rows)} task(s) listed")
