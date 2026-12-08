# ASTU CodeMentor AI

An AI programming study and examination companion for ASTU students. The first knowledge-base subjects are **Python**, **C++**, and **Data Structures & Algorithms (DSA)**.

## Modes

- **Learning mode:** answer questions from course materials, explain concepts and code, and help learners practice.
- **Examination mode:** generate practice MCQs, true/false, short-answer, code-tracing, and programming questions grounded in the uploaded material.

Generated practice questions must be labelled as AI-generated practice, not presented as official ASTU exam questions. Answer keys are tagged separately from question documents.

## Current milestone: document inspection and ingestion

The source archives are extracted into `data/raw/{python,cpp,dsa}`. Original archives should be kept separately and never edited. `reports/file_inspection.json` records format, text extraction, and exact duplicate information.

The ingestion pipeline:

1. Extracts PDF text page-by-page, PowerPoint text slide-by-slide, DOCX paragraphs/tables, and HTML text.
2. Adds metadata: subject, topic, document type, source file, page/slide, and answer-key flag.
3. Skips exact duplicates within each subject and flags likely misfiled/unsupported/scanned files.
4. Splits extracted documents into overlapping chunks.
5. Embeds chunks with `sentence-transformers/all-MiniLM-L6-v2` and stores one persistent Chroma collection per subject.

## Setup (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Python 3.11 is recommended for a smoother ML dependency setup. Python 3.13 may work, but some machine-learning packages can lag behind the newest Python release. For OCR, install the Tesseract OCR application separately and ensure `tesseract` is on PATH (the Python `pytesseract` package alone is not enough).

## Run ingestion

Run from the project root after installing dependencies:

```powershell
python -m src.ingest --subject dsa
python -m src.ingest --subject python
python -m src.ingest --subject cpp
# or all three
python -m src.ingest --subject all
```

The first run downloads the embedding model and may take time. Chroma data is stored in `storage/chroma/`; it is intentionally excluded from Git because it can be regenerated from the source files.

## Important data-quality notes

- Scanned/image-only PDF pages and JPG/PNG files use OCR when the Tesseract executable is installed. OCR output still needs quality review; pages with insufficient text are skipped.
- Legacy `.ppt` files need conversion to `.pptx` or PDF before ingestion.
- Files with ambiguous subject placement must be manually checked. The current script flags the obvious C++-named file in the Python folder.
- The automatic topic and document-type labels are preliminary filename-based labels and should be reviewed before final deployment.
- Do not upload API keys, private credentials, or the vector database to GitHub.

## Next milestones

1. Add OCR and review the flagged source files.
2. Test retrieval quality with real ASTU questions and verify citations/page references.
3. Add FastAPI endpoints for learning and examination modes.
4. Build the Streamlit frontend and add feedback/progress tracking.
5. Add safe, isolated code execution for Python/C++ exercises.
