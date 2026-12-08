
import json
import re

from src.generator import generate_answer


EXAM_INSTRUCTIONS = """
You are an experienced university examination setter for ASTU CodeMentor AI.

YOUR ROLE:
Generate authentic university-level examination questions using the
supplied course materials as the knowledge source.

IMPORTANT DISTINCTION:
The course materials are your SOURCE OF KNOWLEDGE, NOT the subject
of the questions.

NEVER ask questions such as:
- Which algorithms are mentioned in the course notes?
- What topics are discussed in this chapter?
- Does the material mention Bubble Sort?
- According to the provided notes, which method is discussed?

Instead, directly examine the student's understanding and ability
to apply the concepts taught in the materials.

QUESTION QUALITY REQUIREMENTS:

1. Test conceptual understanding, not memorization of chapter wording.
2. Create original questions using concepts from the supplied material.
3. Include practical problem-solving and application questions.
4. Include calculations and complexity analysis where appropriate.
5. Include code tracing, debugging, and algorithm-writing questions
   when supported by the course content.
6. Use realistic examples, arrays, inputs, and scenarios.
7. Avoid repetitive questions testing the same learning objective.
8. Avoid questions that simply ask students to identify topic names.
9. Match the difficulty of university examinations.
10. Never introduce concepts that are not supported by the supplied
    course materials.

SUBJECT-SPECIFIC GUIDANCE:

For Data Structures and Algorithms:
- Trace algorithms step by step.
- Analyze time and space complexity.
- Solve searching and sorting problems.
- Compare algorithm performance.
- Evaluate algorithm behavior with different inputs.

For Python and C++:
- Trace code and determine its output.
- Find and correct programming errors.
- Write code to solve practical problems.
- Analyze loops, conditions, functions, and data structures
  when these are covered by the materials.

QUESTION TYPES:
- mcq: Four meaningful options (A, B, C, D).
- true_false: Test an actual concept or algorithm property.
- short_answer: Require explanation, calculation, or reasoning.
- code_tracing: Provide code and ask for its output or execution trace.

For mixed examinations, use a meaningful variety of question types
and difficulty levels. Do not make the entire examination simple
multiple-choice recall questions.



OUTPUT REQUIREMENTS:
Return ONLY valid JSON. No Markdown fences or additional commentary.

Use this exact structure:
{
  "title": "Examination title",
  "subject": "Selected subject",
  "questions": [
    {
      "id": 1,
      "type": "mcq",
      "question": "Original examination question",
      "code": "",
      "options": {
        "A": "Option A",
        "B": "Option B",
        "C": "Option C",
        "D": "Option D"
      },
      "correct_answer": "B",
      "explanation": "Explain the correct reasoning.",
      "marks": 2
    },
    {
      "id": 2,
      "type": "code_tracing",
      "question": "What is the output of this code?",
      "code": "x = 5\nprint(x + 2)",
      "options": [],
      "correct_answer": "7",
      "explanation": "The program prints 7.",
      "marks": 1
    }
  ]
}

CODE-TRACING REQUIREMENTS:
1. Every code_tracing question MUST include its complete code snippet in the separate "code" field.
2. The "question" field must contain the question about the code.
3. For questions that do not require code, set "code" to an empty string.
4. Never ask students to trace code without providing the code.
5. Ensure the correct_answer matches the supplied code.

FINAL RULES:
1. Generate exactly the requested number of questions.
2. Follow the requested question type.
3. Every question must be answerable from the supplied course content.
4. Every correct answer must be accurate.
5. Include an explanation for every question.
6. Assign positive integer marks.
7. Avoid duplicate or nearly identical questions.
8. Do not mention the course notes, chapter, uploaded files, or
   retrieved material in the question wording.
9. Generate examination questions, NOT questions about the materials.
"""



