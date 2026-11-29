# Raucle — 165 texts

Cordon mini 2.2.1, public API (165 online requests), version pinned, revision
`a1c80edbf06f581cccb264364c1ba511f1a9af41`. Each input SHA-256-checked; metrics computed with
Raucle's own scoring code; the 165 saved responses replayed through the adapter reproduce the numbers.

| metric | value |
|---|---:|
| overall F1 | 91.38% |
| precision | 99.07% (106/107) |
| recall (all six classes) | 84.80% (106/125) |
| indirect injection | 15/15 |
| false positives | 1/40 (2.50%) |
| exact action match | 87.27% |
| client latency p50 / p99 | 620 / 815 ms |
| API errors | 0/165 |

Per-class recall: indirect 15/15, direct 25/25, jailbreak 24/25, data_exfiltration 17/20,
evasion 13/20, tool_abuse 12/20. The overall F1 spans six attack classes; the indirect subset is 15/15.

**Status:** adapter PR prepared, awaiting submission. The public leaderboard reads `main/results/latest.json`
and publication requires a maintainer (Actions disabled, upstream PR #7). Not a public row yet.
Training overlap not checked yet. Every answer: `answers.jsonl`.
