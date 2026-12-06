"""Step 3 (Kaggle): sample candidate solutions for the training prompts.

Paste into a Kaggle Benchmarks notebook (Internet On). Reads training/prompts_docs.jsonl from GitHub
(push it first), asks MODEL for SAMPLES solutions per prompt with the SAME prompt text the baselines
used, and writes /kaggle/working/train_preds_<MODEL>.jsonl lines {"id", "completion", "sample"}.
Resumable: (id, sample) pairs already in the file are skipped.
"""
import json
import re
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutTimeout
from pathlib import Path

import kaggle_benchmarks as kbench

# ---------------- CONFIG ----------------
MODEL = "gemini-3.6-flash"
SAMPLES = 2                 # candidates per prompt (the Mac filter keeps the ones that pass)
LIMIT = None                # e.g. 20 to test the pipeline first
WORKERS = 3
REASONING = "low"
TIMEOUT_S = 300
PROMPTS_URL = ("https://raw.githubusercontent.com/rishabhbhartiya/manim-plugin-bench/main/"
               "training/prompts_docs.jsonl")
OUT = Path("/kaggle/working/train_preds_" + re.sub(r"[^A-Za-z0-9._-]+", "_", MODEL) + ".jsonl")
# ----------------------------------------

# Keep identical to generation/prompt_format.py (tests/test_prompt_format.py guards the copy in kaggle_generate.py).
HEADER = (
    "You write Manim Community Edition v0.22 scenes.\n"
    "Return ONE complete, runnable Python file in a single ```python code block, nothing else.\n"
    "Start with `from manim import *` and import the plugin the task names. Define exactly one Scene "
    "(or ThreeDScene) subclass that directly inherits from Scene/ThreeDScene, and do not read files "
    "or the network.\n\n"
)
_LOCK = threading.Lock()


def build_prompt(r):
    return (f"{HEADER}Plugin: {r['plugin']} (version {r['plugin_version']})\n\n"
            "API reference of the plugin (use these exact class names and import paths; "
            "do not invent others):\n```\n" + r["api_docs"] + "\n```\n\n" + f"Task: {r['prompt']}\n")


@kbench.task(name="manimplugin_sample_solution")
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
    with urllib.request.urlopen(PROMPTS_URL + f"?t={int(time.time())}", timeout=60) as r:
        rows = [json.loads(l) for l in r.read().decode().splitlines() if l.strip()]
    if LIMIT:
        step = max(len(rows) // LIMIT, 1)
        rows = rows[::step][:LIMIT]
    done = set()
    if OUT.exists():
        for l in OUT.read_text().splitlines():
            if l.strip():
                d = json.loads(l)
                done.add((d["id"], d["sample"]))
    jobs = [(r, s) for r in rows for s in range(SAMPLES) if (r["id"], s) not in done]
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
        if i % 25 == 0 or i == len(futs):
            print(f"   [{i}/{len(futs)}] ok {ok} failed {bad}  ({time.time() - t0:.0f}s)", flush=True)
    pool.shutdown(wait=False, cancel_futures=True)
    print("done:", OUT)


main()
