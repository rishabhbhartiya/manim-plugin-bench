"""Command-line entry point for the benchmark.

  python -m harness.evaluate validate --tasks tasks
      Check every task file against the schema.

  python -m harness.evaluate verify --tasks tasks --solutions solutions
      Render every reference solution. A task only belongs in the benchmark
      if its reference passes all of its own checks.

  python -m harness.evaluate score --tasks tasks --predictions preds.jsonl --out results/model.jsonl
      Score model outputs. preds.jsonl has one JSON object per line:
      {"id": "manim-dsa/001", "completion": "...model text...", "sample": 0}
      ("sample" is optional; several samples per task give pass@k.)
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from math import comb
import tempfile
from pathlib import Path

from .checks import extract_code, static_check, verdict
from .frames import frame_report
from .render import render_code
from .tasks import load_tasks, validate_task


def evaluate_one(task: dict, code: str, timeout: int, keep_dir: Path | None = None) -> dict:
    static = static_check(code, task["required_imports"], task["required_classes"],
                          task.get("forbidden"))
    render = None
    frames = None
    need_video = "frames" in task["checks"]
    if "renders" in task["checks"] or "min_duration" in task["checks"] or need_video:
        with tempfile.TemporaryDirectory(prefix="mpb_keep_") as tmp:
            kd = keep_dir if keep_dir is not None else (Path(tmp) if need_video else None)
            render = render_code(code, scene=task.get("scene"), timeout=timeout,
                                 keep_dir=kd).to_dict()
            if need_video and render.get("ok") and render.get("video_path"):
                frames = frame_report(render["video_path"], render.get("duration_s"))
        if render.get("ok"):
            render.pop("stderr_tail", None)
        if keep_dir is None:
            render["video_path"] = None
    v = verdict(task, static, render, frames)
    return {
        "id": task["id"],
        "plugin": task["plugin"],
        "difficulty": task["difficulty"],
        "passed": v["passed"],
        "checks": v["checks"],
        "static": static.to_dict(),
        "render": render,
        "frames": frames,
    }


def pass_at_k(n: int, c: int, k: int) -> float:
    """Unbiased pass@k estimator (Chen et al., 2021)."""
    if n - c < k:
        return 1.0
    return 1.0 - comb(n - c, k) / comb(n, k)


def summarize(results: list[dict], ks=(1, 5)) -> dict:
    by_task: dict[str, list[dict]] = defaultdict(list)
    for r in results:
        by_task[r["id"]].append(r)

    def agg(task_ids: list[str]) -> dict:
        out = {"tasks": len(task_ids)}
        for k in ks:
            vals = []
            for tid in task_ids:
                rs = by_task[tid]
                if len(rs) >= k:
                    vals.append(pass_at_k(len(rs), sum(r["passed"] for r in rs), k))
            if vals:
                out[f"pass@{k}"] = round(sum(vals) / len(vals), 4)
        return out

    groups: dict[str, dict[str, list[str]]] = {"plugin": defaultdict(list), "difficulty": defaultdict(list)}
    for tid, rs in by_task.items():
        groups["plugin"][rs[0]["plugin"]].append(tid)
        groups["difficulty"][rs[0]["difficulty"]].append(tid)

    failures = Counter()
    for r in results:
        if r["passed"]:
            continue
        if r["render"] and not r["render"].get("ok"):
            failures[r["render"].get("error_type") or r["render"]["status"]] += 1
        elif not r["checks"].get("uses_plugin", True):
            failures["PluginNotUsed"] += 1
        else:
            failures["OtherCheckFailed"] += 1

    return {
        "overall": agg(list(by_task)),
        "by_plugin": {p: agg(t) for p, t in sorted(groups["plugin"].items())},
        "by_difficulty": {d: agg(t) for d, t in sorted(groups["difficulty"].items())},
        "failure_types": dict(failures.most_common()),
        "samples": len(results),
    }


def _run_parallel(jobs, workers: int, label: str):
    results = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(*job): job for job in jobs}
        for i, fut in enumerate(as_completed(futures), 1):
            r = fut.result()
            results.append(r)
            mark = "PASS" if r["passed"] else "FAIL"
            why = ""
            if not r["passed"]:
                rend = r.get("render") or {}
                why = rend.get("error_type") or ("plugin not used" if not r["checks"].get("uses_plugin", True) else "check failed")
                why = f"  ({why}: {(rend.get('error_message') or '')[:90]})" if rend.get("error_message") else f"  ({why})"
            print(f"[{i}/{len(futures)}] {mark} {r['id']}{why}", file=sys.stderr, flush=True)
    return sorted(results, key=lambda r: (r["id"], r.get("sample", 0)))


def find_solution(root: Path, rel: str):
    """Reference solution path: repo copy, else the private test-solutions checkout, else None.

    Test-split reference solutions are not published (see README). Maintainers keep them in
    ../manim-plugin-bench-private (or $MPB_PRIVATE_DIR) with the same solutions/<plugin>/NNN.py layout.
    """
    import os
    root = Path(root).resolve()   # relative "tasks/.." has no real parent otherwise
    for base in (root, Path(os.environ.get("MPB_PRIVATE_DIR", root.parent / "manim-plugin-bench-private"))):
        if (base / rel).is_file():
            return base / rel
    return None


def cmd_validate(args) -> int:
    tasks = load_tasks(args.tasks)
    problems = []
    ids = Counter(t.get("id") for t in tasks)
    hidden = 0
    for t in tasks:
        path = Path(t.pop("_path"))
        problems += validate_task(t, path)
        ref = find_solution(Path(args.tasks).parent, t.get("reference_solution", ""))
        if ref is None:
            hidden += 1
    problems += [f"duplicate id {i}" for i, n in ids.items() if n > 1]
    for p in problems:
        print(p)
    print(f"{len(tasks)} tasks, {len(problems)} problems"
          + (f" ({hidden} reference solutions not available here: test split is private)" if hidden else ""))
    return 1 if problems else 0


def cmd_verify(args) -> int:
    tasks = load_tasks(args.tasks, args.plugin)
    root = Path(args.tasks).parent
    jobs, skipped = [], 0
    for t in tasks:
        ref = find_solution(root, t["reference_solution"])
        if ref is None:
            skipped += 1
            continue
        jobs.append((evaluate_one, t, ref.read_text(), args.timeout,
                     (args.keep / t["id"]) if args.keep else None))
    if skipped:
        print(f"skipping {skipped} tasks without a reference solution (private test split)", file=sys.stderr)
    results = _run_parallel(jobs, args.workers, "verify")
    failed = [r for r in results if not r["passed"]]
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text("\n".join(json.dumps(r) for r in results) + "\n")
    print(json.dumps({"tasks": len(results), "references_passing": len(results) - len(failed),
                      "failing": [r["id"] for r in failed]}, indent=2))
    return 1 if failed else 0


def cmd_score(args) -> int:
    tasks = {t["id"]: t for t in load_tasks(args.tasks)}
    preds = [json.loads(l) for l in Path(args.predictions).read_text().splitlines() if l.strip()]
    unknown = sorted({p["id"] for p in preds} - set(tasks))
    if unknown:
        print(f"ignoring {len(unknown)} predictions for unknown task ids, e.g. {unknown[:3]}", file=sys.stderr)
    jobs = []
    for p in preds:
        if p["id"] not in tasks:
            continue

        def job(task=tasks[p["id"]], pred=p):
            r = evaluate_one(task, extract_code(pred["completion"]), args.timeout)
            r["sample"] = pred.get("sample", 0)
            return r

        jobs.append((job,))
    results = _run_parallel(jobs, args.workers, "score")
    missing = sorted(set(tasks) - {r["id"] for r in results})
    summary = summarize(results)
    summary["tasks_without_predictions"] = len(missing)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(json.dumps(r) for r in results) + "\n")
        (out.with_suffix(".summary.json") if out.suffix == ".jsonl" else out.with_name(out.name + ".summary.json")).write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m harness.evaluate")
    sub = ap.add_subparsers(dest="cmd", required=True)

    v = sub.add_parser("validate", help="check task files against the schema")
    v.add_argument("--tasks", type=Path, default=Path("tasks"))

    r = sub.add_parser("verify", help="render every reference solution")
    r.add_argument("--tasks", type=Path, default=Path("tasks"))
    r.add_argument("--solutions", type=Path, default=Path("solutions"),
                   help="kept for clarity; paths come from each task's reference_solution")
    r.add_argument("--plugin", action="append", help="only these plugins (repeatable)")
    r.add_argument("--workers", type=int, default=4)
    r.add_argument("--timeout", type=int, default=180)
    r.add_argument("--keep", type=Path, help="copy rendered videos here")
    r.add_argument("--out", type=Path)

    s = sub.add_parser("score", help="score model predictions")
    s.add_argument("--tasks", type=Path, default=Path("tasks"))
    s.add_argument("--predictions", type=Path, required=True)
    s.add_argument("--out", type=Path)
    s.add_argument("--workers", type=int, default=4)
    s.add_argument("--timeout", type=int, default=180)

    args = ap.parse_args(argv)
    return {"validate": cmd_validate, "verify": cmd_verify, "score": cmd_score}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())