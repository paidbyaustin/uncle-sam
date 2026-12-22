#!/usr/bin/env python3
"""Turn verified claims into a human review sheet (markdown), grouped by page.

The checker proves a quote exists on its cited page. This script is for the next
step, which only a person can do: open the page, read the quote in context, and
decide whether the claim says exactly what the page says.

Usage:
  python3 kit/verify/review_sheet.py --claims work/claims.verified.jsonl --out work/review.md
  python3 kit/verify/review_sheet.py --claims work/claims.verified.jsonl --only-money
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

STATUS = ("fact", "inference", "unverified", "opinion")


def load(path: Path) -> list[dict]:
    rows = []
    for i, line in enumerate(path.read_text(errors="ignore").splitlines()):
        line = line.strip()
        if not line:
            continue
        try:
            c = json.loads(line)
        except json.JSONDecodeError:
            continue
        c["_index"] = i
        rows.append(c)
    return rows


def render(rows: list[dict], doc_title: str | None = None) -> str:
    by_page: dict[int, list[dict]] = defaultdict(list)
    for r in rows:
        try:
            pg = int(str(r.get("page", 0)).split("-")[0])
        except ValueError:
            pg = 0
        by_page[pg].append(r)

    out = []
    out.append("# Human review sheet")
    out.append("")
    if doc_title:
        out.append(f"Document: **{doc_title}**")
        out.append("")
    out.append(f"{len(rows)} claims survived the machine check (quote + page).")
    out.append("For each claim: open the cited page, read the quote in context, then mark ONE:")
    out.append("`[x] agrees` — the page says this; `[ ] fix` — quote ok but claim overstates / misreads;")
    out.append("`[ ] drop` — not worth a receipt.")
    out.append("")
    out.append("A claim is **publishable** only after a `[x] agrees` from a named reviewer.")
    out.append("")
    for pg in sorted(by_page):
        out.append(f"## Page {pg}")
        out.append("")
        for r in by_page[pg]:
            idx = r.get("_index")
            out.append(f"- **#{idx}**  `{r.get('status', '?')}` / {r.get('confidence', '?')}")
            out.append(f"  - claim: {r.get('claim', '')}")
            out.append(f"  - quote: \"{r.get('quote', '')}\"")
            out.append("  - [ ] agrees  [ ] fix  [ ] drop")
            out.append("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--claims", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only-money", action="store_true", help="keep only claims mentioning $ or millions")
    ap.add_argument("--title", default=None)
    args = ap.parse_args()

    rows = load(Path(args.claims))
    if args.only_money:
        rows = [r for r in rows if "$" in r.get("claim", "") or "million" in r.get("claim", "").lower()]
    Path(args.out).write_text(render(rows, args.title), encoding="utf-8")
    print(json.dumps({"claims": len(rows), "out": args.out}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
