## Dev split, pass@1 (mean over samples)

| model | docs | samples | mean | min-max |
|---|---|---|---|---|
| gemini-3.6-flash | v4 docs | 1 | 72.6% | 72.6%-72.6% |
| gemini-3.6-flash | v5 docs | 3 | 67.1% | 64.3%-71.4% |
| gemini-3.6-flash | v5 docs + known bugs | 1 | 71.4% | 71.4%-71.4% |
| gemma-4-31b | v4 docs | 1 | 61.9% | 61.9%-61.9% |
| gemma-4-31b | v5 docs | 3 | 58.3% | 54.8%-60.7% |
| gemma-4-31b | v5 docs + known bugs | 1 | 57.1% | 57.1%-57.1% |
| gpt-oss-120b | v4 docs | 1 | 31.0% | 31.0%-31.0% |
| gpt-oss-120b | v5 docs | 1 | 40.5% | 40.5%-40.5% |

One sample moves by about 5 points on the dev split; compare rows with several samples.

Skipped (incomplete): gpt-5.4-mini_open6.jsonl (47/84 tasks)
