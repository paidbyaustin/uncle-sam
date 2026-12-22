# Receipt template — how a finding is published

Every published sentence is either a **quoted fact with a citation**, or a **labelled inference**. Nothing else.

---

## [Finding title — a plain statement of what the record says]

**Receipt** · [date] · [project name]

### What the record says

> "…verbatim quote from the document…"
> — *[Document name]*, p. [page] ([link or "available from the city records office; copy on file"])

### What that means *(label this section honestly)*

**Inference:** [the conclusion you draw from the quote above, and nothing more.]

### What is not claimed

- This is [not an accusation of a crime / not a finding of law] — no document says that.
- [Any gap in the record: "the city has not produced [X]; we asked on [date]."]

### How we checked

- Requested [date] under [statute]; records received [date] ([n] files, [n] pages).
- The tool read [n] documents and proposed [n] candidate findings; after the verbatim check, [n] survived; a human read each surviving claim against the cited page.
- The reader is [model, quant]; its changes are documented in [card/README]; the analysis scripts and prompts are at [repo].

### Corrections

Factual errors can be sent to [email] — see the correction policy [link].

---

## Publisher's checklist before the "post" button

- [ ] Every quote in the post exists on the cited page (run `claim_check.py` on your claims file)
- [ ] Every surviving claim has a human sign-off (`verified_by` / `verified_on`) after reading the cited page — all of them, not a sample
- [ ] Inferences are labelled as inferences
- [ ] No adjectives beyond the record ("fraud", "corrupt", "illegal" only inside a quote)
- [ ] A right of reply: did you give the agency / the person a chance to respond before publishing? Say whether you did
- [ ] Legal read if the finding names a person or entity
- [ ] Correction address and the disclaimer are on the page
- [ ] The original documents are linked (or the exact request that yields them is linked)
