"""<out>/<set>.jsonl -> summary.json and REPORT.md (excluded ids, if given, are left out of every number)."""
from __future__ import annotations

import json
from pathlib import Path

from . import datasets, metrics


def _f(x) -> str:
    return "-" if x is None else f"{x:.3f}"


def build(out: Path, title: str = "", excluded: set[str] = frozenset()) -> Path:
    summary = {}
    lines = [f"# {title or out.name}", "",
             "| set | questions | errors | answers: EM | F1 | span F1 | no answer: unsure AUC | official EM | official F1 |",
             "|---|---|---|---|---|---|---|---|---|"]
    for p in sorted(out.glob("*.jsonl")):
        if p.stem not in datasets.SETS:
            continue
        s = metrics.summarize([json.loads(l) for l in open(p)], datasets.SETS[p.stem]["scoring"], excluded)
        summary[p.stem] = s
        a, o = s["answers"], s.get("official", {})
        lines.append(f"| {p.stem} | {s['questions']} | {s['errors']} | {_f(a.get('exact'))} | {_f(a.get('f1'))} | {_f(a.get('span_f1'))} | "
                     f"{_f(s.get('no_answer', {}).get('unsure_auc'))} | {_f(o.get('exact'))} | {_f(o.get('f1'))} |")
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    (out / "REPORT.md").write_text("\n".join(lines) + "\n")
    return out / "REPORT.md"
