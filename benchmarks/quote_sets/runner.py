"""Runs a reader over the sets and writes <out>/<set>.jsonl, one line per question: id, golds, spans, unsure, rest (or error).
Resumable: answered questions are skipped; questions that failed (host down, timeout) are asked again. Ctrl-C stops after the documents in flight."""
from __future__ import annotations

import json
import signal
import sys
import time
from pathlib import Path

from . import datasets


def _keep_answered(path: Path) -> set[str]:
    """Ids already answered; rows with an error are dropped from the file so the next run asks them again."""
    if not path.exists():
        return set()
    rows = [json.loads(l) for l in open(path, encoding="utf-8")]
    ok = [r for r in rows if "error" not in r]
    if len(ok) < len(rows):
        tmp = path.with_suffix(".tmp")
        tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ok), encoding="utf-8")
        tmp.replace(path)
    return {r["id"] for r in ok}


def _documents(items: list[dict], size: int) -> list[list[dict]]:
    """Items in chunks of whole documents (about `size` questions each), so a document is read in one chunk."""
    by_doc: dict[str, list[dict]] = {}
    for it in items:
        by_doc.setdefault(it["state"], []).append(it)
    chunks, cur = [], []
    for group in by_doc.values():
        cur += group
        if len(cur) >= size:
            chunks.append(cur); cur = []
    return chunks + ([cur] if cur else [])


def run(reader, names: list[str], out: Path, limit: int = 0, chunk: int = 64) -> None:
    out.mkdir(parents=True, exist_ok=True)
    stop = {"v": False}
    signal.signal(signal.SIGINT, lambda *_: stop.__setitem__("v", True)); signal.signal(signal.SIGTERM, lambda *_: stop.__setitem__("v", True))
    for name in names:
        items, left = datasets.load(name, limit)
        (out / f"{name}.left_out.json").write_text(json.dumps(left, indent=1))
        path = out / f"{name}.jsonl"
        done = _keep_answered(path)
        todo = [it for it in items if it["id"] not in done]
        print(f"== {name}: {len(done)}/{len(items)} done, {len(todo)} to run" + (f"; left out by the loader: {left}" if left else ""), flush=True)
        t0, n = time.time(), len(done)
        with open(path, "a", encoding="utf-8") as f:
            for part in _documents(todo, chunk):
                for it, ans in zip(part, reader.answer(part)):
                    f.write(json.dumps({"id": it["id"], "lang": it["lang"], "golds": it["golds"], **ans}, ensure_ascii=False) + "\n")
                f.flush(); n += len(part)
                print(f"  {name} {n}/{len(items)}  {time.time() - t0:.0f}s", flush=True)
                if stop["v"]:
                    sys.exit(f"stopped at {name} {n}/{len(items)}; continue: the same command")
        print(f"== {name}: finished", flush=True)
