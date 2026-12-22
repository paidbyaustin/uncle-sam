import json
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1]))
import audit  # noqa: E402

CLAIMS = [
    {"claim": "The City spent $10 on coffee.", "quote": "The City spent $10 on coffee",
     "status": "fact", "confidence": "high"},
    {"claim": "The audit found 3 issues.", "quote": "The audit found 3 issues",
     "status": "fact", "confidence": "high"},
]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send(self, obj):
        body = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self._send({"data": [{"id": "mock-model"}]})

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        self.rfile.read(n)
        content = "\n".join(json.dumps(c) for c in CLAIMS)
        self._send({"choices": [{"message": {"content": content, "reasoning_content": ""},
                                 "finish_reason": "stop"}]})


class AuditAgentTest(unittest.TestCase):
    def setUp(self):
        self.srv = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.srv.server_address[1]}"

    def tearDown(self):
        self.srv.shutdown()

    def test_run_then_receipt(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            docs = td / "docs"
            docs.mkdir()
            (docs / "budget.txt").write_text("The City spent $10 on coffee.\fThe audit found 3 issues.")
            rc = audit.main(["run", "--docs", str(docs), "--workdir", str(td / "work"),
                             "--base-url", self.url, "--no-think"])
            self.assertEqual(rc, 0)
            work = td / "work"
            # the mock answers both chunks with both claims -> 4 proposed, 2 survive the page check
            self.assertEqual(audit.count_lines(work / "claims.jsonl"), 4)
            self.assertEqual(audit.count_lines(work / "claims.verified.jsonl"), 2)
            self.assertEqual(audit.count_lines(work / "claims.dropped.jsonl"), 2)
            self.assertTrue((work / "review.md").exists())

            pub = [{"claim": c["claim"], "quote": c["quote"], "document": "budget.txt", "page": 1,
                    "status": "fact", "confidence": "high", "decision": "agrees",
                    "verified_by": "Tester", "verified_on": "2026-12-22"} for c in CLAIMS[:1]]
            pub.append({"claim": "x", "quote": "y", "document": "budget.txt", "page": 1,
                        "status": "fact", "confidence": "high", "decision": "drop",
                        "verified_by": "Tester", "verified_on": "2026-12-22"})
            (work / "publish.jsonl").write_text("\n".join(json.dumps(r) for r in pub) + "\n")
            rc = audit.main(["receipt", "--publish", str(work / "publish.jsonl"),
                             "--out", str(work / "receipt-draft.md"), "--title", "Test audit",
                             "--on", "2026-12-22"])
            self.assertEqual(rc, 0)
            md = (work / "receipt-draft.md").read_text()
            self.assertIn("The City spent $10 on coffee.", md)
            self.assertIn("1 agrees, 1 drop", md)
            self.assertIn("not an accusation", md)


if __name__ == "__main__":
    unittest.main()
