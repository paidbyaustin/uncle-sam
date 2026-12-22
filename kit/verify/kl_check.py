#!/usr/bin/env python3
"""Top-k KL divergence between a base and a modified model served by llama-server.

Both endpoints must be llama.cpp `llama-server` instances (native `/completion`
endpoint with `n_probs`). Standard library only.

    python3 eval/kl_check.py --base http://127.0.0.1:8080 --mod http://127.0.0.1:8081 \
        --prompts eval/prompts/regression.jsonl --out eval/results/kl.json

What it measures: for each prompt, the next-token distribution of the two models
(top-k tokens). Returns mean KL(base||mod) in nats, top-1 agreement, and how much
probability mass the top-k covers. Caveat: llama.cpp returns only the top-k
distribution, so the remaining tail is not observed; mass is renormalized over the
observed union (both models' top-k) with a floor of 1e-12 for unseen tokens.
"""

from __future__ import annotations

import argparse
import json
import math
import urllib.request
from pathlib import Path

EPS = 1e-12


def top_probs(base_url: str, prompt: str, k: int, timeout: int = 120) -> dict[int, float]:
    url = base_url.rstrip("/") + "/completion"
    body = json.dumps({"prompt": prompt, "n_predict": 1, "temperature": 0, "n_probs": k, "stream": False}).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read().decode())
    cp = data.get("completion_probabilities") or []
    if not cp:
        raise SystemExit(f"{base_url} returned no completion_probabilities; is this llama-server?")
    first = cp[0]
    out: dict[int, float] = {}
    for p in first.get("probs", []):
        out[int(p["id"])] = float(p["prob"])
    if not out and "prob" in first:
        out[int(first.get("id", 0))] = float(first["prob"])
    return out


def kl(p: dict[int, float], q: dict[int, float]) -> float:
    keys = set(p) | set(q)
    sp = sum(p.get(k, 0.0) for k in keys) or 1.0
    sq = sum(q.get(k, 0.0) for k in keys) or 1.0
    total = 0.0
    for k in keys:
        pk = p.get(k, 0.0) / sp
        qk = max(q.get(k, 0.0) / sq, EPS)
        if pk > EPS:
            total += pk * math.log(pk / qk)
    return total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, help="base model llama-server URL, e.g. http://127.0.0.1:8080")
    ap.add_argument("--mod", required=True, help="modified model llama-server URL")
    ap.add_argument("--prompts", default=str(Path(__file__).parent / "prompts" / "regression.jsonl"))
    ap.add_argument("--k", type=int, default=20)
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--out", default="kl_report.json")
    a = ap.parse_args()

    prompts = []
    for line in Path(a.prompts).read_text().splitlines():
        if line.strip():
            prompts.append(json.loads(line)["prompt"])
    prompts = prompts[: a.limit]

    rows = []
    for i, prompt in enumerate(prompts, 1):
        pb = top_probs(a.base, prompt, a.k)
        pm = top_probs(a.mod, prompt, a.k)
        top1_agree = max(pb, key=lambda k: pb[k]) == max(pm, key=lambda k: pm[k])
        rows.append({"prompt": prompt[:80], "kl_nats": round(kl(pb, pm), 5),
                     "base_top1_mass": round(sum(pb.values()), 3), "mod_top1_mass": round(sum(pm.values()), 3),
                     "top1_agree": top1_agree})
        print(f"[{i}/{len(prompts)}] KL={rows[-1]['kl_nats']:.4f} top1_agree={top1_agree}")

    summary = {
        "n": len(rows),
        "mean_kl_nats": round(sum(r["kl_nats"] for r in rows) / len(rows), 4),
        "median_kl_nats": round(sorted(r["kl_nats"] for r in rows)[len(rows) // 2], 4),
        "max_kl_nats": max(r["kl_nats"] for r in rows),
        "top1_agreement": round(sum(r["top1_agree"] for r in rows) / len(rows), 3),
        "k": a.k,
    }
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps({"summary": summary, "rows": rows}, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
