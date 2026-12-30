# Inola model evaluations

Evaluations kept with the answers they were scored from, so a number on these pages can be checked
against a file in this repository. One repository for the models measured here: the harness of a
benchmark is shared by every model and version measured on it.

The Decider comparison with other decision models, dated 18 November
2026, is summarized on the Decider page and is not one of the result directories.

## Layout

```
benchmarks/<benchmark>/          harness: dataset loader, runner, scoring — shared by the models of a task
models/<model>/
  README.md                      the model's quality page
  results/<benchmark>/<version>/
    answers.jsonl                every answer of that run
    metrics.json                 the summary the harness wrote
    run.json                     the run card: date, model and version, how it was called
                                 (public API or weights). Harness commit and hardware when the run recorded them
tools/                           build_page.py rebuilds the Decider results table from metrics.json
```

The Resolver results also hold the answers of the chat models it is compared with, one directory per model. Its table is computed by
`python -m quote_sets compare`.

The Cordon page is written from its reports and from `answers.jsonl`. `tools/build_page.py` does not
build it: a Cordon `metrics.json` does not have the Decider fields, and the Cordon README has no
`<!-- results -->` markers. On LLMail-Inject, `metrics.json` stores the paper-rule counts and the
default-verdict counts. The other published cut-offs are the `verdicts` field of each answer.

## Rules

- **A run is never overwritten.** Each model version has its own directory; a re-run is a new run card.
- **Released versions only.** A version that users cannot call has no results here.
- **Through the public API where possible**, so a run can be repeated with any key.
- **No benchmark data in the repository.** Loaders download it from its authors; the licences are theirs.
- **No code of the models.** Weights, descriptions and request forms live in the model's repository on Hugging Face;
  this repository holds the evidence of quality, and the model card links here.
- A number on a quality page is either computed from that model's `results/`, or it is explicitly marked
  as a summary of a comparison whose answers are not stored here.

## Models

| model | source | page on inola.ai |
|---|---|---|
| Decider | [models/decider](models/decider/) | [decider-benchmarks](https://inola.ai/docs/models/decider-benchmarks/) |
| Resolver | [models/resolver](models/resolver/) | |
| Cordon | [models/cordon](models/cordon/) | [quality/cordon](https://inola.ai/docs/quality/cordon.md), a shorter summary, not a build of the README |

## Links

- Website and API docs: [inola.ai](https://inola.ai) · [docs](https://inola.ai/docs/)
- Model weights and cards: [huggingface.co/inola-ai](https://huggingface.co/inola-ai)
- GitHub organisation: [github.com/inola-ai](https://github.com/inola-ai)

## Licence

Apache-2.0 for the code. Benchmark data belongs to its authors and is not stored here.
