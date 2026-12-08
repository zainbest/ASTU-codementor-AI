import inspect
import os
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

load_dotenv()

# Import the already-working project modules; do not duplicate the RAG logic.
from src.learning_mode import learn
from src.exam_mode import generate_exam, grade_exam

app = FastAPI(
    title="ASTU CodeMentor AI API",
    description="Course-grounded learning and examination API",
    version="1.0.0",
)

origins = os.getenv("CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[item.strip() for item in origins],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SUBJECTS = {"python", "cpp", "dsa"}


class LearningRequest(BaseModel):
    question: str = Field(min_length=3, max_length=5000)
    subject: str = "python"
    top_k: int = Field(default=5, ge=1, le=10)


class ExamGenerateRequest(BaseModel):
    subject: str = "python"
    topic: str = Field(min_length=2, max_length=500)
    count: int = Field(default=5, ge=1, le=30)
    question_type: str = "mixed"
    top_k: int = Field(default=5, ge=1, le=10)


class ExamGradeRequest(BaseModel):
    exam: Any
    answers: dict[str, Any]


def validate_subject(subject: str) -> None:
    if subject not in SUBJECTS:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid subject. Choose one of: {', '.join(sorted(SUBJECTS))}",
        )


def smart_call(function, values, positional_values=None):
    """Map common argument aliases to the actual function signature."""
    signature = inspect.signature(function)
    aliases = {
        "subject": ["subject"],
        "topic": ["topic", "question_topic"],
        "count": ["count", "num_questions", "number_of_questions", "n_questions"],
        "question_type": ["question_type", "question_types", "exam_type", "types"],
        "top_k": ["top_k"],
        "exam": ["exam", "exam_data", "questions"],
        "answers": ["answers", "user_answers", "student_answers", "responses"],
    }
    kwargs = {}
    has_kwargs = False
    for name, parameter in signature.parameters.items():
        if parameter.kind == inspect.Parameter.VAR_KEYWORD:
            has_kwargs = True
            continue
        for semantic, names in aliases.items():
            if name.lower() in names and semantic in values:
                kwargs[name] = values[semantic]
                break
    if has_kwargs:
        for key, value in values.items():
            kwargs.setdefault(key, value)
    try:
        return function(**kwargs)
    except TypeError:
        if positional_values is not None:
            return function(*positional_values)
        raise


@app.get("/")
def root():
    return {"name": "ASTU CodeMentor AI API", "docs": "/docs", "status": "online"}


@app.get("/health")
def health():
    return {"status": "healthy", "service": "astu-codementor-api"}


@app.post("/api/learning/ask")
def ask_learning(request: LearningRequest):
    validate_subject(request.subject)
    try:
        result = learn(
            question=request.question.strip(),
            subject=request.subject,
            top_k=request.top_k,
        )
        if isinstance(result, dict):
            return {
                "answer": result.get("answer", result.get("response", str(result))),
                "sources": result.get("sources", []),
                "model": result.get("model"),
            }
        return {"answer": str(result), "sources": []}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Learning request failed: {exc}")


@app.post("/api/exams/generate")
def create_exam(request: ExamGenerateRequest):
    validate_subject(request.subject)
    try:
        result = smart_call(
            generate_exam,
            {
                "subject": request.subject,
                "topic": request.topic.strip(),
                "count": request.count,
                "question_type": request.question_type,
                "top_k": request.top_k,
            },
            positional_values=[
                request.subject, request.topic.strip(),
                request.count, request.question_type,
            ],
        )
        return {"exam": result}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Exam generation failed: {exc}")


@app.post("/api/exams/grade")
def submit_exam(request: ExamGradeRequest):
    try:
        result = smart_call(
            grade_exam,
            {"exam": request.exam, "answers": request.answers},
            positional_values=[request.exam, request.answers],
        )
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Exam grading failed: {exc}")
