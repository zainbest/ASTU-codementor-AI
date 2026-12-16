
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

QUESTION QUALITY REQUIREMENTS:
1. Test conceptual understanding, not memorization.
2. Create original questions using concepts from the materials.
3. Include practical problem-solving and application questions.
4. Include calculations and complexity analysis where appropriate.
5. Include code tracing, debugging, and algorithm-writing questions.
6. Use realistic examples, arrays, inputs, and scenarios.
7. Avoid repetitive questions.
8. Match university examination difficulty.
9. Never introduce unsupported concepts.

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
- Analyze loops, conditions, functions, and data structures.

QUESTION TYPES:
- mcq: Four meaningful options (A, B, C, D).
- true_false: Test an actual concept or algorithm property.
- short_answer: Require explanation, calculation, or reasoning.
- code_tracing: Provide code and ask for its output or execution trace.

MULTIPLE-CHOICE EXPLANATION REQUIREMENTS:
1. Every MCQ MUST include an "option_explanations" JSON object.
2. Include one explanation for every option key (A, B, C, D).
3. Explain why the correct option is correct.
4. Explain specifically why each incorrect option is incorrect.
5. Explanations must be based on the tested concept and supplied course content.
6. Do not use generic statements such as "This option is wrong."
7. Never invent a reason if the course content does not support it.

Example MCQ fields:
"options": {
  "A": "Option A text",
  "B": "Option B text",
  "C": "Option C text",
  "D": "Option D text"
},
"correct_answer": "B",
"option_explanations": {
  "A": "Why option A is incorrect.",
  "B": "Why option B is correct.",
  "C": "Why option C is incorrect.",
  "D": "Why option D is incorrect."
}

OUTPUT REQUIREMENTS:
Return ONLY valid JSON. No Markdown fences or commentary.

Use this structure:
{
  "title": "Examination title",
  "subject": "Selected subject",
  "questions": [
    {
      "id": 1,
      "type": "short_answer",
      "question": "Explain the difference between a stack and a queue.",
      "code": "",
      "options": [],
      "correct_answer": "A stack follows LIFO while a queue follows FIFO.",
      "accepted_answers": [
        "A stack uses Last In First Out and a queue uses First In First Out."
      ],
      "grading_rubric": [
        {
          "criterion": "Correctly explains stack removal order.",
          "keywords": [
            "LIFO",
            "last in first out",
            "last inserted removed first"
          ],
          "marks": 1
        },
        {
          "criterion": "Correctly explains queue removal order.",
          "keywords": [
            "FIFO",
            "first in first out",
            "first inserted removed first"
          ],
          "marks": 1
        }
      ],
      "explanation": "A stack uses LIFO and a queue uses FIFO.",
      "marks": 2
    }
  ]
}

GRADING RUBRIC REQUIREMENTS:
1. For conceptual short-answer questions, include grading_rubric.
2. Break the answer into independent, objectively assessable criteria.
3. Assign marks to each criterion.
4. Include alternative wording in keywords.
5. The sum of rubric marks should equal the question marks.
6. Do not accept statements that contradict the correct concept.
7. Include accepted_answers when reasonable.

CODE-TRACING REQUIREMENTS:
1. Every code_tracing question MUST include its complete code snippet
   in the separate "code" field.
2. The question field must ask about the code.
3. For questions without code, use an empty code string.
4. Ensure the correct_answer matches the supplied code.

