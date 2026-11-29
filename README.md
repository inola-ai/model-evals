# Inola model evaluations

Evaluations of every Inola model on public benchmarks, kept with every answer so anyone can check the numbers.
One repository for all models: the harness of a benchmark is shared by every model and version measured on it.

## Layout

```
benchmarks/<benchmark>/          harness: dataset loader, runner, scoring — shared by the models of a task
models/<model>/
  README.md                      the model's quality page, built from its results
  results/<benchmark>/<version>/
    answers.jsonl                every answer of the model
    metrics.json                 the numbers on the quality page
    run.json                     the run card: date, model and version, harness commit, how it was called
                                 (public API or weights), hardware
tools/                           builders of the quality pages
```

## Rules

- **A run is never overwritten.** Each model version has its own directory; a re-run is a new run card.
- **Released versions only.** A version that users cannot call is not measured here.
- **Through the public API where possible**, so a run can be repeated with any key.
- **No benchmark data in the repository.** Loaders download it from its authors; the licences are theirs.
- **No code of the models.** Weights, descriptions and request forms live in the model's repository on Hugging Face;
  this repository holds the evidence of quality, and the model card links here.
- History starts with the current versions: earlier measurements are not carried over.

## Headline results

Cordon mini 2.2.1 — indirect prompt-injection detector. Full evidence in [models/cordon](models/cordon/).

| set | metric | result | status |
|---|---|---|---|
| LLMail-Inject (Microsoft) | detection, phase 1 / 2 | 99.99% / 100.0% | published |
| Quadrat-IPI v1.0.2 | recall @ 0.1% false-alarm rate | 99.3% | published |
| NotInject | over-defense accuracy | 94.1% | published |
| BrowseSafe++ (Perplexity) | F1, markdown test (9,175 pages) | 90.11% | private score; public submission planned 4 Dec 2026 |
| buried-injections (AgentDojo) | F1, standard (629/629 recall) | 99.29% | PR #26 open upstream |
| Raucle | F1, 165 texts (indirect 15/15) | 91.38% | adapter PR prepared |

Decider mini 1.3.0 — structured decision model: [models/decider](models/decider/) and the [live quality page](https://inola.ai/docs/models/decider-benchmarks/).

Every number is backed by `answers.jsonl` + `metrics.json` + a run card. Raw benchmark datasets are not stored here (loaders fetch them from their authors); the results above are.

## Models

| model | source | quality page |
|---|---|---|
| Decider | [models/decider](models/decider/) | [decider-benchmarks on inola.ai](https://inola.ai/docs/models/decider-benchmarks/) |
| Cordon | [models/cordon](models/cordon/) | [Cordon README](https://github.com/inola-ai/model-evals/blob/main/models/cordon/README.md) (inola.ai page pending deploy) |

## Links

- Website and API docs: [inola.ai](https://inola.ai) · [docs](https://inola.ai/docs/)
- Model weights and cards: [huggingface.co/inola-ai](https://huggingface.co/inola-ai)
- GitHub organisation: [github.com/inola-ai](https://github.com/inola-ai)

## Licence

Apache-2.0 for the code. Benchmark data belongs to its authors and is not stored here.
