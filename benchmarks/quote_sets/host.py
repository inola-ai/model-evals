"""A resolver host as the reader of a run: POST <base>/v1/resolve, one request per document with up to `per_request` of its questions
(the host reads the document once and asks every question over it). Requests run in parallel threads; a question the host refuses
(a document longer than it reads, a bad request) becomes the item's error, and the run goes on.

    request   {"state": document, "questions": {"<id>": {"type": "quote", "instructions": question}, ...}}
    answer    {"answers": {"<id>": {"spans": [{"text", "start", "end", "confidence"}], "unsure": P, "rest": R}}, "usage": {...}}
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor


class HostReader:
    def __init__(self, base: str, workers: int = 4, per_request: int = 16, timeout: float = 900):
        self.base, self.workers, self.per_request, self.timeout = base.rstrip("/"), workers, per_request, timeout

    def describe(self) -> str:
        return f"resolver host {self.base}/v1/resolve"

    def _post(self, state: str, questions: dict) -> dict:
        body = json.dumps({"state": state, "questions": {k: {"type": "quote", "instructions": q} for k, q in questions.items()}}).encode()
        req = urllib.request.Request(self.base + "/v1/resolve", data=body, method="POST", headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            try:
                err = json.loads(e.read()).get("error", {})
            except ValueError:
                err = {}
            return {"error": f"{e.code} {err.get('code', '')}: {err.get('message', '')}".strip()}
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            return {"error": f"{type(e).__name__}: {e}"}

    def answer(self, items: list[dict]) -> list[dict]:
        """items of one or more documents -> one answer per item, in order: {"spans", "unsure", "rest"} or {"error"}."""
        groups: dict[str, list[int]] = {}
        for i, it in enumerate(items):
            groups.setdefault(it["state"], []).append(i)
        calls = [(state, idx[k:k + self.per_request]) for state, idx in groups.items() for k in range(0, len(idx), self.per_request)]
        out: list[dict | None] = [None] * len(items)

        def one(call):
            state, idx = call
            got = self._post(state, {str(i): items[i]["question"] for i in idx})
            for i in idx:
                a = got.get("answers", {}).get(str(i)) if "error" not in got else None
                out[i] = {"error": got.get("error", "no answer for this question")} if a is None else \
                         {"spans": a["spans"], "unsure": a["unsure"], "rest": a.get("rest")}

        with ThreadPoolExecutor(self.workers) as ex:
            list(ex.map(one, calls))
        return out
