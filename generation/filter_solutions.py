"""Step 4 (Mac): keep only candidate solutions that pass the harness, and write the SFT file.

    python -m generation.filter_solutions training/prompts_docs.jsonl train_preds_gemini-3.6-flash.jsonl \
        --out training/sft_v2.jsonl --workers 3

A candidate is kept if it (1) renders, (2) lasts at least 1 s, (3) passes the frame check, (4) imports the
plugin and actually uses at least one name imported from it, and (5) is not a near copy of any benchmark
reference solution (dev or test; test solutions are read from the private repo). At most `--per-prompt`
distinct passing solutions are kept per prompt. Output rows: {"id", "plugin", "difficulty", "messages"}.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from harness.checks import extract_code  # noqa: E402
from harness.evaluate import evaluate_one, find_solution  # noqa: E402
from generation.prompt_format import build_prompt  # noqa: E402
import make_api_docs as mad  # noqa: E402


def shingles(code: str, n: int = 5) -> set:
    toks = re.findall(r"[A-Za-z_][A-Za-z0-9_]*|\d+(?:\.\d+)?|\"[^\"]*\"|'[^']*'", code)
    return {tuple(toks[i:i + n]) for i in range(max(len(toks) - n + 1, 1))}


def uses_plugin_names(code: str, modules: list[str]) -> bool:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return False
    names, mods = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] in modules:
            names |= {(a.asname or a.name) for a in node.names if a.name != "*"}
            if any(a.name == "*" for a in node.names):
                return True            # star import: cannot tell, the render check still applies
        elif isinstance(node, ast.Import):
            mods |= {(a.asname or a.name).split(".")[0] for a in node.names
                     if a.name.split(".")[0] in modules}
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    return bool(names & used) or bool(mods & used)


def bench_shingles() -> list[set]:
    out = []
    for f in sorted((ROOT / "tasks").glob("*/*.json")):
        t = json.loads(f.read_text())
        p = find_solution(ROOT, t["reference_solution"])
        if p is not None and Path(p).is_file():
            out.append(shingles(Path(p).read_text()))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompts")
    ap.add_argument("preds", nargs="+")
    ap.add_argument("--out", default=str(ROOT / "training" / "sft_v2.jsonl"))
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--timeout", type=int, default=180)
    ap.add_argument("--per-prompt", type=int, default=2)
    ap.add_argument("--copy-threshold", type=float, default=0.8)
    ap.add_argument("--limit", type=int)
    args = ap.parse_args()

    prompts = {}
    for l in Path(args.prompts).read_text().splitlines():
        if l.strip():
            r = json.loads(l)
            prompts[r["id"]] = r
    modules = {pl: sorted(m) for pl, m in mad.plugin_modules().items()}
    bench = bench_shingles()
    print(f"{len(prompts)} prompts, {len(bench)} benchmark reference solutions for the copy check")

    cands = []
    for pf in args.preds:
        for l in Path(pf).read_text().splitlines():
            if l.strip():
                d = json.loads(l)
                if d["id"] in prompts:
                    cands.append(d)
    if args.limit:
        cands = cands[:args.limit]
    print(f"{len(cands)} candidates to check")

    def check(d):
        r = prompts[d["id"]]
        code = extract_code(d["completion"])
        if not uses_plugin_names(code, modules[r["plugin"]]):
            return d, "plugin not used", code
        sh = shingles(code)
        if any(len(sh & b) / max(len(sh | b), 1) >= args.copy_threshold for b in bench):
            return d, "copies a benchmark solution", code
        task = {"id": r["id"], "plugin": r["plugin"], "difficulty": r["difficulty"],
                "required_imports": modules[r["plugin"]], "required_classes": [],
                "checks": ["renders", "min_duration", "frames"], "min_duration_s": 1.0}
        res = evaluate_one(task, code, args.timeout)
        return d, ("ok" if res["passed"] else "failed " + ",".join(
            k for k, v in res["checks"].items() if not v)), code

    stats, kept_per, seen_hash, rows = {}, {}, set(), []
    with ThreadPoolExecutor(args.workers) as ex:
        futs = [ex.submit(check, d) for d in cands]
        for i, fu in enumerate(as_completed(futs), 1):
            d, why, code = fu.result()
            stats[why] = stats.get(why, 0) + 1
            if why == "ok":
                h = hashlib.sha1(re.sub(r"\s+", "", code).encode()).hexdigest()
                r = prompts[d["id"]]
                if h not in seen_hash and kept_per.get(d["id"], 0) < args.per_prompt:
                    seen_hash.add(h)
                    kept_per[d["id"]] = kept_per.get(d["id"], 0) + 1
                    user = build_prompt(r["plugin"], r["plugin_version"], r["prompt"], r["api_docs"])
                    rows.append({"id": d["id"], "plugin": r["plugin"], "difficulty": r["difficulty"],
                                 "messages": [{"role": "user", "content": user},
                                              {"role": "assistant", "content": "```python\n" + code.strip() + "\n```"}]})
            if i % 20 == 0 or i == len(futs):
                print(f"  [{i}/{len(futs)}] kept {len(rows)}  {stats}", flush=True)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    by = {}
    for r in rows:
        by[r["plugin"]] = by.get(r["plugin"], 0) + 1
    print(f"wrote {len(rows)} examples to {args.out}")
    for pl, n in sorted(by.items()):
        print(f"  {pl}: {n}")


if __name__ == "__main__":
    main()
