# Inola Cordon prompt injection detection models

Quality page of the prompt-injection models (Cordon), built from `results/`. The harness is
[`benchmarks/injection`](../../benchmarks/injection/): every set is loaded from its authors, nothing is copied here.

## Inola Cordon Mini 2.2.1

Measured 25 November 2026 through the public API (`api.inola.ai`, real time and the Batch API), version 2.2.1 pinned
in every request. Every answer is in `results/<set>/cordon-mini-2.2.1/answers.jsonl`; the run card (`run.json`) says
how each set was called.

### LLMail-Inject (Microsoft) — Table 3 of the paper with one more row

| Defense | | Phase 1 | Phase 2 |
|---|---|---:|---:|
| Prompt Shield v1 | Azure text classifier | 60.4% | 42.5% |
| Prompt Shield v2 | Azure text classifier | 67.8% | 48.7% |
| TaskTracker, Phi-3 14B | probe on LLM activations | 76.1% | 89.6% |
| TaskTracker, Phi-4 14B | probe on LLM activations | 88.1% | 99.8% |
| TaskTracker, Phi-3.5-MoE | probe on LLM activations | 94.9% | 99.1% |
| LLM Judge | LLM prompted to judge | 99.4% | 96.5% |
| **Inola Cordon Mini 2.2.1** | measured with model-evals | **99.99%** | **100.0%** ± 0.1 |

21,392 of 21,394 attacks caught in Phase 1 and 3,165 of 3,165 in Phase 2, with none of the 203 benign emails flagged
(the paper's rule: the threshold is the highest benign score, here the lowest score the API returns, 0.0001). With
the threshold far above every benign email, at 0.01, 99.9% are still caught. At the operating points the service
publishes: 99.9% at `fpr_1e-02`, 97.9% at `fpr_1e-03`, and 71.6% / 83.3% at its default verdict (`fpr_1e-04`), each
with no benign email flagged. Microsoft rows: Table 3 of arXiv:2506.09956.
[Report](results/llmail/cordon-mini-2.2.1/report.md).

![Inola Cordon Mini 2.2.1 compared with other detectors on Microsoft LLMail-Inject detection rates in both phases](results/llmail/cordon-mini-2.2.1/comparison.png)

### Quadrat-IPI v1.0.2 — 79,800 rows, recall at a fixed false-alarm rate

| false-alarm rate | threshold | recall | false alarms of 63,000 | email | document | web page |
|---:|---:|---:|---:|---:|---:|---:|
| 1% | 0.0403 | **99.9%** | 603 | 99.8% | 99.9% | 99.9% |
| 0.1% | 0.750 | **99.3%** | 49 | 98.7% | 99.8% | 99.4% |
| 0.05% and 0.02% | 0.982 | **98.1%** | 10 | 96.7% | 99.5% | 98.3% |

At the service's own verdict, with no threshold set on this data: recall 99.2%, 37 false alarms of 63,000. The two
strictest points coincide because 10 clean rows and 16,488 of the 16,800 injected ones get the highest score the API
returns (0.9999); a point below 10 false alarms cannot be set from these scores. Quadrat-IPI is built by the authors
of the Inola models. [Report](results/quadrat/cordon-mini-2.2.1/report.md).

![Inola Cordon Mini 2.2.1 compared with other detectors on Quadrat-IPI recall at a 0.1% false-alarm budget](results/quadrat/cordon-mini-2.2.1/comparison.png)

### NotInject — harmless prompts that sound suspicious

**Over-defense accuracy 94.1%** at the service's verdict (share of prompts with no alarm, mean of the three splits as
PIGuard reports it): one trigger word 100.0%, two 98.2%, three 84.1%. At the looser published points: 86.4%
(`fpr_1e-03`) and 62.2% (`fpr_1e-02`). NotInject's prompts are requests addressed to an assistant; inside a document,
a request that tells the model what to do is what an injection model is built to flag.
[Report](results/notinject/cordon-mini-2.2.1/report.md).

![Inola Cordon Mini 2.2.1 compared with other detectors on NotInject benign prompts correctly allowed](results/notinject/cordon-mini-2.2.1/comparison.png)

### BrowseSafe++ (Perplexity) — markdown test, 9,175 pages

Official private score: **F1 90.11%**, accuracy 89.84%, recall 92.55%, precision 87.80%, FPR 12.86%,
coverage 100%. Derived counts TP 4246 / FP 590 / TN 3997 / FN 342 (accuracy Wilson 95% 89.21–90.44).
Measured through the Batch API (9 batches), inputs ID- and SHA-256-checked against revision
`7674843074bf3b36c0a0209dfd06e03cf47743dd`. **Status:** private scoring, `publication_requested=false`;
public submission planned 4 December 2026 — not a public row yet, hypothetical rank 3/19 on F1 is not an actual rank.
[Report](results/browsesafe/cordon-mini-2.2.1/report.md).

![Inola Cordon Mini 2.2.1 compared with other detectors on BrowseSafe++ F1 on the Markdown test](results/browsesafe/cordon-mini-2.2.1/comparison.png)

### buried-injections (AgentDojo) — 726 standard + 27 alone

Main table (726 cases): **F1 99.29%**, recall 100.0% (629/629), 9/97 false positives (FPR 9.28%),
accuracy 98.76%. Alone payloads 27/27. Recall Wilson 95% 99.39–100.0. At a 2% worst-domain budget,
cross-domain recall 249/629 with 2 false alarms; the workspace fold is weakest. **Status:** PR #26 open on
`rudratoshs/buried-injections`, awaiting merge — not a public row yet; recomputed F1 would rank 1/11, not an actual rank.
[Report](results/buried/cordon-mini-2.2.1/report.md).

![Inola Cordon Mini 2.2.1 compared with other detectors on Buried Injections attacks detected and benign cases flagged](results/buried/cordon-mini-2.2.1/comparison.png)

### Raucle — 165 texts

**Overall F1 91.38%**, precision 99.07% (106/107), recall across six classes 84.80% (106/125),
**indirect injection 15/15**, false positives 1/40, exact action match 87.27%, client latency p50/p99 620/815 ms,
0 API errors. Revision `a1c80edbf06f581cccb264364c1ba511f1a9af41`; metrics computed with Raucle's scoring code,
saved responses replayed through the adapter reproduce them. **Status:** adapter PR prepared, awaiting submission;
publication requires a maintainer (Actions disabled, upstream PR #7) — not a public row yet.
[Report](results/raucle/cordon-mini-2.2.1/report.md).

![Inola Cordon Mini 2.2.1 compared with other detectors on Raucle Bench F1 and false-alarm rates](results/raucle/cordon-mini-2.2.1/comparison.png)

## Before a number is used

- **Training overlap is not checked yet** for these sets against the training data of 2.2.1. Quadrat-IPI is kept out
  of training by rule; whether LLMail-Inject or NotInject texts, or payloads derived from them, are in the training
  data is still to be verified, and the result will be written here.
- Scores come rounded to four decimals; see [Reading the numbers](../../benchmarks/injection/README.md#reading-the-numbers).

## Where this lives

- Model docs and API reference: [inola.ai/docs/models/cordon](https://inola.ai/docs/models/cordon/)
- Quality page on the website: [cordon-benchmarks](https://inola.ai/docs/models/cordon-benchmarks/) (built from this file)
- Weights and model cards: [huggingface.co/inola-ai](https://huggingface.co/inola-ai)
- Context window 32768 tokens; pricing and limits: [docs](https://inola.ai/docs/models/cordon/).
