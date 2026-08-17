"""
plot_tradeoff.py
================

Generates speed-accuracy tradeoff graphs from the evaluation CSV.

Usage:
    python src/plot_tradeoff.py [--results PATH] [--out_dir DIR]

Input:
    data/generated/results/recall_tradeoff.csv  -- output of eval_recall.py

Output:
    data/generated/results/recall_vs_k.png  -- Recall@k vs k
    data/generated/results/time_vs_k.png    -- Avg time per claim vs k
    data/generated/results/tradeoff.png     -- Speed-accuracy scatter plot
"""

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt


def main() -> None:
    """Read the results CSV and produce the three tradeoff graphs."""
    parser = argparse.ArgumentParser(description="Plot speed/accuracy tradeoff graphs.")
    parser.add_argument(
        "--results",
        type=str,
        default="data/generated/results/recall_tradeoff.csv",
        help="Path to results CSV.",
    )
    parser.add_argument(
        "--out_dir",
        type=str,
        default="data/generated/results",
        help="Output directory for graphs.",
    )
    args = parser.parse_args()

    results_path = Path(args.results)
    out_dir = Path(args.out_dir)

    # Load the evaluation CSV
    rows = []
    with results_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    if not rows:
        raise SystemExit("No rows found in results CSV. Run eval_recall.py first.")

    ks = [int(r["k"]) for r in rows]
    recalls = [float(r["recall"]) for r in rows]
    times = [float(r["avg_ms_per_claim"]) for r in rows]

    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Recall vs k
    plt.figure(figsize=(6, 4))
    plt.plot(ks, recalls, marker="o")
    plt.xlabel("k (top-k evidence)")
    plt.ylabel("Recall@k")
    plt.title("Recall vs k")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_dir / "recall_vs_k.png", dpi=200)
    plt.close()

    # 2. Time vs k
    plt.figure(figsize=(6, 4))
    plt.plot(ks, times, marker="o", color="tab:orange")
    plt.xlabel("k (top-k evidence)")
    plt.ylabel("Avg time per claim (ms)")
    plt.title("Time vs k")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_dir / "time_vs_k.png", dpi=200)
    plt.close()

    # 3. Speed-accuracy tradeoff scatter
    plt.figure(figsize=(6, 4))
    plt.scatter(times, recalls)
    for k, t, r in zip(ks, times, recalls):
        plt.annotate(f"k={k}", (t, r))
    plt.xlabel("Avg time per claim (ms)")
    plt.ylabel("Recall@k")
    plt.title("Speed–Accuracy Tradeoff")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_dir / "tradeoff.png", dpi=200)
    plt.close()

    print(f"Saved graphs to {out_dir}")


if __name__ == "__main__":
    main()