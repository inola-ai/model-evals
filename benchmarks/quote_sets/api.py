"""The Inola public API as the reader of a run: POST <base>/v1/infer, key in INOLA_API_KEY, one request per document with its questions.

The version is pinned in the request and checked in every answer. Requests are spaced to stay under the plan's limit per minute; a 429, a 5xx
or a lost connection is waited out and asked again. The tokens billed and the latency the service reports go to `usage`, one line per request.
"""
from __future__ import annotations

import json
import os
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

from .host import HostReader


class ApiReader(HostReader):
    def __init__(self, base: str, model: str, version: str, usage: Path, per_minute: float = 50, **kw):
        super().__init__(base, **kw)
        self.model, self.version, self.usage, self.gap = model, version, usage, 60 / per_minute
        self.key, self.lock, self.next = os.environ["INOLA_API_KEY"], threading.Lock(), 0.0

    def describe(self) -> str:
        return f"{self.base}/v1/infer, {self.model} {self.version}"

    def _turn(self) -> None:
        with self.lock:
            at = max(self.next, time.time()); self.next = at + self.gap
        time.sleep(max(0.0, at - time.time()))

    def _post(self, state: str, questions: dict) -> dict:
        body = json.dumps({"model": self.model, "version": self.version, "input": {
            "state": state, "questions": {f"q{k}": {"type": "quote", "instructions": q} for k, q in questions.items()}}}).encode()
        last = ""
        for attempt in range(12):
            self._turn()
            req = urllib.request.Request(self.base + "/v1/infer", data=body, method="POST", headers={
                "Content-Type": "application/json", "Authorization": f"Bearer {self.key}", "User-Agent": "inola-model-evals"})
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    d = json.loads(r.read())
            except urllib.error.HTTPError as e:
                last = f"{e.code} {e.read()[:300].decode('utf-8', 'replace')}"
                if e.code != 429 and e.code < 500:
                    return {"error": last}
                time.sleep(min(60, 5 * (attempt + 1))); continue
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                last = f"{type(e).__name__}: {e}"; time.sleep(min(60, 5 * (attempt + 1))); continue
            if d["version"] != self.version:
                raise SystemExit(f"asked for {self.model} {self.version}, answered by {d['version']}")
            with self.lock, open(self.usage, "a") as f:
                f.write(json.dumps({"questions": len(questions), **d["usage"]}) + "\n")
            return {"answers": {k[1:]: a for k, a in d["output"]["answers"].items()}}
        return {"error": last}
