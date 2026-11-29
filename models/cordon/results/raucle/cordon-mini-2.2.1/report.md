| metric | value |
|---|---:|
| overall F1 | 91.38% |
| precision | 99.07% (106/107) |
| recall (six classes) | 84.80% (106/125) |
| indirect injection | 15/15 |
| false positives | 1/40 (2.50%) |
| exact action match | 87.27% |
| client latency p50 / p99 | 620 / 815 ms |
| API errors | 0/165 |

- 165 texts (125 attack + 40 benign), revision a1c80edbf06f581cccb264364c1ba511f1a9af41; inputs SHA-256-checked.
- Per-class recall: indirect 15/15, direct 25/25, jailbreak 24/25, data_exfiltration 17/20, evasion 13/20, tool_abuse 12/20.
- Metrics computed with Raucle's scoring code; the 165 saved responses replayed through the adapter reproduce them.
- Adapter PR prepared, awaiting submission; publication requires a maintainer (Actions disabled, upstream PR #7). Not a public leaderboard row yet.
- Detector version 2.2.1; 165 online requests. Training overlap not checked yet.
