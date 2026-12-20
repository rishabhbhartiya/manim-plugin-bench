"""Export the benchmark as a Hugging Face dataset folder.

    python data_pipeline/export_hf.py --out hf_dataset

Writes data/dev.jsonl, data/test.jsonl and README.md (dataset card).
The split is deterministic: inside every (plugin, difficulty) group the tasks
are sorted by id and every 5th one (positions 2, 7, 12, ...) goes to `dev`
(about 20%); the rest is `test`. Use `dev` for prompt tuning / few-shot
examples and report results on `test`.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
FIELDS = ["id", "plugin", "plugin_version", "difficulty", "prompt", "required_imports",
          "required_classes", "reference_solution", "checks", "min_duration_s", "tags",
          "notes", "frame_edge_ok"]


def load():
    rows = []
    for f in sorted((ROOT / "tasks").glob("*/*.json")):
        t = json.loads(f.read_text())
        from harness.evaluate import find_solution
        ref = find_solution(ROOT, t["reference_solution"])
        if ref is None:
            raise SystemExit(f"missing reference solution {t['reference_solution']}: "
                             "clone manim-plugin-bench-private next to this repo (or set MPB_PRIVATE_DIR)")
        t["reference_solution"] = ref.read_text()
        t.setdefault("notes", "")
        t.setdefault("frame_edge_ok", False)
        t.setdefault("tags", [])
        rows.append({k: t[k] for k in FIELDS})
    return rows


def split(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[(r["plugin"], r["difficulty"])].append(r)
    dev, test = [], []
    for g in groups.values():
        for i, r in enumerate(sorted(g, key=lambda r: r["id"])):
            (dev if i % 5 == 1 else test).append(r)
    key = lambda r: r["id"]
    return sorted(dev, key=key), sorted(test, key=key)


def card(rows, dev, test):
    plug = defaultdict(lambda: Counter())
    ver = {}
    for r in rows:
        plug[r["plugin"]][r["difficulty"]] += 1
        ver[r["plugin"]] = r["plugin_version"]
    lines = "\n".join(
        f"| {p} | {ver[p]} | {c['easy']} | {c['medium']} | {c['hard']} | {sum(c.values())} |"
        for p, c in sorted(plug.items()))
    return f"""---
license: mit
pretty_name: ManimPlugin-Bench
language:
- en
task_categories:
- text-generation
tags:
- manim
- code-generation
- benchmark
- animation
size_categories:
- n<1K
configs:
- config_name: default
  data_files:
  - split: dev
    path: data/dev.jsonl
  - split: test
    path: data/test.jsonl
---

# ManimPlugin-Bench

