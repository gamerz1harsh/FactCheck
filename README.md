# BM25 Fact Checker on FEVER

A fast BM25-based evidence retrieval pipeline for fact checking on the [FEVER](https://fever.ai/) dataset. The system filters Wikipedia to only pages referenced by FEVER evidence, builds a sentence-level BM25 index, retrieves top-k evidence sentences for each claim, and evaluates retrieval quality with **Recall@k** — including explicit **speed–accuracy tradeoff** analysis.

| Metric (FEVER dev, filtered index) | Value  |
|------------------------------------|--------|
| Indexed sentences                  | 124,651|
| Recall@5                          | 0.650  |
| Avg retrieval time per claim        | See `data/generated/results/` graphs |

---

## Table of Contents

- [Architecture](#architecture)
- [Repository Layout](#repository-layout)
- [Prerequisites](#prerequisites)
- [Setup](#setup)
- [Data](#data)
- [Usage](#usage)
  - [1. End-to-end pipeline](#1-end-to-end-pipeline)
  - [2. Query a single claim](#2-query-a-single-claim)
  - [3. Evaluate Recall@k](#3-evaluate-recallk)
  - [4. Generate tradeoff graphs](#4-generate-tradeoff-graphs)
  - [5. GUI runner](#5-gui-runner)
  - [6. Rebuild the report](#6-rebuild-the-report)
- [Results](#results)
- [Git Workflow](#git-workflow)
- [Contributing](#contributing)
- [License](#license)

---

## Architecture

```
FEVER claims + evidence ──> extract page titles ──> filter Wikipedia
      ──> sentence splitting ──> BM25 indexing ──> retrieval (top-k)
      ──> Recall@k evaluation ──> tradeoff graphs
```

The pipeline is **lexical only** (BM25Okapi, `rank-bm25`) — no neural models are required at retrieval time, which keeps indexing and querying fast.

### Workflow

```
prepare_titles.py  ──titles.txt──>  filter_wiki.py  ──wiki_filtered.jsonl──>  build_bm25.py
      ──bm25.pkl + meta.pkl──>  eval_recall.py  ──recall_tradeoff.csv──>  plot_tradeoff.py
      ──>  optional: ui_tradeoff.py (GUI)
```

See `diagrams/workflow.mmd` and `diagrams/flowchart.mmd` for Mermaid diagrams.

---

## Repository Layout

```
FactCheck/
├── README.md                        # This file
├── requirements.txt                 # Python dependencies
├── .gitignore                       # Git ignore rules (data, caches, IDE, etc.)
│
├── src/                             # All pipeline scripts
│   ├── prepare_titles.py            # 1. Extract FEVER evidence page titles
│   ├── filter_wiki.py               # 2. Filter Wikipedia dump to those pages
│   ├── build_bm25.py                # 3. Build sentence-level BM25 index
│   ├── query_bm25.py                #    Retrieve top-k evidence for a claim
│   ├── eval_recall.py               # 4. Evaluate Recall@k on FEVER dev
│   ├── plot_tradeoff.py             # 5. Generate speed-accuracy graphs
│   ├── ui_tradeoff.py               #    Tkinter GUI wrapper for steps 4-5
│   └── generate_report_docx.py      #    Rebuild the .docx report
│
├── diagrams/                        # Mermaid diagrams
│   ├── flowchart.mmd
│   └── workflow.mmd
│
├── docs/
│   └── BM25_FactChecker_Report.docx # Project report
│
└── data/                            # ⚠ Not committed to git (see .gitignore)
    ├── fever/                       #   Raw FEVER dataset (train/dev JSONL)
    ├── wiki-pages/                  #   Raw Wikipedia dump shards (wiki-*.jsonl)
    └── generated/                   #   Rebuildable pipeline artifacts
        ├── titles.txt
        ├── wiki_filtered.jsonl
        ├── index/                   #   bm25.pkl + meta.pkl
        └── results/                 #   recall_tradeoff.csv + PNG graphs
```

> The empty `data/` directories (`fever/`, `wiki-pages/`, `generated/`) are kept so the layout is obvious, but their contents are ignored by git.

---

## Prerequisites

- **Python 3.10+**
- A terminal (PowerShell on Windows, bash on macOS/Linux)

---

## Setup

Clone or copy the project, then install dependencies:

```bash
cd FactCheck
python -m venv .venv                      # optional but recommended
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

---

## Data

Place the raw data at these paths (as referenced by the scripts):

| Dataset                                    | Expected path                          |
|--------------------------------------------|----------------------------------------|
| FEVER train set (`train.jsonl`)            | `data/fever/train.jsonl`               |
| FEVER dev set (`shared_task_dev.jsonl`)    | `data/fever/shared_task_dev.jsonl`     |
| Wikipedia dump shards (`wiki-*.jsonl`)     | `data/wiki-pages/wiki-pages/`          |

These files are **large** and intentionally excluded from git via `.gitignore`.

---

## Usage

Run every command from the **project root** (`FactCheck/`).

### 1. End-to-end pipeline

```bash
# Step 1: Extract evidence page titles from FEVER annotations
python src/prepare_titles.py

# Step 2: Filter the Wikipedia dump to only evidence-linked pages
python src/filter_wiki.py

# Step 3: Build the sentence-level BM25 index
python src/build_bm25.py
```

### 2. Query a single claim

```bash
python src/query_bm25.py --k 5 --query "Nikolaj Coster-Waldau worked with the Fox Broadcasting Company."
```

Output columns: `score  page_id  sent_id  sentence_text`

### 3. Evaluate Recall@k

```bash
# Default k-list: 1,5,10,20  (evaluates 50% of verifiable claims for speed)
python src/eval_recall.py

# Full dev set
python src/eval_recall.py --limit_fraction 1.0

# Custom k values and fixed claim limit
python src/eval_recall.py --klist 1,3,5,10 --limit 1000

# Custom output path
python src/eval_recall.py --results my_results.csv
```

Output: `data/generated/results/recall_tradeoff.csv`

### 4. Generate tradeoff graphs

```bash
python src/plot_tradeoff.py
```

Outputs in `data/generated/results/`:

- `recall_vs_k.png` — Recall@k vs k
- `time_vs_k.png` — Avg time per claim vs k
- `tradeoff.png` — Speed–accuracy scatter plot

### 5. GUI runner

Launches a small Tkinter window that runs the evaluation and plotting together:

```bash
python src/ui_tradeoff.py
```

### 6. Rebuild the report

```bash
python src/generate_report_docx.py
```

Output: `docs/BM25_FactChecker_Report.docx`

---

## Results

The current baseline uses a filtered corpus of **124,651 sentences**.

| k   | Recall@k (approx.) |
|-----|--------------------|
| 1   | —                   |
| 5   | **0.650**          |
| 10  | —                   |
| 20  | —                   |

> Update this table with the actual values printed by `eval_recall.py` (also saved in `data/generated/results/recall_tradeoff.csv`).

Tradeoff analysis: as `k` increases, recall improves but retrieval time grows because more sentences must be sorted/collected per claim. The graphs in `data/generated/results/` visualize this tradeoff.

---

## Git Workflow

The repo is configured to **ignore** raw data and rebuildable artifacts, keeping the repository small and clean.

### Initialize / re-init the repository

```bash
git init
git add .
git commit -m "Initial commit: BM25 fact-checker pipeline on FEVER"
```

### What is committed vs ignored

| Committed                                   | Ignored                                     |
|---------------------------------------------|---------------------------------------------|
| `src/*.py` — pipeline scripts               | `data/fever/`, `data/wiki-pages/` (raw data) |
| `requirements.txt`                          | `data/generated/` (rebuildable artifacts)    |
| `diagrams/*.mmd`                            | `__pycache__/`, `*.pyc`                     |
| `docs/*.docx`                               | `.venv/`, virtual environments              |
| `.gitignore`, `README.md`                   | IDE / OS files (`.vscode`, `.DS_Store`, ...) |

### Typical workflow

```bash
# 1. Make changes
git status                 # see what changed
git diff                   # review changes

# 2. Stage and commit
git add src/               # stage the scripts
git commit -m "Improve BM25 tokenizer"

# 3. Push to remote (if configured)
git remote add origin <your-repo-url>
git push -u origin main
```

### Branches

```bash
git checkout -b feature/bm25-tuning     # create a feature branch
# ... make changes ...
git add .
git commit -m "Tune BM25 parameters"
git checkout main
git merge feature/bm25-tuning
```

---

## Contributing

1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/...`).
3. Commit your changes (`git commit -m "..."`).
4. Push to the branch (`git push origin feature/...`).
5. Open a pull request.

---

## License

This project is provided for research/educational use. FEVER is © its original authors; see the [FEVER website](https://fever.ai/) for dataset licensing details.