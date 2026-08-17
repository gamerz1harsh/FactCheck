"""
filter_wiki.py
==============

Filters the full Wikipedia dump to only pages referenced in FEVER evidence.

Usage:
    python src/filter_wiki.py

Input:
    data/wiki-pages/wiki-pages/wiki-*.jsonl  -- full Wikipedia dump (sharded JSONL)
    data/generated/titles.txt               -- FEVER evidence page titles (one per line)

Output:
    data/generated/wiki_filtered.jsonl      -- pages whose id is in titles.txt
"""

import json
from pathlib import Path


# --- Constants -------------------------------------------------------------
TITLES_PATH = Path("data/generated/titles.txt")
WIKI_DIR = Path("data/wiki-pages/wiki-pages")  # directory containing wiki-*.jsonl shards
OUT_PATH = Path("data/generated/wiki_filtered.jsonl")


def main() -> None:
    """Write only evidence-referenced Wikipedia pages to the filtered corpus."""
    # Load the set of evidence-linked page titles
    titles = set(TITLES_PATH.read_text(encoding="utf-8").splitlines())

    # Stream each dump shard and keep pages whose id is in the title set
    with OUT_PATH.open("w", encoding="utf-8") as out:
        for p in sorted(WIKI_DIR.glob("wiki-*.jsonl")):
            with p.open("r", encoding="utf-8") as f:
                for line in f:
                    obj = json.loads(line)
                    if obj.get("id") in titles:
                        out.write(json.dumps(obj) + "\n")

    print(f"Wrote filtered wiki to {OUT_PATH}")


if __name__ == "__main__":
    main()