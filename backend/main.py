import inspect
import os
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from fastapi.encoders import jsonable_encoder

from src.learning_mode import learn
from src.exam_mode import generate_exam, grade_exam


app = FastAPI(
    title="ASTU CodeMentor AI API",
    description="RAG-powered academic learning and examination API",
    version="1.0.0",
)

origins = os.getenv("CORS_ORIGINS", "*").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in origins],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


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


VALID_SUBJECTS = {"python", "cpp", "dsa"}


def validate_subject(subject: str) -> str:
    subject = subject.strip().lower()
    if subject not in VALID_SUBJECTS:
        raise HTTPException(
            status_code=400,
            detail="Subject must be python, cpp, or dsa.",
        )
    return subject


def call_with_supported_arguments(function, values, aliases):
    """Pass only arguments supported by the existing project function."""
    signature = inspect.signature(function)
    parameters = signature.parameters

    if any(p.kind == inspect.Parameter.VAR_KEYWORD
           for p in parameters.values()):
        return function(**values)

    kwargs = {}
    for parameter_name in parameters:
        for value_name, possible_names in aliases.items():
            if parameter_name in possible_names and value_name in values:
                kwargs[parameter_name] = values[value_name]
                break

    return function(**kwargs)


@app.get("/")
def home():
    return {
        "project": "ASTU CodeMentor AI",
        "status": "running",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
def health():
    return {"status": "healthy", "service": "ASTU CodeMentor AI API"}


@app.post("/api/learning/ask")
def ask_learning(request: LearningRequest):
    subject = validate_subject(request.subject)

    try:
        result = learn(
            request.question,
            subject,
            top_k=request.top_k,
        )
        return jsonable_encoder({
            "success": True,
            "subject": subject,
            "result": result,
        })
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/exams/generate")
def create_exam(request: ExamGenerateRequest):
    subject = validate_subject(request.subject)

    values = {
        "subject": subject,
        "topic": request.topic,
        "count": request.count,
        "question_type": request.question_type,
        "top_k": request.top_k,
    }

    aliases = {
        "subject": ("subject", "course"),
        "topic": ("topic", "unit", "chapter"),
        "count": ("count", "num_questions", "number_of_questions", "n"),
        "question_type": ("question_type", "type", "exam_type"),
        "top_k": ("top_k", "k"),
    }

    try:
        result = call_with_supported_arguments(
            generate_exam, values, aliases
        )
        return jsonable_encoder({
            "success": True,
            "subject": subject,
            "exam": result,
        })
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/exams/grade")
def check_exam(request: ExamGradeRequest):
    values = {
        "exam": request.exam,
        "answers": request.answers,
    }

    aliases = {
        "exam": ("exam", "questions", "test", "generated_exam"),
        "answers": ("answers", "user_answers", "responses", "student_answers"),
    }

    try:
        result = call_with_supported_arguments(
            grade_exam, values, aliases
        )
        return jsonable_encoder({
            "success": True,
            "result": result,
        })
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
