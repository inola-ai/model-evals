# Decider

Quality page of the decision models measured in this repository.

## Compared with other decision models

This section summarizes a comparison published on the website. The answers, the other models'
outputs, and the run card are **not** in this repository. The harness here does not load MNLI,
SQuAD 2.0, or VitaminC, and it cannot rebuild the table.

Inola Decider 1.1.0, the service version, was measured on 18 November 2026 on six public sets of
400 questions each. Average accuracy 78.3%. Eight models are in that comparison. Liquid d1 and
span-02 are from an earlier run on the same questions. A paired gap whose 95% interval contains 0
is not a separation.

| model | average | gap to Decider 1.1.0 | 95% interval | reading |
|---|---:|---:|---|---|
| span-02 | 79.4 | +1.1 | −0.3 to +2.6 | not separated |
| Jev 1.14 | 79.0 | +0.8 | −0.8 to +2.3 | not separated |
| Inola Decider 1.1.0 | 78.3 | 0 | | |
| Liquid d1 | 78.2 | −0.1 | −1.6 to +1.4 | not separated |
| clef-flash | 77.8 | −0.5 | −2.1 to +1.0 | not separated |
| solar-decide-flash | 73.2 | −5.0 | −6.7 to −3.4 | lower |
| joey-1 | 70.2 | −8.0 | −9.9 to −6.2 | lower |
| decisions-fast | 69.5 | −8.8 | −10.6 to −7.0 | lower |

