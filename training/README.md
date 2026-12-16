# Training data

Two sources:

1. `sft.jsonl` (101 examples, kept for reference): dev-split reference solutions re-parameterised by
   `python -m generation.augment`. Training on this makes the dev split no longer clean, so it is **not** used for
   the main fine-tune.
2. `sft_v2.jsonl` (main set, built by the pipeline below): new task prompts written by a strong model, solutions
   sampled from it with the same open-book prompt the baselines use, filtered by the harness.

Pipeline (the dev split is the validation set and is never trained on; test tasks, prompts and solutions are never used):

| step | where | command |
|---|---|---|
| 1. new task prompts | Kaggle | `scripts/kaggle_make_prompts.py` -> `new_prompts.jsonl` |
| 2. dedupe + API reference | Mac | `python -m generation.build_train_docs new_prompts.jsonl` -> `training/prompts_docs.jsonl` (push it) |
| 3. sample solutions | Kaggle | `scripts/kaggle_sample_solutions.py` -> `train_preds_<model>.jsonl` |
| 4. filter with the harness | Mac | `python -m generation.filter_solutions training/prompts_docs.jsonl train_preds_*.jsonl` -> `training/sft_v2.jsonl` |
| 5. train (QLoRA) | Kaggle GPU | `scripts/kaggle_train_lora.py` |
| 6. evaluate | Kaggle GPU + Mac | `scripts/kaggle_eval_ft.py`, then `scripts/score_dir.py` |

Filters: renders, lasts >= 1 s, frame check, uses a name imported from the plugin, and no near copy
(5-gram Jaccard >= 0.8) of any benchmark reference solution; prompts within Jaccard 0.6 of a benchmark prompt are dropped.

## Run log: runs 1 and 2 (December 2026)

| step | result |
|---|---|
| task prompts | 3,320 written by gemini-3.6-flash, 3,107 after dedupe and the near-benchmark filter |
| candidates | 6,214 (2 solutions per prompt) |
| filter | 4,218 kept (67.9%). manim-ml kept only 63 (15%): wrong plugin API use |
| repair round (manim-ml) | 172 failing prompts shown to the model with the real error and the verified notes in `api_docs/errata.json`; 169 more examples passed, so manim-ml has 232 |
| final set | 4,387 examples (`sft_v2.jsonl`, not published) |
| length | the prompts hold about 3,000 to 5,000 tokens of API reference. A 4,096 limit would drop 33% of the examples (and nearly all of extensions, pymunk and chemistry); 6,144 keeps 95% |
| training | 980 examples (70 per plugin), 1 epoch, 31 optimizer steps, about 5 h on a Kaggle T4 |
| result | run 2 (corrected loss): test 28.2% (75/266), dev 27.4% (23/84). Run 1 (first run, loss ignored part of the answer tokens in some batch rows): test 27.8% (74/266), dev 29.8% (25/84). Run 3 (corrected loss, seed 7): test 24.4% (65/266), dev 33.3% (28/84). Any two runs differ on 35 to 46 of the 266 test tasks, so the spread between runs is real. Base SmolLM3-3B on dev: 0.0% (50 of 84 scripts fail with a SyntaxError) |

Lessons:

- The API reference in every prompt makes training slow (12 to 30 s per example on a T4), so the set was capped per plugin.
- SmolLM3's 128k vocabulary makes full-length logits about 3 GB each and ran out of memory. The training script now runs the backbone and computes the loss on the answer tokens only, in chunks.
- The score of the fine-tuned model is one greedy sample. Its failures are mostly wrong API use (AttributeError, NameError, TypeError, ImportError); manim-dsa passed 1 of 23 test tasks.
- Next round: more examples for the weak plugins instead of an equal cap, then preference training with the harness as the reward.
