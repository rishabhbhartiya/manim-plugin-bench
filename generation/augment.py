"""Build SFT training data by re-parameterising dev-split reference solutions.

For every dev task, make several variants by changing the *data* in both the
prompt and the code consistently, so they stay in sync:

  * number lists   [8, 6, 7] -> [9, 5, 7]   (only if the same sequence is in the prompt)
  * string lists   ["Speed", "Power"] -> another themed list of the same length
  * label strings  Text("Sicilian"), name="Model A", title="..." -> other words

Every variant is rendered and scored with the harness (renders, uses plugin,
duration, frame check); only passing ones are kept. Variants identical to a
benchmark prompt or solution are dropped. Test-split tasks are never used.

    python -m generation.augment --variants 5 --out training/sft.jsonl
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "data_pipeline"))

from data_pipeline.export_hf import load, split  # noqa: E402
from harness.evaluate import evaluate_one  # noqa: E402

THEMES = [
    ["Alpha", "Beta", "Gamma", "Delta", "Epsilon", "Zeta", "Eta", "Theta"],
    ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun", "Hol"],
    ["North", "East", "South", "West", "Up", "Down", "Left", "Right"],
    ["Red", "Blue", "Green", "Gold", "Pink", "Teal", "Gray", "Plum"],
    ["Cat", "Dog", "Fox", "Owl", "Bee", "Elk", "Ant", "Bat"],
    ["Iron", "Zinc", "Neon", "Lead", "Tin", "Gold", "Lime", "Salt"],
    ["Apple", "Pear", "Plum", "Kiwi", "Lime", "Mango", "Fig", "Date"],
    ["Rome", "Oslo", "Lima", "Cairo", "Doha", "Pune", "Kyoto", "Nice"],
]
NUM_LIST = re.compile(r"\[(\s*-?\d+(?:\.\d+)?(?:\s*,\s*-?\d+(?:\.\d+)?)+\s*)\]")
STR_LIST = re.compile(r"\[((?:\s*\"[A-Za-z][A-Za-z ]{0,14}\"\s*,){1,11}\s*\"[A-Za-z][A-Za-z ]{0,14}\"\s*)\]")
LABEL = re.compile(r"(?:Text\(|name=|title=|label=)\"([A-Za-z][A-Za-z ]{2,14})\"")


def mutate_numbers(code, prompt, rng):
    for m in list(NUM_LIST.finditer(code)):
        seq = re.sub(r"\s+", " ", m.group(1)).strip()
        if seq not in prompt:
            continue
        mapping = {}
        new = []
        for tok in [t.strip() for t in seq.split(",")]:
            if tok not in mapping:
                v = float(tok)
                nv = max(1.0, v + rng.randint(-3, 3)) if v == int(v) and v >= 1 else v
                mapping[tok] = str(int(nv)) if "." not in tok else tok
            new.append(mapping[tok])
        newseq = ", ".join(new)
        if newseq != seq:
            code = code.replace(m.group(1), newseq) if m.group(1).strip() == seq else code.replace(seq, newseq)
            prompt = prompt.replace(seq, newseq)
    return code, prompt


def mutate_string_lists(code, prompt, rng):
    for m in list(STR_LIST.finditer(code)):
        items = re.findall(r"\"([^\"]+)\"", m.group(1))
        if not all(f"{i}" in prompt for i in items):
            continue
        pool = rng.choice([t for t in THEMES if len(t) >= len(items)] or [None])
        if not pool:
            continue
        new = rng.sample(pool, len(items))
        for old, nw in zip(items, new):
            code = code.replace(f'"{old}"', f'"{nw}"')
            prompt = re.sub(rf"\b{re.escape(old)}\b", nw, prompt)
    return code, prompt


def mutate_labels(code, prompt, rng):
    words = [w for t in THEMES for w in t]
    for m in list(LABEL.finditer(code)):
        old = m.group(1)
        if old not in prompt or old.isupper() or " " in old.strip() and len(old) > 12:
            continue
        nw = rng.choice(words)
        code = code.replace(f'"{old}"', f'"{nw}"')
        prompt = prompt.replace(f'"{old}"', f'"{nw}"').replace(old, nw)
    return code, prompt


def variant(task, seed):
    rng = random.Random(f"{task['id']}:{seed}")
    code, prompt = task["reference_solution"], task["prompt"]
    for fn in (mutate_numbers, mutate_string_lists, mutate_labels):
        if rng.random() < 0.85:
            code, prompt = fn(code, prompt, rng)
    return code, prompt


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", type=int, default=5)
    ap.add_argument("--out", default="training/sft.jsonl")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--timeout", type=int, default=400)
    ap.add_argument("--only")
    a = ap.parse_args()

    rows = load()
    dev, test = split(rows)
    bench_prompts = {norm(r["prompt"]) for r in rows}
    bench_code = {norm(r["reference_solution"]) for r in rows}
    jobs, seen = [], set()
    for t in dev:
        if a.only and a.only not in t["id"]:
            continue
        for s in range(a.variants):
            code, prompt = variant(t, s)
            key = (norm(prompt), norm(code))
            if key[0] in bench_prompts or key[1] in bench_code or key in seen:
                continue
            seen.add(key)
            jobs.append((t, s, code, prompt))
    print(f"{len(jobs)} candidate variants from {len(dev)} dev tasks", flush=True)

    def run(job):
        t, s, code, prompt = job
        task = {k: t[k] for k in ("id", "plugin", "difficulty", "required_imports", "required_classes", "checks", "min_duration_s")}
        task["frame_edge_ok"] = t["frame_edge_ok"]
        res = evaluate_one(task, code, timeout=a.timeout)
        return job, res

    out = Path(ROOT / a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    kept = failed = 0
    with open(out, "w") as f, ThreadPoolExecutor(a.workers) as ex:
        for fut in as_completed([ex.submit(run, j) for j in jobs]):
            (t, s, code, prompt), res = fut.result()
            if res["passed"]:
                kept += 1
                f.write(json.dumps({
                    "id": f"{t['id']}#v{s}", "plugin": t["plugin"], "plugin_version": t["plugin_version"],
                    "difficulty": t["difficulty"], "source_task": t["id"],
                    "messages": [{"role": "user", "content": prompt},
                                 {"role": "assistant", "content": f"```python\n{code}\n```"}],
                }, ensure_ascii=False) + "\n")
                f.flush()
            else:
                failed += 1
            print(f"\r{kept} kept, {failed} dropped", end="", flush=True)
    print(f"\nwrote {kept} examples to {out}")


if __name__ == "__main__":
    main()