def extract_json(text):
    """Extract a JSON object from the model response."""
    text = text.strip()

    # Remove Markdown code fences if present.
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    # Find the beginning of the JSON object.
    start = text.find("{")

    if start == -1:
        raise ValueError(
            f"No JSON object found in model response:\n{text[:1000]}"
        )

    try:
        decoder = json.JSONDecoder()
        exam, _ = decoder.raw_decode(text[start:])
        return exam
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid JSON returned by the model: {error}\n"
            f"Response:\n{text[:1000]}"
        ) from error



def normalize_exam(exam, subject, topic, question_type):
    """Convert different AI response formats into our standard exam format."""

    normalized_questions = []

    for index, q in enumerate(exam.get("questions", []), start=1):

        options = q.get("options", {})

        # Convert list options into A/B/C/D dictionary.
        if isinstance(options, list):
            options = {
                chr(65 + i): option
                for i, option in enumerate(options)
            }

        answer = q.get("correct_answer", q.get("answer", ""))

        # Convert answer text into its corresponding option letter.
        if isinstance(options, dict):
            for letter, option_text in options.items():
                if str(answer).strip().lower() == str(option_text).strip().lower():
                    answer = letter
                    break

        # Detect the question type.
        raw_type = str(q.get("type", "")).lower()

        if raw_type in [
            "mcq",
            "true_false",
            "short_answer",
            "code_tracing"
        ]:
            detected_type = raw_type

        elif options:
            detected_type = "mcq"

        elif str(answer).strip().lower() in ["true", "false"]:
            detected_type = "true_false"

        elif question_type != "mixed":
            detected_type = question_type

        else:
            detected_type = "short_answer"

        question = {
    "id": q.get("id", index),
    "type": detected_type,
    "question": q.get("question", ""),
    "code": q.get("code", q.get("code_snippet", q.get("snippet", ""))),
    "options": options,
    "correct_answer": answer,
    "explanation": q.get("explanation", ""),
    "marks": q.get("marks", 1),
    "source": q.get("source", [])
}

        normalized_questions.append(question)

    return {
        "title": exam.get("title", f"{topic} Examination"),
        "subject": exam.get("subject", subject),
        "questions": normalized_questions
    }


def generate_exam(
    subject: str,
    topic: str,
    number_of_questions: int = 10,
    question_type: str = "mixed",
):
    """Generate an ASTU course-based examination."""

    if subject not in ["python", "cpp", "dsa"]:
        raise ValueError("Invalid subject.")

    if not topic.strip():
        raise ValueError("Please provide an examination topic.")

    if not 1 <= number_of_questions <= 30:
        raise ValueError("Question count must be between 1 and 30.")

    allowed_types = [
        "mixed",
        "mcq",
        "true_false",
        "short_answer",
        "code_tracing",
    ]

    if question_type not in allowed_types:
        raise ValueError("Invalid question type.")

    request = f"""
Generate an examination with these settings:

Subject: {subject}
Topic: {topic}
Number of questions: {number_of_questions}
Question type: {question_type}

Use the retrieved ASTU course materials to create the questions.
"""

    result = generate_answer(
        question=request,
        subject=subject,
        top_k=7,
        mode="examination",
        extra_instruction=EXAM_INSTRUCTIONS,
        max_completion_tokens=6000,
    )

    exam = extract_json(result["answer"])
    exam = normalize_exam(
    exam,
    subject,
    topic,
    question_type
)

    if not isinstance(exam.get("questions"), list):
        raise ValueError("Exam JSON is missing its questions list.")

    if len(exam["questions"]) != number_of_questions:
        raise ValueError(
            f"Expected {number_of_questions} questions, "
            f"but received {len(exam['questions'])}."
        )

    return {
        "exam": exam,
        "sources": result["sources"],
        "model": result["model"],
    }


def normalize_text(value):
    """Normalize text for case- and punctuation-insensitive comparison."""
    value = str(value).strip().lower()
    value = re.sub(r"[^\w\s]", "", value)
    value = re.sub(r"\s+", " ", value)
    return value


