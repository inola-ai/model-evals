"""Scoring of quote answers. The model marks spans of the document, each with its own confidence, and says apart how likely it is that the
text holds no answer (`unsure`). The two are scored apart:

answers — on the questions that have an answer, the spans the model marks:
  squad   the most confident span against every alternative: exact match and token F1 after SQuAD normalisation, the best alternative
  spans   the spans of confidence >= 0.5 (at least the most confident one) as a set: exact-set match, span F1 (a predicted span counts when it
          equals a gold one after normalisation) and token F1 (bags of tokens), the best alternative
  qasper  the spans of confidence >= 0.5 joined by spaces, token F1 against every annotator, the best one (as Qasper's own evaluator)
no answer — on the sets with unanswerable questions, AUC of `unsure` (the questions without an answer against those with one)
the benchmark's own score — where the set defines one over both kinds: SQuAD 2.0 EM / F1 and Qasper answer F1, with the question
  answered "no answer" when unsure >= 0.5

A question the reader could not ask (an error) counts as wrong in every number; how many there were is reported.
"""
from __future__ import annotations

import collections
import re
import string

THRESHOLD = 0.5
_ARTICLES = re.compile(r"\b(a|an|the)\b", re.UNICODE)
_PUNCT = set(string.punctuation)


def normalize(s: str) -> str:
    """SQuAD's normalisation: lower case, no punctuation, no English articles, single spaces."""
    s = "".join(ch for ch in s.lower() if ch not in _PUNCT)
    return " ".join(_ARTICLES.sub(" ", s).split())


def token_f1(pred: str, gold: str) -> float:
    p, g = normalize(pred).split(), normalize(gold).split()
    if not p or not g:
        return float(p == g)
    common = sum((collections.Counter(p) & collections.Counter(g)).values())
    if not common:
        return 0.0
    prec, rec = common / len(p), common / len(g)
    return 2 * prec * rec / (prec + rec)


def exact(pred: str, gold: str) -> float:
    return float(normalize(pred) == normalize(gold))


def best_span(spans: list[dict]) -> str:
    return max(spans, key=lambda s: s["confidence"])["text"] if spans else ""


def span_set(spans: list[dict]) -> list[str]:
    """Spans of confidence >= THRESHOLD in document order, at least the most confident one; equal texts once."""
    keep = [s["text"] for s in spans if s["confidence"] >= THRESHOLD] or ([best_span(spans)] if spans else [])
    return list(dict.fromkeys(keep))


def set_scores(pred: list[str], gold: list[str]) -> dict:
    """exact-set match, span F1 (normalised spans), token F1 (the bags of all tokens)."""
    p, g = {normalize(x) for x in pred}, {normalize(x) for x in gold}
    hit = len(p & g)
    span_f1 = 0.0 if not hit else 2 * hit / (len(p) + len(g))
    return {"exact": float(p == g), "span_f1": span_f1, "f1": token_f1(" ".join(pred), " ".join(gold))}


def auc(pos: list[float], neg: list[float]) -> float | None:
    """P(score of a positive > score of a negative), ties half (Mann-Whitney)."""
    if not pos or not neg:
        return None
    ranked = sorted([(x, 1) for x in pos] + [(x, 0) for x in neg])
    rank_sum, i = 0.0, 0
    while i < len(ranked):
        j = i
        while j < len(ranked) and ranked[j][0] == ranked[i][0]:
            j += 1
        rank_sum += (i + j + 1) / 2 * sum(lab for _, lab in ranked[i:j])
        i = j
    return (rank_sum - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def answer_scores(rec: dict, scoring: str) -> dict:
    """Scores of one answerable question against its best alternative (an error or no span: zeros)."""
    golds = [g for g in rec["golds"] if g]
    spans = [] if rec.get("error") else rec["spans"]
    if scoring == "squad":
        pred = best_span(spans)
        return {"exact": max(exact(pred, g[0]) for g in golds), "f1": max(token_f1(pred, g[0]) for g in golds)}
    if scoring == "qasper":
        pred = " ".join(span_set(spans))
        return {"f1": max(token_f1(pred, " ".join(g)) for g in golds)}
    pred = span_set(spans)
    per = [set_scores(pred, g) for g in golds]
    return {k: max(x[k] for x in per) for k in per[0]}


def official(rec: dict, scoring: str) -> dict:
    """SQuAD 2.0 and Qasper: one score over both kinds, "no answer" when unsure >= THRESHOLD; an unanswerable gold is the empty answer."""
    no = rec.get("error") is None and rec["unsure"] >= THRESHOLD
    if scoring == "qasper":
        pred = "Unanswerable" if no else ("" if rec.get("error") else " ".join(span_set(rec["spans"])))
        return {"f1": max(token_f1(pred, " ".join(g) if g else "Unanswerable") for g in rec["golds"])}
    pred = "" if no or rec.get("error") else best_span(rec["spans"])
    return {"exact": max(exact(pred, g[0] if g else "") for g in rec["golds"]), "f1": max(token_f1(pred, g[0] if g else "") for g in rec["golds"])}


def _mean(xs: list[dict]) -> dict:
    return {k: round(sum(x[k] for x in xs) / len(xs), 4) for k in xs[0]} if xs else {}


def summarize(recs: list[dict], scoring: str, excluded: set[str] = frozenset()) -> dict:
    keep = [r for r in recs if r["id"] not in excluded]
    answerable = [r for r in keep if any(r["golds"])]
    no_answer = [r for r in keep if not any(r["golds"])]
    out = {"questions": len(keep), "left_out": len(recs) - len(keep), "errors": sum(1 for r in keep if r.get("error")),
           "answers": {"questions": len(answerable), **_mean([answer_scores(r, scoring) for r in answerable])}}
    if no_answer:
        asked = [r for r in keep if not r.get("error")]
        a = auc([r["unsure"] for r in asked if not any(r["golds"])], [r["unsure"] for r in asked if any(r["golds"])])
        out["no_answer"] = {"questions": len(no_answer), "unsure_auc": round(a, 4) if a is not None else None}
    if scoring in ("qasper",) or (scoring == "squad" and no_answer):
        out["official"] = _mean([official(r, scoring) for r in keep])
    return out
