"""The public extractive question-answering sets, each turned into one item shape:

    {"id", "dataset", "state": the document, "question", "golds": [[span, ...], ...], "lang"}

`golds` are the alternatives the authors accept (one per annotator or per listed answer); each alternative is a list of spans of the
document, and an empty list means the text has no answer. Documents, questions and answers go as the authors give them: nothing is
rewritten. A question whose answer is not a span of its document (yes/no, a number to compute, free form) is left out, and each loader
counts what it leaves out and why (`left_out`).

Every set is scored by one of three rules (metrics.py): `squad` (one answer, the best alternative), `spans` (a set of spans), `qasper`.
"""
from __future__ import annotations

import collections
import json

from .sources import fetch

SETS = {
    "squad2": {"scoring": "squad", "note": "SQuAD 2.0, dev: 11,873 questions, half without an answer (CC BY-SA 4.0)"},
    "multispanqa": {"scoring": "spans", "note": "MultiSpanQA, validation: answers of several spans (CC BY-SA 4.0)"},
    "multispanqa_expand": {"scoring": "spans", "note": "MultiSpanQA expanded, validation: single, multi-span and unanswerable questions"},
    "qasper": {"scoring": "qasper", "note": "Qasper v0.3, test: questions on full NLP papers; extractive and unanswerable ones (CC BY 4.0)"},
    "cuad": {"scoring": "spans", "note": "CUAD v1, test: 41 clause categories asked of 102 contracts; every marked clause is a span (CC BY 4.0)"},
    "quoref": {"scoring": "spans", "note": "Quoref, dev: questions that need coreference resolution (CC BY 4.0)"},
    "drop_spans": {"scoring": "spans", "note": "DROP, dev: the questions answered by spans of the passage (CC BY-SA 4.0)"},
    "hotpotqa": {"scoring": "squad", "note": "HotpotQA distractor, validation: two-hop questions over ten paragraphs (CC BY-SA 4.0)"},
    "tydi_goldp": {"scoring": "squad", "note": "TyDi QA GoldP, validation: 9 languages, the gold passage given (Apache-2.0)"},
    **{f"xquad_{l}": {"scoring": "squad", "note": f"XQuAD, {l}: 1190 SQuAD questions translated by professionals (CC BY-SA 4.0)"}
       for l in "ar de el en es hi ro ru th tr vi zh".split()},
    **{f"mlqa_{l}": {"scoring": "squad", "note": f"MLQA, dev, context and question in {l} (CC BY-SA 3.0)"} for l in "ar de en es hi vi zh".split()},
}


def _json(name: str):
    with open(fetch(name), encoding="utf-8") as f:
        return json.load(f)


def _rows(name: str) -> list[dict]:
    import pyarrow.parquet as pq
    return pq.read_table(fetch(name)).to_pylist()


def _unique(xs) -> list:
    return list(dict.fromkeys(x for x in xs if x))


def _squad_format(name: str, data_name: str, lang: str = "en", several: bool = False):
    """SQuAD-format files (SQuAD 2.0, XQuAD, MLQA, CUAD). One alternative per distinct annotator answer; with `several` (CUAD) all the
    marked spans of a question are one answer of several spans. No answer (is_impossible or none given) -> [[]]."""
    items, left = [], collections.Counter()
    for art in _json(data_name)["data"]:
        for p in art["paragraphs"]:
            doc = p["context"]
            for qa in p["qas"]:
                answers = _unique(a["text"] for a in qa.get("answers", []))
                if qa.get("is_impossible") or not answers:
                    golds = [[]]
                else:
                    answers = [a for a in answers if a in doc]
                    if not answers:
                        left["answer not in the document"] += 1
                        continue
                    golds = [answers] if several else [[a] for a in answers]
                items.append({"id": f"{name}-{qa['id']}", "dataset": name, "state": doc, "question": qa["question"], "golds": golds, "lang": lang})
    return items, left


def squad2():
    return _squad_format("squad2", "squad2")


def cuad():
    return _squad_format("cuad", "cuad", several=True)


def quoref():
    items, left = [], collections.Counter()
    for art in _json("quoref")["data"]:
        for p in art["paragraphs"]:
            doc = p["context"]
            for qa in p["qas"]:
                spans = [a for a in _unique(a["text"] for a in qa["answers"]) if a in doc]
                if not spans:
                    left["answer not in the document"] += 1
                    continue
                items.append({"id": f"quoref-{qa['id']}", "dataset": "quoref", "state": doc, "question": qa["question"], "golds": [spans], "lang": "en"})
    return items, left


