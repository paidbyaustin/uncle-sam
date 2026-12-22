# Phase 2 — plan: turn the reader into a specialist

Status 2026-12-22: **corpus done, reader pass pending** (needs the model server, Mac-side).
Nothing in this file is spent or bought; the only open money question is at step 4.

## 1. Corpus (done)

`case-studies/02-corpus-manifest.md` + `corpus/manifest.jsonl`: 20 public audit reports from
6 offices (San Diego 7, Seattle 4, Houston 4, California SA 2, Chicago OIG 2, Dallas 1),
749 pages → **747 chunks** at `--max-chars 6000`. Every URL fetched 200, sha256 recorded twice
and matching, page count = `\f`-split page count. Text is in `work/corpus/docs/*.txt`
(gitignored), extracted with `pypdf`.

Chunk shape (measured 2026-12-22): median 2,003 chars, mean 2,024, max 5,205; 2 empty pages
(cover images, no text layer). That is ~600–1,500 tokens per chunk — comfortably in a 16k
context window.

Why 20 reports and not more: every report costs reader time (see step 2), and the eval this
proposes needs a clean held-out document split more than it needs volume. Grow later only if
the first eval says more data is the bottleneck.

## 2. Reader pass (next — Mac side)

With `llama-server` running (`kit/model/serving.md`), from the repo root:

```
python3 kit/agent/audit.py run --docs work/corpus/docs --workdir work/corpus/run1 --no-think --no-pdf --limit 10
```

Time it first (`time …`): seconds per chunk × 747 = the full-run estimate. Then the full pass
and, if interrupted, the same command plus `--resume` (skips chunks in `claims.jsonl.done`):

```
python3 kit/agent/audit.py run --docs work/corpus/docs --workdir work/corpus/run1 --no-think --no-pdf
```

Output: `work/corpus/run1/claims.jsonl` → `claims.verified.jsonl` (verbatim quote + page, or
dropped) → `claims.dropped.jsonl` → `review.md`. These are **training/eval data**, not a
receipt: nobody ticks boxes for publication here.

## 3. Dataset (`kit/agent/build_dataset.py`, already written)

```
python3 kit/agent/build_dataset.py --docs work/corpus/docs --claims work/corpus/run1/claims.verified.jsonl --out work/corpus/run1/train.jsonl --val-frac 0.1 --val-out work/corpus/run1/val.jsonl
```

- one example per chunk: the exact reader prompt + the claims whose quote is inside that
  chunk; a chunk with no surviving claim becomes the negative `{"status": "nothing_to_report"}`
- rows whose `decision` is not `None`/"agrees" are skipped, so dropped claims never train
- train/val split is by document sha1, so whole documents go to one side (no chunk leakage)
- expected size: ≤ 747 examples; positives = chunks with ≥1 claim (unknown until the pass
  runs), negatives = the rest. **747 is a small training set** — keep the LoRA light (below)
  and let the eval decide whether to grow the corpus.
- keep the Austin 15 human-agreed claims (weak seed: 143 verified) out of training, as an
  extra held-out check.

## 4. Base model + fine-tune (decision + spend gate — ask the operator first)

Open decision: which base. Candidates, all small open-weight and local-runnable:

- an **abliterated Qwen3.5-9B-class** checkpoint (consistent with the README's "Qwen3.5-9B
  class, ~6 GB in 4-bit"); train in 4-bit (QLoRA), merge, convert to GGUF for llama.cpp;
- **Bonsai-27B-Heretic** (the Dec 2026 reference reader) — bigger, slower to train, would
  need a rented GPU.

Recipe to propose (adjust after we see timing and data counts):
LoRA/QLoRA rank 16–32, alpha 32–64, target attention + MLP projections, lr 1e-4–2e-4, 1–3
epochs, max seq len 4096, bf16 or 4-bit base. No full fine-tune.

Compute: **$0 default** — a 9B QLoRA on the 16 GB M4 mini is feasible in theory but slow;
the alternative is a few hours on a rented GPU. No hardware purchase (standing decision).
Prices are not quoted here: verify live before asking for any spend.

Stop condition: if the fine-tune does not beat the stock abliterated base on the eval below,
it does not ship — the repo stays honest about what the base can do.

## 5. Eval card (the thing that makes the claim true)

Same frozen prompts, temperature 0, before (base) vs after (fine-tuned):

1. **JSONL validity** — reply parses into the claim schema (line-level).
2. **Quote survival rate** — share of proposed claims whose verbatim quote is on the cited page
   (`claim_check.py`, the same check the pipeline uses).
3. **Claim yield** — claims per page on the held-out documents, and negatives kept quiet
   (chunks that should say `nothing_to_report` and did).
4. **Agreement with the human-gold set** (Austin 15 + any ticked rows) — precision/recall
   against a person's read, not against the model.
5. **Refusal rate / accuracy** on `kit/verify/harness.py` and **KL divergence** on
   `kit/verify/kl_check.py` prompt set — so the ablation + tuning cost is measured, not assumed.

Decision rule: ship the fine-tune only if (2) and (3) improve on the base without (5)
regressing materially. Report the numbers as a table in `docs/` and link it from README; keep
the wording "fine-tuned on 20 public audit reports (747 chunks)" next to them.

## 6. Order of work

1. Mac: reader pass (`--limit 10` timing → full / `--resume`).
2. Build the dataset; report train/val/positive/negative counts.
3. Choose base + compute (operator says go); run QLoRA; merge; convert to GGUF.
4. Run the eval card (before/after); publish the table; update README; post.
