"""Check local prerequisites before running the ingestion pipeline."""
import importlib.util
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
modules = ["fitz", "docx", "pptx", "bs4", "PIL", "pytesseract", "llama_index", "chromadb", "sentence_transformers"]
print(f"Python: {sys.version.split()[0]}")
for module in modules:
    print(f"{'OK' if importlib.util.find_spec(module) else 'MISSING':8} {module}")
print(f"{'OK' if shutil.which('tesseract') else 'MISSING':8} Tesseract executable (needed for OCR)")
for subject in ("python", "cpp", "dsa"):
    folder = ROOT / "data" / "raw" / subject
    count = sum(1 for p in folder.rglob("*") if p.is_file()) if folder.exists() else 0
    print(f"{'OK' if count else 'MISSING':8} data/raw/{subject} ({count} files)")