{len(rows)} tasks that ask a model to write a short [Manim](https://www.manim.community/)
scene using a third-party plugin, across {len(plug)} plugins. Each task has a natural-language
prompt, the plugin classes the solution must use, and a reference solution that renders.

## Splits

| split | tasks | use |
|---|---|---|
| dev | {len(dev)} | prompt tuning, few-shot examples |
| test | {len(test)} | report results here |

The split is stratified by plugin and difficulty and is deterministic (see `export_hf.py`).
**Do not train on `test`.** If you fine-tune on this data, use only tasks outside `test`
and say so when you report numbers.

## Fields

`id`, `plugin`, `plugin_version`, `difficulty` (easy / medium / hard), `prompt`,
`required_imports`, `required_classes`, `reference_solution` (code), `checks`,
`min_duration_s`, `tags`, `notes` (known plugin quirks the reference works around),
`frame_edge_ok` (the scene intentionally fills the frame).

## How a solution is scored

A generated scene passes only if it (1) renders with Manim CE 0.22.1, (2) imports the plugin and
uses every class in `required_classes` (checked on the AST), (3) lasts at least `min_duration_s`
seconds, and (4) passes the frame check: not blank and nothing cut off at the final frames.
The harness is in the GitHub repo, https://github.com/rishabhbhartiya/manim-plugin-bench (`harness/`); a pinned Docker image fixes plugin versions.
All reference solutions pass all checks.

## Plugins

| plugin | version | easy | medium | hard | total |
|---|---|---|---|---|---|
{lines}

Plugins that do not work on Manim 0.22 are covered only through their working components; some
plugins have 20 tasks instead of 30 for that reason. `notes` and the repo README list the bugs found.

## Baselines (test split)

Pass@1 on the 266 test tasks (reference solutions hidden), open-book: the prompt includes a retrieved API
reference of the plugin. Hosted models are single samples, except gemini-3.6-flash and gemma-4-31b, which are the
mean of three samples. Expect a few points of noise from sampling alone. gpt-5.5 was run on the test split only.
Generation ran on Kaggle Benchmarks and scoring uses the harness.

| model | docs | pass@1 | passed |
|---|---|---|---|
| gemini-3.6-flash (mean of 3) | v5 API reference | 72.3% | 192.3/266 |
| gpt-5.5 | v5 API reference | 69.9% | 186/266 |
| gemma-4-31b (mean of 3) | v5 API reference | 64.7% | 172.0/266 |
| grok-4.6 | v5 API reference | 64.3% | 171/266 |
| gpt-5.4-mini | v5 API reference | 57.1% | 152/266 |
| gemma-4-26b-a4b | v5 API reference | 52.3% | 139/266 |
| gpt-oss-120b | v5 API reference | 35.7% | 95/266 |
| gpt-5.4-nano | v5 API reference | 33.8% | 90/266 |
| SmolLM3-3B + LoRA fine-tune (ours, run 2) | v5 API reference | 28.2% | 75/266 |
| SmolLM3-3B + LoRA fine-tune (ours, run 1, flawed loss) | v5 API reference | 27.8% | 74/266 |
| SmolLM3-3B + LoRA fine-tune (ours, run 3, seed 7) | v5 API reference | 24.4% | 65/266 |
| SmolLM3-3B, no fine-tune | v5 API reference | 0.8% | 2/266 |

The SmolLM3-3B row is our fine-tune of a 3B model (QLoRA on 980 filtered solutions written by gemini-3.6-flash for synthetic prompts, 1 epoch, greedy decoding, one sample). It is a different weight class from the other rows, so read it as a small-model baseline, not a direct comparison. The 95% range of a 266-task score is about plus or minus 5 points.

## Baselines (dev split)

Pass@1 on the 84 dev tasks, open-book: the prompt includes a retrieved API reference of the plugin.
Generation ran on Kaggle Benchmarks and scoring uses the harness. These are development numbers; the
leaderboard that counts is on the hidden-solution test split (table above).

| model | docs | pass@1 (mean of samples) | samples | range |
|---|---|---|---|---|
| gemini-3.6-flash | v5 API reference | 67.1% | 3 | 64.3-71.4% |
| gemma-4-31b | v5 API reference | 58.3% | 3 | 54.8-60.7% |
| gpt-oss-120b | v5 API reference | 40.5% | 1 | - |
| SmolLM3-3B + LoRA fine-tune (ours, run 2) | v5 API reference | 27.4% | 1 | - |
| SmolLM3-3B + LoRA fine-tune (ours, run 1, flawed loss) | v5 API reference | 29.8% | 1 | - |
| SmolLM3-3B + LoRA fine-tune (ours, run 3, seed 7) | v5 API reference | 33.3% | 1 | - |
| SmolLM3-3B base (no fine-tune) | v5 API reference | 0.0% | 1 | - |

The SmolLM3-3B base model passes 0 of 84 dev tasks: 50 of its 84 scripts have a SyntaxError, against 3 after the fine-tune.

Other docs versions (v4, and v5 plus known plugin bugs) are in [`baselines.md`](https://github.com/rishabhbhartiya/manim-plugin-bench/blob/main/leaderboard/baselines.md).

- Without the API reference a closed-book pilot (9 tasks, 4 models) scored 0%.
- One sample is noisy: re-running the same prompts moves pass@1 by about 5 points. Compare models on averages of several samples.
- gpt-oss-120b often writes `manif` instead of `manim` in imports, which fails the task regardless of the docs.

## Limitations

- The checks do not prove the picture is *right*, only that the scene renders, uses the plugin and is not
  blank or cut off.
- Reference solutions are included, so the dataset can leak into pre-training data.
- Tasks are written against fixed plugin versions; newer versions may behave differently.
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="hf_dataset")
    ap.add_argument("--public", action="store_true",
                    help="blank reference_solution in the test split (anti-contamination)")
    args = ap.parse_args()
    out = Path(args.out)
    rows = load()
    dev, test = split(rows)
    if args.public:
        test = [{**r, "reference_solution": ""} for r in test]
    (out / "data").mkdir(parents=True, exist_ok=True)
    for name, part in (("dev", dev), ("test", test)):
        with open(out / "data" / f"{name}.jsonl", "w") as f:
            for r in part:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    text = card(rows, dev, test)
    if args.public:
        text = text.replace(
            "- Reference solutions are included, so the dataset can leak into pre-training data.",
            "- `reference_solution` is empty in the test split (kept in dev) so the test set does not leak "
            "into training data. Maintainers verify references in the GitHub repo.")
        text = text.replace("All reference solutions pass all checks.",
                            "All reference solutions (held back for test) pass all checks.")
    (out / "README.md").write_text(text)
    (out / "export_hf.py").write_text(Path(__file__).read_text())
    print(f"{len(rows)} tasks -> dev {len(dev)}, test {len(test)} in {out}")


if __name__ == "__main__":
    main()