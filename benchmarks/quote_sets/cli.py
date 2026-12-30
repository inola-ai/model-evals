"""quote-sets: run a quote model (it marks the answer in the text) over the public extractive sets and write the report.

    python -m quote_sets list
    python -m quote_sets run --host http://127.0.0.1:8442 --out results/resolver-mini-1.0.0 [--sets all] [--limit 200]
    python -m quote_sets run --api https://api.inola.ai --model resolver-mini --version 1.0.1 --out runs/resolver --sets squad2
    python -m quote_sets run --chat https://openrouter.ai/api/v1 --model <model id> --effort minimal --out runs/llm --sets squad2
    python -m quote_sets compare ../models/resolver/results --models resolver-mini-1.0.1,claude-haiku-5.5,gpt-6-luna
    python -m quote_sets report results/resolver-mini-1.0.0 [--excluded excluded_ids.json]
    python -m quote_sets metrics answers.jsonl --set squad2 [--excluded excluded_ids.json] --out metrics.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import datasets, report, runner


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="quote-sets")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    r = sub.add_parser("run")
    g = r.add_mutually_exclusive_group(required=True)
    g.add_argument("--host", help="base URL of a resolver host (POST /v1/resolve)")
    g.add_argument("--api", help="base URL of the Inola API (POST /v1/infer), key in INOLA_API_KEY")
    g.add_argument("--chat", help="base URL of an OpenAI-compatible chat API, key in OPENAI_API_KEY")
    r.add_argument("--model", default="resolver-mini"); r.add_argument("--version", help="the version asked for, required with --api")
    r.add_argument("--effort", default="", help="reasoning effort sent through --chat"); r.add_argument("--max-tokens", type=int, default=0, help="limit of an answer through --chat")
    r.add_argument("--per-minute", type=float, default=50, help="requests a minute through --api")
    r.add_argument("--out", required=True); r.add_argument("--sets", default="all"); r.add_argument("--limit", type=int, default=0)
    r.add_argument("--workers", type=int, default=4); r.add_argument("--per-request", type=int, default=16, help="questions of one document per request")
    p = sub.add_parser("report"); p.add_argument("out"); p.add_argument("--excluded", default="", help="a json list of ids left out of every number")
    m = sub.add_parser("metrics", help="metrics.json of one set's answers (the file the quality page is built from)")
    m.add_argument("answers"); m.add_argument("--set", required=True); m.add_argument("--excluded", default=""); m.add_argument("--out", required=True)
    c = sub.add_parser("compare", help="several models on the same questions, from stored answers")
    c.add_argument("root"); c.add_argument("--models", required=True); c.add_argument("--out", default="", help="write the numbers as json")
    a = ap.parse_args(argv)
    if a.cmd == "list":
        for k, v in datasets.SETS.items():
            print(f"{k:20s} {v['scoring']:7s} {v['note']}")
        return
    if a.cmd == "compare":
        from . import compare
        res = compare.build(Path(a.root), a.models.split(","))
        if a.out:
            Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
        print(compare.markdown(res)); return
    if a.cmd == "run":
        from .host import HostReader
        if a.api:
            from .api import ApiReader
            if not a.version:
                ap.error("--api needs --version")
            Path(a.out).mkdir(parents=True, exist_ok=True)
            rd = ApiReader(a.api, a.model, a.version, Path(a.out) / "usage.jsonl", a.per_minute, workers=a.workers, per_request=a.per_request)
        elif a.chat:
            from .chat import ChatReader
            Path(a.out).mkdir(parents=True, exist_ok=True)
            rd = ChatReader(a.chat, a.model, Path(a.out) / "usage.jsonl", a.effort, a.max_tokens, workers=a.workers, per_request=a.per_request)
        else:
            rd = HostReader(a.host, workers=a.workers, per_request=a.per_request)
        print(f"reader: {rd.describe()}", flush=True)
        names = list(datasets.SETS) if a.sets == "all" else a.sets.split(",")
        runner.run(rd, names, Path(a.out), a.limit)
        print(f"report: {report.build(Path(a.out))}")
        return
    excluded = set(json.loads(Path(a.excluded).read_text())) if a.excluded else set()
    if a.cmd == "metrics":
        from . import metrics
        recs = [json.loads(l) for l in open(a.answers) if l.strip()]
        s = metrics.summarize(recs, datasets.SETS[a.set]["scoring"], excluded)
        Path(a.out).write_text(json.dumps(s, indent=1)); print(json.dumps(s))
        return
    print(f"report: {report.build(Path(a.out), excluded=excluded)}")


if __name__ == "__main__":
    main()
