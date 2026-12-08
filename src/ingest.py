"""Extract ASTU course materials and build one Chroma index per subject.

Run from the repository root:
    python -m src.ingest --subject all
    python -m src.ingest --subject dsa

Scanned PDFs and image files are OCR-processed when Tesseract is installed; weak OCR is reported/skipped.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import io
from pathlib import Path

import fitz
from bs4 import BeautifulSoup
from docx import Document as DocxDocument
from pptx import Presentation
from PIL import Image
import pytesseract
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

from llama_index.core import Document, Settings, StorageContext, VectorStoreIndex
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore
import chromadb

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
REPORT_DIR = ROOT / "reports"
CHROMA_DIR = ROOT / "storage" / "chroma"
SUBJECTS = ("python", "cpp", "dsa")
SUPPORTED = {".pdf", ".docx", ".pptx", ".html", ".htm", ".jpg", ".jpeg", ".png"}


def clean_text(value: str) -> str:
    value = value.replace("\x00", " ")
    value = re.sub(r"[ \t]+", " ", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def infer_document_type(filename: str) -> str:
    name = filename.lower()
    if any(x in name for x in ("answer", "answerkey", "answer key", "solution", "answers")):
        return "answer_key"
    if any(x in name for x in ("exam", "mid", "final", "test", "quiz")):
        return "examination"
    if any(x in name for x in ("worksheet", "exercise", "workout", "practice", "lab", "question")):
        return "exercise"
    if any(x in name for x in ("lecture", "chapter", "note", "fundamental", "think python")):
        return "lecture_note"
    return "course_material"


def infer_topic(filename: str) -> str:
    name = Path(filename).stem.lower()
    topic_map = {
        "searching_sorting": ("search", "sort", "sorting"),
        "linked_list": ("linked list", "linklist"),
        "stack": ("stack",), "queue": ("queue",), "tree": ("tree",),
        "graph": ("graph",), "pointer": ("pointer",), "array": ("array",),
        "file_handling": ("file",), "control_flow": ("loop", "control", "condition"),
        "function": ("function",), "recursion": ("recursion",),
        "data_types": ("data type", "dictionary", "string"),
    }
    for topic, terms in topic_map.items():
        if any(term in name for term in terms):
            return topic
    return "general_or_unclassified"


def is_suspected_misfile(subject: str, filename: str) -> bool:
    name = filename.lower()
    return subject == "python" and ("c++" in name or "cpp" in name)


def ocr_image(image: Image.Image) -> str:
    """OCR helper. Requires the Tesseract executable installed on the computer."""
    return pytesseract.image_to_string(image, config="--psm 6")


def make_document(text: str, subject: str, path: Path, root: Path,
                  page_number: int | None = None, unit: str = "document") -> Document | None:
    text = clean_text(text)
    if len(text.split()) < 20:
        return None
    metadata = {
        "subject": subject,
        "topic": infer_topic(path.name),
        "document_type": infer_document_type(path.name),
        "source_file": str(path.relative_to(root)).replace("\\", "/"),
        "file_name": path.name,
        "content_unit": unit,
        "answer_key": infer_document_type(path.name) == "answer_key",
    }
    if page_number is not None:
        metadata["page_number"] = page_number
    return Document(text=text, metadata=metadata)


def extract_file(path: Path, subject: str, subject_root: Path) -> list[Document]:
    ext = path.suffix.lower()
    docs: list[Document] = []
    if ext == ".pdf":
        with fitz.open(path) as pdf:
            for page_index, page in enumerate(pdf, start=1):
                page_text = page.get_text("text")
                if len(page_text.split()) < 20:
                    # Many uploaded exam papers are scanned images rather than text PDFs.
                    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                    image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                    try:
                        page_text = ocr_image(image)
                    except Exception as exc:
                        page_text = ""
                        print(f"OCR unavailable for {path.name} page {page_index}: {exc}")
                doc = make_document(page_text, subject, path, subject_root,
                                    page_number=page_index, unit="pdf_page_ocr_or_text")
                if doc:
                    docs.append(doc)
    elif ext == ".docx":
        word = DocxDocument(path)
        parts = [p.text for p in word.paragraphs if p.text.strip()]
        for table in word.tables:
            for row in table.rows:
                parts.append(" | ".join(cell.text.strip() for cell in row.cells))
        doc = make_document("\n".join(parts), subject, path, subject_root, unit="docx_document")
        if doc:
            docs.append(doc)
    elif ext == ".pptx":
        deck = Presentation(path)
        for slide_no, slide in enumerate(deck.slides, start=1):
            parts = []
            for shape in slide.shapes:
                if getattr(shape, "has_text_frame", False):
                    parts.append(shape.text)
                if getattr(shape, "has_table", False):
                    for row in shape.table.rows:
                        parts.append(" | ".join(cell.text for cell in row.cells))
                # OCR pictures embedded in slides when Tesseract is available.
                if getattr(shape, "shape_type", None) == 13:  # MSO_SHAPE_TYPE.PICTURE
                    try:
                        parts.append(ocr_image(Image.open(io.BytesIO(shape.image.blob))))
                    except Exception:
                        pass
            doc = make_document("\n".join(parts), subject, path, subject_root,
                                page_number=slide_no, unit="pptx_slide")
            if doc:
                docs.append(doc)
    elif ext in (".jpg", ".jpeg", ".png"):
        try:
            image = Image.open(path)
            doc = make_document(ocr_image(image), subject, path, subject_root, unit="image_ocr")
            if doc:
                docs.append(doc)
        except Exception as exc:
            print(f"Image OCR failed for {path.name}: {exc}")
    elif ext in (".html", ".htm"):
        html = BeautifulSoup(path.read_text(encoding="utf-8", errors="ignore"), "html.parser")
        for tag in html(["script", "style", "noscript"]):
            tag.decompose()
        doc = make_document(html.get_text("\n", strip=True), subject, path, subject_root,
                            unit="html_document")
        if doc:
            docs.append(doc)
    return docs


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def build_subject_index(subject: str, splitter: SentenceSplitter) -> dict:
    subject_root = RAW_DIR / subject
    if not subject_root.exists():
        raise FileNotFoundError(f"Missing subject folder: {subject_root}")

    documents: list[Document] = []
    skipped: list[dict] = []
    seen_hashes: dict[str, str] = {}
    file_count = 0

    for path in sorted(subject_root.rglob("*")):
        if not path.is_file() or path.suffix.lower() == ".zip":
            continue
        file_count += 1
        rel = str(path.relative_to(subject_root)).replace("\\", "/")
        if is_suspected_misfile(subject, path.name):
            skipped.append({"file": rel, "reason": "possible_wrong_subject_folder; manual review required"})
            continue
        if path.suffix.lower() not in SUPPORTED:
            skipped.append({"file": rel, "reason": f"unsupported_or_visual_format:{path.suffix.lower()}"})
            continue
        digest = sha256(path)
        if digest in seen_hashes:
            skipped.append({"file": rel, "reason": f"exact_duplicate_of:{seen_hashes[digest]}"})
            continue
        seen_hashes[digest] = rel
        try:
            extracted = extract_file(path, subject, subject_root)
            if not extracted:
                skipped.append({"file": rel, "reason": "no_reliable_text_extracted; OCR_or_review_needed"})
            documents.extend(extracted)
        except Exception as exc:
            skipped.append({"file": rel, "reason": f"extraction_error:{type(exc).__name__}:{exc}"})

    if not documents:
        raise RuntimeError(f"No text documents extracted for {subject}. See inspection report.")

    nodes = splitter.get_nodes_from_documents(documents, show_progress=True)
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection_name = f"astucodementor_{subject}"
    # This command rebuilds the selected subject index from scratch to avoid duplicate nodes.
    try:
        client.delete_collection(name=collection_name)
    except Exception:
        pass
    collection = client.get_or_create_collection(name=collection_name)
    vector_store = ChromaVectorStore(chroma_collection=collection)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    VectorStoreIndex(nodes, storage_context=storage_context, show_progress=True)

    return {
        "subject": subject,
        "files_seen": file_count,
        "extracted_page_or_slide_documents": len(documents),
        "chunks_indexed": len(nodes),
        "unique_supported_source_files_seen": len(seen_hashes),
        "skipped_count": len(skipped),
        "skipped": skipped,
        "chroma_collection": f"astucodementor_{subject}",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build ASTU CodeMentor AI subject indexes")
    parser.add_argument("--subject", choices=[*SUBJECTS, "all"], default="all")
    parser.add_argument("--chunk-size", type=int, default=768)
    parser.add_argument("--chunk-overlap", type=int, default=100)
    args = parser.parse_args()

    model_name = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    Settings.embed_model = HuggingFaceEmbedding(
    model_name=model_name,
    cache_folder=r"C:\ASTU_CM\hf_cache"
)
    splitter = SentenceSplitter(chunk_size=args.chunk_size, chunk_overlap=args.chunk_overlap)

    selected = SUBJECTS if args.subject == "all" else (args.subject,)
    results = []
    for subject in selected:
        print(f"\n=== Ingesting {subject.upper()} ===")
        results.append(build_subject_index(subject, splitter))

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    output = REPORT_DIR / "ingestion_report.json"
    output.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nIngestion report saved: {output}")
    for result in results:
        print(f"{result['subject']}: {result['chunks_indexed']} chunks indexed; {result['skipped_count']} skipped for review")


if __name__ == "__main__":
    main()
