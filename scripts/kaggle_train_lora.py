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

subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "transformers", "peft", "bitsandbytes",
                "accelerate", "datasets", "huggingface_hub"], check=False)

import torch  # noqa: E402
from datasets import load_dataset  # noqa: E402
from huggingface_hub import hf_hub_download  # noqa: E402
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training  # noqa: E402
from transformers import (AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig,  # noqa: E402
                          DataCollatorForSeq2Seq, Trainer, TrainingArguments)

# ---------------- CONFIG ----------------
SMOKE = True                                  # True: 40 examples, 10 steps, to check everything runs
MODEL_ID = "HuggingFaceTB/SmolLM3-3B"         # check the license on the model card before publishing the result
SFT_REPO = "rishabhbhartiya/manimplugin-sft"  # HF dataset repo holding sft_v2.jsonl
SFT_FILE = "sft_v2.jsonl"
BENCH_REPO = "rishabhbhartiya/manimplugin-bench"
OPEN_BOOK_URL = ("https://raw.githubusercontent.com/rishabhbhartiya/manim-plugin-bench/main/"
                 "api_docs/open_book.jsonl")
MAX_LEN = 6144                                # longer examples are dropped (4096 would drop 33% of the data)
EPOCHS = 2
LR = 2e-4
ACCUM = 16
LORA_R = 32
OUT_DIR = "/kaggle/working/ft"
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
    out, dropped = [], 0
    for line in open(path):
        r = json.loads(line)
        e = encode(r["messages"][0]["content"], r["messages"][1]["content"])
        if e:
            out.append(e)
        else:
            dropped += 1
    print(f"train: {len(out)} examples ({dropped} longer than {MAX_LEN} tokens dropped)")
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

bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
                         bnb_4bit_compute_dtype=torch.float16)
model = AutoModelForCausalLM.from_pretrained(MODEL_ID, quantization_config=bnb, device_map={"": 0},
                                             torch_dtype=torch.float16)
model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)
model = get_peft_model(model, LoraConfig(r=LORA_R, lora_alpha=2 * LORA_R, lora_dropout=0.05,
                                         target_modules="all-linear", task_type="CAUSAL_LM"))
model.print_trainable_parameters()

args = TrainingArguments(
    output_dir=OUT_DIR, per_device_train_batch_size=1, per_device_eval_batch_size=1,
    gradient_accumulation_steps=2 if SMOKE else ACCUM, num_train_epochs=EPOCHS,
    max_steps=10 if SMOKE else -1, learning_rate=LR, lr_scheduler_type="cosine", warmup_ratio=0.03,
    fp16=True, gradient_checkpointing=True, optim="paged_adamw_8bit", max_grad_norm=0.3,
    logging_steps=5 if SMOKE else 10, save_steps=10 if SMOKE else 100, save_total_limit=2,
    eval_strategy="steps", eval_steps=10 if SMOKE else 100, report_to="none", remove_unused_columns=False)
trainer = Trainer(model=model, args=args, train_dataset=train, eval_dataset=dev,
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
