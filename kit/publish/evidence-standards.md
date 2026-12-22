# Evidence standards — the ladder and the rules

The single place where a civic-audit project lives or dies is whether a reader can check a claim.

## The ladder

| Status | What it means | Example |
|---|---|---|
| **fact** | A source document says it, and the exact words are quoted with a page | The adopted budget line reads "$1,400,000" — *FY27 budget*, p. 14 |
| **inference** | A conclusion drawn from facts; say which facts | "The division was funded in the amendment but not in the adopted budget" — from documents A p.4 and B p.9 |
| **unverified** | Someone said it, no document yet | "A city employee said the audit was delayed." Mark it; don't present it as fact |
| **opinion** | Your judgment or someone's | "This spending doesn't match the council's stated priority." Label it |

## The rules

1. **No citation, no claim.** If you can't point to a document and a page, don't write the sentence.
2. **Verbatim means verbatim.** Whitespace and typography may vary; words may not. Run `claim_check.py`.
3. **Quote the whole sentence.** A fragment can invert meaning.
4. **No adjectives the record doesn't use.** Write what the record says; let a reader decide whether it is "fraud".
5. **Absence is not proof.** "The city didn't produce X" is a fact about the request, not evidence about the world — say which one it is.
6. **Give the other side a chance.** Ask the agency or person for comment before publishing a finding that names them. Record whether they replied. Include the reply.
7. **Show your work.** The requests, the document list, the scripts and the model are part of the receipt.
8. **Numbers carry their year and their fund.** Most audit errors are wrong-year or wrong-fund matches.
