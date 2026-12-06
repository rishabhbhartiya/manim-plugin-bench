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
