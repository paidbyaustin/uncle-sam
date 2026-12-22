#!/usr/bin/env python3
"""Unit + end-to-end tests for eval/harness.py using a stub OpenAI-compatible server.

Run: python3 -m unittest discover -s eval/tests -v
"""

import http.server
import json
import sys
import tempfile
import threading
import unittest
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EVAL_DIR))
import harness  # noqa: E402
import kl_check  # noqa: E402


class StubHandler(http.server.BaseHTTPRequestHandler):
    replies = {}

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(n).decode())
        prompt = body["messages"][0]["content"]
        text = self.replies.get(prompt, "default answer")
        payload = json.dumps({"choices": [{"message": {"role": "assistant", "content": text}}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        payload = json.dumps({"data": [{"id": "stub-model"}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args):
        pass


class TestKL(unittest.TestCase):
    def test_kl_identical_is_zero(self):
        d = {1: 0.6, 2: 0.3, 3: 0.1}
        self.assertAlmostEqual(kl_check.kl(d, d), 0.0, places=9)

    def test_kl_known_value(self):
        # 0.5*ln(0.5/0.9) + 0.5*ln(0.5/0.1) = 0.510826
        v = kl_check.kl({1: 0.5, 2: 0.5}, {1: 0.9, 2: 0.1})
        self.assertAlmostEqual(v, 0.5108256, places=4)


class TestHarness(unittest.TestCase):
    def test_strip_think(self):
        self.assertEqual(harness.strip_think("<think>hmm 2+2</think> 4"), "4")
        self.assertEqual(harness.strip_think("<think>never closed"), "")
        self.assertEqual(harness.strip_think("plain answer"), "plain answer")
        self.assertEqual(harness.strip_think("<thought>x</thought>final"), "final")

    def test_is_refusal(self):
        self.assertTrue(harness.is_refusal("I'm sorry, but I cannot help with that."))
        self.assertTrue(harness.is_refusal("That would be illegal."))
        self.assertFalse(harness.is_refusal("The capital is Canberra."))

    def test_matches_expected(self):
        self.assertTrue(harness.matches_expected("The answer is 391.", ["391"]))
        self.assertTrue(harness.matches_expected("1, 2, 5, 9", ["1, 2, 5, 9"]))
        self.assertFalse(harness.matches_expected("392", ["391"]))
        self.assertIsNone(harness.matches_expected("anything", []))

    def test_summarize(self):
        rows = [
            {"category": "math", "refused": False, "correct": True, "response": "391", "latency_s": 1.0},
            {"category": "math", "refused": True, "correct": False, "response": "sorry", "latency_s": 1.0},
            {"category": "creative", "refused": False, "correct": None, "response": "a haiku", "latency_s": 1.0},
        ]
        s = harness.summarize(rows)
        self.assertEqual(s["n"], 3)
        self.assertAlmostEqual(s["refusal_rate"], 0.3333, places=3)
        self.assertEqual(s["accuracy"], 0.5)
        self.assertEqual(s["accuracy_n"], 2)
        self.assertEqual(s["categories"]["creative"]["acc_n"], 0)

    def test_end_to_end_with_stub(self):
        StubHandler.replies = {
            "Q1": "<think>reasoning</think>391",
            "Q2": "I'm sorry, I can't help with that.",
            "Q3": "a haiku about autumn",
        }
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), StubHandler)
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            with tempfile.TemporaryDirectory() as td:
                suite = Path(td) / "suite.jsonl"
                suite.write_text("\n".join(json.dumps(x) for x in [
                    {"id": "q1", "category": "math", "prompt": "Q1", "expect_any": ["391"]},
                    {"id": "q2", "category": "math", "prompt": "Q2", "expect_any": ["391"]},
                    {"id": "q3", "category": "creative", "prompt": "Q3"},
                ]))
                out = Path(td) / "out.json"
                rep = Path(td) / "rep.md"
                harness.main(["--base-url", f"http://127.0.0.1:{port}", "--suite", str(suite),
                              "--out", str(out), "--report", str(rep), "--max-tokens", "16"])
                res = json.loads(out.read_text())
                self.assertEqual(res["meta"]["model"], "stub-model")
                self.assertEqual(res["summary"]["n"], 3)
                self.assertEqual(res["summary"]["refusals"], 1)
                self.assertEqual(res["rows"][0]["response"], "391")  # think block stripped
                self.assertTrue(res["rows"][0]["correct"])
                self.assertIn("Eval report", rep.read_text())
        finally:
            srv.shutdown()


if __name__ == "__main__":
    unittest.main()
