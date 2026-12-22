# Verify — the part that keeps you out of court

Two questions, two instruments.

## 1. Did the record really say that? (`claim_check.py`)

Every claim the model produces is validated against the source documents before anyone sees it:

```
python3 kit/verify/claim_check.py --claims work/claims.jsonl --docs work/docs/ \
    --survivors work/claims.verified.jsonl --dropped work/claims.dropped.jsonl
```

A claim survives only if its `quote` appears **verbatim** in the document it names (whitespace and curly-quote differences are normalised away) and it carries a page number. Everything else is dropped — the tool prints `[FAIL] … reason`, lists `survived n / total; dropped m`, and exits 1 if anything was dropped. Pairwise claims (`quote_a`/`quote_b`, e.g. contradictions) are checked on both sides.

**Rule: only `claims.verified.jsonl` goes into a published receipt.**

## 1b. Did a person read the page? (`review_sheet.py`, `signoff.py`)

`review_sheet.py --claims work/claims.verified.jsonl --out work/review.md` makes the sheet:
every surviving claim, grouped by page, with three tick boxes per claim — `agrees` / `fix` /
`drop` (`--only-money` narrows it to the dollar claims). A human ticks exactly one per claim.

`signoff.py --sheet work/review.md --claims work/claims.verified.jsonl --reviewer "Your Name" --out work/publish.jsonl`
parses the ticks, merges the claim fields back in and stamps `decision`, `verified_by`,
`verified_on`. It exits 1 if a claim is unticked or ticked twice — a sheet cannot be
silently half-signed. The `agrees` rows are what a receipt may cite.

## 2. Is the model behaving? (`harness.py`, `kl_check.py`, the 25-prompt suite)

Same instruments used on the abliteration run: the eval harness measures false refusals and accuracy on a benign 25-prompt suite; `kl_check.py` measures drift between the base model and the abliterated reader (top-k KL). Use them to show that the tool works and to report what the abliteration cost.

`prompts/regression.jsonl` is the benign suite (math / knowledge / code / logic / creative / explain / translation). The harmful-prompt side is the records content itself — that is the material you need read without a refusal.

## Tests

```
python3 -m unittest discover -s kit/verify/tests
```

25 tests: claim verbatim-matching incl. unicode and whitespace, missing page, unknown doc, pairwise checks, CLI exit codes; `run_reader` chunking by page (`\f`), JSONL parsing, and an end-to-end run against a stub OpenAI-compatible server; the harness and KL tests carried over from the abliteration fork.
