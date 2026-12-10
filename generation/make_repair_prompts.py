"""Build repair prompts: for prompts of one plugin with no passing candidate, show the model its failing code
and the real error and ask for a fixed full file.

python -m generation.make_repair_prompts training/prompts_docs.jsonl train_preds_*.jsonl --plugin manim-ml \
    --out training/repair_manim-ml.jsonl [--workers 3 --timeout 180]
Output rows: {id, plugin, plugin_version, difficulty, prompt, api_docs, bad_code, error}  (id keeps the original id).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from harness.checks import extract_code  # noqa: E402
from harness.evaluate import evaluate_one  # noqa: E402
import make_api_docs as mad  # noqa: E402


def error_text(res: dict) -> str:
    rd = res.get("render") or {}
    msg = f"{rd.get('error_type') or ''}: {rd.get('error_message') or ''}".strip(": ")
    tail = rd.get("stderr_tail") or ""
    m = re.findall(r"^(?:\w+Error|\w+Exception)[^\n]*(?:\n(?!\s*$)[^\n]*){0,3}", tail, flags=re.M)
    detail = m[-1] if m else ""
    failed = [k for k, v in (res.get("checks") or {}).items() if not v]
    return (detail or msg or "failed checks: " + ",".join(failed))[:600]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompts")
    ap.add_argument("preds", nargs="+")
    ap.add_argument("--plugin", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--timeout", type=int, default=180)
    a = ap.parse_args()
    prompts = {}
    for l in Path(a.prompts).read_text().splitlines():
        if l.strip():
            r = json.loads(l)
            if r["plugin"] == a.plugin:
                prompts[r["id"]] = r
    modules = {pl: sorted(m) for pl, m in mad.plugin_modules().items()}[a.plugin]
    cands = []
    for pf in a.preds:
        for l in Path(pf).read_text().splitlines():
            if l.strip():
                d = json.loads(l)
                if d["id"] in prompts:
                    cands.append(d)
    print(f"{len(prompts)} prompts, {len(cands)} candidates", flush=True)

    def check(d):
        r = prompts[d["id"]]
        code = extract_code(d["completion"])
        task = {"id": r["id"], "plugin": a.plugin, "difficulty": r["difficulty"], "required_imports": modules,
                "required_classes": [], "checks": ["renders", "min_duration", "frames"], "min_duration_s": 1.0}
        res = evaluate_one(task, code, a.timeout)
        return d["id"], res["passed"], code, error_text(res)

    passed, bad = set(), {}
    with ThreadPoolExecutor(a.workers) as ex:
        for i, (pid, ok, code, err) in enumerate(ex.map(check, cands), 1):
            if ok:
                passed.add(pid)
            else:
                bad.setdefault(pid, (code, err))
            if i % 20 == 0 or i == len(cands):
                print(f"  [{i}/{len(cands)}] prompts passing {len(passed)}  failing-only {len(set(bad) - passed)}", flush=True)
    rows = []
    for pid, (code, err) in bad.items():
        if pid in passed:
            continue
        r = prompts[pid]
        rows.append({**{k: r[k] for k in ("id", "plugin", "plugin_version", "difficulty", "prompt", "api_docs")},
                     "bad_code": code, "error": err})
    Path(a.out).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows))
    print(f"wrote {len(rows)} repair prompts to {a.out}")


if __name__ == "__main__":
    main()
