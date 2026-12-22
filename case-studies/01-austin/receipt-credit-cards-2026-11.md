# Receipt — Austin's credit card program: $45 million on 1,571 cards, thin controls

**Receipt** · 2026-12-22 · Uncle Sam (civic-audit-kit)

**Source document:** City of Austin Office of the City Auditor, *Credit Cards* audit report, November 2026.
<https://www.kxan.com/wp-content/uploads/sites/40/2026/11/Credit_Cards_November_2026.pdf>
(retrieved 2026-12-22; SHA-256 `cb894d8a38a5c8e04439dbe91878a45aecfebfb03f8b9bf1e8b6fb8216ce45db`)

**Reviewer:** Clerk of Records · 2026-12-22 · every claim below was read against the cited page (sign-off in `case-studies/01-austin/publish.jsonl`).

---

## What the record says

### 1. About $45 million on 1,571 individual cards in fiscal year 2025 — not counting Austin Energy

> "In fiscal year 2025, the City of Austin spent almost $45 million across 1,571 individual credit cards, not including Austin Energy cards."
> — *Credit Cards* (Nov 2026), p. 2 · `#5` · `fact` · verified Clerk of Records 2026-12-22

### 2. Austin spent about $5,000 more per card than the next peer city

> "We divided the amount spent by number of cards for the cities that reported their figures and noted Austin still spent about $5,000 more per card than the next city."
> — *Credit Cards* (Nov 2026), p. 4 · `#31` · `fact` · verified Clerk of Records 2026-12-22

Exhibit 1 (p. 4) puts Austin at ~$28,400 spent per card. `#30` (the same table row quoted as a raw string) was dropped at review; the figure survives only through `#31` and Exhibit 1.

### 3. Two pools the headline figure leaves out

> "AE reported about $10 million was spent on these cards."
> — *Credit Cards* (Nov 2026), p. 3, footnote 2 · `#21` · `fact` · verified Clerk of Records 2026-12-22

> "In fiscal year 2025, Austin also had 137 contract and scoped cards which are named for a vendor or purchase category, such as AT&T. The City spent about $32 million on these cards."
> — *Credit Cards* (Nov 2026), p. 3, footnote 1 · `#22` · `fact` · verified Clerk of Records 2026-12-22

### 4. A rebate of about $1.2 million

> "In fiscal year 2025, staff reported the total rebate was about $1.2 million."
> — *Credit Cards* (Nov 2026), p. 4 · `#29` · `fact` · verified Clerk of Records 2026-12-22

### 5. Transaction descriptions the auditor found unclear (examples from its sample)

> "“PDC Coffee Supplies” $1,521"
> — *Credit Cards* (Nov 2026), p. 8, Exhibit 4 · `#89` · `fact` · verified Clerk of Records 2026-12-22

> "“automatic toll charge” $1,050"
> — p. 8, Exhibit 4 · `#90` · `fact` · verified Clerk of Records 2026-12-22

> "“out on leave” $285"
> — p. 8, Exhibit 4 · `#91` · `fact` · verified Clerk of Records 2026-12-22

> "“video” $168"
> — p. 8, Exhibit 4 · `#92` · `fact` · verified Clerk of Records 2026-12-22

### 6. Millions coded to generic purchase categories

> "$4.2 million was coded to “small tools/minor equipment,”"
> — *Credit Cards* (Nov 2026), p. 8 · `#93` · `fact` · verified Clerk of Records 2026-12-22

> "$2.8 million was coded to “services-other,”"
> — p. 8 · `#94` · `fact` · verified Clerk of Records 2026-12-22

> "$2.5 million was coded to “educational travel.”"
> — p. 8 · `#95` · `fact` · verified Clerk of Records 2026-12-22

### 7. Tolls — $863,000 Citywide, $560,000 (65%) by two departments

> "In fiscal year 2025, Citywide credit card spending on tolls was about $863,000."
> — *Credit Cards* (Nov 2026), p. 9 · `#101` · `fact` · verified Clerk of Records 2026-12-22

> "About $560,000 (65%) was spent by two departments."
> — p. 9 · `#102` · `fact` · verified Clerk of Records 2026-12-22

### 8. A prior case: at least $1.3 million in personal purchases in a 2020 audit

> "A 2020 report detailed a City staff member using their City credit card to purchase at least $1.3 million in goods for personal use by exploiting weak reviews."
> — *Credit Cards* (Nov 2026), p. 9 · `#104` · `fact` · verified Clerk of Records 2026-12-22

---

## What that means *(labelled inference — not quoted)*

**Inference:** adding the three pools the audit reports — ~$45 million individual, ~$32 million contract and scoped, ~$10 million Austin Energy — gives on the order of **$87 million** in FY2025 credit card spending. Each pool is the auditor's own rounded figure; the audit's scope was individual cards only.

**Inference:** the three generic categories alone ($4.2m + $2.8m + $2.5m = **$9.5 million**) sit in buckets that, in the auditor's words quoted above, "do not provide specific insights into what goods and services were bought."

## What is not claimed

- This is not an accusation that anyone committed a crime, and not a finding that the City violated a law. The quoted passages are the City Auditor's findings; the 2020 case is the Auditor's Integrity Unit's own prior report.
- We did not audit the audit. We verified that each quoted sentence exists on the page cited, and a human read each quote in context.
- The $28,400 per-card figure is the auditor's rounded calculation in Exhibit 1; Austin Energy and contract cards are excluded from the per-card comparison (Exhibit 1 note `**`).

## How we checked

- Source: 15-page PDF, downloaded 2026-12-22 from the KXAN-hosted copy of the November 2026 City Auditor report.
- Text: `pdftotext` (no `-layout`), 15 pages; a local reader model (Bonsai-27B-Heretic, Q2_0, llama.cpp) proposed 143 candidate claims in 15 chunks.
- Verbatim check (`claim_check.py`): **143 / 143** survived — every quote exists on the page it cites.
- Human read (`review_sheet.py --only-money` + `signoff.py`): 18 money claims read against their pages; **15 agrees, 3 drop** (#18, #28 duplicates; #30 raw table quote). Sign-off: `verified_by: Clerk of Records`, `verified_on: 2026-12-22` (`case-studies/01-austin/publish.jsonl`).
- Pipeline code and prompts: this repository (`kit/`); reader settings in `docs/loop.md`.

## Corrections

Factual errors: see `kit/publish/correction-policy.md` (open an issue or email the address there). Corrections are appended, not deleted.
