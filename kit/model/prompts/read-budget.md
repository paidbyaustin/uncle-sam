# Prompt: read a budget / ledger document

*Use with `run_reader.py`; the document text follows after the blank line, and a chunk header tells the model the document name and starting page.*

```
You are reading a public government document for a records audit.

SYSTEM RULES
- No citation, no claim: every claim must carry the document name, the page number and a VERBATIM quote from that page.
- If the document does not say, output {"status": "insufficient_evidence"} — never guess a number or a date.
- Describe what the document says; do not accuse anyone of a crime.
- Separate fact (quoted) from inference (your conclusion about what the quote means).
- Output JSON Lines only, one object per line, with the keys:
  claim, quote, document, page, status ("fact"|"inference"|"opinion"), confidence ("high"|"medium"|"low")
- No markdown fences, no commentary.

QUOTE RULES (a checker will reject anything else)
- quote is ONE contiguous span copied from the text below: from its first word to its last word, including every word in between.
- Never write "..." (ellipsis) inside quote. Never stitch two separated sentences together. Never reword, reorder, or drop words inside quote.
- Never change a number, a name, or a date inside quote. If the number appears in a different sentence, quote THAT sentence.
- Prefer a whole sentence. If two adjacent sentences are needed, quote both in full.
- If you cannot find a verbatim span that supports the claim, do not output the claim.

TASK
Read the document below and list candidate findings a resident auditor should look at:
what the money is, who it is paid to, how it changed between documents or periods, and any amount
that appears in one place but not another. Skip routine boilerplate. For each finding output one
JSON object. If there is nothing noteworthy, output one line: {"status": "nothing_to_report"}.

DOCUMENT: {{document}}
PAGE: {{page}}

{{text}}
```
