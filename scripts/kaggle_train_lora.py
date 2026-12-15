"""Step 5 (Kaggle GPU): QLoRA fine-tune of a ~3B model on training/sft_v2.jsonl.

Notebook settings: Accelerator = GPU (T4 x2 or P100), Internet = On. Paste this file into one cell and run.
Only one GPU is used (the second T4 stays idle). Checkpoints go to /kaggle/working/ft and training resumes from
the last checkpoint if the cell is run again. Validation = the 84 DEV tasks (public reference solutions,
same open-book prompt); dev is never trained on. NOT tested on a GPU yet: run with SMOKE = True first.
"""
import json
import os
import subprocess
import sys
import urllib.request

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "transformers", "peft", "bitsandbytes",
                "accelerate", "datasets", "huggingface_hub"], check=False)

import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from datasets import load_dataset  # noqa: E402
from huggingface_hub import hf_hub_download  # noqa: E402
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training  # noqa: E402
from transformers import (AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig,  # noqa: E402
                          DataCollatorForSeq2Seq, Trainer, TrainingArguments)

class CompletionLossTrainer(Trainer):
    """Loss on the answer tokens only. The first attempts ran out of memory because SmolLM3 has a 128k vocabulary:
    full-length (6k tokens) fp32 logits are ~3 GB each. Here the backbone is run first, then lm_head + cross-entropy
    are applied to the answer positions in checkpointed chunks, so no big logits tensor is ever kept.
    Works for any micro-batch size: the slice starts at the earliest answer token over all rows, and prompt tokens
    of every row are already -100 in the labels, so they are ignored by the loss."""

    def compute_loss(self, model, inputs, return_outputs=False, num_items_in_batch=None, **kwargs):
        from torch.utils.checkpoint import checkpoint
        labels = inputs.pop("labels")
        has_ans = (labels != -100)
        first = int(has_ans.any(dim=0).nonzero()[0].item())       # earliest answer token over ALL rows (>= 1)
        inner = self.accelerator.unwrap_model(model).get_base_model()   # SmolLM3ForCausalLM with the LoRA layers
        h = inner.model(input_ids=inputs["input_ids"], attention_mask=inputs.get("attention_mask"),
                        use_cache=False).last_hidden_state
        h = h[:, first - 1:-1, :]                                   # position p predicts token p+1
        tgt = labels[:, first:]

        def chunk_loss(hc, tc):
            lg = inner.lm_head(hc).float()
            return F.cross_entropy(lg.reshape(-1, lg.size(-1)), tc.reshape(-1), ignore_index=-100, reduction="sum")

        loss = 0.0
        for i in range(0, h.size(1), 512):
            hc, tc = h[:, i:i + 512], tgt[:, i:i + 512]
            loss = loss + (checkpoint(chunk_loss, hc, tc, use_reentrant=False) if torch.is_grad_enabled()
                           else chunk_loss(hc, tc))
        n = num_items_in_batch if num_items_in_batch is not None else (tgt != -100).sum()
        loss = loss / torch.as_tensor(n, device=loss.device)
        return (loss, {"loss": loss}) if return_outputs else loss


# ---------------- CONFIG ----------------
SMOKE = True                                  # True: 40 examples, 10 steps, to check everything runs
MODEL_ID = "HuggingFaceTB/SmolLM3-3B"         # check the license on the model card before publishing the result
SFT_REPO = "rishabhbhartiya/manimplugin-sft"  # HF dataset repo holding sft_v2.jsonl
SFT_FILE = "sft_v2.jsonl"
BENCH_REPO = "rishabhbhartiya/manimplugin-bench"
OPEN_BOOK_URL = ("https://raw.githubusercontent.com/rishabhbhartiya/manim-plugin-bench/main/"
                 "api_docs/open_book.jsonl")
MAX_LEN = 6144                                # longer examples are dropped (4096 would drop 33% of the data)
EPOCHS = 1
PER_PLUGIN_CAP = 70                           # max examples per plugin (None = all). 12-30 s/example on a T4: 70*14 = 980 examples ~ 4-8 h
LR = 2e-4
ACCUM = 16
LORA_R = 32
OUT_DIR = "/kaggle/working/ft_smoke" if SMOKE else "/kaggle/working/ft"   # smoke checkpoints must never be resumed by the real run
SYSTEM = "/no_think" if "SmolLM3" in MODEL_ID else None
# ----------------------------------------

HEADER = (
    "You write Manim Community Edition v0.22 scenes.\n"
    "Return ONE complete, runnable Python file in a single ```python code block, nothing else.\n"
    "Start with `from manim import *` and import the plugin the task names. Define exactly one Scene "
    "(or ThreeDScene) subclass that directly inherits from Scene/ThreeDScene, and do not read files "
    "or the network.\n\n"
)


def build_prompt(plugin, version, task, docs):
    return (f"{HEADER}Plugin: {plugin} (version {version})\n\n"
            "API reference of the plugin (use these exact class names and import paths; "
            "do not invent others):\n```\n" + docs + "\n```\n\n" + f"Task: {task}\n")


