#!/usr/bin/env python3
"""Uncle Sam — the audit agent.

One command that runs the whole loop for a folder of public records:

  pdfs ──(pdftotext)──▶ docs/*.txt ──(local model)──▶ claims.jsonl
       ──(claim_check.py: verbatim quote + page)──▶ claims.verified.jsonl
       ──(review_sheet.py)──▶ review.md  ──(human ticks + signoff.py)──▶ publish.jsonl
       ──(receipt)──▶ receipt-draft.md

The agent does the reading and the checking. The human does the judging.
Nothing gets published unless a quote is on the cited page AND a person read it.

Usage (run the whole loop up to the human review sheet):
  python3 kit/agent/audit.py run --docs work/docs --workdir work \
      --prompt kit/model/prompts/read-budget.md --base-url http://127.0.0.1:8080 --no-think

After the human ticks review.md and signoff.py writes publish.jsonl:
  python3 kit/agent/audit.py receipt --publish work/publish.jsonl \
      --out work/receipt-draft.md --title "Austin's credit card program"
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]  # .../kit
PY = sys.executable


def _run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, text=True, **kw)


def convert_pdfs(pdfs_dir: Path, docs_dir: Path) -> int:
    """pdftotext (NO -layout: -layout interleaves sidebars mid-sentence) every PDF."""
    pdfs = sorted(pdfs_dir.glob("*.pdf")) if pdfs_dir.is_dir() else []
    if not pdfs:
        return 0
    if not shutil.which("pdftotext"):
        print("[warn] pdftotext not found — install poppler to convert PDFs", file=sys.stderr)
        return 0
    docs_dir.mkdir(parents=True, exist_ok=True)
    n = 0
    for pdf in pdfs:
        out = docs_dir / (pdf.stem + ".txt")
        if out.exists() and out.stat().st_size > 0:
            continue
        r = _run(["pdftotext", str(pdf), str(out)])
        if r.returncode == 0:
            n += 1
            print(f"[pdf] {pdf.name} -> {out}", file=sys.stderr)
        else:
            print(f"[warn] pdftotext failed on {pdf.name}", file=sys.stderr)
    return n


def count_lines(p: Path) -> int:
    return sum(1 for l in p.read_text(errors="ignore").splitlines() if l.strip()) if p.exists() else 0


def cmd_run(a) -> int:
    docs = Path(a.docs).resolve()
    work = Path(a.workdir).resolve()
    work.mkdir(parents=True, exist_ok=True)
    claims = work / "claims.jsonl"
    survivors = work / "claims.verified.jsonl"
    dropped = work / "claims.dropped.jsonl"
    sheet = work / (a.sheet_name or "review.md")

    converted = 0
    if a.pdfs:
        converted += convert_pdfs(Path(a.pdfs), docs)
    converted += 0 if a.no_pdf else convert_pdfs(docs, docs)  # PDFs sitting in docs/ too

    have_docs = docs.is_dir() and any(p.suffix.lower() in (".txt", ".md") and p.is_file()
                                       for p in docs.iterdir())
    if not have_docs:
        print(f"No .txt/.md documents in {docs}. Put the records there "
              f"(PDFs are converted automatically if pdftotext is installed), then re-run.",
              file=sys.stderr)
        return 2

    # 1. read — local model proposes claims with verbatim quotes
    if claims.exists() and not a.resume:
        claims.unlink()  # reader appends; a rerun should not double-count
    read_cmd = [PY, str(KIT / "model" / "run_reader.py"), "--docs", str(docs),
                "--prompt", a.prompt, "--out", str(claims), "--base-url", a.base_url]
    for flag, val in (("--model", a.model), ("--limit", a.limit), ("--max-tokens", a.max_tokens)):
        if val:
            read_cmd += [flag, str(val)]
    if a.no_think:
        read_cmd.append("--no-think")
    if a.resume:
        read_cmd.append("--resume")
    r = _run(read_cmd, capture_output=True)
    if r.returncode != 0:
        print((r.stderr or r.stdout or f"reader exited {r.returncode}")[-3000:], file=sys.stderr)
        return r.returncode or 2
    if r.stderr:
        print(r.stderr, file=sys.stderr, end="")  # per-chunk progress from run_reader

    # 2. verify — verbatim quote + cited page, or drop
    ver = _run([PY, str(KIT / "verify" / "claim_check.py"), "--claims", str(claims),
                "--docs", str(docs), "--survivors", str(survivors), "--dropped", str(dropped)],
               capture_output=True)
    print(ver.stdout.splitlines()[-1] if ver.stdout else f"[claim_check] exit {ver.returncode}", file=sys.stderr)

    # 3. human review sheet — every survivor, grouped by page
    if survivors.exists():
        sh = [PY, str(KIT / "verify" / "review_sheet.py"), "--claims", str(survivors), "--out", str(sheet)]
        if a.only_money:
            sh.append("--only-money")
        _run(sh)

    summary = {
        "pdfs_converted": converted,
        "claims": count_lines(claims),
        "survived": count_lines(survivors),
        "dropped": count_lines(dropped),
        "review_sheet": str(sheet) if sheet.exists() else None,
        "next": (f"human reads {sheet.name} and ticks each claim; then run "
                 f"signoff.py --sheet {sheet} --claims {survivors} --reviewer <name> "
                 f"--out {work / 'publish.jsonl'}"),
    }
    print(json.dumps(summary, indent=2))
    return 0


def build_receipt(publish_rows: list[dict], title: str, source: str, sha: str | None,
                  today: str) -> str:
    agrees = [r for r in publish_rows if r.get("decision") == "agrees"]
    agrees.sort(key=lambda r: (str(r.get("document", "")), int(str(r.get("page", 0)).split("-")[0] or 0)))
    reviewers = sorted({str(r.get("verified_by", "")) for r in publish_rows if r.get("verified_by")})

    out = [f"# Receipt — {title}", "",
           f"**Receipt** · {today} · Uncle Sam (audit agent)", "",
           f"**Source document:** {source}" + (f" · SHA-256 `{sha}`" if sha else ""), "",
           f"**Reviewer:** {', '.join(reviewers) or '—'} · {today} · every claim below was read against the cited page.", "",
           "---", "", "## What the record says", ""]
    for i, r in enumerate(agrees, 1):
        out += [f"### {i}. {str(r.get('claim', '')).strip()}",
                f"> \"{str(r.get('quote', '')).strip()}\"",
                f"> — *{r.get('document', '')}*, p. {r.get('page', '?')} · `{r.get('status', 'fact')}` · "
                f"verified {r.get('verified_by', '?')} {r.get('verified_on', '?')}", ""]
    n_drop = len(publish_rows) - len(agrees)
    out += ["## What is not claimed", "",
            "- These are quoted statements from the cited document, not an accusation of a crime.", "",
            "## How we checked", "",
            f"- A local reader model proposed {len(publish_rows)} money claims; a human read each against the cited page: "
            f"**{len(agrees)} agrees, {n_drop} drop**.",
            "- Verbatim + page check (`claim_check.py`): every quote below exists on the page it cites.",
            "- Sign-off record: `publish.jsonl` beside this receipt.", ""]
    return "\n".join(out)


def cmd_receipt(a) -> int:
    rows = [json.loads(l) for l in Path(a.publish).read_text(errors="ignore").splitlines() if l.strip()]
    today = a.on or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    md = build_receipt(rows, a.title, a.source or "the cited document(s)", a.sha256, today)
    Path(a.out).write_text(md, encoding="utf-8")
    print(json.dumps({"claims_agrees": sum(1 for r in rows if r.get("decision") == "agrees"),
                      "out": a.out}))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="pdfs -> docs -> claims -> verify -> review sheet")
    r.add_argument("--docs", required=True, help="directory holding the text documents (and maybe PDFs)")
    r.add_argument("--pdfs", help="directory holding PDFs to convert into --docs (default: any PDFs inside --docs)")
    r.add_argument("--no-pdf", action="store_true", help="skip PDF conversion")
    r.add_argument("--workdir", default="work")
    r.add_argument("--prompt", default=str(KIT / "model" / "prompts" / "read-budget.md"))
    r.add_argument("--base-url", default="http://127.0.0.1:8080")
    r.add_argument("--model", default=None)
    r.add_argument("--no-think", action="store_true")
    r.add_argument("--limit", type=int, default=None)
    r.add_argument("--resume", action="store_true",
                   help="continue an interrupted run: keep claims.jsonl and skip chunks already read")
    r.add_argument("--max-tokens", type=int, default=None)
    r.add_argument("--only-money", action="store_true", help="review sheet limited to dollar claims")
    r.add_argument("--sheet-name", default=None)
    r.set_defaults(fn=cmd_run)

    rc = sub.add_parser("receipt", help="publish.jsonl (after human sign-off) -> receipt-draft.md")
    rc.add_argument("--publish", required=True)
    rc.add_argument("--out", required=True)
    rc.add_argument("--title", default="audit receipt")
    rc.add_argument("--source", default=None)
    rc.add_argument("--sha256", default=None)
    rc.add_argument("--on", default=None)
    rc.set_defaults(fn=cmd_receipt)

    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
