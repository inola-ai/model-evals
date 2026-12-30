# Resolver

Quality page of Inola Resolver, the model that answers an open question with pieces of the document.

On three public question answering benchmarks its quotes match the reference answers better than those of Claude Haiku 5.5 and
GPT-6 Luna. The number is token F1: 1 means the same words as the reference, 0 means no word in common.

| benchmark | questions | Inola Resolver mini 1.0.1 | Claude Haiku 5.5 | GPT-6 Luna |
|---|---:|---:|---:|---:|
| SQuAD 2.0, English | 5811 | **0.85** | 0.74 | 0.80 |
| XQuAD, mean of 6 languages | 7084 | **0.72** | 0.58 | 0.70 |
| MLQA, mean of 3 languages | 2064 | **0.65** | 0.53 | 0.59 |

XQuAD here is English, German, Greek, Spanish, Romanian and Russian. MLQA here is English, German and Spanish. 14959 questions in total.
Resolver was called through the public API on 30 December 2026.

## Check it

The table is computed from the stored answers. No key is needed, the sets are downloaded from their authors:

```bash
git clone https://github.com/inola-ai/model-evals && cd model-evals/benchmarks
python -m quote_sets compare ../models/resolver/results --models resolver-mini-1.0.1,claude-haiku-5.5,gpt-6-luna
```

## Run it again

Resolver, with a key from [inola.ai](https://inola.ai) in `INOLA_API_KEY`. The free plan is enough: the ten sets take about an hour
and a half at 50 requests a minute, `--limit 200` gives a quick look.

```bash
python -m quote_sets run --api https://api.inola.ai --model resolver-mini --version 1.0.1 --out runs/resolver --workers 4 \
  --sets squad2,xquad_en,xquad_de,xquad_el,xquad_es,xquad_ro,xquad_ru,mlqa_en,mlqa_de,mlqa_es
```

Any chat model behind an OpenAI-compatible API, with its key in `OPENAI_API_KEY`:

```bash
python -m quote_sets run --chat <base url> --model <model id> --out runs/llm --sets squad2,xquad_en,mlqa_en
```

`runs/<name>/REPORT.md` holds the scores of every set. Python 3.10 or later, no packages to install for these sets.

## By language

| set | questions | Inola Resolver mini 1.0.1 | Claude Haiku 5.5 | GPT-6 Luna |
|---|---:|---:|---:|---:|
| `xquad_de` | 1190 | **0.71** | 0.58 | 0.68 |
| `xquad_el` | 1186 | **0.69** | 0.54 | 0.68 |
| `xquad_en` | 1159 | **0.80** | 0.67 | 0.74 |
| `xquad_es` | 1182 | **0.73** | 0.56 | 0.68 |
| `xquad_ro` | 1183 | **0.71** | 0.56 | 0.70 |
| `xquad_ru` | 1184 | 0.69 | 0.55 | **0.71** |
| `mlqa_de` | 486 | **0.57** | 0.44 | 0.52 |
| `mlqa_en` | 1095 | **0.74** | 0.61 | 0.65 |
| `mlqa_es` | 483 | **0.64** | 0.54 | 0.60 |

## What the comparison covers

- **Questions with an answer in the document.** SQuAD 2.0 also has questions without one. They were asked in the same runs and are not
  part of this comparison: the table does not say how well a model notices that the answer is missing.
- **English and other European languages.** This scope was set after a first run of Resolver 1.0.0 on 24 public sets, which also had Arabic, Chinese,
  Hindi, Thai, Turkish and Vietnamese, multi-hop questions and answers in several parts. Over all 24 the average F1 of Resolver and
  GPT-6 Luna was the same, 0.65, and Haiku 5.5 had 0.55. Outside this page's scope Luna was often ahead.
- **Two chat models.** This is not a ranking of all models that quote. Extraction models made for the same task are not in the table.

## Method

- One request per document with up to 16 of its questions, for every model. Resolver gets each question as a `quote` question. The chat
  models get one instruction: copy the shortest piece that fully answers, or write UNANSWERABLE (`benchmarks/quote_sets/chat.py`).
- The answer scored is the most confident piece. F1 and exact match follow SQuAD's own rules, against the closest reference answer. XQuAD and MLQA are plain means of their languages.
- A longer quote than the reference lowers F1 even when it holds the answer. Chat models tend to quote more, so F1 partly measures how tight a quote is.
- 143 questions for which Haiku 5.5 returned no line are left out for all three models.
- 126 questions are left out because their document shares text with a file used to train or select this model (`excluded_ids.json`). The check looks for exact text, so paraphrases are not found.
  All three are language models that may have met these Wikipedia-based sets in the public text they learned from; this check does not cover that.

F1 of Resolver minus F1 of the other model, with a 95% interval (documents resampled 2000 times):

| benchmark | against Claude Haiku 5.5 | against GPT-6 Luna |
|---|---:|---:|
| SQuAD 2.0 | +0.113 (+0.098 to +0.128) | +0.050 (+0.038 to +0.062) |
| XQuAD | +0.145 (+0.130 to +0.160) | +0.024 (+0.012 to +0.034) |
| MLQA | +0.123 (+0.102 to +0.145) | +0.061 (+0.041 to +0.081) |

Exact match, Resolver / Haiku 5.5 / GPT-6 Luna: SQuAD 2.0 0.74 / 0.56 / 0.60; XQuAD 0.53 / 0.35 / 0.40; MLQA 0.47 / 0.29 / 0.34.

## Files

`results/<benchmark>/<model>/answers.jsonl` has the pieces every model returned, `run.json` how it was called, `results/comparison.json` the
numbers of this page. The texts and reference answers of the sets are not stored here.

| set | source |
|---|---|
| SQuAD 2.0, dev | [rajpurkar.github.io/SQuAD-explorer](https://rajpurkar.github.io/SQuAD-explorer/) |
| XQuAD | [google-deepmind/xquad](https://github.com/google-deepmind/xquad) |
| MLQA, dev, question and document in one language | [facebookresearch/MLQA](https://github.com/facebookresearch/MLQA) |
