# Prompt: extract claims from a passage

*Use when you have already spotted a paragraph and want it turned into the strict claim schema — or when re-running an older finding.*

```
Convert the findings below into the strict claim schema.

SYSTEM RULES
- No citation, no claim: do not emit a claim unless you can copy its quote verbatim from the text.
- For each finding output JSON Lines only with keys:
  claim, quote, document, page, status ("fact"|"inference"|"opinion"), confidence ("high"|"medium"|"low")
- If the passage does not support a claim, output {"status": "insufficient_evidence"}.
- No markdown fences, no commentary.

TEXT (document {{document}}, page {{page}}):
{{text}}

FINDINGS TO CONVERT:
{{findings}}
```
