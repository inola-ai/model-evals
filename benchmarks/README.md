# Benchmarks

One directory per benchmark: loader, runner and scoring shared by every model measured on it.

## `decision_sets`

Yes-no, choice, and scale questions for Decider. Loaders: `decision-questions`, `boolq`, `arc`,
`helpsteer`, `jevbench`. A third answer (`tfu`) is not scored. There is no loader for MNLI,
SQuAD 2.0, or VitaminC. Run from `benchmarks/`: `python -m decision_sets`.

## `injection`

Prompt-injection detection through the Inola API (real time or the Batch API): LLMail-Inject (Table 3 of the paper),
NotInject (over-defense) and Quadrat-IPI (recall at fixed false-alarm rates). See [injection/README.md](injection/README.md).
