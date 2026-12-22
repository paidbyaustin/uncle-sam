import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1]))
import build_dataset  # noqa: E402


class BuildDatasetTest(unittest.TestCase):
    def test_pairs_and_negatives(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            docs = td / "docs"
            docs.mkdir()
            (docs / "budget.txt").write_text(
                "The City spent $10 on coffee.\fThe audit found 3 issues.\fRoutine boilerplate page.")
            claims = td / "claims.jsonl"
            rows = [
                {"claim": "The City spent $10 on coffee.", "quote": "The City spent $10 on coffee",
                 "document": "budget.txt", "page": 1, "status": "fact", "confidence": "high",
                 "decision": "agrees"},
                {"claim": "The audit found 3 issues.", "quote": "The audit found 3 issues",
                 "document": "budget.txt", "page": 2, "status": "fact", "confidence": "high",
                 "decision": "agrees"},
                {"claim": "dropped one", "quote": "nope", "document": "budget.txt", "page": 2,
                 "status": "fact", "confidence": "high", "decision": "drop"},
            ]
            claims.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            out = td / "train.jsonl"
            rc = build_dataset.main(["--docs", str(docs), "--claims", str(claims), "--out", str(out),
                                     "--prompt", str(HERE.parents[2] / "model" / "prompts" / "read-budget.md")])
            self.assertEqual(rc, 0)
            data = [json.loads(l) for l in out.read_text().splitlines() if l.strip()]
            self.assertEqual(len(data), 3)
            self.assertEqual([d["meta"]["claims"] for d in data], [1, 1, 0])
            self.assertTrue(data[2]["meta"]["negative"])
            self.assertEqual(json.loads(data[2]["messages"][1]["content"]), {"status": "nothing_to_report"})
            self.assertIn("The City spent $10 on coffee.", data[0]["messages"][0]["content"])
            self.assertIn("budget.txt", data[0]["messages"][0]["content"])


if __name__ == "__main__":
    unittest.main()
