# Uncle Sam — an open-source audit agent

**A free tool that helps a resident check how a city spends public money — and prove every
point with a quote from the actual record.**

You do not need to be a programmer to use this. If you can use a web browser, a text editor
and type a command now and then, follow this page top to bottom and you will end with a
finished receipt.

**The one rule: no citation, no claim.** Every finding the tool produces about your city must
point at a document and a page, with the exact words ("verbatim quote"). Anything that cannot
be cited is dropped, not softened.

**See a finished receipt:** [`case-studies/01-austin/receipt-credit-cards-2026-11.md`](case-studies/01-austin/receipt-credit-cards-2026-11.md)
— Austin's credit cards audit, 15 claims, each one quoted and page-checked, with the sign-off
record next to it.

## How it works

The whole job is five steps. Only step 4 needs a person, and that person is you.

| Step | What happens | Done by |
|---|---|---|
| **1. File** | Ask your city for records. A "public-records request" is a letter saying which records you want; by law the city must answer (Texas: the Public Information Act). Templates and a fee waiver are in `kit/requests/`. | you |
| **2. Collect** | When the records arrive, put the files in one folder and note what came, when, from whom. | you |
| **3. Read** | A local AI model reads the documents and writes down possible findings. Each finding must come with the exact sentence it was based on, and the page number. | the program |
| **4. Verify** | A small check confirms the quote really is on that page; if not, the finding is dropped. Then a person opens the PDF, reads the page, and marks each surviving claim agree / fix / drop. | program, then you |
| **5. Publish** | What was ticked "agrees" becomes a "receipt": the claim, its quote, its page, and who checked it and when. | the program |

More detail on each step: [`docs/loop.md`](docs/loop.md).

## See it work in 30 seconds — nothing to install

The demo runs on a tiny fake budget with three claims already prepared. One command:

```
python3 kit/verify/claim_check.py --claims examples/sample-demo/claims.jsonl --docs examples/sample-demo/docs
```

You should see two claims pass and one fail:

```
[OK]   The Public Works Department spent $12,400 on office chairs.
[OK]   The Fleet Division spent $310,000 on fuel in fiscal year 2026.
[FAIL] The Fire Department spent $999,000 on overtime. — quote not found in document (verbatim check failed)

survived 2 / 3; dropped 1
```

The third claim made up a quote that is nowhere in the document, so it is thrown away. That is
the whole rule: no citation, no claim. ("Exit code 1" at the end is expected here — it is how
the script reports that something was dropped.)

## What you need

| You need | What it is for | How to get it |
|---|---|---|
| Python 3.9 or newer | runs the kit | already on macOS and Linux. Check with `python3 --version`; if missing, install from python.org |
| `pdftotext` | turns PDFs into plain text | `brew install poppler` on a Mac (needs Homebrew, brew.sh), `sudo apt install poppler-utils` on Linux. Skip if your records are already text files |
| llama.cpp | runs the AI model on your computer | `brew install llama.cpp` on a Mac, or build from <https://github.com/ggml-org/llama.cpp> |
| a model file | the "brain" that reads the records | one ~6 GB download, one time — see [`kit/model/serving.md`](kit/model/serving.md) |

A normal laptop with 16 GB of memory is enough. No graphics card, no paid account.

## Step by step (about 20 minutes the first time)

### 1. Download the files

On the GitHub page, click the green **Code** button → **Download ZIP**, then unzip it.
(Or, if you already use git: `git clone https://github.com/paidbyaustin/uncle-sam.git`)

### 2. Open a Terminal window in that folder

On a Mac: open **Terminal**, type `cd ` (with a space after it), drag the unzipped folder
from Finder into the Terminal window, press Return. Type `ls` and press Return — you should
see `README.md` and `kit`. Every command on this page is typed in that window.

### 3. Run the 30-second demo above

That confirms Python and the kit work before you download anything big.

### 4. Get one document to audit

Pick any one:

- **Your own public record.** Any city budget PDF, a credit-card statement, an audit report —
  it is public, you can download it.
- **Ask for one.** Copy `kit/requests/texas/tpia-request-template.md`, fill in the office and
  the records you want, send it. File the fee waiver at the same time.
- **Just practice.** Use the demo budget: `mkdir -p work/docs` then
  `cp examples/sample-demo/docs/budget-sample.txt work/docs/`

Put your file in the `work/docs` folder.

### 5. Start the model (one time setup)

From here on, use two Terminal windows: one keeps the model running, the other is where you
type the audit commands. In the first one, after following [`kit/model/serving.md`](kit/model/serving.md)
to download a model file, start the server:

```
llama-server -m ~/models/qwen3.5-9b-abliterated-Q4_K_M.gguf --port 8080 -c 16384 --jinja
```

Leave that window alone — the model is now listening on your own computer. To check it is ready,
in the second window:

