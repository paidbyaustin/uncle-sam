# Serving the reader model

The reader is an open-weight model running on your own machine. Nothing leaves it — which is the point: you are handling other people's records and possibly your sources' documents.

## Which model

- **Base:** Qwen3.5-9B class instruction model (~9 B parameters). In 4-bit GGUF that is ≈ 6 GB — it fits a 16 GB laptop/Mac, and runs at ~10 tokens/s on an M4-class chip.
  Any 9B-class GGUF works: search Hugging Face for `Qwen3.5-9B abliterated GGUF` (or your own abliteration) and pick a Q4_K_M file (~6 GB); no account needed.
- **Abliterated build** (recommended for records work): use a published abliterated Qwen3.5-9B GGUF, or make your own from the fork — see [heretic fork](https://github.com/paidbyaustin/heretic) and the smoke-tested pipeline in its `cards/`/`eval/`. Why: police reports, abuse complaints and exploitation records are exactly what stock safety filters refuse to read. That refusal is a false positive that stops the work; ablating it costs a small amount of model quality, measured by KL divergence (target: lowest KL among runs that clear refusals).
- **Bigger is better if you have the RAM:** a 27B Q4 (~17 GB) fits a 24 GB+ GPU or a 32 GB Mac.
- **What the reference machine is running (Dec 2026):** `Bonsai-27B-Heretic` — 26.9 B params, **Q2_0** (~7.7 GB), 32k context, served by the `com.hermes.llama-server` LaunchAgent at 127.0.0.1:8080. Q2 is the lowest practical quant — expect more errors than Q4; swap to a Q4 9B (~6 GB) or Q4 27B (~17 GB) when quality matters. Always read the live model id from `curl -s http://127.0.0.1:8080/v1/models`, not from a saved plist copy.

## Run it

With [llama.cpp](https://github.com/ggml-org/llama.cpp) installed (`brew install llama.cpp` on macOS; build from source otherwise — you need `llama-server` on your PATH):

```
llama-server -m ~/models/qwen3.5-9b-abliterated-Q4_K_M.gguf --port 8080 -c 16384 --jinja
```

Then check it: `curl -s http://127.0.0.1:8080/v1/models`.

`-c 16384` is the context window: keep chunks under what fits. When a document is longer than the window, split it at a paragraph boundary and keep the page number in the chunk header (the prompts tell the model to put the page on every claim).

## Determinism

Set temperature 0 for extraction work (the prompts do). `run_reader.py` calls `/v1/chat/completions` with `temperature: 0`.

## Using the model — two ways

1. **Chat client** with an OpenAI-compatible endpoint: point it at `http://127.0.0.1:8080/v1` (model id from `/v1/models`). Good for asking follow-up questions.
2. **`run_reader.py`** — batch mode for the loop:

```
python3 kit/model/run_reader.py --docs work/docs --prompt kit/model/prompts/read-budget.md --out work/claims.jsonl --no-think
```

It feeds each document (chunked as needed) to the model and appends the model's JSON Lines to `work/claims.jsonl`. Then run `kit/verify/claim_check.py`.

**Thinking models need `--no-think`.** Bonsai-27B-Heretic (the reader on the Dec 2026 Mac mini) is a thinking model: without the flag it spends the whole 4,096-token budget inside `<think>` and returns empty `content` (`finish=length`). With `--no-think` (server-side `chat_template_kwargs: {"enable_thinking": false}`) the same page returned 5 schema-valid claims in seconds. The runner warns `reasoning_only_replies>0` when this happens — use the flag or raise `--max-tokens`.
