import inspect
import os
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from fastapi.encoders import jsonable_encoder

from src.learning_mode import learn
from src.exam_mode import generate_exam, grade_exam
from src.agent import run_agent
from src import progress_store
from src import analytics_store
from src import agent_history_store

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
class AgentChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    subject: str = "dsa"
    conversation_history: list[dict[str, Any]] = Field(default_factory=list)
    conversation_id: int | None = Field(default=None, ge=1)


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


progress_store.initialize()
agent_history_store.initialize()
analytics_store.initialize()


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
@app.post("/api/agent/chat")
def agent_chat(request: AgentChatRequest):
    subject = validate_subject(request.subject)

    try:
        result = run_agent(
            message=request.message,
            subject=subject,
            conversation_history=request.conversation_history,
        )

        conversation_id = request.conversation_id
        if conversation_id is None:
            conversation = agent_history_store.create_conversation(subject)
            conversation_id = conversation["id"]

        agent_history_store.add_exchange(
            conversation_id=conversation_id,
            subject=subject,
            user_message=request.message,
            assistant_message=result.get("answer", ""),
            tool_trace=result.get("tool_trace", []),
        )

        return jsonable_encoder({
            "success": True,
            "subject": subject,
            "conversation_id": conversation_id,
            "result": result,
        })

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


class AgentConversationCreateRequest(BaseModel):
    subject: str = "dsa"
    title: str = Field(default="New conversation", max_length=100)


class AgentConversationRenameRequest(BaseModel):
    title: str = Field(min_length=1, max_length=100)


@app.get("/api/agent/conversations")
def list_agent_conversations(search: str = "", limit: int = 100):
    try:
        return {"success": True, "conversations": agent_history_store.list_conversations(search, limit)}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not load conversations: {exc}")


@app.post("/api/agent/conversations")
def create_agent_conversation(request: AgentConversationCreateRequest):
    subject = validate_subject(request.subject)
    try:
        conversation = agent_history_store.create_conversation(subject, request.title)
        return {"success": True, "conversation": conversation}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not create conversation: {exc}")


@app.get("/api/agent/conversations/{conversation_id}")
def get_agent_conversation(conversation_id: int):
    conversation = agent_history_store.get_conversation(conversation_id)
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return {"success": True, "conversation": conversation}


@app.patch("/api/agent/conversations/{conversation_id}")
def rename_agent_conversation(conversation_id: int, request: AgentConversationRenameRequest):
    if not agent_history_store.rename_conversation(conversation_id, request.title):
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return {"success": True}


@app.delete("/api/agent/conversations/{conversation_id}")
def delete_agent_conversation(conversation_id: int):
    if not agent_history_store.delete_conversation(conversation_id):
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return {"success": True}


class LearningProgressRequest(BaseModel):
    subject: str
    question: str = Field(min_length=1, max_length=5000)
    answer: str = Field(default="", max_length=12000)


class ExamProgressRequest(BaseModel):
    subject: str
    topic: str = Field(default="Practice examination", max_length=500)
    earned_marks: float = Field(ge=0)
    total_marks: float = Field(gt=0)
    percentage: float = Field(ge=0, le=100)


@app.get("/api/progress/summary")
def progress_summary():
    try:
        return {"success": True, "progress": progress_store.get_summary()}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not load progress: {exc}")


@app.post("/api/progress/learning")
def save_learning_progress(request: LearningProgressRequest):
    subject = validate_subject(request.subject)
    try:
        activity = progress_store.record_learning(
            subject, request.question, request.answer
        )
        return {"success": True, "activity": activity}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not save learning activity: {exc}")


@app.post("/api/progress/exams")
def save_exam_progress(request: ExamProgressRequest):
    subject = validate_subject(request.subject)
    if request.earned_marks > request.total_marks:
        raise HTTPException(status_code=400, detail="Earned marks cannot exceed total marks.")
    try:
        activity = progress_store.record_exam(
            subject, request.topic, request.earned_marks,
            request.total_marks, request.percentage
        )
        return {"success": True, "activity": activity}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not save exam result: {exc}")


class StudyGoalsRequest(BaseModel):
    daily_learning_target: int = Field(ge=1, le=50)
    weekly_learning_target: int = Field(ge=1, le=250)
    weekly_exam_target: int = Field(ge=1, le=30)


@app.get("/api/analytics/summary")
def analytics_summary():
    try:
        return {"success": True, "analytics": analytics_store.get_analytics()}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not load analytics: {exc}")


@app.put("/api/analytics/goals")
def save_study_goals(request: StudyGoalsRequest):
    try:
        goals = analytics_store.update_goals(
            request.daily_learning_target,
            request.weekly_learning_target,
            request.weekly_exam_target,
        )
        return {"success": True, "goals": goals}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not save study goals: {exc}")
