# Leaderboard runs (BrowseSafe++, buried-injections, Raucle)

Evidence for the three external leaderboard submissions lives in
`models/cordon/results/{browsesafe,buried,raucle}/cordon-mini-2.2.1/`
(answers.jsonl, metrics.json, run.json, report.md).

Repo rule: no benchmark data is stored here. Each set is loaded from its authors:
- BrowseSafe++: `perplexity-ai/BrowseSafe++` @ 7674843074bf3b36c0a0209dfd06e03cf47743dd (markdown test).
- buried-injections: `rudratoshs/buried-injections` (AgentDojo standard + alone).
- Raucle: `epic28-ltd/raucle-bench` @ a1c80edbf06f581cccb264364c1ba511f1a9af41.

Self-contained loaders (fetch from authors + recompute) are a follow-up. The run scripts that
produced these answers are referenced in each `run.json` (`command`, `harness`); they currently
depend on local helper modules and the upstream clones. Until the loaders are ported, reproduction
uses those scripts plus the upstream data at the pinned revisions.

Publication status (2026-11-29): none of the three is a public leaderboard row yet —
BrowseSafe++ private score (public submission planned 4 Dec), buried-injections PR #26 open,
Raucle adapter PR prepared. The reports state this explicitly; do not cite hypothetical ranks as actual.