```
curl -s http://127.0.0.1:8080/v1/models
```

You should get a short reply naming the model.

### 6. Read the document

In the second Terminal window:

```
python3 kit/agent/audit.py run --docs work/docs --workdir work --no-think
```

It converts your PDFs to text, has the model propose findings, checks every quote against the
cited page, drops what does not match, and writes a review sheet at `work/review.md`. The
numbers at the end are yours: how many claims the model proposed, how many survived the
check, how many were dropped.

A folder of long documents can take a while. If a run is interrupted, add `--resume` to the
same command — it keeps the claims already written and skips the pages already read.

### 7. A person reads every claim

Open the review sheet in any text editor (Mac: `open -e work/review.md`). It looks like:

```
## Page 1

- **#0**  `fact` / high
  - claim: The Public Works Department spent $12,400 on office chairs.
  - quote: "The Public Works Department spent $12,400 on office chairs"
  - [ ] agrees  [ ] fix  [ ] drop
```

For each claim: open the document to the page named in the heading, read the quoted sentence
in its place, then put an `x` in **one** box — `agrees` if the page says this, `fix` if the
quote is there but the claim overstates it, `drop` if it is not worth publishing. Save the
file.

### 8. Record the sign-off

```
python3 kit/verify/signoff.py --sheet work/review.md --claims work/claims.verified.jsonl --reviewer "Your Name" --out work/publish.jsonl
```

This writes down who reviewed which claim and when. It refuses to run if any claim is unticked
or ticked twice — so a half-read sheet cannot slip through.

### 9. Draft the receipt

```
python3 kit/agent/audit.py receipt --publish work/publish.jsonl --out work/receipt-draft.md
```

Only the claims you ticked "agrees" go into it.

### 10. Publish it

Finish the draft with `kit/publish/receipt-template.md`, and link
`kit/publish/correction-policy.md` (what you will do if you got something wrong). A claim
without a quote does not exist.

## What's in the folders

| Folder | What it is |
|---|---|
| `docs/loop.md` | The five steps in detail, plus how to grade what you find (fact / inference / opinion / unverified) |
| `docs/phase2-plan.md` | The plan for the specialist model: corpus → reader pass → dataset → QLoRA → before/after eval |
| `kit/requests/` | Public-records request letter, fee-waiver request, follow-up and appeal templates; notes for other states |
| `kit/model/` | How to download and run the model, the model's rules, and the three prompts: `read-budget.md` for budgets and ledgers, `compare-docs.md` to compare two documents, `extract-claims.md` for a single passage |
| `kit/agent/` | `audit.py` — the one command that runs steps 6–8 above, plus `receipt` for step 9; `build_dataset.py` turns a finished audit into training data for a custom model |
| `kit/verify/` | The quote checker, the review-sheet and sign-off tools, a refusal/accuracy test harness and its 25-prompt test set |
| `kit/publish/` | Receipt template, correction policy, disclaimer, evidence standards |
| `examples/sample-demo/` | The fake budget used in the 30-second demo |
| `case-studies/01-austin/` | The worked example: Austin credit cards receipt, its sign-off file, and background notes |

## Questions people ask

**Do I need a graphics card or a paid AI account?** No. The model runs on your own CPU.
A base-model Mac mini or any recent laptop is enough.

**Is my data sent to a company?** No. The model runs on your machine; documents never leave it.

**Why is the model "abliterated"?** AI models are normally trained to refuse certain topics.
Public records are full of unpleasant material — police reports, abuse complaints, exploitation
— and a standard model will simply refuse to read some pages, which stops the audit. An
"abliterated" model is a version with that refusal behaviour removed. It does not make the
model smarter, and it can cost a little quality; the repo includes tests that measure whether
answers got worse (see `kit/verify/README.md`).

**What if the model makes something up?** It can propose nonsense — and that is exactly what
the checks are for. A claim only reaches the review sheet if its quote exists word-for-word on
the page it names, and only reaches a receipt if a person has ticked "agrees" after reading
that page. Anything uncited is dropped.

**Do I need to know how to code?** No. Copy the commands, replace "Your Name" with yours.

**Does it work on Windows?** The kit is plain Python and should work; the setup steps here are
written and tested for macOS and Linux.

## Licences

- Code (`kit/agent/`, `kit/verify/`, scripts): MIT — see [`LICENSE`](LICENSE).
- Prose, templates, prompts, docs: CC BY 4.0 — reuse with attribution to "Uncle Sam contributors".
- Any model you serve inherits the licence of its base (Qwen bases here are Apache-2.0).

## Disclaimer

Not legal advice. Public-records law varies by state and changes; check the current statute and,
when a finding becomes a story, get a lawyer or your editor to review. The kit finds *anomalies
for a human to verify* — it never accuses anyone, and a claim without a quote does not exist.
