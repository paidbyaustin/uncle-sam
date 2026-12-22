import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import signoff  # noqa: E402

SHEET = """# Human review sheet

- **#5**  `fact` / high
  - claim: A
  - quote: "q"
  - [ x] agrees  [ ] fix  [ ] drop

- **#18**  `fact` / high
  - claim: B
  - quote: "q"
  - [ ] agrees  [ ] fix  [x ] drop

- **#29**  `fact` / high
  - claim: C
  - quote: "q"
  - [x] agrees  [ ] fix  [ ] drop
"""


class SignoffTest(unittest.TestCase):
    def test_tolerates_spaces_inside_brackets(self):
        d = signoff.parse_sheet(SHEET)
        self.assertEqual(d, {5: "agrees", 18: "drop", 29: "agrees"})

    def test_unticked_block_raises(self):
        with self.assertRaises(ValueError) as cm:
            signoff.parse_sheet(SHEET.replace("[x] agrees", "[ ] agrees", 1))
        self.assertIn("no tick", str(cm.exception))

    def test_two_ticks_raises(self):
        with self.assertRaises(ValueError):
            signoff.parse_sheet(SHEET.replace("[ ] fix  [x ] drop", "[x] fix  [x] drop"))

    def test_cli_writes_stamped_jsonl(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            (td / "sheet.md").write_text(SHEET)
            claims = [{"claim": f"c{i}", "quote": "q", "document": "d", "page": 1,
                       "status": "fact", "confidence": "high"} for i in range(30)]
            (td / "claims.jsonl").write_text("\n".join(json.dumps(c) for c in claims) + "\n")
            r = subprocess.run([sys.executable, str(Path(signoff.__file__)),
                                "--sheet", str(td / "sheet.md"), "--claims", str(td / "claims.jsonl"),
                                "--reviewer", "T", "--on", "2026-12-22", "--out", str(td / "pub.jsonl")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            rows = [json.loads(l) for l in (td / "pub.jsonl").read_text().splitlines()]
            self.assertEqual([x["decision"] for x in rows], ["agrees", "drop", "agrees"])
            self.assertEqual(rows[0]["verified_by"], "T")
            self.assertEqual(rows[0]["verified_on"], "2026-12-22")


if __name__ == "__main__":
    unittest.main()
