"""Score every preds_*.jsonl in a folder; skip ones already scored; show errors; print a table.

    python scripts/score_dir.py ~/kg            # scores into results/baselines/<name>.jsonl
"""
import json
import subprocess
import sys
from pathlib import Path

src = Path(sys.argv[1]).expanduser()
out_dir = Path("results/baselines")
out_dir.mkdir(parents=True, exist_ok=True)
rows = []
for f in sorted(src.glob("preds_*.jsonl")):
    name = f.stem.removeprefix("preds_")
    out = out_dir / f"{name}.jsonl"
    if not out.exists():
        r = subprocess.run([sys.executable, "-m", "harness.evaluate", "score", "--predictions", str(f),
                            "--out", str(out), "--workers", "3"], capture_output=True, text=True)
        if r.returncode != 0 or not out.exists():
            print(f"!! {name}: scoring failed\n{(r.stderr or r.stdout)[-600:]}")
            continue
    res = [json.loads(l) for l in out.read_text().splitlines() if l.strip()]
    ok = sum(bool(x["passed"]) for x in res)
    rows.append((name, ok, len(res)))
    print(f"{name:45s} {ok:3d}/{len(res)}  {ok/max(len(res),1):.1%}", flush=True)
