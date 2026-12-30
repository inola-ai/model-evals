"""A chat LLM as the reader of a run: any OpenAI-compatible API (POST <base>/chat/completions, key in OPENAI_API_KEY).

One request per document with up to `per_request` numbered questions. The model answers each with a verbatim quote, several quotes joined by
" || ", or UNANSWERABLE. A chat answer has no probability: a quote gets confidence 1; unsure is 1 for UNANSWERABLE and 0 otherwise.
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

SYSTEM = ("You answer questions about a document by quoting it. For each numbered question write one line: the question number, a tab, "
          "then the answer copied verbatim from the document - the shortest piece of the document that fully answers the question. "
          "If several separate pieces of the document together answer it (a list), give each piece, separated by ' || '. "
          "If the document does not answer the question, write UNANSWERABLE. Write only these lines, nothing else.")


def prompt(state: str, questions: list[str]) -> str:
    return "Document:\n" + state + "\n\nQuestions:\n" + "\n".join(f"{n}. {q}" for n, q in enumerate(questions, 1))


def parse(text: str, keys: list[str]) -> dict:
    """The numbered lines of an answer -> {key: answer}; a question without a line is an error."""
    lines = {}
    for line in text.splitlines():
        num, sep, ans = line.strip().partition("\t")
        if not sep:
            num, sep, ans = line.strip().partition(". ")
        if num.strip().rstrip(".").isdigit():
            lines[int(num.strip().rstrip("."))] = ans.strip()
    if not lines:      # a bare answer without numbers: taken in order when the count matches
        bare = [x.strip() for x in text.splitlines() if x.strip()]
        lines = dict(enumerate(bare, 1)) if len(bare) == len(keys) else {}
    out = {}
    for n, key in enumerate(keys, 1):
        a = lines.get(n)
        if a is None:
            continue
        none = not a or a.upper().strip(" .") == "UNANSWERABLE"
        out[key] = {"spans": [] if none else [{"text": t.strip(), "confidence": 1.0} for t in a.split("||") if t.strip()],
                    "unsure": float(none), "rest": None}
    return out


class ChatReader(HostReader):
    def __init__(self, base: str, model: str, usage: Path, effort: str = "", max_tokens: int = 0, **kw):
        super().__init__(base, **kw)
        self.model, self.usage, self.effort, self.max_tokens = model, usage, effort, max_tokens
        self.key, self.lock = os.environ["OPENAI_API_KEY"], threading.Lock()

    def describe(self) -> str:
        return f"{self.base}/chat/completions, {self.model}" + (f", reasoning effort {self.effort}" if self.effort else "")

    def _post(self, state: str, questions: dict) -> dict:
        body = {"model": self.model, "messages": [{"role": "system", "content": SYSTEM},
                                                  {"role": "user", "content": prompt(state, list(questions.values()))}]}
        if self.effort:
            body["reasoning_effort"] = self.effort
        if self.max_tokens:
            body["max_completion_tokens"] = self.max_tokens
        last = ""
        for attempt in range(8):
            req = urllib.request.Request(self.base + "/chat/completions", data=json.dumps(body).encode(), method="POST",
                                         headers={"Content-Type": "application/json", "Authorization": f"Bearer {self.key}"})
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    d = json.loads(r.read())
            except urllib.error.HTTPError as e:
                last = f"{e.code} {e.read()[:300].decode('utf-8', 'replace')}"
                if e.code != 429 and e.code < 500:
                    return {"error": last}
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                last = f"{type(e).__name__}: {e}"
            else:
                with self.lock, open(self.usage, "a") as f:
                    f.write(json.dumps({"questions": len(questions), **(d.get("usage") or {})}) + "\n")
                return {"answers": parse(d["choices"][0]["message"]["content"] or "", list(questions))}
            time.sleep(min(60, 5 * (attempt + 1)))
        return {"error": last}
