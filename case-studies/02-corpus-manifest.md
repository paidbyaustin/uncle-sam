# 02 — Corpus manifest (Phase 2)

Built 2026-12-22 (UTC). 20 public audit reports from 6 issuing offices, 749 pages, 1,512,023 characters of extracted text, 747 reader chunks at `--max-chars 6000`.

Machine-readable copy: [`corpus/manifest.jsonl`](../corpus/manifest.jsonl). Raw PDFs and page text are **not** in git — they live under `work/corpus/` (`pdfs/`, `docs/`, gitignored).

**What was checked for every row:** the URL returned HTTP 200 and `application/pdf` when fetched on 2026-12-22; the downloaded bytes were hashed (sha256, below); the page count is the PDF's own page count and equals the number of `\f`-separated pages in the extracted text; text was extracted with `pypdf` (page text joined with a form feed `\f` between pages, the layout `kit/verify/claim_check.py` expects). Each row was fetched a second time (21:17 UTC) and the sha256 matched. Titles, report numbers and dates were read off the PDF's own cover/letter pages, not from the index page.

No Austin report is in this set (the set is deliberately other governments — the Austin credit-cards document is the seed, not training input).

## Reports

| # | id | Title | Report date | Report no. | Issuing body | Pages | Chars | Chunks | sha256 (first 16) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `sd-contract-management` | Performance Audit of the City's Contract Management Process | July 2024 | OCA-25-02 | City of San Diego Office of the City Auditor | 50 | 89,759 | 50 | `99e921ff26960022` |
| 2 | `sd-facility-maintenance` | Performance Audit of Facility Maintenance | July 2024 | OCA-25-01 | City of San Diego Office of the City Auditor | 66 | 128,946 | 66 | `dafc55c97252dae6` |
| 3 | `sd-fleet-maintenance` | Performance Audit of the City's Fleet Maintenance | January 2025 | OCA-25-06 | City of San Diego Office of the City Auditor | 50 | 82,998 | 50 | `de8a242b2450bffc` |
| 4 | `sd-fire-overtime` | Performance Audit of Fire-Rescue Overtime | May 2025 | OCA-25-09 | City of San Diego Office of the City Auditor | 69 | 132,828 | 69 | `7250d42c5b56a501` |
| 5 | `sd-trash-recycling` | Performance Audit of the City's Trash, Recycling, and Organics Collection and Handling | May 2025 | OCA-25-08 | City of San Diego Office of the City Auditor | 65 | 120,361 | 65 | `2a485bfaa7a8cd26` |
| 6 | `sd-sdpd-overtime` | Performance Audit of SDPD Overtime | February 2024 | OCA-24-08 | City of San Diego Office of the City Auditor | 51 | 87,011 | 51 | `163b9cd057b29b05` |
| 7 | `sd-user-fees` | Performance Audit of the City's General Fund User Fees | October 2021 | OCA-22-004 | City of San Diego Office of the City Auditor | 40 | 65,597 | 40 | `ce8b7a8563b9c887` |
| 8 | `sea-spu-solid-waste-billing` | Seattle Public Utilities Commercial Solid Waste Billing Controls Audit | September 2, 2026 | — | Seattle Office of City Auditor | 23 | 44,718 | 23 | `111a64e6994cf7f0` |
| 9 | `sea-sdci-final-inspections` | Final Inspections of Buildings Audit Report | December 23, 2025 | — | Seattle Office of City Auditor | 8 | 21,254 | 8 | `544665176766e5ac` |
| 10 | `sea-permitting-2023` | City's Construction Permitting Needs More Customer Focus and Consistency | October 18, 2023 | — | Seattle Office of City Auditor | 33 | 77,452 | 33 | `83ee19ab3664679a` |
| 11 | `sea-astound-cable` | Audit of Astound's Compliance with Seattle's Cable Customer Bill of Rights | October 8, 2026 | — | Seattle Office of City Auditor | 48 | 88,667 | 48 | `24bf7acd019adf97` |
| 12 | `hou-fuel-card` | Fleet Management Department Fuel Card Program Audit, FY2026 | October 28, 2025 | 2026-03 | City of Houston Controller's Office - Audit Division | 39 | 85,079 | 39 | `34f9b717cf0f82fb` |
| 13 | `hou-gsd-contract-mgmt` | General Services Department Contract Management and Trends Audit, FY2026 | March 25, 2026 | 2026-05 | City of Houston Controller's Office - Audit Division | 12 | 20,222 | 12 | `cfc7237a967f3faf` |
| 14 | `hou-hits-payroll` | HITS and ARA: Payroll Application Security Control Audit, FY2026 | April 14, 2026 | 2026-07 | City of Houston Controller's Office - Audit Division | 26 | 42,860 | 26 | `9796e72bf08563ef` |
| 15 | `hou-hr-hiring` | Human Resources Hiring Process Audit, FY2027 | November 2, 2026 | 2027-04 | City of Houston Controller's Office - Audit Division | 36 | 78,721 | 36 | `8fbd98452f86b1f3` |
| 16 | `csa-high-risk-2025-605` | State High-Risk Program: Assessment of Department of Health Care Services Oversight of Medi-Cal Provider Payments | October 15, 2026 | 2025-605 | California State Auditor | 48 | 143,444 | 48 | `b9bdcb1285bb0512` |
| 17 | `csa-fi-cal-2026-039` | FI$Cal | December 10, 2026 | 2026-039 | California State Auditor | 11 | 38,841 | 11 | `51c5affec33fe0c1` |
| 18 | `chi-oig-q3-2026` | OIG Third Quarter Report 2026 | Q3 2026 (July 1 - September 30, 2026); report dated October 2026 | — | City of Chicago Office of Inspector General | 48 | 130,223 | 47 | `6d7a28f10162db37` |
| 19 | `chi-oig-pbc-q3-2026` | PBC Third Quarter Report 2026 (Public Building Commission of Chicago) | October 15, 2026 | — | City of Chicago Office of Inspector General | 7 | 9,634 | 6 | `4e0938e31515857b` |
| 20 | `dal-express-business-center` | Audit of Express Business Center | December 18, 2026 | — | City of Dallas Office of the City Auditor | 19 | 23,408 | 19 | `144e06fc72476202` |