FINAL RULES:
1. Generate exactly the requested number of questions.
2. Follow the requested question type.
3. Every question must be answerable from the supplied course content.
4. Every correct answer must be accurate.
5. Include an explanation for every question.
6. Assign positive integer marks.
7. Avoid duplicate questions.
8. Never mention course notes or uploaded files in question wording.
"""


def extract_json(text):
    """Extract a JSON object from the model response."""
    text = text.strip()

    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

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

        if isinstance(options, list):
            options = {
                chr(65 + i): option
                for i, option in enumerate(options)
            }

        answer = q.get("correct_answer", q.get("answer", ""))

        if isinstance(options, dict):
            for letter, option_text in options.items():
                if (
                    str(answer).strip().lower()
                    == str(option_text).strip().lower()
                ):
                    answer = letter
                    break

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
            "code": q.get(
                "code",
                q.get("code_snippet", q.get("snippet", ""))
            ),
            "options": options,
            "correct_answer": answer,
            "accepted_answers": q.get("accepted_answers", []),
            "grading_rubric": q.get("grading_rubric", []),
            "explanation": q.get("explanation", ""),
            "option_explanations": q.get("option_explanations", {}),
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
    """
    Normalize answers so punctuation, capitalization and spacing
    differences do not cause otherwise identical answers to fail.
    """
    value = str(value).strip().lower()
    value = re.sub(r"[^\w\s]", " ", value)
    value = re.sub(r"\s+", " ", value)

    return value.strip()


def normalize_code_output(value):
    """
    Normalize program output while preserving line order.
    Commas and spaces are equivalent separators.
    """
    lines = str(value).strip().splitlines()

    normalized_lines = []

    for line in lines:
        line = line.strip()
        line = re.sub(r"\s*,\s*", " ", line)
        line = re.sub(r"\s+", " ", line)
        normalized_lines.append(line)

    return normalized_lines


def contains_phrase(text, phrase):
    """Check for a phrase without matching it inside unrelated words."""

    text = normalize_text(text)
    phrase = normalize_text(phrase)

    if not phrase:
        return False

    return bool(
        re.search(
            r"(?<!\w)" + re.escape(phrase) + r"(?!\w)",
            text
        )
    )





def detect_stack_queue_concepts(answer):
    """
    Evaluate stack and queue definitions independently
    to prevent one concept from affecting the other.
    """

    # Preserve punctuation so we can separate answer clauses.
    raw = str(answer).lower()

    clauses = re.split(
        r"\b(?:but|while|whereas|and)\b|[,;]",
        raw
    )

    stack_clauses = []
    queue_clauses = []

    for clause in clauses:
        normalized = normalize_text(clause)

        if "stack" in normalized:
            stack_clauses.append(normalized)

        if "queue" in normalized:
            queue_clauses.append(normalized)

    def has_any(text, phrases):
        return any(
            contains_phrase(text, phrase)
            for phrase in phrases
        )

    stack_text = " ".join(stack_clauses)
    queue_text = " ".join(queue_clauses)

    # Stack must follow Last In, First Out.
    stack_correct = has_any(stack_text, [
        "lifo",
        "last in first out",
    ]) or bool(re.search(
        r"last.{0,40}(inserted|added).{0,30}first",
        stack_text
    ))

    stack_wrong = has_any(stack_text, [
        "fifo",
        "first in first out",
    ]) or bool(re.search(
        r"first.{0,40}(inserted|added).{0,30}last",
        stack_text
    ))

    # Queue must follow First In, First Out.
    queue_correct = has_any(queue_text, [
        "fifo",
        "first in first out",
        "oldest element removed first",
    ]) or bool(re.search(
        r"first.{0,40}(inserted|added).{0,30}first",
        queue_text
    ))

    queue_wrong = has_any(queue_text, [
        "lifo",
        "last in first out",
    ]) or bool(re.search(
        r"first.{0,40}(inserted|added).{0,30}last",
        queue_text
    ))

    return {
        "stack_correct": stack_correct and not stack_wrong,
        "stack_wrong": stack_wrong,
        "queue_correct": queue_correct and not queue_wrong,
        "queue_wrong": queue_wrong,
    }



def grade_stack_queue_answer(answer, marks):
    """
    Give partial credit for a stack-versus-queue explanation.

    The question is split into two independent criteria:
    1. Stack uses LIFO.
    2. Queue uses FIFO.
    """

    concepts = detect_stack_queue_concepts(answer)

    stack_marks = marks / 2
    queue_marks = marks / 2

    awarded = 0.0
    feedback = []

    if concepts["stack_correct"]:
        awarded += stack_marks
        feedback.append(
            "Correct: a stack follows LIFO "
            "(Last In, First Out)."
        )
    else:
        feedback.append(
            "Missing or incorrect: a stack removes "
            "the most recently inserted element first."
        )

    if concepts["queue_correct"]:
        awarded += queue_marks
        feedback.append(
            "Correct: a queue follows FIFO "
            "(First In, First Out)."
        )
    else:
        feedback.append(
            "Missing or incorrect: a queue removes "
            "the earliest inserted element first."
        )

    return min(awarded, marks), feedback


def grade_with_rubric(answer, rubric, question_marks):
    """
    Grade each independent rubric criterion.

    Each criterion should contain:
    - criterion
    - keywords: alternative phrases expressing that concept
    - marks
    """

    if not isinstance(rubric, list) or not rubric:
        return None

    awarded = 0.0
    feedback = []
    valid_criteria = 0

    for criterion in rubric:

        if not isinstance(criterion, dict):
            continue

        criterion_marks = float(
            criterion.get("marks", 0)
        )

        if criterion_marks <= 0:
            continue

        valid_criteria += 1

        keywords = criterion.get("keywords", [])

        if isinstance(keywords, str):
            keywords = [keywords]

        matched = any(
            contains_phrase(answer, keyword)
            for keyword in keywords
            if keyword
        )

        description = criterion.get(
            "criterion",
            "Required concept"
        )

        if matched:
            awarded += criterion_marks
            feedback.append(
                f"Correct: {description}"
            )
        else:
            feedback.append(
                f"Missing or incorrect: {description}"
            )

    if valid_criteria == 0:
        return None

    # Never award more than the question is worth.
    awarded = min(awarded, question_marks)

    return awarded, feedback




def extract_complexity_class(text):
    """Identify common Big-O complexity classes."""
    value = str(text).lower()

    value = value.translate(str.maketrans({
        "²": "^2",
        "³": "^3",
        "⁴": "^4",
    }))

    compact = re.sub(r"\s+", "", value)

    if (
        re.search(r"n(?:\^|\*\*)2", compact)
        or "quadratic" in value
        or "n squared" in value
    ):
        return "quadratic"

    if re.search(r"nlog(?:2)?n", compact):
        return "n_log_n"

    if (
        re.search(r"log(?:2)?n", compact)
        or "logarithmic" in value
    ):
        return "logarithmic"

    if (
        re.search(r"o\(\s*n\s*\)", value)
        or "linear time" in value
    ):
        return "linear"

    if (
        re.search(r"o\(\s*1\s*\)", value)
        or "constant time" in value
    ):
        return "constant"

    return None


def extract_search_case_complexities(text):
    """
    Extract complexity classes associated with best, average,
    and worst cases. Supports grouped phrases such as
    'best and average case O(1)'.
    """
    value = str(text).lower()

    value = value.translate(str.maketrans({
        "²": "^2",
        "³": "^3",
        "⁴": "^4",
    }))

    pattern = (
    r"\b((?:best|average|worst)"
    r"(?:(?:\s+and\s+|\s*,\s*)"
    r"(?:best|average|worst))*)"
    r"(?:[\s-]*case)?\b"
      )

    matches = list(re.finditer(pattern, value))
    results = {}

    for index, match in enumerate(matches):
        labels = re.findall(
            r"\b(best|average|worst)\b",
            match.group(1)
        )

        end = (
            matches[index + 1].start()
            if index + 1 < len(matches)
            else len(value)
        )

        segment = value[match.end():end]

        # Ignore unrelated clauses after contrast words.
        segment = re.split(
            r"\b(?:but|whereas|while)\b|[.;]",
            segment,
            maxsplit=1
        )[0]

        complexity = extract_complexity_class(segment)

        if complexity:
            for label in labels:
                results[label] = complexity

    return results


def grade_search_case_complexity(question, submitted, expected, marks):
    """
    Grade best, average and worst search complexities independently.
    Never award marks for an explicitly incorrect complexity.
    """
    qtext = normalize_text(question.get("question", ""))

    if not any(term in qtext for term in (
        "linear search",
        "binary search",
        "search algorithm"
    )):
        return None

    expected_cases = extract_search_case_complexities(expected)

    required_cases = ("best", "average", "worst")

    if not all(case in expected_cases for case in required_cases):
        return None

    submitted_cases = extract_search_case_complexities(submitted)

    labels = {
        "constant": "O(1)",
        "linear": "O(n)",
        "logarithmic": "O(log n)",
        "n_log_n": "O(n log n)",
        "quadratic": "O(n²)",
    }

    awarded = 0.0
    case_marks = marks / 3
    feedback = []

    for case in required_cases:
        expected_class = expected_cases[case]
        actual_class = submitted_cases.get(case)

        correct_label = labels.get(
            expected_class,
            expected_class
        )

        if actual_class == expected_class:
            awarded += case_marks
            feedback.append(
                f"Correct: {case.capitalize()} case is {correct_label}."
            )

        elif actual_class:
            actual_label = labels.get(
                actual_class,
                actual_class
            )

            feedback.append(
                f"Incorrect: you stated {actual_label} for the "
                f"{case} case; the correct complexity is "
                f"{correct_label}."
            )

        else:
            feedback.append(
                f"Missing: the {case} case should be {correct_label}."
            )

    return min(awarded, marks), feedback


def get_algorithm_complexity_segment(text, algorithm):
    """Extract the clause associated with linear or binary search."""
    value = str(text).lower()

    pattern = (
        r"\bbinary\s+search\b"
        if algorithm == "binary"
        else r"\blinear\s+(?:search|time)\b"
    )

    match = re.search(pattern, value)

    if not match:
        return ""

    tail = value[match.start():]

    next_match = re.search(
        r"\b(?:binary\s+search|linear\s+(?:search|time))\b",
        tail[match.end():]
    )

    if next_match:
        tail = tail[:match.end() + next_match.start()]

    return re.split(
        r"\b(?:but|whereas|while)\b|[;]",
        tail
    )[0]


def grade_complexity_comparison(question, submitted, expected, marks):
    """Validate linear versus binary search complexity."""
    qtext = normalize_text(question.get("question", ""))
    context = f"{qtext} {normalize_text(expected)}"

    if not (
        "linear" in context
        and "binary" in context
        and any(term in qtext for term in (
            "time complexity",
            "complexity",
            "compare"
        ))
    ):
        return None

    expected_classes = {}
    submitted_classes = {}

    for algorithm in ("linear", "binary"):
        expected_classes[algorithm] = extract_complexity_class(
            get_algorithm_complexity_segment(expected, algorithm)
        )

        submitted_classes[algorithm] = extract_complexity_class(
            get_algorithm_complexity_segment(submitted, algorithm)
        )

    if expected_classes != {
        "linear": "linear",
        "binary": "logarithmic"
    }:
        return None

    rubric = question.get("grading_rubric", [])

    if not isinstance(rubric, list) or not rubric:
        rubric = [
            {"criterion": "linear search complexity", "marks": marks / 2},
            {"criterion": "binary search complexity", "marks": marks / 2},
        ]

    awarded = 0.0
    feedback = []

    for criterion in rubric:
        if not isinstance(criterion, dict):
            continue

        criterion_marks = float(
            criterion.get("marks", 0) or 0
        )

        if criterion_marks <= 0:
            continue

        description = str(
            criterion.get("criterion", "Required complexity")
        )

        keywords = criterion.get("keywords", [])

        if isinstance(keywords, str):
            keywords = [keywords]

        criterion_text = " ".join(
            [description] + [str(x) for x in keywords]
        ).lower()

        algorithm = (
            "linear" if "linear" in criterion_text
            else "binary" if "binary" in criterion_text
            else None
        )

        if algorithm:
            actual = submitted_classes[algorithm]

            correct_label = (
                "O(n)" if algorithm == "linear"
                else "O(log n)"
            )

            if actual == expected_classes[algorithm]:
                awarded += criterion_marks
                feedback.append(
                    f"Correct: {algorithm} search has "
                    f"{correct_label} time complexity."
                )

            elif actual:
                feedback.append(
                    f"Incorrect: your stated complexity for "
                    f"{algorithm} search is {actual}; "
                    f"the correct complexity is {correct_label}."
                )

            else:
                feedback.append(
                    f"Missing: state the correct time complexity "
                    f"for {algorithm} search."
                )

        else:
            matched = any(
                contains_phrase(submitted, keyword)
                for keyword in keywords if keyword
            )

            if matched:
                awarded += criterion_marks
                feedback.append(f"Correct: {description}")
            else:
                feedback.append(
                    f"Missing or incorrect: {description}"
                )

    return min(awarded, marks), feedback

def grade_short_answer(question, submitted, expected, marks):
    """Grade a short answer using exact answers, rubrics and concepts."""

    accepted_answers = question.get(
        "accepted_answers",
        []
    )

    if isinstance(accepted_answers, str):
        accepted_answers = [accepted_answers]

    accepted_answers = [
        expected,
        *accepted_answers
    ]

    if submitted and any(
        normalize_text(submitted) == normalize_text(answer)
        for answer in accepted_answers
        if str(answer).strip()
    ):
        return marks, [
            "Correct: your answer matches an accepted answer."
        ]

       # Validate best, average and worst search complexity first.
    case_result = grade_search_case_complexity(
        question, submitted, expected, marks
    )
    if case_result is not None:
        return case_result

    # Preserve the existing linear-versus-binary comparison grader.
    complexity_result = grade_complexity_comparison(
        question, submitted, expected, marks
    )
    if complexity_result is not None:
        return complexity_result

    rubric_result = grade_with_rubric(
        submitted,
        question.get("grading_rubric", []),
        marks
    )

    if rubric_result is not None:
        return rubric_result

    question_text = normalize_text(
        question.get("question", "")
    )

    # Special deterministic grading for stack and queue comparisons.
    if (
        "stack" in question_text
        and "queue" in question_text
        and submitted
    ):
        return grade_stack_queue_answer(
            submitted,
            marks
        )

    if not submitted:
        return 0, ["No answer was submitted."]

    return 0, [
        "Your answer does not match an accepted answer.",
        "Review the correct answer and explanation."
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
        feedback = []
        awarded = 0.0

        # Multiple-choice grading.
        if question_type == "mcq":

            options = question.get("options", {})

            if isinstance(options, list):
                options = {
                    chr(65 + i): option
                    for i, option in enumerate(options)
                }

            submitted_normalized = normalize_text(
                submitted_text
            )

            expected_normalized = normalize_text(
                expected_text
            )

            correct = (
                bool(submitted_text)
                and submitted_normalized == expected_normalized
            )

            if not correct and isinstance(options, dict):
                correct_option = options.get(
                    expected_text.upper()
                )

                if correct_option is not None:
                    correct = (
                        submitted_normalized
                        == normalize_text(correct_option)
                    )

            awarded = marks if correct else 0

            feedback.append(
                "Correct option selected."
                if correct
                else "Incorrect option. Review the correct answer."
            )

        # True/False grading.
        elif question_type == "true_false":

            correct = (
                bool(submitted_text)
                and normalize_text(submitted_text)
                == normalize_text(expected_text)
            )

            awarded = marks if correct else 0

            feedback.append(
                "Correct answer."
                if correct
                else "Incorrect. Review the correct True/False answer."
            )

        # Short-answer grading.
        elif question_type == "short_answer":

            awarded, feedback = grade_short_answer(
                question,
                submitted_text,
                expected_text,
                marks
            )

            correct = awarded >= marks

        # Code-tracing grading.
        elif question_type == "code_tracing":

            accepted_answers = question.get(
                "accepted_answers",
                []
            )

            if isinstance(accepted_answers, str):
                accepted_answers = [accepted_answers]

            accepted_answers = [
                expected_text,
                *accepted_answers
            ]

            submitted_output = normalize_code_output(
                submitted_text
            )

            correct = (
                bool(submitted_text)
                and any(
                    submitted_output == normalize_code_output(answer)
                    for answer in accepted_answers
                    if str(answer).strip()
                )
            )

            awarded = marks if correct else 0

            feedback.append(
                "Correct program output."
                if correct
                else "The submitted output does not match the expected output."
            )

        awarded = round(min(float(awarded), marks), 2)
        earned_marks += awarded

        results.append({
            "question_id": question["id"],
            "question": question.get("question", ""),
            "submitted_answer": submitted_text,
            "correct_answer": expected_text,
            "correct": correct,
            "marks_awarded": awarded,
            "total_marks": marks,
            "partial_credit": 0 < awarded < marks,
            "feedback": feedback,
            "explanation": question.get("explanation", ""),
            "options": question.get("options", {}),
            "option_explanations": question.get("option_explanations", {}),
        })

    percentage = (
        (earned_marks / total_marks) * 100
        if total_marks else 0
    )

    return {
        "earned_marks": round(earned_marks, 2),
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

    for question in exam["questions"]:
        print(f"\nQuestion {question['id']}")
        print(question["question"])

        for key, value in question.get("options", {}).items():
            print(f"{key}. {value}")

    print("\nExam generated successfully.")
    print("Correct answers are kept out of the student display.")
    print("Do not publish the exam JSON containing answer keys.")
