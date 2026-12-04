# Training data

`sft.jsonl`: chat-format SFT examples (`messages`: user prompt, assistant ```python block), with `plugin`,
`difficulty`, `source_task`.

**How it was made** (`python -m generation.augment`): the data (number lists, label words, axis names) of
**dev-split** reference solutions is re-parameterised in the prompt and the code together. Every variant is
rendered and must pass all harness checks (renders, uses plugin, duration, frame check). Variants that
equal a benchmark prompt or solution are dropped. **Test-split tasks are never used**, and `dev` is no
longer a clean dev set once you train on this file.

**Size:** 101 examples from 84 dev tasks (9 of 14 plugins). Variants differ only in data, not in the
program structure, so diversity is low; this is a seed set, not enough to teach 14 plugins.

**Next:** sample many candidates from a strong LLM given plugin docs, then filter them with the same
harness (`evaluate_one`) and drop anything close to a test task.