tok = AutoTokenizer.from_pretrained(MODEL_ID)
if tok.pad_token is None:
    tok.pad_token = tok.eos_token


def encode(user, answer):
    msgs = ([{"role": "system", "content": SYSTEM}] if SYSTEM else []) + [{"role": "user", "content": user}]
    prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    p = tok(prompt, add_special_tokens=False)["input_ids"]
    a = tok(answer + tok.eos_token, add_special_tokens=False)["input_ids"]
    ids = p + a
    if len(ids) > MAX_LEN:
        return None
    return {"input_ids": ids, "attention_mask": [1] * len(ids), "labels": [-100] * len(p) + a}


def load_train():
    token = os.environ.get("HF_TOKEN")
    if not token:
        try:  # Kaggle: Add-ons -> Secrets -> HF_TOKEN (needed while the SFT repo is private)
            from kaggle_secrets import UserSecretsClient
            token = UserSecretsClient().get_secret("HF_TOKEN")
        except Exception:
            token = None
    path = hf_hub_download(SFT_REPO, SFT_FILE, repo_type="dataset", token=token)
    by_plugin, dropped = {}, 0
    for line in open(path):
        r = json.loads(line)
        e = encode(r["messages"][0]["content"], r["messages"][1]["content"])
        if e:
            by_plugin.setdefault(r["plugin"], []).append(e)
        else:
            dropped += 1
    import random
    rng, out = random.Random(0), []
    for pl in sorted(by_plugin):
        rows = by_plugin[pl]
        rng.shuffle(rows)
        out += rows[:PER_PLUGIN_CAP] if PER_PLUGIN_CAP else rows
    rng.shuffle(out)
    print(f"train: {len(out)} examples ({dropped} longer than {MAX_LEN} tokens dropped; cap {PER_PLUGIN_CAP}/plugin)")
    print({pl: min(len(v), PER_PLUGIN_CAP or len(v)) for pl, v in sorted(by_plugin.items())})
    return out


def load_dev():
    docs = {}
    with urllib.request.urlopen(OPEN_BOOK_URL, timeout=60) as r:
        for line in r.read().decode().splitlines():
            if line.strip():
                d = json.loads(line)
                docs[d["id"]] = d["api_docs"]
    out = []
    for r in load_dataset(BENCH_REPO, split="dev"):
        user = build_prompt(r["plugin"], r["plugin_version"], r["prompt"], docs[r["id"]])
        e = encode(user, "```python\n" + r["reference_solution"].strip() + "\n```")
        if e:
            out.append(e)
    print(f"validation: {len(out)} dev examples")
    return out


train, dev = load_train(), load_dev()
if SMOKE:
    train, dev = train[:40], dev[:8]
else:
    dev = dev[:40]                            # validation passes cost GPU time; 40 dev tasks is enough to watch the loss

bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
                         bnb_4bit_compute_dtype=torch.float16)
model = AutoModelForCausalLM.from_pretrained(MODEL_ID, quantization_config=bnb, device_map={"": 0},
                                             torch_dtype=torch.float16)
model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)
model = get_peft_model(model, LoraConfig(r=LORA_R, lora_alpha=2 * LORA_R, lora_dropout=0.05,
                                         target_modules="all-linear", task_type="CAUSAL_LM"))
model.print_trainable_parameters()

import inspect  # newer transformers renamed warmup_ratio -> warmup_steps (a float < 1 means a ratio)
WARMUP = ({"warmup_ratio": 0.03} if "warmup_ratio" in inspect.signature(TrainingArguments.__init__).parameters
          else {"warmup_steps": 0.03})
args = TrainingArguments(
    output_dir=OUT_DIR, per_device_train_batch_size=1, per_device_eval_batch_size=1,
    gradient_accumulation_steps=2 if SMOKE else ACCUM, num_train_epochs=EPOCHS,
    max_steps=10 if SMOKE else -1, learning_rate=LR, lr_scheduler_type="cosine", **WARMUP,
    fp16=True, gradient_checkpointing=True, optim="paged_adamw_8bit", max_grad_norm=0.3,
    logging_steps=5 if SMOKE else 10, save_steps=10 if SMOKE else 20, save_total_limit=2,
    eval_strategy="steps", eval_steps=10 if SMOKE else 40, report_to="none", remove_unused_columns=False, prediction_loss_only=True)
trainer = CompletionLossTrainer(model=model, args=args, train_dataset=train, eval_dataset=dev,
                  data_collator=DataCollatorForSeq2Seq(tok, padding=True, label_pad_token_id=-100))
last = None
if os.path.isdir(OUT_DIR):
    ck = [d for d in os.listdir(OUT_DIR) if d.startswith("checkpoint-")]
    last = os.path.join(OUT_DIR, max(ck, key=lambda d: int(d.split("-")[1]))) if ck else None
print("resuming from", last)
trainer.train(resume_from_checkpoint=last)
model.save_pretrained(OUT_DIR + "/adapter")
tok.save_pretrained(OUT_DIR + "/adapter")
print("saved adapter to", OUT_DIR + "/adapter")
