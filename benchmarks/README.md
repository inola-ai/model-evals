# Benchmarks

One directory per benchmark: loader, runner and scoring shared by every model measured on it.

## `decision_sets`

Yes-no, choice, and scale questions for Decider. Loaders: `decision-questions`, `boolq`, `arc`,
`helpsteer`, `jevbench`. A third answer (`tfu`) is not scored. There is no loader for MNLI,
SQuAD 2.0, or VitaminC. Run from `benchmarks/`: `python -m decision_sets`.

## `injection`

Prompt-injection detection through the Inola API (real time or the Batch API): LLMail-Inject (Table 3 of the paper),
NotInject (over-defense) and Quadrat-IPI (recall at fixed false-alarm rates). See [injection/README.md](injection/README.md).

## `quote_sets`

Extractive question answering: the model marks the answer in the document as spans, each with its own confidence, and says apart how
likely it is that the text holds no answer. Public sets, each downloaded from its authors at a pinned commit or revision and checked
against its sha256 (`sources.py`); nothing is stored here: `squad2`, `multispanqa`, `multispanqa_expand`, `qasper`, `cuad`, `quoref`,
`drop_spans`, `hotpotqa`, `tydi_goldp`, `xquad_<lang>` (12 languages), `mlqa_<lang>` (7). `python -m quote_sets list` shows them.
Questions whose answer is not a span of the document (yes/no, computed numbers, free form) are left out, counted per set in
`<out>/<set>.left_out.json`.

A model is read in one of three ways, one request per document with up to 16 of its questions:

| reader | how | example |
|---|---|---|
| Inola API | `POST /v1/infer`, key in `INOLA_API_KEY`, version pinned | `python -m quote_sets run --api https://api.inola.ai --model resolver-mini --version 1.0.1 --out <dir> --sets squad2` |
| chat LLM | an OpenAI-compatible chat API, key in `OPENAI_API_KEY`; verbatim quotes or UNANSWERABLE (`chat.py`) | `python -m quote_sets run --chat <base url> --model <model id> --out <dir> --sets squad2` |
| resolver host | `POST /v1/resolve` (`host.py`), for those who serve the model | `python -m quote_sets run --host http://127.0.0.1:8442 --out <dir> --sets squad2` |

`compare <results> --models a,b,c` scores several models on the same questions from their stored answers (`compare.py`), see
[models/resolver](../models/resolver/).

`report <out> [--excluded ids.json]` writes `REPORT.md` and `summary.json`. Answers and "no answer" are scored apart (`metrics.py`):

| part | questions | numbers |
|---|---|---|
| answers | those with an answer | one-answer sets: exact match and token F1 of the most confident span (SQuAD normalisation, best alternative); multi-span sets: the spans of confidence ≥ 0.5 as a set — exact-set match, span F1, token F1; Qasper: token F1 of the joined spans, best annotator |
| no answer | sets with unanswerable questions | AUC of the model's "no answer" probability, unanswerable against answerable |
| official | SQuAD 2.0, Qasper | the set's own score over both kinds, "no answer" when its probability is ≥ 0.5 |

A question that could not be asked (a document longer than the host reads, an error) counts as wrong; the count is in the report.
Runs resume where they stopped and stop cleanly on Ctrl-C.

Tests: `cd benchmarks && python -m unittest tests/test_quote_sets.py` (local stand-ins, no network).
