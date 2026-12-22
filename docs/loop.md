# The loop — how a civic audit works

Five steps, in order. Each one exists to stop a specific failure mode.

## 1. File

Send a records request to the exact office that holds the record (the department, not the city "generally"). Texas: **Texas Public Information Act, Tex. Gov't Code ch. 552**. Request in writing, identify the records reasonably (dates, program, vendor), ask for electronic copies, and request a fee waiver for public-interest requests in the same letter.

- Template: `kit/requests/texas/tpia-request-template.md`
- Fee waiver: `kit/requests/texas/tpia-fee-waiver-template.md`
- Follow-up / appeal: `kit/requests/texas/tpia-followup-appeal-template.md`
- Other states: `kit/requests/other-states-notes.md`

**Failure mode this stops:** asking for "all documents about X" and getting a fee estimate you cannot pay, or a "no responsive records" answer because the request named nothing specific.

## 2. Collect

Keep a log: `work/log.md` — each request, each response, each date, each attachment. Convert every PDF to text with `pdftotext` (NO `-layout`) and keep the original page breaks (the page number is the citation unit). `-layout` preserves visual columns — on a report with a sidebar, the sidebar text lands in the middle of a sentence and no verbatim quote can match. Check: `grep -o "...your phrase..."` should come out contiguous; if a sentence is interleaved with other text, re-extract without `-layout`.

```
work/
  log.md
  docs/
    2026-09-budget-amendment.txt   (one file per source document)
    ...
```

**Failure mode this stops:** a finding you can't reproduce or a page you can't point to.

## 3. Read — the model proposes, with citations

Serve the local model (see `kit/model/serving.md`), then run the prompts in `kit/model/prompts/` over each document:

- `read-budget.md` — read a budget/ledger document and list candidate findings
- `compare-docs.md` — compare two documents and report contradictions
- `extract-claims.md` — turn a passage into the strict claim schema

Shortcut: `python3 kit/agent/audit.py run --docs work/docs --workdir work --no-think` runs this step and the next one in one command (PDFs → docs → claims → verify → review sheet).

The model must answer in the claim schema (JSON Lines, one claim per line):

```json
{"claim": "The $1.4M Human Rights Division line appears in FY27 but not in the adopted budget", "quote": "exact words copied from the document", "document": "2026-09-budget-amendment.txt", "page": 7, "status": "fact", "confidence": "high"}
```

Rules the model is given (`kit/model/system_rules.md`): the quote must be verbatim; every claim must carry document + page; "insufficient evidence" is a valid answer; no accusations, describe what the record says.

**Failure mode this stops:** the confident hallucination — a plausible number that is nowhere in the record.

## 4. Verify — no citation, no claim

Run `python3 kit/verify/claim_check.py --claims work/claims.jsonl --docs work/docs/`:

- every claim's `quote` must appear verbatim in the cited `document` (whitespace-normalised);
- the quote must be on the cited **page** (pages split on the form feed `pdftotext` writes);
  a quote that is elsewhere in the document, or spans a page break, is dropped with a reason;
- a claim whose quote is missing is **dropped** (not corrected, not softened);
- the command prints the surviving claims and the rejected ones; exit code 1 if anything was rejected.

**Then a human reads every surviving claim against its cited page — every one, not a sample.**

`python3 kit/verify/review_sheet.py --claims work/claims.verified.jsonl --out work/review.md`
makes the reading sheet: every claim, grouped by page, with a tick box per claim
(`agrees` / `fix` / `drop`). `--only-money` narrows it to the dollar figures for a first pass.

This is the one step that can never be skipped and can never be automated away: the script
proves the words exist on the page, but only a person can tell whether the page actually says
what the claim claims — the right year, the right fund, the right parties, not a sentence cut
off mid-clause. A claim whose page nobody has read is **not published**.

Record the sign-off: tick each claim on the sheet (`agrees` / `fix` / `drop`) and run

```
python3 kit/verify/signoff.py --sheet work/review.md --claims work/claims.verified.jsonl --reviewer "Your Name" --out work/publish.jsonl
```

It stamps `verified_by`, `verified_on` and the decision on every claim and refuses to run if any
block is unticked. Then `python3 kit/agent/audit.py receipt --publish work/publish.jsonl --out work/receipt-draft.md`
drafts the receipt from the `agrees` rows. The publish checklist in `kit/publish/receipt-template.md` requires it.

The tool finds anomalies; the person makes the call.

**Evidence ladder** — tag every published statement with one of:

| status | meaning |
|---|---|
| **fact** | A document says this, quoted. You have the page. |
| **inference** | A conclusion you draw from facts. Say what it is drawn from. |
| **unverified** | Someone said it; no document yet. Publish as "unverified" or not at all. |
| **opinion** | Yours or someone else's judgment. Label it. |

**Failure mode this stops:** the defamation claim, the correction, the apology — the one thing that ends a civic-audit project.

## 5. Publish — receipts

Use `kit/publish/receipt-template.md`. Every sentence is either a cited quote or a labelled inference. Link the original documents (or state where a reader can request them). Attach a correction policy that says how corrections are handled. State plainly that the project is not affiliated with the city.

**Failure mode this stops:** a story that can't survive the second day. The receipts are the defence.
