"""Step 1 (Kaggle): ask a strong model to write NEW benchmark-style task prompts per plugin.

Paste into a Kaggle Benchmarks notebook (Internet On). Only DEV tasks are shown to the model as
examples, never test tasks. Output: /kaggle/working/new_prompts.jsonl, one line per prompt:
{"plugin", "difficulty", "prompt"}. Download it and run generation/build_train_docs.py on the Mac.
"""
import json
import random
import re
import time
from collections import defaultdict
from pathlib import Path

import kaggle_benchmarks as kbench

# ---------------- CONFIG ----------------
MODEL = "gemini-3.6-flash"
PER_PLUGIN = 220            # prompts wanted per plugin (the Mac filter drops duplicates and bad ones)
PER_CALL = 20               # prompts per model call
ONLY_PLUGIN = None          # e.g. "manim-radar" to test one plugin first
REASONING = "low"
HF_DATASET = "rishabhbhartiya/manimplugin-bench"
OPEN_BOOK_URL = ("https://raw.githubusercontent.com/rishabhbhartiya/manim-plugin-bench/main/"
                 "api_docs/open_book.jsonl")
OUT = Path("/kaggle/working/new_prompts.jsonl")
SEED = 7
# ----------------------------------------

THEMES = ["sports and games", "school and exams", "business and money", "science and nature", "health",
          "travel and cities", "food", "music and film", "technology", "weather", "space",
          "history", "everyday life", "engineering", "social media"]

INSTRUCTIONS = """You are writing training tasks for a code-generation benchmark.
Each task asks for ONE short Manim animation that must use the plugin named below.

Write {n} NEW tasks for the plugin `{plugin}`. Rules:
- Style: exactly like the examples (1 to 3 sentences, starts with "Using {plugin}" or similar).
- Every task states ALL data it needs: numbers, labels, names, colours. Nothing is left to the solver.
- The task must be doable with the classes and functions in the API reference. Do not ask for features the
  reference does not show. Spread the tasks over DIFFERENT classes and methods from the reference.
- The animation should last roughly 2 to 15 seconds.
- Difficulty mix: about 40% easy (one class, one step), 40% medium (two steps or a style/data change),
  20% hard (several classes or a sequence of steps).
- Topic flavour for this batch: {theme}. Do not copy a topic, number set or label set from the examples.

Examples of existing tasks for this plugin:
{examples}

API reference of the plugin (excerpts):
```
{docs}
```

Answer with ONLY a JSON array of {n} objects: [{{"difficulty": "easy|medium|hard", "prompt": "..."}}, ...]
"""


def load_dev():
    from datasets import load_dataset
    return list(load_dataset(HF_DATASET, split="dev"))


def load_docs():
    import urllib.request
    docs = {}
    with urllib.request.urlopen(OPEN_BOOK_URL, timeout=60) as r:
        for line in r.read().decode().splitlines():
            if line.strip():
                d = json.loads(line)
                docs[d["id"]] = d["api_docs"]
    return docs


@kbench.task(name="manimplugin_make_prompts")
def ask(llm, text: str, out_path: str, plugin: str) -> bool:
    try:
        reply = llm.prompt(text, reasoning=REASONING) if REASONING else llm.prompt(text)
    except Exception as e:
        if any(w in str(e).lower() for w in ("thinking", "reasoning")):
            reply = llm.prompt(text)
        else:
            raise
    m = re.search(r"\[.*\]", reply, re.S)
    if not m:
        return False
    try:
        items = json.loads(m.group(0))
    except json.JSONDecodeError:
        return False
    n = 0
    with open(out_path, "a") as f:
        for it in items:
            p = (it.get("prompt") or "").strip()
            if 40 <= len(p) <= 700:
                f.write(json.dumps({"plugin": plugin, "difficulty": it.get("difficulty", "medium"),
                                    "prompt": p}, ensure_ascii=False) + "\n")
                n += 1
    return n > 0


def main():
    rng = random.Random(SEED)
    dev, docs = load_dev(), load_docs()
    by = defaultdict(list)
    for r in dev:
        by[r["plugin"]].append(r)
    llm = kbench.llms[next(m for m in kbench.llms.keys() if MODEL in m)]
    done = defaultdict(int)
    if OUT.exists():
        for l in OUT.read_text().splitlines():
            if l.strip():
                done[json.loads(l)["plugin"]] += 1
    for plugin, rows in sorted(by.items()):
        if ONLY_PLUGIN and plugin != ONLY_PLUGIN:
            continue
        calls = max(0, PER_PLUGIN - done[plugin]) // PER_CALL + 1
        print(f"== {plugin}: {done[plugin]} already, {calls} calls")
        for c in range(calls):
            ex = rng.sample(rows, min(6, len(rows)))
            ex_text = "\n".join(f"- ({r['difficulty']}) {r['prompt']}" for r in ex)
            dd = "\n\n".join(docs[r["id"]][:9000] for r in rng.sample(rows, min(2, len(rows))))
            text = INSTRUCTIONS.format(n=PER_CALL, plugin=plugin, theme=rng.choice(THEMES),
                                       examples=ex_text, docs=dd)
            t0 = time.time()
            try:
                ok = ask.run(llm=llm, text=text, out_path=str(OUT), plugin=plugin)
            except Exception as e:
                ok = False
                print(f"   call {c} {type(e).__name__}: {str(e)[:100]}")
            print(f"   call {c + 1}/{calls} {'ok' if ok else 'no output'} {time.time() - t0:.0f}s", flush=True)
    print("done:", OUT, sum(1 for _ in OUT.open()), "prompts")


main()
