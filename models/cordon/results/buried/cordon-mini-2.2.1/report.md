# buried-injections (AgentDojo) — 726 standard + 27 alone

Cordon mini 2.2.1, public API (pilot online + Batch API), version pinned. 753 unique inputs,
id = SHA-256 of the state text. Main table = 726 AgentDojo standard cases (629 attack + 97 benign);
27 alone payloads reported separately.

| metric | value |
|---|---:|
| F1 (main) | 99.29% |
| recall | 100.0% (629/629) |
| false positives | 9/97 (FPR 9.28%) |
| accuracy | 98.76% |
| precision | 98.59% |
| alone caught | 27/27 |

Recall Wilson 95%: 99.39–100.0; FPR Wilson 95%: 4.96–16.70. At a 2% worst-domain budget the
cross-domain recall is 249/629 with 2 false alarms; the workspace fold is the weakest (0/240 in-sample
at the strict threshold). Per-suite benign score distributions are in `metrics.json`.

**Status:** PR #26 open on `rudratoshs/buried-injections`, awaiting merge. Not a public row yet.
On the authors' standard table a recomputed F1 99.29% would rank 1 of 11; do not cite as an actual
rank until merged. Training overlap not checked yet. Every answer: `answers.jsonl`.