def _multispanqa(name: str):
    """BIO labels over the authors' tokens; the document and the spans are those tokens joined by spaces, as distributed."""
    items = []
    for x in _json(name)["data"]:
        spans, cur = [], []
        for token, label in zip(x["context"], x["label"]):
            if label == "B" or (label == "O" and cur):
                if cur:
                    spans.append(" ".join(cur))
                cur = [token] if label == "B" else []
            elif label == "I" and cur:
                cur.append(token)
        if cur:
            spans.append(" ".join(cur))
        items.append({"id": f"{name}-{x['id']}", "dataset": name, "state": " ".join(x["context"]), "question": " ".join(x["question"]),
                      "golds": [_unique(spans)], "lang": "en"})
    return items, collections.Counter()


def qasper():
    """One alternative per annotator: its extractive spans, or [] when it marked the question unanswerable. A question is kept when every
    annotator answered with spans or as unanswerable. The document: title, abstract and every section heading and paragraph."""
    items, left = [], collections.Counter()
    for pid, paper in _json("qasper").items():
        parts = [paper["title"], "Abstract", paper["abstract"]]
        for s in paper["full_text"]:
            parts += [s["section_name"] or ""] + s["paragraphs"]
        doc = "\n\n".join(x for x in parts if x)
        for qa in paper["qas"]:
            golds = []
            for a in (x["answer"] for x in qa["answers"]):
                spans = _unique(s.strip() for s in a["extractive_spans"])
                if a["unanswerable"]:
                    golds.append([])
                elif spans and all(s in doc for s in spans):
                    golds.append(spans)
                else:
                    golds = None
                    break
            if not golds:
                left["yes/no, free-form or not a span of the paper"] += 1
                continue
            items.append({"id": f"qasper-{qa['question_id']}", "dataset": "qasper", "state": doc, "question": qa["question"], "golds": golds, "lang": "en"})
    return items, left


def drop_spans():
    """The questions whose every accepted answer is a set of spans of the passage (numbers and dates are computed, not quoted)."""
    items, left = [], collections.Counter()
    for pid, p in _json("drop").items():
        doc = p["passage"]
        for qa in p["qa_pairs"]:
            golds = []
            for a in [qa["answer"]] + qa.get("validated_answers", []):
                spans = a.get("spans") or []
                if not spans or a.get("number") or not all(s in doc for s in spans):
                    golds = None
                    break
                if spans not in golds:
                    golds.append(spans)
            if not golds:
                left["a number or date, or a span not verbatim"] += 1
                continue
            items.append({"id": f"drop-{qa['query_id']}", "dataset": "drop_spans", "state": doc, "question": qa["question"], "golds": golds, "lang": "en"})
    return items, left


def hotpotqa():
    items, left = [], collections.Counter()
    for r in _rows("hotpotqa"):
        c = r["context"]
        doc = "\n\n".join(title + "\n" + "".join(sents) for title, sents in zip(c["title"], c["sentences"]))
        if r["answer"] in ("yes", "no"):
            left["yes/no answer"] += 1
        elif r["answer"] not in doc:
            left["answer not in the document"] += 1
        else:
            items.append({"id": f"hotpotqa-{r['id']}", "dataset": "hotpotqa", "state": doc, "question": r["question"], "golds": [[r["answer"]]], "lang": "en"})
    return items, left


def tydi_goldp():
    items, left = [], collections.Counter()
    for r in _rows("tydi_goldp"):
        answers = [a for a in _unique(r["answers"]["text"]) if a in r["context"]]
        if not answers:
            left["answer not in the document"] += 1
            continue
        items.append({"id": f"tydi-{r['id']}", "dataset": "tydi_goldp", "state": r["context"], "question": r["question"],
                      "golds": [[a] for a in answers], "lang": r["id"].split("-")[0]})
    return items, left


LOADERS = {
    "squad2": squad2, "multispanqa": lambda: _multispanqa("multispanqa"), "multispanqa_expand": lambda: _multispanqa("multispanqa_expand"),
    "qasper": qasper, "cuad": cuad, "quoref": quoref, "drop_spans": drop_spans, "hotpotqa": hotpotqa, "tydi_goldp": tydi_goldp,
    **{n: (lambda n=n: _squad_format(n, n, lang=n.split("_")[1])) for n in SETS if n.startswith(("xquad_", "mlqa_"))},
}


def load(name: str, limit: int = 0) -> tuple[list[dict], dict]:
    """(items, left_out counts). limit > 0: a seeded random sample of that many items (the same on every run)."""
    if name not in LOADERS:
        raise KeyError(f"unknown set {name!r}; known: {', '.join(LOADERS)}")
    items, left = LOADERS[name]()
    if limit and limit < len(items):
        import random
        items = random.Random(0).sample(items, limit)
    return items, dict(left)
