"""Build a markdown leaderboard from results/baselines/*.summary.json.

    python scripts/leaderboard.py results/baselines > leaderboard/baselines.md
"""
import json
import sys
from pathlib import Path

d = Path(sys.argv[1] if len(sys.argv) > 1 else "results/baselines")
rows = []
for f in sorted(d.glob("*.summary.json")):
    s = json.loads(f.read_text())
    rows.append((f.name.removesuffix(".summary.json"), s))
if not rows:
    sys.exit(f"no *.summary.json in {d}")

plugins = sorted({p for _, s in rows for p in s["by_plugin"]})
rows.sort(key=lambda r: -r[1]["overall"].get("pass@1", 0))
print("## Overall (pass@1)\n")
print("| model | tasks | pass@1 | easy | medium | hard |")
print("|---|---|---|---|---|---|")
for name, s in rows:
    bd = s["by_difficulty"]
    cell = lambda k: f"{bd[k]['pass@1']:.1%}" if k in bd and "pass@1" in bd[k] else "-"
    print(f"| {name} | {s['overall']['tasks']} | {s['overall'].get('pass@1', 0):.1%} | "
          f"{cell('easy')} | {cell('medium')} | {cell('hard')} |")
print("\n## By plugin (pass@1)\n")
print("| plugin | " + " | ".join(n for n, _ in rows) + " |")
print("|---|" + "---|" * len(rows))
for p in plugins:
    cells = []
    for _, s in rows:
        v = s["by_plugin"].get(p, {})
        cells.append(f"{v['pass@1']:.0%} ({v['tasks']})" if "pass@1" in v else "-")
    print(f"| {p} | " + " | ".join(cells) + " |")
print("\n## Top failure types\n")
for name, s in rows:
    top = ", ".join(f"{k}: {v}" for k, v in list(s.get("failure_types", {}).items())[:4])
    print(f"- **{name}**: {top or 'none'}")
