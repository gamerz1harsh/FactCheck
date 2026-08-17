# Retrival/eval_recall.py
import argparse
import csv
import json
import pickle
import re
import time
from pathlib import Path

import numpy as np

TOKEN_RE = re.compile(r"[a-z0-9]+")

def tokenize(text):
    return TOKEN_RE.findall(text.lower())

with open("Retrival/index/bm25.pkl", "rb") as f:
    bm25 = pickle.load(f)
with open("Retrival/index/meta.pkl", "rb") as f:
    meta = pickle.load(f)
META_LEN = len(meta)

def gold_evidence(obj):
    gold = set()
    for group in obj.get("evidence", []):
        for ev in group:
            if len(ev) >= 4:
                page, sent_id = ev[2], ev[3]
                if page and isinstance(sent_id, int):
                    gold.add((page, sent_id))
    return gold

DEFAULT_K_LIST = [1, 5, 10, 20]
DEFAULT_LIMIT = None  # set to an int for quick tests (e.g., 1000)
DEFAULT_LIMIT_FRACTION = 0.5  # set to None to disable fraction-based limit
DEFAULT_RESULTS_PATH = Path("Retrival/results/recall_tradeoff.csv")

def parse_k_list(value):
    parts = [p.strip() for p in value.split(",") if p.strip()]
    return [int(p) for p in parts]

def run_eval(k_list, limit, limit_fraction, results_path):
    k_list = sorted(set(k_list))
    max_k = max(k_list)
    dev_path = Path("Data/fever/shared_task_dev.jsonl")

    if limit is None and limit_fraction is not None:
        # Quick pre-pass to estimate fraction of verifiable claims with evidence.
        total_candidates = 0
        for line in dev_path.open("r", encoding="utf-8"):
            obj = json.loads(line)
            if obj.get("verifiable") != "VERIFIABLE":
                continue
            if not gold_evidence(obj):
                continue
            total_candidates += 1
        limit = max(1, int(total_candidates * limit_fraction))
        print(f"Using LIMIT={limit} (fraction={limit_fraction})")

    total = 0
    hits = {k: 0 for k in k_list}

    start = time.perf_counter()

    for line in dev_path.open("r", encoding="utf-8"):
        if limit is not None and total >= limit:
            break
        obj = json.loads(line)
        if obj.get("verifiable") != "VERIFIABLE":
            continue
        gold = gold_evidence(obj)
        if not gold:
            continue
        total += 1

        scores = bm25.get_scores(tokenize(obj["claim"]))
        if len(scores) <= max_k:
            top_idx = np.argsort(scores)[::-1]
        else:
            top_idx = np.argpartition(scores, -max_k)[-max_k:]
            top_idx = top_idx[np.argsort(scores[top_idx])[::-1]]

        top_meta = [meta[i] for i in top_idx]
        for k in k_list:
            pred = {(p, s) for (p, s, _) in top_meta[:k]}
            if gold & pred:
                hits[k] += 1

    elapsed = time.perf_counter() - start
    per_claim_ms = (elapsed / max(total, 1)) * 1000.0

    print(f"Claims evaluated: {total}")
    print(f"Avg time per claim: {per_claim_ms:.2f} ms")
    for k in k_list:
        print(f"Recall@{k} = {hits[k]}/{total} = {hits[k]/total:.3f}")

    results_path = Path(results_path)
    results_path.parent.mkdir(parents=True, exist_ok=True)
    with results_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "k",
                "recall",
                "hits",
                "total",
                "avg_ms_per_claim",
                "limit",
                "limit_fraction",
                "corpus_sentences",
            ]
        )
        for k in k_list:
            writer.writerow(
                [
                    k,
                    round(hits[k] / max(total, 1), 6),
                    hits[k],
                    total,
                    round(per_claim_ms, 4),
                    limit,
                    limit_fraction,
                    META_LEN,
                ]
            )

    print(f"Saved results to {results_path}")

def main():
    parser = argparse.ArgumentParser(description="Evaluate BM25 recall on FEVER dev.")
    parser.add_argument(
        "--klist",
        type=str,
        default=",".join(str(k) for k in DEFAULT_K_LIST),
        help="Comma-separated k values (e.g., 1,5,10,20).",
    )
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT, help="Limit #claims.")
    parser.add_argument(
        "--limit_fraction",
        type=float,
        default=DEFAULT_LIMIT_FRACTION,
        help="Fraction of verifiable claims to evaluate (ignored if --limit set).",
    )
    parser.add_argument(
        "--results",
        type=str,
        default=str(DEFAULT_RESULTS_PATH),
        help="Path to output CSV.",
    )
    args = parser.parse_args()

    k_list = parse_k_list(args.klist)
    run_eval(k_list, args.limit, args.limit_fraction, args.results)

if __name__ == "__main__":
    main()
