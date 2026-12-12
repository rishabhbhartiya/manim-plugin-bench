"""Step 6 (Kaggle GPU): generate with the fine-tuned adapter on the benchmark prompts.

Same prompts as the baselines (open-book, plain docs). Output: /kaggle/working/preds_<NAME>_v5-plain-<SPLIT>-s1.jsonl
(for SPLIT = dev the "-dev" part is dropped, like the baseline files) - score it on the Mac with scripts/score_dir.py.
Greedy decoding. Resumable. NOT tested on a GPU yet.
"""
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "transformers", "peft", "accelerate", "datasets"],
               check=False)

import torch  # noqa: E402
from datasets import load_dataset  # noqa: E402
from peft import PeftModel  # noqa: E402
from transformers import AutoModelForCausalLM, AutoTokenizer  # noqa: E402

# ---------------- CONFIG ----------------
SPLIT = "test"                                  # "dev" (84 tasks) or "test" (266)
NAME = "ft-smollm3-3b"                          # output file name; CHANGE it for every different model (base: "smollm3-3b-base")
MODEL_ID = "HuggingFaceTB/SmolLM3-3B"
ADAPTER = "/kaggle/input/notebooks/rishabhbhartiya/manim-plugin-smoke/ft/adapter"   # None = base model, no fine-tuning
DOCS = "plain"
SAMPLE = 1
LIMIT = None
BATCH = 4
MAX_NEW = 1800
BENCH_REPO = "rishabhbhartiya/manimplugin-bench"
OPEN_BOOK_URL = ("https://raw.githubusercontent.com/rishabhbhartiya/manim-plugin-bench/main/api_docs/" +
                 {"plain": "open_book.jsonl", "errata": "open_book_errata.jsonl"}[DOCS])
SYSTEM = "/no_think" if "SmolLM3" in MODEL_ID else None
# ----------------------------------------

HEADER = (
    "You write Manim Community Edition v0.22 scenes.\n"
    "Return ONE complete, runnable Python file in a single ```python code block, nothing else.\n"
    "Start with `from manim import *` and import the plugin the task names. Define exactly one Scene "
    "(or ThreeDScene) subclass that directly inherits from Scene/ThreeDScene, and do not read files "
    "or the network.\n\n"
)


def build_prompt(r, docs):
    return (f"{HEADER}Plugin: {r['plugin']} (version {r['plugin_version']})\n\n"
            "API reference of the plugin (use these exact class names and import paths; "
            "do not invent others):\n```\n" + docs + "\n```\n\n" + f"Task: {r['prompt']}\n")


tag = f"v5-{DOCS}" + ("" if SPLIT == "dev" else f"-{SPLIT}") + f"-s{SAMPLE}"
out = Path(f"/kaggle/working/preds_{re.sub(r'[^A-Za-z0-9._-]+', '_', NAME)}_{tag}.jsonl")

docs = {}
with urllib.request.urlopen(f"{OPEN_BOOK_URL}?t={int(time.time())}", timeout=60) as r:
    for line in r.read().decode().splitlines():
        if line.strip():
            d = json.loads(line)
            docs[d["id"]] = d["api_docs"]
rows = list(load_dataset(BENCH_REPO, split=SPLIT))
if LIMIT:
    rows = rows[:LIMIT]
done = {json.loads(l)["id"] for l in out.read_text().splitlines() if l.strip()} if out.exists() else set()
todo = [r for r in rows if r["id"] not in done]
print(f"{len(rows)} tasks in '{SPLIT}', {len(todo)} to do -> {out.name}")

tok = AutoTokenizer.from_pretrained(MODEL_ID)
tok.padding_side = "left"
if tok.pad_token is None:
    tok.pad_token = tok.eos_token
model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float16, device_map={"": 0})
model = PeftModel.from_pretrained(model, ADAPTER) if ADAPTER else model   # ADAPTER = None -> the plain base model
model.eval()


def chat(user):
    msgs = ([{"role": "system", "content": SYSTEM}] if SYSTEM else []) + [{"role": "user", "content": user}]
    return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)


todo.sort(key=lambda r: len(docs[r["id"]]))
t0 = time.time()
for i in range(0, len(todo), BATCH):
    chunk = todo[i:i + BATCH]
    enc = tok([chat(build_prompt(r, docs[r["id"]])) for r in chunk], return_tensors="pt", padding=True,
              add_special_tokens=False).to("cuda:0")
    with torch.inference_mode():
        gen = model.generate(**enc, max_new_tokens=MAX_NEW, do_sample=False, pad_token_id=tok.pad_token_id)
    with open(out, "a") as f:
        for r, g in zip(chunk, gen):
            text = tok.decode(g[enc["input_ids"].shape[1]:], skip_special_tokens=True)
            f.write(json.dumps({"id": r["id"], "completion": text, "sample": SAMPLE - 1}) + "\n")
    print(f"[{min(i + BATCH, len(todo))}/{len(todo)}] {time.time() - t0:.0f}s", flush=True)
print("done:", out)
