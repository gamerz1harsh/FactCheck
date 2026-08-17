"""
query_bm25.py
=============

Interactive BM25 retrieval demo. Given a claim, prints the top-k
evidence sentences from the filtered Wikipedia index.

Usage:
    python src/query_bm25.py [--k <5>] [--query "your claim text"]

Input:
    data/generated/index/bm25.pkl  -- pickled BM25Okapi index
    data/generated/index/meta.pkl  -- (page_id, sent_id, sent_text) metadata
"""

import argparse
import pickle
import re
from pathlib import Path


# --- Constants -------------------------------------------------------------
INDEX_DIR = Path("data/generated/index")


def tokenize(text: str) -> list[str]:
    """Lowercase alphanumeric tokenization matching the indexing step."""
    return re.findall(r"[a-z0-9]+", text.lower())


def load_index():
    """Load the pickled BM25 index and its sentence metadata."""
    with (INDEX_DIR / "bm25.pkl").open("rb") as f:
        bm25 = pickle.load(f)
    with (INDEX_DIR / "meta.pkl").open("rb") as f:
        meta = pickle.load(f)
    return bm25, meta


def search(bm25, meta, query: str, k: int = 5) -> list[tuple[float, int, int, str]]:
    """
    Score every sentence against the query and return the top-k results.

    Returns a list of (score, page_id, sent_id, sent_text) tuples, best first.
    """
    scores = bm25.get_scores(tokenize(query))
    top_idx = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]

    results = []
    for i in top_idx:
        page_id, sent_id, sent_text = meta[i]
        results.append((scores[i], page_id, sent_id, sent_text))
    return results


def main() -> None:
    """Print the top-k evidence sentences for the given query."""
    parser = argparse.ArgumentParser(description="Retrieve top-k BM25 evidence.")
    parser.add_argument("--k", type=int, default=5, help="Number of results (top-k).")
    parser.add_argument(
        "--query",
        type=str,
        default="Nikolaj Coster-Waldau worked with the Fox Broadcasting Company.",
        help="Claim text to search.",
    )
    args = parser.parse_args()

    bm25, meta = load_index()

    for score, page_id, sent_id, sent_text in search(bm25, meta, args.query, k=args.k):
        print(f"{score:.3f}\t{page_id}\t{sent_id}\t{sent_text}")


if __name__ == "__main__":
    main()
