"""
prepare_titles.py
=================

Extracts the set of Wikipedia page titles referenced by FEVER evidence annotations.

Usage:
    python src/prepare_titles.py

Input:
    data/fever/train.jsonl           -- FEVER training set (JSONL)
    data/fever/shared_task_dev.jsonl -- FEVER development set (JSONL)

Output:
    data/generated/titles.txt        -- evidence-linked page titles (one per line)
"""

import json
from pathlib import Path


# --- Constants -------------------------------------------------------------
FEVER_DIR = Path("data/fever")
OUT_PATH = Path("data/generated/titles.txt")

# FEVER evidence annotation format: [[[ann_id, sent_id, page, line], ...], ...]
#   - ev[2] is the Wikipedia page title
#   - ev[3] is the sentence (line) id in that page


def add_titles_from_file(path: Path, title_set: set[str]) -> None:
    """Collect every evidence page title from one FEVER JSONL file."""
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            for group in obj.get("evidence", []):
                for ev in group:
                    if len(ev) >= 3 and ev[2]:
                        title_set.add(ev[2])


def main() -> None:
    """Build the evidence title set from the FEVER train + dev sets."""
    titles: set[str] = set()

    for name in ["train.jsonl", "shared_task_dev.jsonl"]:
        add_titles_from_file(FEVER_DIR / name, titles)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text("\n".join(sorted(titles)), encoding="utf-8")

    print(f"Saved {len(titles)} titles to {OUT_PATH}")


if __name__ == "__main__":
    main()