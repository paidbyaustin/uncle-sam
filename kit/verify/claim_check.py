#!/usr/bin/env python3
"""No citation, no claim — validate a claims.jsonl against the source documents.

A claim survives only if its `quote` appears verbatim in the cited `document`
(whitespace/quote-mark differences normalised away) and the page is stated.
Pairwise claims (quote_a/quote_b) must satisfy the same rule on both sides.

Usage:
    python3 kit/verify/claim_check.py --claims work/claims.jsonl --docs work/docs/
Exit code 0 = every claim survived; 1 = at least one was dropped.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

SUFFIXES = {".txt", ".md", ".csv", ".tsv", ".json"}
SKIP_STATUS = {"insufficient_evidence"}


QUOTE_CHARS = "'\"\u2018\u2019\u201c\u201d\u2032\u2033\u2022\u00ab\u00bb"


def norm(s: str) -> str:
    """Normalise text for matching.

    - NFKC; unify dashes/space; delete quote marks and bullets entirely (the model
      writes ' while the PDF has “” - quote-mark *kind* must not affect a match);
    - collapse whitespace; casefold.
    """
    s = unicodedata.normalize("NFKC", s)
    for a, b in (("–", "-"), ("—", "-"), (" ", " ")):
        s = s.replace(a, b)
    s = s.translate({ord(c): None for c in QUOTE_CHARS})
    return re.sub(r"\s+", " ", s).strip().lower()


def load_docs(docs_dir: Path) -> dict[str, list[str]]:
    """name -> list of normalised page strings.

    Pages are split on form feed (\f), which is how pdftotext separates pages.
    A document with no form feed is a single page.
    """
    docs: dict[str, list[str]] = {}
    for p in sorted(docs_dir.glob("*")):
        if p.is_file() and p.suffix.lower() in SUFFIXES:
            raw = p.read_text(errors="ignore")
            docs[p.name] = [norm(pg) for pg in raw.split("\f")]
    return docs


def _verify_quote(docs: dict[str, list[str]], doc: str, q: str, page) -> list[str]:
    """Verbatim check for one quote, plus the page check (quote must be ON the cited page)."""
    if doc not in docs:
        return [f"document not found: {doc}"]
    pages = docs[doc]
    qn = norm(q)
    hits = [i + 1 for i, pg in enumerate(pages) if qn in pg]
    if not hits:
        if qn in " ".join(pages):
            return ["quote spans a page break — cite the pages it touches or shorten the quote"]
        return ["quote not found in document (verbatim check failed)"]
    if page is None or str(page).strip() == "":
        return ["missing page"]
    try:
        pgn = int(str(page).strip())
    except ValueError:
        return [f"page is not a number: {page!r}"]
    if pgn not in hits:
        return [f"page mismatch: quote is on page {hits[0]}, claim cites page {pgn}"]
    return []


def check_claim(c: dict, docs: dict[str, list[str]]) -> list[str]:
    errs: list[str] = []
    if not str(c.get("claim", "")).strip():
        errs.append("missing claim text")

    if "quote" in c or ("document" in c and "quote_a" not in c):
        doc, q = c.get("document"), c.get("quote")
        if not doc:
            errs.append("missing document")
        if not q:
            errs.append("missing quote")
        if doc and q:
            errs.extend(_verify_quote(docs, doc, q, c.get("page")))
        elif not c.get("page"):
            errs.append("missing page")
        return errs

    if "quote_a" in c or "quote_b" in c or "doc_a" in c or "doc_b" in c:
        for side in ("a", "b"):
            doc, q = c.get(f"doc_{side}"), c.get(f"quote_{side}")
            if not doc or not q:
                errs.append(f"missing doc_{side} or quote_{side}")
                continue
            errs.extend(f"quote_{side}: {e}" for e in _verify_quote(docs, doc, q, c.get(f"page_{side}")))
        return errs

    errs.append("no quote in any form")
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--claims", required=True)
    ap.add_argument("--docs", required=True, help="directory of source documents (txt/md/csv/tsv/json)")
    ap.add_argument("--survivors", help="write surviving claims here (JSONL)")
    ap.add_argument("--dropped", help="write dropped claims with reasons here (JSONL)")
    a = ap.parse_args(argv)

    docs = load_docs(Path(a.docs))
    if not docs:
        print(f"No documents found in {a.docs}", file=sys.stderr)
        return 2

    survived, dropped = [], []
    for lineno, line in enumerate(Path(a.claims).read_text().splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            c = json.loads(line)
        except json.JSONDecodeError as e:
            dropped.append({"_line": lineno, "_errors": [f"invalid JSON: {e}"], "_raw": line[:200]})
            print(f"[FAIL] line {lineno}: invalid JSON ({e})")
            continue
        if c.get("status") in SKIP_STATUS:
            continue
        errs = check_claim(c, docs)
        if errs:
            dropped.append({**c, "_errors": errs})
            print(f"[FAIL] {str(c.get('claim', c.get('claim_a', line)))[:90]} — " + "; ".join(errs))
        else:
            survived.append(c)
            print(f"[OK]   {str(c.get('claim', c.get('claim_a', '')))[:100]}")

    print(f"\nsurvived {len(survived)} / {len(survived) + len(dropped)}; dropped {len(dropped)}")
    if a.survivors:
        Path(a.survivors).write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in survived))
    if a.dropped:
        Path(a.dropped).write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in dropped))
    return 0 if not dropped else 1


if __name__ == "__main__":
    sys.exit(main())