## Source URLs (live-verified 2026-12-22)

1. **sd-contract-management** — https://www.sandiego.gov/sites/default/files/2024-07/25-02-performance-audit-of-the-city-s-contract-management-process.pdf
   - listed on https://www.sandiego.gov/auditor/reports · 3,208,075 bytes · local `work/corpus/pdfs/sd-contract-management.pdf` → `work/corpus/docs/sd-contract-management.txt`
2. **sd-facility-maintenance** — https://www.sandiego.gov/sites/default/files/2024-07/25-01-performance-audit-of-facility-maintenance.pdf
   - listed on https://www.sandiego.gov/auditor/reports · 9,081,933 bytes · local `work/corpus/pdfs/sd-facility-maintenance.pdf` → `work/corpus/docs/sd-facility-maintenance.txt`
3. **sd-fleet-maintenance** — https://www.sandiego.gov/sites/default/files/2025-01/performance-audit-of-the-city-s-fleet-maintenance.pdf
   - listed on https://www.sandiego.gov/auditor/reports · 4,871,319 bytes · local `work/corpus/pdfs/sd-fleet-maintenance.pdf` → `work/corpus/docs/sd-fleet-maintenance.txt`
4. **sd-fire-overtime** — https://www.sandiego.gov/sites/default/files/2025-05/performance-audit-of-fire-rescue-overtime.pdf
   - listed on https://www.sandiego.gov/auditor/reports · 11,617,653 bytes · local `work/corpus/pdfs/sd-fire-overtime.pdf` → `work/corpus/docs/sd-fire-overtime.txt`
5. **sd-trash-recycling** — https://www.sandiego.gov/sites/default/files/2025-05/25-08-performance-audit-of-the-city-s-trash-recycling-and-organics-collection-and-handling.pdf
   - listed on https://www.sandiego.gov/auditor/reports · 9,101,678 bytes · local `work/corpus/pdfs/sd-trash-recycling.pdf` → `work/corpus/docs/sd-trash-recycling.txt`
