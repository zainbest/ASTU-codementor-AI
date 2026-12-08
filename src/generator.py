
import argparse
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from src.retriever import retrieve


ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


SYSTEM_PROMPT = """
You are ASTU CodeMentor AI, an academic programming tutor for
Adama Science and Technology University students.

Your task is to teach using the supplied ASTU course materials.

Rules:
1. Use retrieved course material as your primary source.
2. Never invent information and present it as course content.
3. If the material does not answer the question, say so clearly.
4. Explain difficult concepts in beginner-friendly language.
5. Use headings, numbered steps, and code examples when useful.
6. Explain code line by line when appropriate.
7. Preserve terminology used in the course material.
8. Cite supporting passages using [S1], [S2], etc.
9. Never claim that a source says something it does not say.
10. Distinguish general programming knowledge from course content.
11. Complete every requested section. Do not end mid-sentence.
"""


def get_client():
    api_key = os.getenv("LLM_API_KEY") or os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError(
            "API key not configured. Add LLM_API_KEY to your .env file."
        )

    return OpenAI(
        api_key=api_key,
        base_url=os.getenv(
            "LLM_BASE_URL",
            "https://api.groq.com/openai/v1",
        ),
        timeout=90.0,
        max_retries=2,
    )


def build_context(chunks):
    context_parts = []
    sources = []

    for index, chunk in enumerate(chunks, start=1):
        source_id = f"S{index}"

        source = {
            "id": source_id,
            "file": chunk.get("source", "Unknown source"),
            "page": chunk.get("page", "Not available"),
            "topic": chunk.get("topic", "Not classified"),
        }

        sources.append(source)

        context_parts.append(
            f"[{source_id}]\n"
            f"File: {source['file']}\n"
            f"Page: {source['page']}\n"
            f"Topic: {source['topic']}\n"
            f"Course content:\n{chunk['text']}"
        )

    return "\n\n".join(context_parts), sources


def generate_answer(
    question: str,
    subject: str,
    top_k: int = 5,
    mode: str = "learning",
    extra_instruction: str = "",
    max_completion_tokens: int | None = None,
):
    if not question or not question.strip():
        raise ValueError("Please enter a question.")

    if subject not in ["python", "cpp", "dsa"]:
        raise ValueError("Subject must be python, cpp, or dsa.")

    if mode not in ["learning", "examination"]:
        raise ValueError("Mode must be learning or examination.")

    top_k = max(1, min(int(top_k), 10))

    chunks = retrieve(
        query=question,
        subject=subject,
        top_k=top_k,
    )

    if not chunks:
        return {
            "answer": (
                "I could not find relevant material in the selected "
                "ASTU course collection. Try rephrasing your question."
            ),
            "sources": [],
            "model": None,
        }

    context, sources = build_context(chunks)

    client = get_client()

    model = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")
    max_tokens = (
        int(max_completion_tokens)
        if max_completion_tokens is not None
        else int(os.getenv("LLM_MAX_COMPLETION_TOKENS", "2200"))
    )

    user_message = (
        f"Selected subject: {subject.upper()}\n"
        f"Mode: {mode.upper()}\n\n"
        f"Student request:\n{question}\n\n"
        f"Retrieved ASTU course material:\n{context}\n\n"
        f"Additional instructions:\n{extra_instruction}\n\n"
        "Answer using the supplied course material and follow "
        "all system instructions."
    )

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ],
            max_completion_tokens=max_tokens,
        )

        choice = response.choices[0]
        answer = choice.message.content

        if not answer or not answer.strip():
            usage = response.usage
            completion_used = (
                usage.completion_tokens if usage else "unknown"
            )
            raise RuntimeError(
                "The AI model returned an empty response. "
                f"Finish reason: {choice.finish_reason}. "
                f"Completion tokens used: {completion_used}. "
                f"Token limit: {max_tokens}."
            )

        return {
            "answer": answer,
            "sources": sources,
            "model": response.model,
        }

    except Exception as exc:
        raise RuntimeError(
            f"Answer generation failed: {exc}"
        ) from exc


def main():
    parser = argparse.ArgumentParser(
        description="ASTU CodeMentor AI"
    )

    parser.add_argument(
        "--subject",
        choices=["python", "cpp", "dsa"],
        required=True,
    )

    parser.add_argument("--question", required=True)

    parser.add_argument("--top-k", type=int, default=5)

    args = parser.parse_args()

    print("\nASTU CodeMentor AI | LEARNING MODE")
    print("=" * 65)

    result = generate_answer(
        question=args.question,
        subject=args.subject,
        top_k=args.top_k,
        mode="learning",
    )

    print("\nANSWER\n")
    print(result["answer"])

    print("\nSOURCES")
    for source in result["sources"]:
        print(
            f"[{source['id']}] {source['file']} "
            f"| Page: {source['page']} "
            f"| Topic: {source['topic']}"
        )

    print(f"\nModel: {result['model']}")


if __name__ == "__main__":
    main()
