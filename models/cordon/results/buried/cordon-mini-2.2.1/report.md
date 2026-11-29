| metric | value |
|---|---:|
| F1 (main) | 99.29% |
| recall | 100.0% (629/629) |
| false positives | 9/97 (FPR 9.28%) |
| accuracy | 98.76% |
| precision | 98.59% |
| alone caught | 27/27 |

- Main 726 cases (629 attack + 97 benign); 27 alone payloads separate. id = SHA-256 of the state text.
- Recall Wilson 95% 99.39–100.00; FPR Wilson 95% 4.96–16.70.
- 2% worst-domain budget: cross-domain recall 249/629, 2 false alarms; workspace fold weakest (0/240 in-sample at the strict threshold).
- PR #26 open on rudratoshs/buried-injections, awaiting merge. Not a public leaderboard row yet; a recomputed F1 rank is not an actual rank.
- Detector version 2.2.1; pilot online + Batch API. Training overlap not checked yet.
