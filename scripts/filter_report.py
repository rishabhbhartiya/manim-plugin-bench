import collections, json, sys
from pathlib import Path

preds, sft, out = sys.argv[1:4]
cand = collections.Counter()
for l in open(preds):
    if l.strip():
        cand[json.loads(l)["id"].split("/")[1]] += 1
kept, diff = collections.Counter(), collections.Counter()
for l in open(sft):
    if l.strip():
        r = json.loads(l)
        kept[r["plugin"]] += 1
        diff[r.get("difficulty", "?")] += 1
lines = ["# Filter report", "", f"candidates: {sum(cand.values())}   kept: {sum(kept.values())}"
         f"   pass rate: {100*sum(kept.values())/max(1,sum(cand.values())):.1f}%", "",
         "| plugin | candidates | kept | pass % |", "|---|---:|---:|---:|"]
for p in sorted(cand):
    lines.append(f"| {p} | {cand[p]} | {kept[p]} | {100*kept[p]/cand[p]:.0f}% |")
lines += ["", "difficulty of kept: " + ", ".join(f"{k}={v}" for k, v in sorted(diff.items())), ""]
low = [p for p in cand if kept[p] < 100]
lines.append("WARNING: under 100 examples: " + ", ".join(low) if low else "All plugins have 100+ examples.")
Path(out).write_text("\n".join(lines) + "\n")
print("\n".join(lines))
