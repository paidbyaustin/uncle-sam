# Case study 01 — the Austin audit (work in progress)

*The worked example. This page was written first, from the project's earlier public posts,
and is kept as background. **The verified product of this audit is the receipt:
[`receipt-credit-cards-2026-11.md`](receipt-credit-cards-2026-11.md) with its sign-off record
[`publish.jsonl`](publish.jsonl)** — 15 claims, each quoted and read against its page. The
"fraud" wording in the posts quoted below is the project's earlier language, not the audit's:
the City Auditor's report does not allege a crime, and the receipt says so.*

## What was done

A resident-run accountability audit of the City of Austin, published by
[@paidbyaustin](https://x.com/paidbyaustin), using:

- a public-records request,
- public filings (budget documents), and
- an "AI swarm" (agent-driven review of the documents),

reported as taking **about a week**. The project described the method and the result in
public posts, including:

- "Austin's city government could not run a proper audit. So a few residents did. A records
  request, public filings, an AI swarm and about a week is all it took to find $215,000 in
  fraud." — [post](https://x.com/paidbyaustin/status/2131796400727785527)
- "I unleashed an AI swarm to audit the City of Austin. It found DEI was never banned in
  Texas. Austin kept funding it. $6.3M for Equity and Inclusion, $2.8M Equity Division,
  $1.4M new Human Rights Division…" — [post](https://x.com/paidbyaustin/status/2132847982420566345)

*(Quoted as the project's public statements; the figures are the project's reporting, not
independently verified here.)*

## How it maps to the kit

| Step | What was used | Kit equivalent |
|---|---|---|
| 1. File | records request to the city | `kit/requests/texas/tpia-request-template.md` + fee waiver |
| 2. Collect | public filings (budget documents) | `work/docs/` + `work/log.md` |
| 3. Read | "AI swarm" reviewing the documents | `kit/model/` — local reader + prompts (`read-budget.md`, `compare-docs.md`) |
| 4. Verify | — (the gap this kit closes) | `kit/verify/claim_check.py` — verbatim quote + page, or the claim is dropped |
| 5. Publish | posts with figures | `kit/publish/receipt-template.md` + correction policy |

## What the kit changes for the next city

1. **The reader is local and uncensored.** Records about police, abuse, exploitation stop a
   stock model cold. The abliterated local reader reads them; the eval suite reports what
   the edit cost.
2. **Every figure gets a page.** The claim schema + `claim_check.py` mean a dollar amount
   cannot be published unless it is quoted verbatim from a named document and page.
3. **The loop is portable.** Another city = same kit + that state's records statute
   (`kit/requests/other-states-notes.md`).

## Open items for this case study

- [ ] List of requests sent (office, date, substance) and what came back
- [ ] Document inventory (file name → source, pages)
- [ ] The candidate claims and the verified survivors (`claims.verified.jsonl`)
- [ ] Which reader model/quant was used and its card
- [ ] Corrections, if any
