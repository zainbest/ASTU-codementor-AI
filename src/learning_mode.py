
from src.generator import generate_answer


LEARNING_INSTRUCTIONS = """
You are operating in ASTU CodeMentor AI Learning Mode.

Your goal is to help university students understand programming
and computer science concepts using their ASTU course materials.

When appropriate, organize explanations using:

1. Concept introduction
2. Important definitions
3. Step-by-step explanation
4. Practical examples
5. Code examples
6. Line-by-line code explanation
7. Common mistakes
8. Time or space complexity (when relevant)
9. Short summary
10. Practice questions

Important:
- Adapt the explanation to a beginner university student.
- Use simple language without sacrificing technical accuracy.
- Use ASTU course terminology.
- Cite relevant retrieved sources using their [S1], [S2] labels.
- Do not force every section into every answer.
- Do not invent course content.
- Complete the answer without cutting off.
"""


def learn(
    question: str,
    subject: str,
    top_k: int = 5,
):
    return generate_answer(
        question=question,
        subject=subject,
        top_k=top_k,
        mode="learning",
        extra_instruction=LEARNING_INSTRUCTIONS,
    )


if __name__ == "__main__":
    result = learn(
        question="Explain binary search with a worked example.",
        subject="dsa",
    )

    print("\nASTU CODEMENTOR AI | LEARNING MODE")
    print("=" * 60)
    print(result["answer"])

    print("\nSOURCES")
    for source in result["sources"]:
        print(
            f"[{source['id']}] {source['file']} "
            f"| Page: {source['page']}"
        )
