"""Generate Manim code for ManimPlugin-Bench tasks with Kaggle Benchmarks models.

Paste this whole file into a notebook created at https://www.kaggle.com/benchmarks/tasks/new
(Internet must be On so the dataset can be downloaded from Hugging Face), edit the CONFIG block
and run. It only GENERATES code; scoring (rendering) is done afterwards on your own machine with

    python -m harness.evaluate score --predictions preds_<model>.jsonl --out results/baselines/<model>.jsonl

Output: one file per model, /kaggle/working/preds_<model>.jsonl, lines {"id", "completion", "sample"}.
The run is resumable: tasks already present in a model's file are skipped, so a crash or a
budget stop loses nothing.
"""
import json
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutTimeout
from pathlib import Path

import kaggle_benchmarks as kbench

# ---------------- CONFIG ----------------
# Substrings matched against the model ids in kbench.llms (see the printed list on first run).
MODELS = ["gemini-3.6-flash", "gemma-4-31b", "gpt-5.4-mini", "gpt-oss-120b"]
SPLIT = "dev"
LIMIT = None                   # None = saare 84 tasks
ONLY = None                    # exact ids ki list, jaise ["code-blocks-redux/001"]
ONLY_PLUGIN = None             # ya plugin ka naam/prefix, jaise "code-blocks-redux" (ONLY ke saath bhi chalta hai)
MODE = "open"                  # "closed" = sirf task; "open" = task + retrieved plugin API reference
DOCS_FILE = "open_book.jsonl" # "open_book.jsonl" = v5 docs; "open_book_errata.jsonl" = docs + known bugs
RUN_TAG = "open6"              # output file ka suffix (open mode mein). errata run: "open6e"
REASONING = "low"              # "low" | "medium" | "high" | None. Kam = tez aur sasta
TIMEOUT_S = 300                # ek call itni der se zyada ho to skip
WORKERS = 3                    # ek model ke parallel tasks
WORKERS_BY_MODEL = {"gpt-6.2-astra": 1, "gemini-4-neon": 1}   # mehnge models ek-ek karke
OUT_DIR = Path("/kaggle/working")
HF_DATASET = "rishabhbhartiya/manimplugin-bench"
OPEN_BOOK_URL = ("https://raw.githubusercontent.com/rishabhbhartiya/manim-plugin-bench/main/"
                 "api_docs/" + DOCS_FILE)
# ----------------------------------------

HEADER = (
    "You write Manim Community Edition v0.22 scenes.\n"
    "Return ONE complete, runnable Python file in a single ```python code block, nothing else.\n"
    "Start with `from manim import *` and import the plugin the task names. Define exactly one Scene "
    "(or ThreeDScene) subclass that directly inherits from Scene/ThreeDScene, and do not read files "
    "or the network.\n\n"
)


def load_rows():
    from datasets import load_dataset
    return list(load_dataset(HF_DATASET, split=SPLIT))


_API = {}


def load_api_docs():
    import urllib.request
    url = f"{OPEN_BOOK_URL}?t={int(time.time())}"      # cache-bust: hamesha taza file
    with urllib.request.urlopen(url, timeout=60) as r:
        raw = r.read().decode()
        print(f"open_book: {len(raw)/1e6:.2f} MB, 'module-level object' in "
              f"{raw.count('module-level object')} places; ABSTRACT markers: {raw.count('ABSTRACT')}; "
              f"errata sections: {raw.count('Known documentation errors')}")
        for line in raw.splitlines():
            if line.strip():
                d = json.loads(line)
                _API[d["id"]] = d["api_docs"]
    print(f"loaded API reference for {len(_API)} tasks")


def build_prompt(row):
    base = f"{HEADER}Plugin: {row['plugin']} (version {row['plugin_version']})\n\n"
    if MODE == "open":
        base += ("API reference of the plugin (use these exact class names and import paths; "
                 "do not invent others):\n```\n" + _API.get(row["id"], "") + "\n```\n\n")
    return base + f"Task: {row['prompt']}\n"


def pick_models():
    available = list(kbench.llms.keys())
    print("available models:", available)
    chosen = {}
    for want in MODELS:
        hits = [m for m in available if want.lower() in m.lower()]
        if not hits:
            print(f"!! no model matches '{want}', skipping")
            continue
        chosen[want] = hits[0]
        print(f"{want} -> {hits[0]}")
    return chosen


def done_ids(path):
    if not path.exists():
        return set()
    return {json.loads(l)["id"] for l in path.read_text().splitlines() if l.strip()}


def safe(name):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name)


@kbench.task(name="manimplugin_generate")
def generate(llm, task_id: str, prompt: str, out_path: str) -> bool:
    """Ask the model for Manim code and append the raw completion to a jsonl file."""
    t0 = time.time()
    try:
        completion = llm.prompt(prompt, reasoning=REASONING) if REASONING else llm.prompt(prompt)
    except Exception as e:
        if any(w in str(e).lower() for w in ("thinking", "reasoning")):
            completion = llm.prompt(prompt)      # model has no reasoning option (e.g. gemma)
        else:
            raise
    with _LOCK, open(out_path, "a") as f:
        f.write(json.dumps({"id": task_id, "completion": completion, "sample": 0,
                            "seconds": round(time.time() - t0, 1)}) + "\n")
    return bool(completion and completion.strip())


_LOCK = threading.Lock()


def main():
    rows = load_rows()
    if MODE == "open":
        load_api_docs()
    if ONLY:
        rows = [r for r in rows if r["id"] in ONLY]
    if ONLY_PLUGIN:
        rows = [r for r in rows if r["id"].startswith(ONLY_PLUGIN) or r["plugin"] == ONLY_PLUGIN]
    if LIMIT:
        step = max(len(rows) // LIMIT, 1)      # spread over all plugins, not just the first one
        rows = rows[::step][:LIMIT]
    print(f"{len(rows)} tasks from split '{SPLIT}'")
    for want, model_id in pick_models().items():
        llm = kbench.llms[model_id]
        out = OUT_DIR / f"preds_{safe(want)}{('_' + RUN_TAG) if MODE == 'open' else ''}.jsonl"
        seen = done_ids(out)
        todo = [r for r in rows if r["id"] not in seen]
        print(f"== {model_id}: {len(todo)} to do, {len(seen)} already done ({out.name})")
        t_model = time.time()

        def one(r, llm=llm, out=out):      # bind now: abandoned threads must keep this model/file
            t0 = time.time()
            generate.run(llm=llm, task_id=r["id"], prompt=build_prompt(r), out_path=str(out))
            return r["id"], time.time() - t0

        pool = ThreadPoolExecutor(max_workers=WORKERS_BY_MODEL.get(want, WORKERS))
        futs = [(r["id"], pool.submit(one, r)) for r in todo]
        for i, (tid, fut) in enumerate(futs, 1):
            try:
                _, secs = fut.result(timeout=TIMEOUT_S)
                print(f"   [{i}/{len(todo)}] {tid} ok {secs:.0f}s  (total {time.time() - t_model:.0f}s)")
            except FutTimeout:
                print(f"   [{i}/{len(todo)}] {tid} TIMEOUT after {TIMEOUT_S}s, skipped")
            except Exception as e:  # keep going; one bad call must not burn the whole run
                print(f"   [{i}/{len(todo)}] {tid} {type(e).__name__}: {str(e)[:120]}")
        pool.shutdown(wait=False, cancel_futures=True)
    print("done. Download the preds_*.jsonl files from /kaggle/working")


main()