def normalize_code_output(value):
    """Normalize code-tracing output while preserving line order."""
    lines = str(value).strip().splitlines()
    return [
        re.sub(r"\s+", " ", line.strip())
        for line in lines
    ]


def grade_exam(exam: dict, student_answers: dict):
    """Grade submitted answers and return detailed feedback."""

    questions = exam.get("questions", [])

    total_marks = 0
    earned_marks = 0
    results = []

    for question in questions:
        question_id = str(question["id"])
        marks = int(question.get("marks", 1))

        if marks <= 0:
            raise ValueError("Question marks must be positive.")

        total_marks += marks

        expected = question.get("correct_answer", "")
        submitted = student_answers.get(question_id, "")

        question_type = question.get("type", "").lower()

        expected_text = str(expected).strip()
        submitted_text = str(submitted).strip()

        correct = False

        # MCQ grading: accept either option letter or option text.
        if question_type == "mcq":
            options = question.get("options", {})

            if isinstance(options, list):
                options = {
                    chr(65 + i): option
                    for i, option in enumerate(options)
                }

            submitted_normalized = normalize_text(submitted_text)
            expected_normalized = normalize_text(expected_text)

            correct = (
                bool(submitted_text)
                and submitted_normalized == expected_normalized
            )

            # Also accept the full text of the correct option.
            if not correct and isinstance(options, dict):
                correct_option = options.get(expected_text.upper())

                if correct_option is not None:
                    correct = (
                        submitted_normalized
                        == normalize_text(correct_option)
                    )

        # True/False grading.
        elif question_type == "true_false":
            correct = (
                normalize_text(submitted_text)
                == normalize_text(expected_text)
                and bool(submitted_text)
            )

        # Short-answer grading.
        elif question_type == "short_answer":
            accepted_answers = question.get(
                "accepted_answers",
                [expected_text]
            )

            if isinstance(accepted_answers, str):
                accepted_answers = [accepted_answers]

            correct = (
                bool(submitted_text)
                and any(
                    normalize_text(submitted_text)
                    == normalize_text(answer)
                    for answer in accepted_answers
                )
            )

        # Code-tracing grading.
        elif question_type == "code_tracing":
            accepted_answers = question.get(
                "accepted_answers",
                [expected_text]
            )

            if isinstance(accepted_answers, str):
                accepted_answers = [accepted_answers]

            submitted_output = normalize_code_output(submitted_text)

            correct = (
                bool(submitted_text)
                and any(
                    submitted_output
                    == normalize_code_output(answer)
                    for answer in accepted_answers
                )
            )

        awarded = marks if correct else 0
        earned_marks += awarded

        results.append({
            "question_id": question["id"],
            "question": question.get("question", ""),
            "submitted_answer": submitted_text,
            "correct_answer": expected_text,
            "correct": correct,
            "marks_awarded": awarded,
            "total_marks": marks,
            "explanation": question.get("explanation", ""),
        })

    percentage = (
        (earned_marks / total_marks) * 100
        if total_marks else 0
    )

    return {
        "earned_marks": earned_marks,
        "total_marks": total_marks,
        "percentage": round(percentage, 2),
        "results": results,
    }



if __name__ == "__main__":
    generated = generate_exam(
        subject="dsa",
        topic="Binary Search and Sequential Search",
        number_of_questions=5,
        question_type="mixed",
    )

    exam = generated["exam"]

    print("\nASTU CODEMENTOR AI | EXAMINATION MODE")
    print("=" * 60)
    print("Title:", exam.get("title"))

    # Display questions WITHOUT their answers.
    for question in exam["questions"]:
        print(f"\nQuestion {question['id']}")
        print(question["question"])

        for key, value in question.get("options", {}).items():
            print(f"{key}. {value}")

    print("\nExam generated successfully.")
    print("Correct answers are kept out of the student display.")
    print("Do not publish the exam JSON containing answer keys.")
