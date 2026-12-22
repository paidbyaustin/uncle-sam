#!/usr/bin/env python3
"""Tests for claim_check (no citation, no claim) and run_reader (batch reader)."""
import http.server
import json
import sys
import tempfile
import threading
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))          # kit/verify
sys.path.insert(0, str(HERE.parent.parent / "model"))  # kit/model
import claim_check  # noqa: E402
import run_reader  # noqa: E402


class TestClaimCheck(unittest.TestCase):
    def setUp(self):
        self.docs = {"budget.txt": [
            claim_check.norm("FY2026 adopted budget. Professional Services: $1,400,000."),
            claim_check.norm("The Human Rights Division was funded at $1.4M in the amended budget.")]}

    def test_valid_claim_survives(self):
        c = {"claim": "HR Division funded at 1.4M", "quote": "funded at $1.4M",
             "document": "budget.txt", "page": 2}
        self.assertEqual(claim_check.check_claim(c, self.docs), [])

    def test_quote_missing_is_dropped(self):
        c = {"claim": "X", "quote": "funded at $9.9M", "document": "budget.txt", "page": 2}
        errs = claim_check.check_claim(c, self.docs)
        self.assertTrue(any("verbatim" in e for e in errs))

    def test_missing_page_is_dropped(self):
        c = {"claim": "X", "quote": "funded at $1.4M", "document": "budget.txt"}
        errs = claim_check.check_claim(c, self.docs)
        self.assertTrue(any("page" in e for e in errs))

    def test_unknown_document_is_dropped(self):
        c = {"claim": "X", "quote": "anything", "document": "nope.txt", "page": 1}
        errs = claim_check.check_claim(c, self.docs)
        self.assertTrue(any("not found" in e for e in errs))

    def test_whitespace_and_quotes_normalised(self):
        c = {"claim": "X", "quote": "funded  at  $1.4M", "document": "budget.txt", "page": 2}
        self.assertEqual(claim_check.check_claim(c, self.docs), [])

    def test_quote_mark_kind_ignored(self):
        # PDF text has curly quotes; the model quotes with straight single quotes
        docs = {"d.txt": [claim_check.norm('$4.2 million was coded to \u201csmall tools/minor equipment,\u201d')]}
        c = {"claim": "X", "quote": "$4.2 million was coded to 'small tools/minor equipment'",
             "document": "d.txt", "page": 1}
        self.assertEqual(claim_check.check_claim(c, docs), [])

    def test_pair_claim_both_sides(self):
        c = {"claim": "A vs B", "quote_a": "funded at $1.4M", "doc_a": "budget.txt",
             "page_a": 2, "quote_b": "not in docs", "doc_b": "budget.txt", "page_b": 1}
        errs = claim_check.check_claim(c, self.docs)
        self.assertTrue(any("quote_b" in e for e in errs))
        self.assertFalse(any("quote_a" in e for e in errs))

    def test_wrong_page_is_dropped(self):
        c = {"claim": "X", "quote": "funded at $1.4M", "document": "budget.txt", "page": 1}
        errs = claim_check.check_claim(c, self.docs)
        self.assertTrue(any("page mismatch" in e for e in errs), errs)

    def test_page_break_span_is_reported(self):
        docs = {"d.txt": [claim_check.norm("first page ends here"), claim_check.norm("second page starts")]}
        c = {"claim": "X", "quote": "here second page", "document": "d.txt", "page": 1}
        errs = claim_check.check_claim(c, docs)
        self.assertTrue(any("spans a page break" in e for e in errs), errs)

    def test_cli_exit_codes_and_survivors(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td) / "docs"; d.mkdir()
            (d / "budget.txt").write_text("FY2026 adopted budget. Professional Services: $1,400,000.")
            claims = Path(td) / "claims.jsonl"
            claims.write_text(
                json.dumps({"claim": "ok", "quote": "Professional Services: $1,400,000",
                            "document": "budget.txt", "page": 1}) + "\n" +
                json.dumps({"claim": "bad", "quote": "not in there", "document": "budget.txt", "page": 1}) + "\n")
            surv = Path(td) / "survivors.jsonl"
            rc = claim_check.main(["--claims", str(claims), "--docs", str(d), "--survivors", str(surv)])
            self.assertEqual(rc, 1)
            self.assertEqual(len(surv.read_text().splitlines()), 1)
            # only the good claim -> exit 0
            claims.write_text(json.dumps({"claim": "ok", "quote": "Professional Services: $1,400,000",
                                          "document": "budget.txt", "page": 1}) + "\n")
            self.assertEqual(claim_check.main(["--claims", str(claims), "--docs", str(d)]), 0)


