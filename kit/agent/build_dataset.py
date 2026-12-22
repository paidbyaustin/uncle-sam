#!/usr/bin/env python3
"""Build fine-tuning data (chat JSONL) from the audit pipeline's own output.

Each example is (prompt, completion): the reader prompt rendered with one chunk of a
record, and the claims that humans / claim_check certified for that chunk. Chunks with
no claims become negative examples (`{"status": "nothing_to_report"}`), so the model
also learns when to stay quiet.

Seed corpus: the Austin credit-cards audit (143 claims), plus any other reports
processed with the kit.

Usage:
  python3 kit/agent/build_dataset.py --docs work/docs --claims work/claims.verified.jsonl \
      --out train.jsonl --val-frac 0.1 --val-out val.jsonl
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "model"))
sys.path.insert(0, str(KIT / "verify"))

import run_reader  # noqa: E402  (chunk_doc)
import claim_check  # noqa: E402  (norm)

FIELDS = ("claim", "quote", "document", "page", "status", "confidence")
NEG = json.dumps({"status": "nothing_to_report"})


def load_claims(path: Path) -> list[dict]:
    out = []
    for line in path.read_text(errors="ignore").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            c = json.loads(line)
        except json.JSONDecodeError:
            continue
        if c.get("decision") not in (None, "agrees"):
            continue  # publish.jsonl rows that were ticked "drop"/"fix" are not training truth
        if c.get("status") in ("insufficient_evidence", "nothing_to_report"):
            continue
        if "claim" in c and "quote" in c:
            out.append(c)
    return out


def render(template: str, doc: str, page: int, chunk: str) -> str:
    return (template.replace("{{document}}", doc)
                    .replace("{{page}}", str(page))
                    .replace("{{text}}", chunk))


def in_val(doc: str, val_frac: float) -> bool:
    if val_frac <= 0:
        return False
    h = int(hashlib.sha1(doc.encode()).hexdigest(), 16) / 16**40
    return h < val_frac


def build(docs_dir: Path, claims: list[dict], template: str, max_chars: int) -> list[dict]:
    rows: list[dict] = []
    by_key: dict[tuple[str, int], list[dict]] = {}
    for c in claims:
        key = (Path(str(c.get("document", ""))).name, int(str(c.get("page", 0)).split("-")[0] or 0))
        by_key.setdefault(key, []).append(c)

    for doc in sorted(p for p in docs_dir.iterdir() if p.is_file() and p.suffix.lower() in run_reader.SUFFIXES):
        text = doc.read_text(errors="ignore")
        for ci, (page, chunk) in enumerate(run_reader.chunk_doc(text, max_chars)):
            nchunk = claim_check.norm(chunk)
            kept = []
            for c in by_key.get((doc.name, page), []):
                q = claim_check.norm(str(c.get("quote", "")))
                if q and q in nchunk:  # the quote must be inside THIS chunk
                    kept.append({k: c.get(k) for k in FIELDS if k in c} | {"document": doc.name, "page": page})
            completion = ("\n".join(json.dumps(k, ensure_ascii=False) for k in kept)
                          if kept else NEG)
            ex = {"messages": [{"role": "user", "content": render(template, doc.name, page, chunk)},
                               {"role": "assistant", "content": completion}],
                  "meta": {"document": doc.name, "page": page, "chunk": ci,
                           "claims": len(kept), "negative": not kept}}
            rows.append(ex)
    return rows


def build_split(docs_dir: Path, claims: list[dict], template: str, max_chars: int, val_frac: float):
    rows = build(docs_dir, claims, template, max_chars)
    if val_frac <= 0:
        return rows, []
    tr, va = [], []
    for ex in rows:
        (va if in_val(ex["meta"]["document"], val_frac) else tr).append(ex)
    return tr, va


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--docs", required=True)
    ap.add_argument("--claims", required=True)
    ap.add_argument("--prompt", default=str(KIT / "model" / "prompts" / "read-budget.md"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--val-out", default=None)
    ap.add_argument("--val-frac", type=float, default=0.0)
    ap.add_argument("--max-chars", type=int, default=6000)
    a = ap.parse_args(argv)

    claims = load_claims(Path(a.claims))
    template = Path(a.prompt).read_text()
    train, val = build_split(Path(a.docs), claims, template, a.max_chars, a.val_frac)

    def dump(rows, path):
        Path(path).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))

    dump(train, a.out)
    if a.val_out:
        dump(val, a.val_out)
    print(json.dumps({"train": len(train), "val": len(val),
                      "positive": sum(1 for r in train + val if not r["meta"]["negative"]),
                      "negative": sum(1 for r in train + val if r["meta"]["negative"]),
                      "out": a.out}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
