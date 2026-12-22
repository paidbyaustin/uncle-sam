# Uncle Sam — Civic Audit Kit v0.1

**A free, open-source tool to audit your city government and bring the money back where it belongs — in your community.**

A toolkit for a resident with a laptop: file the public-records request, collect the documents, let a local model read the record and propose findings, verify every claim against a page, publish a receipt.

**The one rule of this repo: no citation, no claim.** Every sentence the tool outputs about your city must point at a document and a page, with a verbatim quote. Anything that cannot be cited is dropped, not softened.

## The loop (five steps)

```
1. FILE      public-records request (template + fee waiver)
2. COLLECT   assemble documents, keep a log (what arrived, when, from whom)
3. READ      local model reads + proposes claims, each pinned to doc + page
4. VERIFY    quote must appear in the source; unverified claims are dropped; human checks
5. PUBLISH   receipt: claim, quote, page, status; corrections policy attached
```

Details: [`docs/loop.md`](docs/loop.md).

## The agent — one command

`kit/agent/audit.py` runs the loop on a folder of records:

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
| `kit/agent/` | `audit.py` — one command for the whole loop (pdfs → docs → claims → verify → review sheet), and `receipt` to draft a receipt from the signed claims |
| `kit/verify/` | `claim_check.py` (every claim must carry a verbatim quote that exists in the source), the eval harness (refusal/accuracy), the 25-prompt regression suite and its tests |
| `kit/publish/` | Receipt template, correction policy, disclaimer, evidence standards |
| `case-studies/01-austin/` | The worked example — what the Austin audit did, with the public receipts it pointed to |

## Quickstart (≈ 20 minutes, no GPU)

1. Read `docs/loop.md`.
2. Copy `kit/requests/texas/tpia-request-template.md`, fill it for the office you are auditing, send it. File the fee waiver at the same time.
3. When the records arrive, put the text files (and/or the PDFs) in `work/docs/`.
4. Serve the model (`kit/model/serving.md`), then run `python3 kit/agent/audit.py run --docs work/docs --workdir work --no-think` — it converts PDFs, has the model propose claims, runs the verbatim + page check, and writes the human review sheet.
5. Tick the sheet, run `kit/verify/signoff.py` to record who read what, then `python3 kit/agent/audit.py receipt --publish work/publish.jsonl --out work/receipt-draft.md`.
6. Publish using `kit/publish/receipt-template.md`, with `kit/publish/correction-policy.md` linked.

## The model — and why abliterated

The reader is a local open-weight model (Qwen3.5-9B class, run with llama.cpp on your own machine, roughly 6 GB in 4-bit). It runs locally for the confidentiality of sources and documents; and the abliterated build is used **because public records are about unpleasant things** — police reports, abuse complaints, exploitation — and stock models refuse to read them. That refusal is a false positive that stops the work; the abliteration removes it without adding any capability, and the eval suite reports what changed (see `kit/verify/README.md`).

## Licences

- Code (`kit/verify/`, scripts): MIT — see [`LICENSE`](LICENSE).
- Prose, templates, prompts, docs: CC BY 4.0 — reuse with attribution to "Uncle Sam contributors".
- Any model you serve inherits the licence of its base (Qwen bases here are Apache-2.0).

## Disclaimer

Not legal advice. Public-records law varies by state and changes; check the current statute and, when a finding becomes a story, get a lawyer or your editor to review. The kit finds *anomalies for a human to verify* — it never accuses anyone, and a claim without a quote does not exist.
