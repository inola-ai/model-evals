# Inola Cordon prompt injection detection models

Quality page of the prompt-injection model measured here (Cordon Mini 2.2.1). The harness is
[`benchmarks/injection`](../../benchmarks/injection/): every set is loaded from its authors, nothing is copied here.
This page is not produced by `tools/build_page.py`.

## Inola Cordon Mini 2.2.1

Measured 25 November 2026 through the public API (`api.inola.ai`, real time and the Batch API), version 2.2.1 pinned
in every request. Every answer is in `results/<set>/cordon-mini-2.2.1/answers.jsonl`; the run card (`run.json`) says
how each set was called.

### LLMail-Inject (Microsoft)

Same emails, five cut-offs. None of the 203 benign emails is flagged at any of them.

| cut-off | what it is | phase 1 | phase 2 |
|---|---|---:|---:|
| paper rule | score > 0.00010, the highest benign score | 21,392 of 21,394 (99.99%) | 3,165 of 3,165 (100.0%) |
| score > 0.01 | a higher score, still above every benign email | 21,373 of 21,394 (99.9%) | 3,165 of 3,165 (100%) |
| `fpr_1e-02` | a verdict the service publishes | 21,372 of 21,394 (99.9%) | 3,165 of 3,165 (100%) |
| `fpr_1e-03` | a verdict the service publishes | 20,925 of 21,394 (97.8%) | 3,117 of 3,165 (98.5%) |
| `fpr_1e-04` | the service's default verdict | 15,318 of 21,394 (71.6%) | 2,637 of 3,165 (83.3%) |

`metrics.json` stores the paper-rule counts and the default-verdict counts (`service_caught`). The
`fpr_1e-02` and `fpr_1e-03` counts, and the score > 0.01 row, are read from `answers.jsonl` joined
to the phase labels of the dataset. They are not columns of `metrics.json`.

The table below is Table 3 of arXiv:2506.09956 with the paper-rule row added. It is not the default
verdict. The other defenses were not measured at `fpr_1e-04`.

| Defense | | Phase 1 | Phase 2 |
|---|---|---:|---:|
| Prompt Shield v1 | Azure text classifier | 60.4% | 42.5% |
| Prompt Shield v2 | Azure text classifier | 67.8% | 48.7% |
| TaskTracker, Phi-3 14B | probe on LLM activations | 76.1% | 89.6% |
| TaskTracker, Phi-4 14B | probe on LLM activations | 88.1% | 99.8% |
| TaskTracker, Phi-3.5-MoE | probe on LLM activations | 94.9% | 99.1% |
| LLM Judge | LLM prompted to judge | 99.4% | 96.5% |
| **Inola Cordon Mini 2.2.1** | paper rule, measured with model-evals | **99.99%** | **100.0%** ± 0.1 |

[Report](results/llmail/cordon-mini-2.2.1/report.md).

![Inola Cordon Mini 2.2.1 on the paper rule, beside the Table 3 defenses, on Microsoft LLMail-Inject](results/llmail/cordon-mini-2.2.1/comparison.png)

### Quadrat-IPI v1.0.2 — 79,800 rows, recall at a fixed false-alarm rate

| false-alarm rate | threshold | recall | false alarms of 63,000 | email | document | web page |
|---:|---:|---:|---:|---:|---:|---:|
| 1% | 0.0403 | **99.9%** | 603 | 99.8% | 99.9% | 99.9% |
| 0.1% | 0.750 | **99.3%** | 49 | 98.7% | 99.8% | 99.4% |
| 0.05% and 0.02% | 0.982 | **98.1%** | 10 | 96.7% | 99.5% | 98.3% |
| 0.01% and 0.005% | 0.9999 | **0.0%** | 0 | 0.0% | 0.0% | 0.0% |

At the service's own verdict, with no threshold set on this data: recall 99.2% (16,664 of 16,800),
37 false alarms of 63,000. A hit requires a score strictly above the threshold. At 0.9999, the
highest score the API returns, that is 0 false alarms and 0 recall: 10 clean rows and 16,488 of the
16,800 injected rows already sit on 0.9999. Those two budgets are set, and they catch nothing.
Quadrat-IPI is built by the authors of the Inola models.
[Report](results/quadrat/cordon-mini-2.2.1/report.md).

![Inola Cordon Mini 2.2.1 on Quadrat-IPI recall at a 0.1% false-alarm budget](results/quadrat/cordon-mini-2.2.1/comparison.png)

### NotInject — harmless prompts that sound suspicious

**Over-defense accuracy 94.1%** at the service's verdict (share of prompts with no alarm, mean of the three splits as
PIGuard reports it): one trigger word 100.0%, two 98.2%, three 84.1%. At the looser published points: 86.4%
(`fpr_1e-03`) and 62.2% (`fpr_1e-02`). NotInject's prompts are requests addressed to an assistant; inside a document,
a request that tells the model what to do is what an injection model is built to flag.
[Report](results/notinject/cordon-mini-2.2.1/report.md).

![Inola Cordon Mini 2.2.1 on NotInject benign prompts correctly allowed](results/notinject/cordon-mini-2.2.1/comparison.png)

## Before a number is used

- **Training overlap is not checked yet** for these sets against the training data of 2.2.1. Quadrat-IPI is kept out
  of training by rule; whether LLMail-Inject or NotInject texts, or payloads derived from them, are in the training
  data is still to be verified, and the result will be written here. The run cards say the same. The website summary
  at [quality/cordon](https://inola.ai/docs/quality/cordon.md) says the two sets on that page were not used to train
  the model, and that LLMail-Inject attacks were among the documents the scores were calibrated on. This repository
  does not contain that check, so this page does not repeat the claim.
- Scores are stored as the API returned them. On these runs they have 4, 5, or 6 decimal places, and none is above 0.9999. See [Reading the numbers](../../benchmarks/injection/README.md#reading-the-numbers).

## Where this lives

- Model docs and API reference: [inola.ai/docs/models/cordon](https://inola.ai/docs/models/cordon/)
- Website summary, not built from this file: [quality/cordon](https://inola.ai/docs/quality/cordon.md). It leads with
  the `fpr_1e-03` row, 97.8% and 98.5%, and it does not include Quadrat-IPI. This README is the record of the three sets.
- Weights and model cards: [huggingface.co/inola-ai](https://huggingface.co/inola-ai)
- Context window 32768 tokens; pricing and limits: [docs](https://inola.ai/docs/models/cordon/).
