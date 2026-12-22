#!/usr/bin/env python3
"""Turn a ticked review sheet (from review_sheet.py) into a sign-off record.

The review sheet is plain markdown: every claim block ends with

    - [ ] agrees  [ ] fix  [ ] drop

Tick exactly one box by typing an x inside it, e.g. `[x] agrees`.
This script parses that, merges the original claim fields back in, stamps
`verified_by` / `verified_on`, and writes one JSONL line per claim:

    {"claim": ..., "quote": ..., "page": 4, "status": "fact",
     "decision": "agrees", "verified_by": "Clerk of Records", "verified_on": "2026-12-22"}

Claims with decision "agrees" are the publishable ones; --out publishes.jsonl
holds only those. Exit code 1 if any block has zero or two ticks.

Usage:
  python3 kit/verify/signoff.py --sheet work/review-money.md \
      --claims work/claims.verified.jsonl --reviewer "Clerk of Records" \
      --out work/publish.jsonl
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from pathlib import Path

BLOCK = re.compile(r"^- \*\*#(\d+)\*\*")
TICK = re.compile(r"\[\s*([xX]?)\s*\]\s*(agrees|fix|drop)")


def parse_sheet(text: str) -> dict[int, str]:
    decisions: dict[int, str] = {}
    idx: int | None = None
    current: list[str] = []
    for line in text.splitlines():
        m = BLOCK.match(line.strip())
        if m:
            if idx is not None:
                decisions[idx] = _tick(current, idx)
            idx = int(m.group(1))
            current = []
            continue
        if idx is not None:
            current.append(line)
    if idx is not None:
        decisions[idx] = _tick(current, idx)
    return decisions


def _tick(lines: list[str], idx: int) -> str:
    ticks = []
    for ln in lines:
        for mark, label in TICK.findall(ln):
            if mark.lower() == "x":
                ticks.append(label)
    if len(ticks) == 0:
        raise ValueError(f"claim #{idx}: no tick (tick exactly one of agrees/fix/drop)")
    if len(ticks) > 1:
        raise ValueError(f"claim #{idx}: {len(ticks)} ticks ({', '.join(ticks)}); tick exactly one")
    return ticks[0]


def load_claims(path: Path) -> dict[int, dict]:
    rows = {}
    for i, line in enumerate(path.read_text(errors="ignore").splitlines()):
        line = line.strip()
        if not line:
            continue
        try:
            rows[i] = json.loads(line)
        except json.JSONDecodeError:
            continue
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", required=True)
    ap.add_argument("--claims", required=True)
    ap.add_argument("--reviewer", required=True)
    ap.add_argument("--on", default=None, help="review date YYYY-MM-DD (default: today UTC)")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    try:
        decisions = parse_sheet(Path(args.sheet).read_text(errors="ignore"))
    except ValueError as e:
        print(f"ERROR: {e}")
        return 1

    claims = load_claims(Path(args.claims))
    missing = [i for i in decisions if i not in claims]
    if missing:
        print(f"ERROR: sheet refers to claim(s) not in the claims file: {missing}")
        return 1

    on = args.on or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    out_rows = []
    for i, decision in decisions.items():
        row = dict(claims[i])
        row["decision"] = decision
        row["verified_by"] = args.reviewer
        row["verified_on"] = on
        out_rows.append(row)

    out = Path(args.out)
    out.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in out_rows) + "\n", encoding="utf-8")

    counts: dict[str, int] = {}
    for r in out_rows:
        counts[r["decision"]] = counts.get(r["decision"], 0) + 1
    print(json.dumps({"reviewed": len(out_rows), "counts": counts, "out": str(out)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