6. **sd-sdpd-overtime** — https://www.sandiego.gov/sites/default/files/2024-02/24-08_performance_audit_sdpd_ot.pdf
   - listed on https://www.sandiego.gov/auditor/reports · 3,910,824 bytes · local `work/corpus/pdfs/sd-sdpd-overtime.pdf` → `work/corpus/docs/sd-sdpd-overtime.txt`
7. **sd-user-fees** — https://www.sandiego.gov/sites/default/files/22-004_user_fees.pdf
   - listed on https://www.sandiego.gov/auditor/reports · 2,488,237 bytes · local `work/corpus/pdfs/sd-user-fees.pdf` → `work/corpus/docs/sd-user-fees.txt`
   - note: oldest report in set; single-column layout differs from 2024-25 SD reports
8. **sea-spu-solid-waste-billing** — https://www.seattle.gov/documents/Departments/CityAuditor/auditreports/2026/2026SPU_CommercialSolidWasteFinal.pdf
   - listed on https://www.seattle.gov/city-auditor/reports · 1,005,496 bytes · local `work/corpus/pdfs/sea-spu-solid-waste-billing.pdf` → `work/corpus/docs/sea-spu-solid-waste-billing.txt`
9. **sea-sdci-final-inspections** — https://www.seattle.gov/documents/Departments/CityAuditor/auditreports/2025/SDCIFinalInspectionsReport.pdf
   - listed on https://www.seattle.gov/city-auditor/reports · 430,997 bytes · local `work/corpus/pdfs/sea-sdci-final-inspections.pdf` → `work/corpus/docs/sea-sdci-final-inspections.txt`
   - note: issued as a memorandum to a councilmember and department director
10. **sea-permitting-2023** — https://www.seattle.gov/documents/Departments/CityAuditor/auditreports/2023/ConstructionPermittingAudit_final.pdf
   - listed on https://www.seattle.gov/city-auditor/reports · 1,337,295 bytes · local `work/corpus/pdfs/sea-permitting-2023.pdf` → `work/corpus/docs/sea-permitting-2023.txt`
11. **sea-astound-cable** — https://www.seattle.gov/documents/Departments/CityAuditor/auditreports/2026/AstoundCCBORAuditFinalReport.pdf
   - listed on https://www.seattle.gov/city-auditor/reports · 1,155,827 bytes · local `work/corpus/pdfs/sea-astound-cable.pdf` → `work/corpus/docs/sea-astound-cable.txt`
   - note: audit of a private cable franchisee's compliance, not a city department
12. **hou-fuel-card** — https://www.houstontx.gov/sites/default/files/migrated/controller/audit/reports/2026-03.pdf
   - listed on https://www.houstontx.gov/controller/audit/auditreports · 2,616,255 bytes · local `work/corpus/pdfs/hou-fuel-card.pdf` → `work/corpus/docs/hou-fuel-card.txt`
13. **hou-gsd-contract-mgmt** — https://www.houstontx.gov/sites/default/files/migrated/controller/audit/reports/2026-05.pdf
   - listed on https://www.houstontx.gov/controller/audit/auditreports · 659,085 bytes · local `work/corpus/pdfs/hou-gsd-contract-mgmt.pdf` → `work/corpus/docs/hou-gsd-contract-mgmt.txt`
14. **hou-hits-payroll** — https://www.houstontx.gov/sites/default/files/migrated/controller/audit/reports/2026-07.pdf
   - listed on https://www.houstontx.gov/controller/audit/auditreports · 1,877,102 bytes · local `work/corpus/pdfs/hou-hits-payroll.pdf` → `work/corpus/docs/hou-hits-payroll.txt`
   - note: cover page still carries the FY2026-03 fuel-card header block above the 2026-07 block
15. **hou-hr-hiring** — https://www.houstontx.gov/sites/default/files/migrated/controller/audit/reports/2027/2027-04_HR_Hiring_Process_Audit_Report-110226.pdf
   - listed on https://www.houstontx.gov/controller/audit/auditreports · 2,656,364 bytes · local `work/corpus/pdfs/hou-hr-hiring.pdf` → `work/corpus/docs/hou-hr-hiring.txt`
16. **csa-high-risk-2025-605** — https://www.auditor.ca.gov/wp-content/uploads/2026/10/2025-605-Report.pdf
   - listed on https://www.auditor.ca.gov/reports/2025-605/ · 2,092,848 bytes · local `work/corpus/pdfs/csa-high-risk-2025-605.pdf` → `work/corpus/docs/csa-high-risk-2025-605.txt`
   - note: state agency report; long (48 pp)
