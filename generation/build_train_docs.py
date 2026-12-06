"""Step 2 (Mac): turn new_prompts.jsonl into training prompts with their API reference.

    python -m generation.build_train_docs new_prompts.jsonl --out training/prompts_docs.jsonl

Drops prompts that are near-duplicates of any benchmark prompt (dev and test) or of each other
(token Jaccard >= 0.6), then builds the same retrieved API reference the baselines used
(scripts/make_api_docs.py, plain docs). Run in the venv where the plugins are installed.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import make_api_docs as mad  # noqa: E402


def jaccard(a: set, b: set) -> float:
    return len(a & b) / max(len(a | b), 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompts")
    ap.add_argument("--out", default=str(ROOT / "training" / "prompts_docs.jsonl"))
    ap.add_argument("--max-per-plugin", type=int, default=250)
    ap.add_argument("--threshold", type=float, default=0.6)
    args = ap.parse_args()

    tasks = [json.loads(f.read_text()) for f in sorted((ROOT / "tasks").glob("*/*.json"))]
    bench = [set(mad.toks(t["prompt"])) for t in tasks]
    version = {t["plugin"]: t["plugin_version"] for t in tasks}
    idx = {pl: mad.index_for(tops) for pl, tops in sorted(mad.plugin_modules().items())}

    kept, seen, dropped = [], [], Counter()
    per = Counter()
    for line in Path(args.prompts).read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        pl = r["plugin"]
        if pl not in idx:
            dropped["unknown plugin"] += 1
            continue
        if per[pl] >= args.max_per_plugin:
            dropped["over cap"] += 1
            continue
        tk = set(mad.toks(r["prompt"]))
        if any(jaccard(tk, b) >= args.threshold for b in bench):
            dropped["near a benchmark prompt"] += 1
            continue
        if any(jaccard(tk, s) >= args.threshold for s in seen):
            dropped["duplicate"] += 1
            continue
        seen.append(tk)
        got = mad.retrieve(idx[pl], r["prompt"], 15)
        names = {e["name"] for e in got}
        qt = frozenset(mad.toks(r["prompt"]))
        text = "\n\n".join(mad.render(e, qt) for e in got)
        toc = mad.contents(idx[pl], names)
        if toc:
            text += "\n\n# Other public names in this plugin (name only):\n" + toc
        quirks = mad.QUIRKS.get(pl)
        if quirks:
            text += "\n\n# Known documentation errors (corrections):\n" + "\n".join("- " + x for x in quirks)
        per[pl] += 1
        kept.append({"id": f"train/{pl}/{per[pl]:04d}", "plugin": pl, "plugin_version": version[pl],
                     "difficulty": r.get("difficulty", "medium"), "prompt": r["prompt"], "api_docs": text})
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text("".join(json.dumps(k, ensure_ascii=False) + "\n" for k in kept))
    print(f"kept {len(kept)}; dropped {dict(dropped)}")
    for pl, n in sorted(per.items()):
        print(f"  {pl}: {n}")


if __name__ == "__main__":
    main()
