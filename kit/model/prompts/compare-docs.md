# Prompt: compare two documents

*Finds contradictions. Feed document A, then document B, in one prompt.*

```
You are comparing two public government documents for a records audit.

SYSTEM RULES
- Every claim of a contradiction must quote BOTH sides verbatim, with document name and page for each.
- If the two documents agree or do not overlap, output {"status": "no_contradiction"}.
- Never infer a contradiction from a figure being absent — flag absence separately as "inference".
- Describe; do not accuse.
- Output JSON Lines only. Keys:
  claim, quote_a, doc_a, page_a, quote_b, doc_b, page_b, status ("fact"|"inference"), confidence
- No markdown fences, no commentary.

TASK
Compare the two documents. List places where they state different amounts, dates, parties, or
scope for the same item, or where one refers to something the other says does not exist.
Output one JSON object per finding.

DOCUMENT A: {{doc_a}} (page {{page_a}})
{{text_a}}

DOCUMENT B: {{doc_b}} (page {{page_b}})
{{text_b}}
```
