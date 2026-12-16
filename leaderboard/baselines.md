Fine-tuned rows: `ft-smollm3-3b` is run 1 (flawed loss), `ft-smollm3-3b-v2` is run 2 (corrected loss), `ft-smollm3-3b-seed7` is run 3 (corrected loss, seed 7). `smollm3-3b-base` is the base model without LoRA.

## Test split (266 tasks, reference solutions hidden), pass@1 (mean over samples)

| model | docs | samples | mean | min-max |
|---|---|---|---|---|
| ft-smollm3-3b | v5 docs | 1 | 27.8% | 27.8%-27.8% |
| ft-smollm3-3b-seed7 | v5 docs | 1 | 24.4% | 24.4%-24.4% |
| ft-smollm3-3b-v2 | v5 docs | 1 | 28.2% | 28.2%-28.2% |
| gemini-3.6-flash | v5 docs | 1 | 72.6% | 72.6%-72.6% |
| gemma-4-31b | v5 docs | 1 | 66.2% | 66.2%-66.2% |
| gpt-oss-120b | v5 docs | 1 | 35.7% | 35.7%-35.7% |
| smollm3-3b-base | v5 docs | 1 | 0.8% | 0.8%-0.8% |

## Dev split (84 tasks), pass@1 (mean over samples)

| model | docs | samples | mean | min-max |
|---|---|---|---|---|
| ft-smollm3-3b | v5 docs | 1 | 29.8% | 29.8%-29.8% |
| ft-smollm3-3b-seed7 | v5 docs | 1 | 33.3% | 33.3%-33.3% |
| ft-smollm3-3b-v2 | v5 docs | 1 | 27.4% | 27.4%-27.4% |
| gemini-3.6-flash | v4 docs | 1 | 72.6% | 72.6%-72.6% |
| gemini-3.6-flash | v5 docs | 3 | 67.1% | 64.3%-71.4% |
| gemini-3.6-flash | v5 docs + known bugs | 1 | 71.4% | 71.4%-71.4% |
| gemma-4-31b | v4 docs | 1 | 61.9% | 61.9%-61.9% |
| gemma-4-31b | v5 docs | 3 | 58.3% | 54.8%-60.7% |
| gemma-4-31b | v5 docs + known bugs | 1 | 57.1% | 57.1%-57.1% |
| gpt-oss-120b | v4 docs | 1 | 31.0% | 31.0%-31.0% |
| gpt-oss-120b | v5 docs | 1 | 40.5% | 40.5%-40.5% |
| smollm3-3b-base | v5 docs | 1 | 0.0% | 0.0%-0.0% |

One sample moves by about 5 points on the dev split; compare rows with several samples.