Version 1.3.0 and the open weights were not on this run. Prices are as listed on 18 November 2026
and are not converted: Decider 0.75 / 1.5 ¢ EUR per million tokens (batch / real time); the others
are US cents on OpenRouter per million tokens, except decisions-fast, which is 0.1 ¢ USD per
request. The full table, per-set scores, and method are on
[decider-benchmarks](https://inola.ai/docs/models/decider-benchmarks/).

![span-02 leads on the point, 79.4 to 78.3. That gap is not separated. Six public sets, Decider 1.1.0, 18 November 2026.](decider-1.1.0-vs-field.png)

## What this repository holds

Two full-set runs. Neither is the 400-question comparison above.

| directory | what it is | measured | called through |
|---|---|---|---|
| `inola-decider-mini-1.3.0` | the service version of decider-mini | 2026-11-24 | public API, `https://api.inola.tech` |
| `inola-decider-open-1.1.0` | the published weights | 2026-11-16 | local weights |

The name "1.1.0" in the comparison above is the previous service version. It is not the
`inola-decider-open-1.1.0` directory. The website says that service version was not run on these
full sets.

## Benchmarks

The harness is `benchmarks/decision_sets`: every set is loaded from its authors' repository, nothing is copied here.

| set | source | what it is |
|---|---|---|
| `decision-questions` | [mihailgribov/decision-questions](https://huggingface.co/datasets/mihailgribov/decision-questions) | ours: yes-no, choice, score (3358 questions; those with a third answer are not scored) |
| `jevbench` | [fstandhartinger/jevbench](https://github.com/fstandhartinger/jevbench), public items, pinned commit | 231 public decision tasks of JevBench |
| `boolq` | [google/boolq](https://huggingface.co/datasets/google/boolq) | yes-no reading questions, at most 3000 drawn with seed 0 |
| `arc` | [allenai/ai2_arc](https://huggingface.co/datasets/allenai/ai2_arc) | ARC-Challenge, multiple choice |
| `helpsteer` | [nvidia/HelpSteer](https://huggingface.co/datasets/nvidia/HelpSteer) | rate the helpfulness of a response, five levels |

Per question: `id, type, expected, probs, logits` (`logits` only for a run on the weights: the public API returns probabilities alone). The kind `noul` is yes or no. The kind `choice` is one of several options. The kind `score` is a level on a scale. A question with a third answer, kind `tfu` (true, false, or unknown), is not scored. Per set and kind: accuracy ± binomial SE (one SE, not a 95% interval), the NLL of the right answer and the ECE of the confidence in the most probable answer (10 equal-width bins). The probabilities are the calibrated ones the model ships with.
A question that cannot be asked counts as wrong.

The same runs are printed on the website as percents with the half-width of a 95% interval. An accuracy of 0.926 ± 0.008 here is 92.6% ± 1.5 there.

## Before a number is published

Each set is checked against the training data of the measured version (by state text, `tools/overlap.py`). The check is exact: two runs of at least 30 plain characters of each state are searched verbatim, so paraphrases and near-duplicates are not found. The questions that share text are listed in
`excluded_ids.json` next to the answers and are left out of every number; the count is in the last column.

## Results

<!-- results -->

| version | set | kind | questions | accuracy ± SE | NLL | ECE | left out |
|---|---|---|---|---|---|---|---|
| inola-decider-mini-1.3.0 | ARC-Challenge (test) | `choice` | 1169 | 0.926 ± 0.008 | 0.233 | 0.014 | 3 |
| inola-decider-open-1.1.0 | ARC-Challenge (test) | `choice` | 1170 | 0.920 ± 0.008 | 0.275 | 0.034 | 2 |
| inola-decider-mini-1.3.0 | BoolQ (validation) | `noul` | 2884 | 0.877 ± 0.006 | 0.308 | 0.030 | 116 |
| inola-decider-open-1.1.0 | BoolQ (validation) | `noul` | 2881 | 0.876 ± 0.006 | 0.387 | 0.074 | 119 |
| inola-decider-mini-1.3.0 | decision-questions | `choice` | 754 | 0.935 ± 0.009 | 0.172 | 0.027 | 115 |
| inola-decider-mini-1.3.0 | decision-questions | `noul` | 1152 | 0.909 ± 0.009 | 0.221 | 0.017 | 104 |
| inola-decider-mini-1.3.0 | decision-questions | `score` | 190 | 0.774 ± 0.030 | 0.548 | 0.070 | 86 |
| inola-decider-open-1.1.0 | decision-questions | `choice` | 734 | 0.941 ± 0.009 | 0.177 | 0.028 | 135 |
| inola-decider-open-1.1.0 | decision-questions | `noul` | 1128 | 0.905 ± 0.009 | 0.268 | 0.047 | 128 |
| inola-decider-open-1.1.0 | decision-questions | `score` | 161 | 0.783 ± 0.033 | 0.537 | 0.053 | 115 |
| inola-decider-mini-1.3.0 | HelpSteer (validation, helpfulness 0-4) | `score` | 1789 | 0.415 ± 0.012 | 1.296 | 0.123 | 0 |
| inola-decider-open-1.1.0 | HelpSteer (validation, helpfulness 0-4) | `score` | 1789 | 0.481 ± 0.012 | 1.264 | 0.072 | 0 |
| inola-decider-mini-1.3.0 | JevBench public items | `choice` | 139 | 0.871 ± 0.029 | 0.332 | 0.045 | 0 |
| inola-decider-mini-1.3.0 | JevBench public items | `noul` | 74 | 0.905 ± 0.034 | 0.288 | 0.030 | 0 |
| inola-decider-mini-1.3.0 | JevBench public items | `score` | 18 | 0.833 ± 0.088 | 0.371 | 0.182 | 0 |
| inola-decider-open-1.1.0 | JevBench public items | `choice` | 139 | 0.827 ± 0.032 | 0.395 | 0.082 | 0 |
| inola-decider-open-1.1.0 | JevBench public items | `noul` | 74 | 0.919 ± 0.032 | 0.260 | 0.039 | 0 |
| inola-decider-open-1.1.0 | JevBench public items | `score` | 18 | 0.833 ± 0.088 | 0.288 | 0.124 | 0 |

<!-- /results -->

The service runs in this repository were called at `https://api.inola.tech`. The docs index lists the OpenAPI file at `https://api.inola.ai`. The two hosts are not the same string. Repeat a run against the host the key is issued for: `cd benchmarks && python -m decision_sets run --api <host> --model decider-mini --out <dir> --sets jevbench,boolq,arc,helpsteer,decision-questions` (key in `INOLA_API_KEY`). A local run: `python -m decision_sets run --model <release dir or Hub id> --out <dir> --sets ...`. Through the API a question with a third answer is asked as a choice of three; it is still not scored.
A run is never overwritten: a new version or a re-run has its own directory and run card.
