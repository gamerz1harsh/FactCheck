"""
generate_report_docx.py
=======================

Generates the project report as a Microsoft Word (.docx) document.

Usage:
    python src/generate_report_docx.py

Output:
    docs/BM25_FactChecker_Report.docx
"""

from pathlib import Path

from docx import Document


# --- Constants -------------------------------------------------------------
OUT_PATH = Path("docs/BM25_FactChecker_Report.docx")


def add_heading(doc, text: str, level: int = 1) -> None:
    """Add a heading with a given outline level."""
    doc.add_heading(text, level=level)


def add_paragraph(doc, text: str) -> None:
    """Add a paragraph of body text."""
    doc.add_paragraph(text)


def add_bullets(doc, items: list[str]) -> None:
    """Add a list of bullet items."""
    for item in items:
        doc.add_paragraph(item, style="List Bullet")


def main() -> None:
    """Build and save the report document."""
    doc = Document()

    doc.add_heading(
        "Fast BM25-Based Fact Checker on FEVER: Speed-Accuracy Tradeoff", 0
    )

    add_heading(doc, "Abstract", level=1)
    add_paragraph(
        doc,
        "This report describes a BM25-based fact-checking retrieval pipeline built "
        "on the FEVER dataset and a Wikipedia dump. The system filters Wikipedia "
        "pages to only those referenced by FEVER evidence, performs sentence-level "
        "BM25 indexing, and retrieves top-k evidence sentences for each claim. "
        "Evaluation is conducted using Recall@k on the FEVER development set. "
        "The current baseline achieves Recall@5 = 0.650 with an indexed corpus of "
        "124,651 sentences. The focus of this report is the speed-accuracy tradeoff "
        "supported by retrieval timing and recall graphs.",
    )

    add_heading(doc, "Introduction", level=1)
    add_paragraph(
        doc,
        "This project builds a fast lexical evidence retriever for fact checking. "
        "Given a claim, the system retrieves evidence sentences from a filtered "
        "Wikipedia corpus using BM25. The project emphasizes practical speed and "
        "accuracy tradeoffs for retrieval in a FEVER-style pipeline.",
    )

    add_heading(doc, "Literature Review", level=1)
    add_paragraph(
        doc,
        "(Placeholder: external literature review on fact checking, FEVER, and BM25.)",
    )

    add_heading(doc, "Previous Works", level=1)
    add_paragraph(
        doc, "(Placeholder: external summary of prior retrieval baselines.)"
    )

    add_heading(doc, "Research Gaps", level=1)
    add_bullets(
        doc,
        [
            "Need for explicit measurement of speed-accuracy tradeoffs in the current retrieval pipeline.",
            "Limited reporting of index size and runtime alongside Recall@k within this project.",
            "No comparison yet between filtered Wikipedia indexing and a full Wikipedia baseline.",
        ],
    )

    add_heading(doc, "Objectives", level=1)
    add_bullets(
        doc,
        [
            "To build a fast BM25-based evidence retriever for FEVER claims.",
            "To evaluate retrieval quality using Recall@k on the FEVER development set.",
            "To analyze speed-accuracy tradeoffs through runtime and recall graphs.",
        ],
    )

    add_heading(doc, "Methodology", level=1)
    add_bullets(
        doc,
        [
            "Extract evidence page titles from FEVER evidence annotations.",
            "Filter Wikipedia dump to only the extracted page titles.",
            "Split filtered pages into sentences using the provided line indices.",
            "Build a sentence-level BM25 index using the rank_bm25 library.",
            "Retrieve top-k sentences per claim and compute Recall@k.",
            "Measure runtime per claim and generate tradeoff graphs.",
        ],
    )

    add_heading(doc, "Flowchart and Workflow Diagram", level=1)
    add_paragraph(doc, "Flowchart (text):")
    add_paragraph(
        doc,
        "FEVER claims + evidence -> extract page titles -> filter Wikipedia -> "
        "sentence splitting -> BM25 indexing -> retrieval (top-k) -> Recall@k evaluation -> graphs.",
    )
    add_paragraph(doc, "Workflow (text):")
    add_paragraph(
        doc,
        "Prepare titles (prepare_titles.py) -> filter wiki (filter_wiki.py) -> "
        "build index (build_bm25.py) -> evaluate recall (eval_recall.py) -> "
        "plot graphs (plot_tradeoff.py) or use UI (ui_tradeoff.py).",
    )

    add_heading(doc, "Design Part", level=1)
    add_bullets(
        doc,
        [
            "Filtered corpus: only Wikipedia pages referenced in FEVER evidence.",
            "Sentence-level indexing to align with FEVER evidence granularity.",
            "BM25 lexical retrieval for speed and simplicity.",
            "Batch evaluation for multiple k values to reduce runtime.",
            "Optional half-dataset evaluation for faster iteration.",
        ],
    )

    add_heading(doc, "Architecture of the Used Methodology", level=1)
    add_bullets(
        doc,
        [
            "Data Ingestion: FEVER claims and Wikipedia dump.",
            "Title Extraction: evidence-based page title list.",
            "Corpus Filtering: wiki_filtered.jsonl creation.",
            "Sentence Parser: sentence and line ID extraction.",
            "Indexing: BM25Okapi index and metadata storage.",
            "Retrieval: top-k evidence lookup per claim.",
            "Evaluation and Visualization: Recall@k, timing, and graphs.",
        ],
    )

    add_heading(doc, "Results", level=1)
    add_bullets(
        doc,
        [
            "Recall@5 on FEVER dev (filtered index): 0.650.",
            "Indexed sentences: 124,651.",
            "Graphs produced: recall vs k, time vs k, speed-accuracy tradeoff.",
            "(Placeholder: additional Recall@k values and timing if needed.)",
        ],
    )

    add_heading(doc, "Discussion", level=1)
    add_paragraph(
        doc,
        "The BM25 retrieval baseline provides a strong starting point for a fast "
        "fact-checking pipeline. The filtered Wikipedia index reduces corpus size "
        "and supports faster retrieval without relying on neural models. The "
        "current results demonstrate workable recall at k=5 and provide a basis for "
        "an explicit speed-accuracy tradeoff analysis. Key limitations include the "
        "dependency on evidence-linked pages and the absence of a verification model.",
    )

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_PATH))
    print(f"Saved {OUT_PATH}")


if __name__ == "__main__":
    main()