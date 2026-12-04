"""Move test-split reference solutions out of the public repo.

Run once from the repo root:  python scripts/hide_test_solutions.py
Moves solutions/<plugin>/NNN.py of every *test* task to ../manim-plugin-bench-private/solutions/...
(dev-split solutions stay). The harness finds them there again (or via $MPB_PRIVATE_DIR).
"""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from data_pipeline.export_hf import load, split  # noqa: E402

PRIV = ROOT.parent / "manim-plugin-bench-private"
rows = load()
dev, test = split(rows)
tasks = {}
for f in (ROOT / "tasks").glob("*/*.json"):
    import json
    t = json.loads(f.read_text())
    tasks[t["id"]] = t["reference_solution"]
moved = 0
for r in test:
    rel = tasks[r["id"]]
    src = ROOT / rel
    if src.is_file():
        dst = PRIV / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        moved += 1
print(f"moved {moved} test solutions to {PRIV}; {len(dev)} dev solutions stay in {ROOT / 'solutions'}")