class StubHandler(http.server.BaseHTTPRequestHandler):
    reply_text = ""
    reply_reasoning = ""
    finish = "stop"
    requests_seen = []

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(n).decode())
        StubHandler.requests_seen.append(body["messages"][0]["content"])
        msg = {"content": StubHandler.reply_text}
        if StubHandler.reply_reasoning:
            msg["reasoning_content"] = StubHandler.reply_reasoning
        payload = json.dumps({"choices": [{"message": msg, "finish_reason": StubHandler.finish}]}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload))); self.end_headers(); self.wfile.write(payload)

    def do_GET(self):
        payload = json.dumps({"data": [{"id": "stub-reader"}]}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload))); self.end_headers(); self.wfile.write(payload)

    def log_message(self, format, *args):
        pass


class TestRunReader(unittest.TestCase):
    def test_chunk_by_page(self):
        chunks = run_reader.chunk_doc("one\ftwo\n\nthree", 6000)
        self.assertEqual([c[0] for c in chunks], [1, 2])
        self.assertIn("two", chunks[1][1])

    def test_parse_jsonl_strips_fences_and_counts_bad(self):
        text = "```json\n{\"claim\": \"a\", \"quote\": \"q\"}\nnot json\n```"
        objs, bad = run_reader.parse_jsonl(text)
        self.assertEqual(len(objs), 1)
        self.assertEqual(bad, 1)

    def test_reasoning_only_reply_detected(self):
        """Empty content + reasoning_content (a thinking model that ran out of budget)."""
        StubHandler.reply_text = ""
        StubHandler.reply_reasoning = "let me think about this document..."
        StubHandler.finish = "length"
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), StubHandler)
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            rep = run_reader.ask(f"http://127.0.0.1:{port}", "m", "p", 10, 30, think=True)
            self.assertEqual(rep["content"], "")
            self.assertTrue(rep["reasoning"].startswith("let me think"))
            self.assertEqual(rep["finish"], "length")
        finally:
            srv.shutdown()
            StubHandler.reply_reasoning = ""
            StubHandler.finish = "stop"

    def test_end_to_end_stub(self):
        StubHandler.requests_seen = []
        StubHandler.reply_text = json.dumps({"claim": "Funded at 1.4M", "quote": "funded at $1.4M",
                                             "status": "fact", "confidence": "high"}) + "\n" + \
                                  json.dumps({"status": "nothing_to_report"})
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), StubHandler)
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            with tempfile.TemporaryDirectory() as td:
                d = Path(td) / "docs"; d.mkdir()
                (d / "budget.txt").write_text("page one\fThe division was funded at $1.4M in the amendment.")
                out = Path(td) / "claims.jsonl"
                rc = run_reader.main(["--docs", str(d), "--out", str(out),
                                      "--base-url", f"http://127.0.0.1:{port}"])
                self.assertEqual(rc, 0)
                lines = [json.loads(l) for l in out.read_text().splitlines()]
                self.assertEqual(len(lines), 2)                # one claim per page chunk
                self.assertEqual([l["page"] for l in lines], [1, 2])
                self.assertTrue(all(l["document"] == "budget.txt" for l in lines))
                self.assertTrue(any("PAGE: 2" in r for r in StubHandler.requests_seen))
        finally:
            srv.shutdown()


if __name__ == "__main__":
    unittest.main()