17. **csa-fi-cal-2026-039** — https://www.auditor.ca.gov/wp-content/uploads/2026/12/2026-039-Report.pdf
   - listed on https://www.auditor.ca.gov/reports/2026-039/ · 658,549 bytes · local `work/corpus/pdfs/csa-fi-cal-2026-039.pdf` → `work/corpus/docs/csa-fi-cal-2026-039.txt`
   - note: letter report to the Governor and legislative leaders on the State's progress implementing and operating the Financial Information System for California (FI$Cal); the office's report page titles it '2026-039 FI$Cal'
18. **chi-oig-q3-2026** — https://igchicago.org/wp-content/uploads/2026/10/OIG-Quarterly-Report-Third-Quarter-2026.pdf
   - listed on https://igchicago.org/publications/ · 986,427 bytes · local `work/corpus/pdfs/chi-oig-q3-2026.pdf` → `work/corpus/docs/chi-oig-q3-2026.txt`
   - note: quarterly operations report, not a program audit; page 1 is a cover image with no text layer
19. **chi-oig-pbc-q3-2026** — https://igchicago.org/wp-content/uploads/2026/10/OIG-Q3-2026-Public-Building-Commission-Report.pdf
   - listed on https://igchicago.org/publications/ · 595,605 bytes · local `work/corpus/pdfs/chi-oig-pbc-q3-2026.pdf` → `work/corpus/docs/chi-oig-pbc-q3-2026.txt`
   - note: quarterly PBC oversight report
20. **dal-express-business-center** — https://www.dallascityhall.com/departments/auditor/DCH%20Documents/Audit%20of%20Express%20Business%20Center.pdf
   - listed on https://www.dallascityhall.com/departments/auditor/Pages/2027-Audit-Reports.aspx · 408,820 bytes · local `work/corpus/pdfs/dal-express-business-center.pdf` → `work/corpus/docs/dal-express-business-center.txt`

## Contents by issuing body

- **City of San Diego Office of the City Auditor** — 7 reports, 391 pages
- **Seattle Office of City Auditor** — 4 reports, 112 pages
- **City of Houston Controller's Office - Audit Division** — 4 reports, 113 pages
- **California State Auditor** — 2 reports, 59 pages
- **City of Chicago Office of Inspector General** — 2 reports, 55 pages
- **City of Dallas Office of the City Auditor** — 1 reports, 19 pages

## Fetched but not included

- `csa-state-2026-006` — 2-page affidavit letter to the Secretary of State (2 pages, 2,130 chars); too short to be a useful chunk and not an audit finding report

## Full sha256 and byte counts

