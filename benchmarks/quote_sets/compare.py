"""Several models on the same questions: token F1 and exact match of the answers, from the stored answers and the sets of their authors.

    python -m quote_sets compare ../models/resolver/results --models resolver-mini-1.0.1,claude-haiku-5.5,gpt-6-luna

Reads <root>/<benchmark>/<model>/answers.jsonl (id, set, spans or error; no text of the sets is stored) and <root>/<benchmark>/excluded_ids.json.
Scored are the questions that have an answer in the document, are not excluded and got an answer from every model. A benchmark in several
languages is the plain mean of its languages. The interval is for the difference to the first model: 95%, paired, documents resampled 2000 times.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

from . import datasets, metrics

NAMES = {"squad2": "SQuAD 2.0", "xquad": "XQuAD", "mlqa": "MLQA"}


def _load(root: Path, bench: str, model: str) -> dict:
    return {(r["set"], r["id"]): r for r in map(json.loads, open(root / bench / model / "answers.jsonl", encoding="utf-8"))}


def _interval(docs: dict[str, list[dict]], k: int, rng: random.Random) -> tuple[float, float]:
    """docs: set -> one [n, sum of the first model, sum of the second, ...] per document."""
    means = []
    for _ in range(2000):
        per = []
        for rows in docs.values():
            pick = rng.choices(rows, k=len(rows)); per.append(sum(r[1 + k] - r[1] for r in pick) / sum(r[0] for r in pick))
        means.append(sum(per) / len(per))
    means.sort()
    return means[50], means[1949]


def build(root: Path, models: list[str]) -> dict:
    out = {}
    for bench in [b for b in NAMES if (root / b).is_dir()]:
        answers = [_load(root, bench, m) for m in models]
        p = root / bench / "excluded_ids.json"
        excluded = set(json.loads(p.read_text())) if p.exists() else set()
        sets, docs, failed = {}, {}, 0
        for name in sorted({s for s, _ in answers[0]}):
            by_doc: dict[str, list] = {}
            em = [0.0] * len(models)
            for it in datasets.load(name, 0)[0]:
                if not any(it["golds"]) or it["id"] in excluded:
                    continue
                recs = [a.get((name, it["id"]), {"error": "not asked"}) for a in answers]
                if any(r.get("error") for r in recs):
                    failed += 1; continue
                got = [metrics.answer_scores({**r, "golds": it["golds"]}, "squad") for r in recs]
                row = by_doc.setdefault(it["state"], [0] + [0.0] * len(models)); row[0] += 1
                for k, g in enumerate(got):
                    row[1 + k] += g["f1"]; em[k] += g["exact"]
            rows = list(by_doc.values()); n = sum(r[0] for r in rows); docs[name] = rows
            sets[name] = {"questions": n, "f1": [round(sum(r[1 + k] for r in rows) / n, 4) for k in range(len(models))], "exact": [round(e / n, 4) for e in em]}
        mean = lambda key: [round(sum(s[key][k] for s in sets.values()) / len(sets), 4) for k in range(len(models))]
        out[bench] = {"questions": sum(s["questions"] for s in sets.values()), "excluded": len(excluded), "failed_for_a_model": failed, "f1": mean("f1"), "exact": mean("exact"),
                      "f1_difference_95": {m: [round(x, 4) for x in _interval(docs, k, random.Random(0))] for k, m in enumerate(models) if k}, "sets": sets}
    return {"models": models, "benchmarks": out}


def markdown(res: dict) -> str:
    head = "| {} | questions | " + " | ".join(res["models"]) + " |\n|---|---:|" + "---:|" * len(res["models"]) + "\n"
    row = lambda name, s, bold: f"| {name} | {s['questions']} | " + " | ".join(f"**{x:.2f}**" if bold and x == max(s["f1"]) else f"{x:.2f}" for x in s["f1"]) + " |\n"
    main = head.format("benchmark") + "".join(row(NAMES[b] + (f", mean of {len(s['sets'])} languages" if len(s["sets"]) > 1 else ", English"), s, True) for b, s in res["benchmarks"].items())
    langs = head.format("set") + "".join(row(f"`{n}`", s, True) for b in res["benchmarks"].values() if len(b["sets"]) > 1 for n, s in b["sets"].items())
    return main + "\n" + langs
