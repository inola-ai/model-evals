"""quote_sets: the scoring rules on hand-made answers, and the host reader against a local stand-in (no network)."""
import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

from quote_sets import compare, metrics as M
from quote_sets.chat import parse
from quote_sets.host import HostReader


def span(text, c):
    return {"text": text, "start": 0, "end": len(text), "confidence": c}


class Scoring(unittest.TestCase):
    def test_normalisation_is_squad(self):
        self.assertEqual(M.normalize("The  Eiffel-Tower!"), "eiffeltower")
        self.assertEqual(M.exact("an apple", "Apple."), 1.0)
        self.assertAlmostEqual(M.token_f1("red big apple", "big apple"), 0.8)

    def test_squad_takes_the_most_confident_span_and_the_best_alternative(self):
        rec = {"golds": [["Paris"], ["Paris, France"]], "spans": [span("France", 0.3), span("Paris", 0.6)], "unsure": 0.1}
        self.assertEqual(M.answer_scores(rec, "squad"), {"exact": 1.0, "f1": 1.0})

    def test_spans_keep_the_confident_set_and_at_least_one(self):
        self.assertEqual(M.span_set([span("a", 0.2), span("b", 0.4)]), ["b"])
        self.assertEqual(M.span_set([span("a", 0.9), span("b", 0.4), span("c", 0.7), span("a", 0.6)]), ["a", "c"])
        rec = {"golds": [["Anna", "Ben"]], "spans": [span("Anna", 0.9), span("Carl", 0.6)], "unsure": 0.0}
        s = M.answer_scores(rec, "spans")
        self.assertEqual((s["exact"], s["span_f1"]), (0.0, 0.5))

    def test_an_error_is_wrong(self):
        self.assertEqual(M.answer_scores({"golds": [["x"]], "error": "413"}, "squad"), {"exact": 0.0, "f1": 0.0})

    def test_official_squad2_answers_no_answer_above_the_threshold(self):
        no = {"golds": [[]], "spans": [span("x", 0.9)], "unsure": 0.8}
        yes = {"golds": [["x"]], "spans": [span("x", 0.9)], "unsure": 0.8}
        self.assertEqual(M.official(no, "squad")["exact"], 1.0)
        self.assertEqual(M.official(yes, "squad")["exact"], 0.0)

    def test_qasper_unanswerable_is_its_own_answer(self):
        rec = {"golds": [[], ["BERT"]], "spans": [span("BERT", 0.9)], "unsure": 0.7}
        self.assertEqual(M.official(rec, "qasper")["f1"], 1.0)

    def test_auc(self):
        self.assertEqual(M.auc([0.9, 0.8], [0.1, 0.2]), 1.0)
        self.assertEqual(M.auc([0.5], [0.5]), 0.5)
        self.assertIsNone(M.auc([], [0.1]))

    def test_summary_scores_answers_on_answerable_questions_and_unsure_apart(self):
        recs = [{"id": "a", "golds": [["x"]], "spans": [span("x", 0.9)], "unsure": 0.1},
                {"id": "b", "golds": [[]], "spans": [], "unsure": 0.9},
                {"id": "c", "golds": [["y"]], "spans": [span("z", 0.9)], "unsure": 0.2}]
        s = M.summarize(recs, "squad", excluded={"c"})
        self.assertEqual((s["questions"], s["left_out"], s["answers"]["questions"], s["answers"]["exact"]), (2, 1, 1, 1.0))
        self.assertEqual(s["no_answer"]["unsure_auc"], 1.0)


class Chat(unittest.TestCase):
    def test_numbered_lines_become_quotes(self):
        got = parse("1\tParis\n2. UNANSWERABLE\n3\tAnna || Ben", ["a", "b", "c", "d"])
        self.assertEqual([x["text"] for x in got["a"]["spans"]], ["Paris"])
        self.assertEqual((got["b"]["spans"], got["b"]["unsure"]), ([], 1.0))
        self.assertEqual([x["text"] for x in got["c"]["spans"]], ["Anna", "Ben"])
        self.assertNotIn("d", got)

    def test_a_bare_answer_is_taken_when_the_count_matches(self):
        self.assertEqual(parse("Paris", ["a"])["a"]["spans"][0]["text"], "Paris")
        self.assertEqual(parse("one\ntwo", ["a"]), {})


class Compare(unittest.TestCase):
    def test_same_questions_for_every_model(self):
        items = [{"id": i, "state": f"doc {i}", "question": "?", "golds": g} for i, g in (("a", [["x"]]), ("b", [["y"]]), ("c", [["z"]]), ("n", [[]]))]
        answers = {"m1": {"a": "x", "b": "y", "c": "q"}, "m2": {"a": "q", "b": None, "c": "z"}}
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            for m, got in answers.items():
                d = root / "squad2" / m; d.mkdir(parents=True)
                (d / "answers.jsonl").write_text("".join(json.dumps({"id": i, "set": "squad2", **({"error": "e"} if a is None else {"spans": [span(a, 1.0)]})}) + "\n" for i, a in got.items()))
            (root / "squad2" / "excluded_ids.json").write_text('["c"]')
            with mock.patch.object(compare.datasets, "load", return_value=(items, {})):
                s = compare.build(root, ["m1", "m2"])["benchmarks"]["squad2"]
        self.assertEqual((s["questions"], s["excluded"], s["failed_for_a_model"], s["f1"]), (1, 1, 1, [1.0, 0.0]))


class Stub(BaseHTTPRequestHandler):
    seen = []

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        Stub.seen.append(body)
        if "long" in body["state"]:
            self.send_response(413); self.end_headers()
            self.wfile.write(json.dumps({"error": {"code": "too_long", "message": "the state is too long"}}).encode()); return
        answers = {k: {"spans": [span(body["state"][:4], 0.9)], "unsure": 0.05, "rest": 0.1} for k in body["questions"]}
        self.send_response(200); self.end_headers(); self.wfile.write(json.dumps({"answers": answers}).encode())

    def log_message(self, *a):
        pass


class Host(unittest.TestCase):
    def test_one_request_per_document_and_refusals_become_errors(self):
        srv = HTTPServer(("127.0.0.1", 0), Stub)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            items = [{"state": "doc one", "question": "q1"}, {"state": "long doc", "question": "q2"}, {"state": "doc one", "question": "q3"}]
            got = HostReader(f"http://127.0.0.1:{srv.server_port}", workers=1).answer(items)
        finally:
            srv.shutdown(); srv.server_close()
        self.assertEqual(len(Stub.seen), 2)
        first = next(b for b in Stub.seen if b["state"] == "doc one")
        self.assertEqual([q["instructions"] for q in first["questions"].values()], ["q1", "q3"])
        self.assertEqual(first["questions"]["0"]["type"], "quote")
        self.assertEqual(got[0]["spans"][0]["text"], "doc ")
        self.assertTrue(got[1]["error"].startswith("413 too_long"))


if __name__ == "__main__":
    unittest.main()