- `sd-contract-management` — 99e921ff26960022504625b0abebbfddf5de8bfe9b0f56066020d053b0b67743 (3,208,075 bytes)
- `sd-facility-maintenance` — dafc55c97252dae6f1e5329fe6eb9759a2eaae151e802c628007f8c8fe0234d5 (9,081,933 bytes)
- `sd-fleet-maintenance` — de8a242b2450bffccba04d0275f78537b8634f1bed900d351efe7e4e2b012f7f (4,871,319 bytes)
- `sd-fire-overtime` — 7250d42c5b56a501c7acb49a2bd1bbc1e10b50a6b6a12deaf82bb05fae1bc894 (11,617,653 bytes)
- `sd-trash-recycling` — 2a485bfaa7a8cd26785fff9a8bf50b3656632c4edf89dadc0b9208b06d9fdfe8 (9,101,678 bytes)
- `sd-sdpd-overtime` — 163b9cd057b29b05b8242b10c8bb674549d258cb4e2225ec7e5bc8771c0dd664 (3,910,824 bytes)
- `sd-user-fees` — ce8b7a8563b9c8875f4d15657bddde9939bcd3923446fdecd105fb4588b8fc49 (2,488,237 bytes)
- `sea-spu-solid-waste-billing` — 111a64e6994cf7f0671e108ccb243e1f7b1f37a47907e2bba780089fd5f9cda3 (1,005,496 bytes)
- `sea-sdci-final-inspections` — 544665176766e5ac4e1ab222f12542c85773a4d3cef9e528328d8d71b71ab620 (430,997 bytes)
- `sea-permitting-2023` — 83ee19ab3664679a48cb368378dc0d9766413e93d48f2ae54a82c65dc89a4c2d (1,337,295 bytes)
- `sea-astound-cable` — 24bf7acd019adf97e58571ac4588bdca590a88cad333b109a4d88c222a6c239f (1,155,827 bytes)
- `hou-fuel-card` — 34f9b717cf0f82fb3c264874ab6bb360d11932ba4a8fc95fc856f8f0e315a209 (2,616,255 bytes)
- `hou-gsd-contract-mgmt` — cfc7237a967f3fafd60676b3bcaedf35b5ffd45172fd619095e36d8efe4b8abf (659,085 bytes)
- `hou-hits-payroll` — 9796e72bf08563ef8a4685f2926671820080a84aa813aa762268d62f0942d913 (1,877,102 bytes)
- `hou-hr-hiring` — 8fbd98452f86b1f33ff3ce5e33cef75824920dd95e125c6f638df64a09bdf399 (2,656,364 bytes)
- `csa-high-risk-2025-605` — b9bdcb1285bb051288162e6474793a29f3ad69617936964a353f2d264317cada (2,092,848 bytes)
- `csa-fi-cal-2026-039` — 51c5affec33fe0c18a99196800d3256cf28fb41e75114122ee405878f79d03c4 (658,549 bytes)
- `chi-oig-q3-2026` — 6d7a28f10162db37db75c2c0259f85f0998943762383ee067c1a1f9ab84d8391 (986,427 bytes)
- `chi-oig-pbc-q3-2026` — 4e0938e31515857b70d548e82d844fc0199c28e255392209ff894e8bb0d3736f (595,605 bytes)
- `dal-express-business-center` — 144e06fc7247620242750723e9f75a6df8165fa50b12d3c26638ca747742ee35 (408,820 bytes)

## Known caveats for a reader pass

- Extracted text is `pypdf`, not `pdftotext`: page furniture (running headers, page numbers) and table cells come out in reading order, and a few pages are cover images with no text layer (noted per row where relevant). A verbatim quote must be checked against the same extracted text the reader was given — `claim_check.py` does exactly that.
- Do not publish findings from this set. It is training/eval input only; other cities' audit findings are not our claims until the operator decides and a human reads the page.

## Next step — the reader pass (Mac side, not run here)

This server has no `pdftotext` and no model server, so the corpus was fetched and converted here (`pypdf`, form-feed page breaks) and the reader was **not** run. The `work/corpus/docs/*.txt` files travel in the same tarball as this manifest (they are gitignored, like the PDFs).

First serve the model as usual (`kit/model/serving.md`), then from the repo root time a small pass:

```
python3 kit/agent/audit.py run --docs work/corpus/docs --workdir work/corpus/run1 --no-think --no-pdf --limit 10
```

`--limit 10` reads the first 10 of the 747 chunks and stops. Read the per-chunk lines it prints, then run the whole set:

```
python3 kit/agent/audit.py run --docs work/corpus/docs --workdir work/corpus/run1 --no-think --no-pdf
```

The reader appends every claim to `work/corpus/run1/claims.jsonl` and records each finished chunk in `claims.jsonl.done`. If a long run is interrupted (Ctrl-C, laptop sleeps, crash), run the same command with `--resume`: it keeps the claims already written and skips the chunks already in `.done`, so nothing is read twice. Without `--resume`, a run starts over from the first chunk and clears `claims.jsonl`.

```
python3 kit/agent/audit.py run --docs work/corpus/docs --workdir work/corpus/run1 --no-think --no-pdf --resume
```

- `--no-pdf` keeps the agent from trying to reconvert anything; the text files are already page-split.
- Timing for the full set is **not known** — the Austin run was one 15-page document. Use the `--limit 10` pass to measure seconds per chunk before committing to a full run.
- Output: `work/corpus/run1/claims.jsonl` → `claims.verified.jsonl` / `claims.dropped.jsonl` → `review.md` (the human sheet). Nobody ticks those boxes except a person; for this corpus the output is training data and statistics, not a receipt.

