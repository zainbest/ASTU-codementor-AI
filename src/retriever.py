import os

# Use locally cached Hugging Face models.
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
from pathlib import Path
import argparse

import chromadb
from llama_index.core import Settings, VectorStoreIndex
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.embeddings.huggingface import HuggingFaceEmbedding


ROOT = Path(__file__).resolve().parent.parent
CHROMA_DIR = ROOT / "storage" / "chroma"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_CACHE = r"C:\ASTU_CM\hf_cache"

COLLECTIONS = {
    "python": "astucodementor_python",
    "cpp": "astucodementor_cpp",
    "dsa": "astucodementor_dsa",
}


def configure_embeddings():
    """Use the same embedding model used during ingestion."""
    Settings.embed_model = HuggingFaceEmbedding(
        model_name=MODEL_NAME,
        cache_folder=MODEL_CACHE,
    )


def get_retriever(subject: str, top_k: int = 5):
    """Connect to one subject's existing ChromaDB collection."""
    if subject not in COLLECTIONS:
        raise ValueError(f"Unknown subject: {subject}")

    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection_name = COLLECTIONS[subject]

    try:
        collection = client.get_collection(collection_name)
    except Exception as exc:
        raise RuntimeError(
            f"Collection '{collection_name}' was not found. "
            "Run ingestion for this subject first."
        ) from exc

    if collection.count() == 0:
        raise RuntimeError(f"The {subject} collection is empty.")

    vector_store = ChromaVectorStore(chroma_collection=collection)

    index = VectorStoreIndex.from_vector_store(
        vector_store=vector_store,
        embed_model=Settings.embed_model,
    )

    return index.as_retriever(similarity_top_k=top_k)


def retrieve(query: str, subject: str, top_k: int = 5):
    """Retrieve relevant course material for a question."""
    if not query.strip():
        raise ValueError("Please enter a question.")

    configure_embeddings()
    retriever = get_retriever(subject, top_k)
    results = retriever.retrieve(query)

    chunks = []
    for item in results:
        node = item.node
        metadata = node.metadata or {}

        chunks.append({
            "text": node.get_content(),
            "score": item.score,
            "source": (
                metadata.get("file_name")
                or metadata.get("source_file")
                or metadata.get("file_path")
                or "Unknown source"
            ),
            "page": (
                metadata.get("page_label")
                or metadata.get("page_number")
                or metadata.get("page")
                or "Not available"
            ),
            "topic": metadata.get("topic", "Not classified"),
            "metadata": metadata,
        })

    return chunks


def main():
    parser = argparse.ArgumentParser(
        description="Retrieve ASTU course material from the RAG knowledge base."
    )
    parser.add_argument(
        "--subject",
        choices=COLLECTIONS.keys(),
        required=True,
    )
    parser.add_argument(
        "--question",
        required=True,
        help="Your question about the course material.",
    )
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    print(f"\nSearching {args.subject.upper()} course materials...")
    results = retrieve(args.question, args.subject, args.top_k)

    if not results:
        print("No relevant course material was found.")
        return

    for number, result in enumerate(results, start=1):
        score = result["score"]
        score_text = f"{score:.4f}" if score is not None else "N/A"

        print(f"\n{'=' * 65}")
        print(f"RESULT {number} | Similarity score: {score_text}")
        print(f"Source: {result['source']}")
        print(f"Page: {result['page']} | Topic: {result['topic']}")
        print("-" * 65)
        print(result["text"])

    print(f"\nRetrieved {len(results)} relevant chunks.")


if __name__ == "__main__":
    main()

