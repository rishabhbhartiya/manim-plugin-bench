"""Kaggle: ask the model to FIX its failing scripts, given the real error and verified plugin notes.

Paste into a Kaggle Benchmarks notebook (Internet On). Reads training/repair_<PLUGIN>.jsonl from GitHub (push it
first). Writes /kaggle/working/repair_preds_<PLUGIN>.jsonl lines {"id","completion","sample"} (sample = 10+k).
The Mac filter then checks them like any other candidate (same id => same original open-book prompt).
Resumable.
"""
import json, re, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutTimeout
from pathlib import Path

import kaggle_benchmarks as kbench

MODEL = "gemini-3.6-flash"
PLUGIN = "manim-ml"
SAMPLES = 2
LIMIT = None            # e.g. 10 to test
WORKERS = 3
REASONING = "low"
TIMEOUT_S = 300
URL = ("https://raw.githubusercontent.com/rishabhbhartiya/manim-plugin-bench/main/"
       f"training/repair_{PLUGIN}.jsonl")
OUT = Path(f"/kaggle/working/repair_preds_{PLUGIN}.jsonl")

HEADER = (
    "You write Manim Community Edition v0.22 scenes.\n"
    "Return ONE complete, runnable Python file in a single ```python code block, nothing else.\n"
    "Start with `from manim import *` and import the plugin the task names. Define exactly one Scene "
    "(or ThreeDScene) subclass that directly inherits from Scene/ThreeDScene, and do not read files "
    "or the network.\n\n"
)
_LOCK = threading.Lock()


def build_prompt(r):
    base = (f"{HEADER}Plugin: {r['plugin']} (version {r['plugin_version']})\n\n"
            "API reference of the plugin (use these exact class names and import paths; "
            "do not invent others):\n```\n" + r["api_docs"] + "\n```\n\n" + f"Task: {r['prompt']}\n")
    notes = "\n".join(f"- {n}" for n in r.get("notes", []))
    return (base + "\nA previous attempt at this task failed.\n\nFailing code:\n```python\n" + r["bad_code"].strip()
            + "\n```\n\nError when rendering it:\n```\n" + r["error"].strip() + "\n```\n\n"
            + ("Verified notes about this plugin on Manim 0.22:\n" + notes + "\n\n" if notes else "")
            + "Fix the problem and return the corrected, complete file for the task above.\n")


@kbench.task(name="manimplugin_repair")
def solve(llm, task_id: str, sample: int, prompt: str, out_path: str) -> bool:
    try:
        text = llm.prompt(prompt, reasoning=REASONING) if REASONING else llm.prompt(prompt)
    except Exception as e:
        if any(w in str(e).lower() for w in ("thinking", "reasoning")):
            text = llm.prompt(prompt)
        else:
            raise
    with _LOCK, open(out_path, "a") as f:
        f.write(json.dumps({"id": task_id, "completion": text, "sample": sample}) + "\n")
    return bool(text and text.strip())


def main():
    with urllib.request.urlopen(URL + f"?t={int(time.time())}", timeout=60) as r:
        rows = [json.loads(l) for l in r.read().decode().splitlines() if l.strip()]
    if LIMIT:
        rows = rows[:LIMIT]
    done = set()
    if OUT.exists():
        for l in OUT.read_text().splitlines():
            if l.strip():
                d = json.loads(l)
                done.add((d["id"], d["sample"]))
    jobs = [(r, 10 + s) for r in rows for s in range(SAMPLES) if (r["id"], 10 + s) not in done]
    print(f"{len(rows)} prompts, {len(jobs)} calls to do ({len(done)} already done)")
    llm = kbench.llms[next(m for m in kbench.llms.keys() if MODEL in m)]
    pool = ThreadPoolExecutor(max_workers=WORKERS)
    t0 = time.time()
    futs = [(r["id"], s, pool.submit(lambda r=r, s=s: solve.run(
        llm=llm, task_id=r["id"], sample=s, prompt=build_prompt(r), out_path=str(OUT)))) for r, s in jobs]
    ok = bad = 0
    for i, (tid, s, fut) in enumerate(futs, 1):
        try:
            fut.result(timeout=TIMEOUT_S)
            ok += 1
        except FutTimeout:
            bad += 1
        except Exception as e:
            bad += 1
            if bad <= 10:
                print(f"   {tid}#{s} {type(e).__name__}: {str(e)[:100]}")
            if "estimated cost" in str(e) or "quota" in str(e).lower():
                print("QUOTA HIT: stopping. Download repair_preds_*.jsonl; rerun later to resume.")
                pool.shutdown(wait=False, cancel_futures=True)
                return
        if i % 25 == 0 or i == len(futs):
            print(f"   [{i}/{len(futs)}] ok {ok} failed {bad}  ({time.time() - t0:.0f}s)", flush=True)
    pool.shutdown(wait=False, cancel_futures=True)
    print("done:", OUT)


main()
