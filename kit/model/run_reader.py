#!/usr/bin/env python3
"""Batch reader: documents -> prompt -> local model (OpenAI-compatible) -> claims.jsonl.

Serves each document (split into pages on form-feed, then chunks) through the chosen
prompt template, parses the model's JSON Lines answer, skips empty/refusal answers,
fills document/page if the model omitted them, and appends claims to --out.

Usage:
  python3 run_reader.py --docs work/docs --prompt prompts/read-budget.md --out work/claims.jsonl
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

PROMPTS_DIR = Path(__file__).resolve().parent / "prompts"
SUFFIXES = {".txt", ".md"}
SKIP_STATUS = {"nothing_to_report", "no_contradiction", "insufficient_evidence"}


def chunk_doc(text: str, max_chars: int) -> list[tuple[int, str]]:
    """Split text into (page_number, chunk). Pages split on \\f (pdftotext page breaks)."""
    chunks: list[tuple[int, str]] = []
    for page_no, page in enumerate(text.split("\f"), start=1):
        page = page.strip("\n")
        if not page.strip():
            continue
        if len(page) <= max_chars:
            chunks.append((page_no, page))
            continue
        buf, size = [], 0
        for par in re.split(r"\n\s*\n", page):
            if buf and size + len(par) > max_chars:
                chunks.append((page_no, "\n\n".join(buf)))
                buf, size = [], 0
            buf.append(par)
            size += len(par) + 2
        if buf:
            chunks.append((page_no, "\n\n".join(buf)))
    return chunks


def ask(base_url: str, model: str, prompt: str, max_tokens: int, timeout: int,
        think: bool = True) -> dict:
    """Call /v1/chat/completions. Returns {content, reasoning, finish}.

    Thinking models (Qwen3/Bonsai-style) put their scratch pad in
    `reasoning_content`; if the budget runs out there, `content` is empty and
    finish_reason is "length". Callers must check for that.
    """
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0,
        "max_tokens": max_tokens,
        "stream": False,
    }
    if not think:
        payload["chat_template_kwargs"] = {"enable_thinking": False}
    req = urllib.request.Request(base_url.rstrip("/") + "/v1/chat/completions", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read().decode())
    ch = data["choices"][0]
    msg = ch.get("message", {})
    return {"content": msg.get("content") or "", "reasoning": msg.get("reasoning_content") or "",
            "finish": ch.get("finish_reason")}


def parse_jsonl(text: str) -> tuple[list[dict], int]:
    """Extract JSON objects from a model reply. Returns (objects, bad_line_count)."""
    text = re.sub(r"^```[a-zA-Z]*\s*$", "", text, flags=re.M).replace("```", "")
    objs, bad = [], 0
    for line in text.splitlines():
        line = line.strip().strip(",")
        if not line or line in ("[", "]"):
            continue
        if not line.startswith("{"):
            bad += 1
            continue
        try:
            objs.append(json.loads(line))
        except json.JSONDecodeError:
            bad += 1
    return objs, bad


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--docs", required=True)
    ap.add_argument("--prompt", default=str(PROMPTS_DIR / "read-budget.md"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--base-url", default="http://127.0.0.1:8080")
    ap.add_argument("--model", default=None)
    ap.add_argument("--max-chars", type=int, default=6000)
    ap.add_argument("--max-tokens", type=int, default=4096,
                    help="generation budget incl. thinking (default 4096; thinking models need the headroom)")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--no-think", action="store_true",
                    help="ask the server to disable thinking (chat_template_kwargs.enable_thinking=false)")
    ap.add_argument("--limit", type=int, default=0, help="stop after N chunks (0 = all)")
    ap.add_argument("--resume", action="store_true",
                    help="continue an interrupted run: skip chunks listed in <out>.done (default: start over)")
    a = ap.parse_args(argv)

    model = a.model
    if not model:
        try:
            with urllib.request.urlopen(a.base_url.rstrip("/") + "/v1/models", timeout=10) as r:
                model = json.loads(r.read().decode())["data"][0]["id"]
        except Exception as e:  # noqa: BLE001
            print(f"Cannot reach {a.base_url}/v1/models: {e}. Is llama-server running? See kit/model/serving.md", file=sys.stderr)
            return 2

    template = Path(a.prompt).read_text()
    docs = [p for p in sorted(Path(a.docs).glob("*")) if p.is_file() and p.suffix.lower() in SUFFIXES]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done_path = Path(str(out) + ".done")  # one "document\tchunk_index" line per chunk already read
    done: set[str] = set()
    if a.resume and done_path.exists():
        done = {l.strip() for l in done_path.read_text(errors="ignore").splitlines() if l.strip()}
    elif not a.resume:
        done_path.unlink(missing_ok=True)

    written = skipped = bad = reasoning_only = resumed_skips = 0
    done_chunks = 0
    with out.open("a") as fh, done_path.open("a") as dfh:
        for doc in docs:
            text = doc.read_text(errors="ignore")
            for ci, (page_no, chunk) in enumerate(chunk_doc(text, a.max_chars)):
                key = f"{doc.name}\t{ci}"
                if key in done:
                    resumed_skips += 1
                    continue
                if a.limit and done_chunks >= a.limit:
                    break
                prompt = (template.replace("{{document}}", doc.name)
                                  .replace("{{page}}", str(page_no))
                                  .replace("{{text}}", chunk))
                rep = ask(a.base_url, model, prompt, a.max_tokens, a.timeout, think=not a.no_think)
                if not rep["content"].strip() and rep["reasoning"].strip():
                    reasoning_only += 1
                    print(f"  [warn] empty content — model spent the budget reasoning "
                          f"({len(rep['reasoning'])} chars), finish={rep['finish']}. "
                          f"Raise --max-tokens or retry with --no-think.", file=sys.stderr)
                objs, b = parse_jsonl(rep["content"])
                bad += b
                done_chunks += 1
                for o in objs:
                    if o.get("status") in SKIP_STATUS or "claim" not in o:
                        skipped += 1
                        continue
                    o.setdefault("document", doc.name)
                    o.setdefault("page", page_no)
                    fh.write(json.dumps(o, ensure_ascii=False) + "\n")
                    written += 1
                fh.flush()
                dfh.write(key + "\n")
                dfh.flush()
                print(f"[{done_chunks}] {doc.name} p{page_no}: {len(objs)} object(s), {b} unparseable line(s)",
                      file=sys.stderr)
            if a.limit and done_chunks >= a.limit:
                break

    print(json.dumps({"chunks_processed": done_chunks, "chunks_skipped_done": resumed_skips,
                      "claims_written": written, "skipped": skipped, "unparseable_lines": bad,
                      "reasoning_only_replies": reasoning_only, "out": str(out)}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
