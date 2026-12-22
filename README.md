# Uncle Sam — open-source audit agent

**A free, open-source tool to audit your city government and bring the money back where it belongs — in your community.**

A toolkit for a resident with a laptop: file the public-records request, collect the documents, let a local model read the record and propose findings, verify every claim against a page, publish a receipt.

**The one rule of this repo: no citation, no claim.** Every sentence the tool outputs about your city must point at a document and a page, with a verbatim quote. Anything that cannot be cited is dropped, not softened.

**See a finished receipt:** [`case-studies/01-austin/receipt-credit-cards-2026-11.md`](case-studies/01-austin/receipt-credit-cards-2026-11.md) — Austin's credit cards audit, 15 claims, each one quoted and page-checked, with the sign-off record beside it.

## The loop (five steps)

```
1. FILE      public-records request (template + fee waiver)
2. COLLECT   assemble documents, keep a log (what arrived, when, from whom)
3. READ      local model reads + proposes claims, each pinned to doc + page
4. VERIFY    quote must appear in the source; unverified claims are dropped; human checks
5. PUBLISH   receipt: claim, quote, page, status; corrections policy attached
```

Details: [`docs/loop.md`](docs/loop.md).

## See it work — 30 seconds, no model

```
python3 kit/verify/claim_check.py --claims examples/sample-demo/claims.jsonl --docs examples/sample-demo/docs
```

Two claims pass (the quote is on the cited page), one is dropped (its quote is nowhere in the
document). Exit code 1 because one was dropped. That is the whole rule: no citation, no claim.

## The agent — one command

`kit/agent/audit.py` runs the loop on a folder of records (default prompt: `kit/model/prompts/read-budget.md` for budgets and ledgers; pass `--prompt kit/model/prompts/compare-docs.md` to compare two documents, or `extract-claims.md` for a single passage):

```
python3 kit/agent/audit.py run --docs work/docs --workdir work --no-think
```

It converts any PDFs (`pdftotext`, no `-layout`), has the local model propose claims, runs
`claim_check.py` (verbatim quote + cited page, or dropped), and writes `work/review.md` — the
human sheet. The agent stops there on purpose: a person ticks each claim, `signoff.py` records
who read what, and `audit.py receipt --publish work/publish.jsonl --out work/receipt-draft.md`
turns the signed claims into a receipt draft. The agent reads and checks; the human judges.

## What's in the box

| Path | What it is |
|---|---|
| `docs/loop.md` | The five-step workflow in detail, with the evidence ladder (fact / inference / opinion / unverified) |
| `kit/requests/` | Texas Public Information Act request, fee-waiver, follow-up and appeal templates + notes for other states |
| `kit/model/` | Serving instructions (llama.cpp), the system rules, and the prompts that turn documents into claims |
| `kit/agent/` | `audit.py` — one command for the whole loop (pdfs → docs → claims → verify → review sheet), and `receipt` to draft a receipt from the signed claims; `build_dataset.py` turns a finished audit into fine-tuning pairs (Phase 2) |
| `examples/sample-demo/` | A 2-page fake budget with 3 claims — 2 pass, 1 is dropped — so you can see the rule work in 30 seconds without a model |
| `kit/verify/` | `claim_check.py` (every claim must carry a verbatim quote that exists in the source), the eval harness (refusal/accuracy), the 25-prompt regression suite and its tests |
| `kit/publish/` | Receipt template, correction policy, disclaimer, evidence standards |
| `case-studies/01-austin/` | The worked example — the Austin credit cards receipt (15 page-checked claims), its `publish.jsonl` sign-off, and background notes |

## What you need

- **Python 3.9+** — the kit is stdlib-only; no `pip install`.
- **`pdftotext`** (poppler) to convert PDFs: `brew install poppler` (macOS) / `sudo apt install poppler-utils` (Linux).
- **llama.cpp** (`llama-server`) and a local model — any Qwen3.5-9B-class GGUF (~6 GB in 4-bit) fits a 16 GB machine; an abliterated build is recommended, see [`kit/model/serving.md`](kit/model/serving.md). A 27B at Q2 (~7.7 GB) or Q4 (~17 GB) also works if you have the RAM.

## Quickstart (≈ 20 minutes, no GPU)

1. Read `docs/loop.md`.
2. Copy `kit/requests/texas/tpia-request-template.md`, fill it for the office you are auditing, send it. File the fee waiver at the same time.
3. When the records arrive, `mkdir -p work/docs` and put the text files (and/or the PDFs) in it. (No document yet? `cp examples/sample-demo/docs/budget-sample.txt work/docs/` — a 2-page demo budget.)
4. Serve the model (`kit/model/serving.md`), then run `python3 kit/agent/audit.py run --docs work/docs --workdir work --no-think` — it converts PDFs, has the model propose claims, runs the verbatim + page check, and writes the human review sheet.
5. Open `work/review.md`, tick ONE box per claim, then `python3 kit/verify/signoff.py --sheet work/review.md --claims work/claims.verified.jsonl --reviewer "Your Name" --out work/publish.jsonl` — then `python3 kit/agent/audit.py receipt --publish work/publish.jsonl --out work/receipt-draft.md`.
6. Publish using `kit/publish/receipt-template.md`, with `kit/publish/correction-policy.md` linked.

## The model — and why abliterated

The reader is a local open-weight model (Qwen3.5-9B class, run with llama.cpp on your own machine, roughly 6 GB in 4-bit). It runs locally for the confidentiality of sources and documents; and the abliterated build is used **because public records are about unpleasant things** — police reports, abuse complaints, exploitation — and stock models refuse to read them. That refusal is a false positive that stops the work; the abliteration removes it without adding any capability, and the eval suite reports what changed (see `kit/verify/README.md`).

## Licences

- Code (`kit/agent/`, `kit/verify/`, scripts): MIT — see [`LICENSE`](LICENSE).
- Prose, templates, prompts, docs: CC BY 4.0 — reuse with attribution to "Uncle Sam contributors".
- Any model you serve inherits the licence of its base (Qwen bases here are Apache-2.0).

## Disclaimer

Not legal advice. Public-records law varies by state and changes; check the current statute and, when a finding becomes a story, get a lawyer or your editor to review. The kit finds *anomalies for a human to verify* — it never accuses anyone, and a claim without a quote does not exist.
