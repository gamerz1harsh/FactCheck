"""
build_bm25.py
=============

Builds a sentence-level BM25 (Okapi) index from the filtered Wikipedia corpus.

Usage:
    python src/build_bm25.py

Input:
    data/generated/wiki_filtered.jsonl  -- filtered Wikipedia pages (FEVER evidence pages only)

Output:
    data/generated/index/bm25.pkl       -- pickled BM25Okapi index
    data/generated/index/meta.pkl       -- list of (page_id, sent_id, sent_text) tuples
"""

import json
import pickle
import re
from pathlib import Path

from rank_bm25 import BM25Okapi


# --- Constants -------------------------------------------------------------
WIKI_FILTERED_PATH = Path("data/generated/wiki_filtered.jsonl")
INDEX_DIR = Path("data/generated/index")


def tokenize(text: str) -> list[str]:
    """Lowercase alphanumeric tokenization used by the BM25 index."""
    return re.findall(r"[a-z0-9]+", text.lower())


def main() -> None:
    """Parse filtered Wikipedia JSONL and build/export the BM25 index."""
    corpus: list[list[str]] = []   # tokenized sentences
    meta: list[tuple[int, int, str]] = []  # (page_id, sent_id, sent_text)

    # Each JSONL line is one Wikipedia page with "lines" = TSV sentences:
    #   sent_id \t sentence_text  (one entry per line)
    with WIKI_FILTERED_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            page_id = obj.get("id")
            lines = obj.get("lines", "")

            for row in lines.split("\n"):
                if not row.strip():
                    continue

                parts = row.split("\t", 1)
                if len(parts) != 2:
                    continue

                sent_id, sent_text = parts
                if not sent_id.isdigit():
                    continue

                toks = tokenize(sent_text)
                if not toks:
                    continue

                corpus.append(toks)
                meta.append((page_id, int(sent_id), sent_text))

    # Build the BM25 Okapi index over the tokenized sentence corpus
    bm25 = BM25Okapi(corpus)

    # Persist index and metadata
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    with (INDEX_DIR / "bm25.pkl").open("wb") as f:
        pickle.dump(bm25, f)
    with (INDEX_DIR / "meta.pkl").open("wb") as f:
        pickle.dump(meta, f)

    print(f"Indexed {len(meta)} sentences.")


if __name__ == "__main__":
    main()