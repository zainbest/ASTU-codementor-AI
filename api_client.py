import os
import requests

API_BASE_URL = os.getenv(
    "ASTU_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

TIMEOUT = 180


def _post(endpoint, payload):
    url = f"{API_BASE_URL}{endpoint}"

    try:
        response = requests.post(
            url,
            json=payload,
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            "Cannot connect to ASTU CodeMentor AI API. "
            "Start the FastAPI server first."
        )

    except requests.exceptions.Timeout:
        raise RuntimeError(
            "The API request timed out. Please try again."
        )

    except requests.exceptions.HTTPError as exc:
        try:
            detail = response.json().get("detail", str(exc))
        except Exception:
            detail = str(exc)
        raise RuntimeError(f"API error: {detail}")


def ask_learning(question, subject="python", top_k=5):
    return _post(
        "/api/learning/ask",
        {
            "question": question,
            "subject": subject,
            "top_k": top_k,
        },
    )


def generate_exam_api(
    subject,
    topic,
    count=5,
    question_type="mixed",
    top_k=5,
):
    return _post(
        "/api/exams/generate",
        {
            "subject": subject,
            "topic": topic,
            "count": count,
            "question_type": question_type,
            "top_k": top_k,
        },
    )


def grade_exam_api(exam, answers):
    return _post(
        "/api/exams/grade",
        {
            "exam": exam,
            "answers": answers,
        },
    )
def agent_chat(
    message,
    subject="dsa",
    conversation_history=None,
):
    return _post(
        "/api/agent/chat",
        {
            "message": message,
            "subject": subject,
            "conversation_history": conversation_history or [],
        },
    )