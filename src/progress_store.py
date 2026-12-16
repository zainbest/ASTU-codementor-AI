"""Persistent local student progress storage for ASTU CodeMentor AI."""
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = Path(os.getenv(
    "ASTU_PROGRESS_DB",
    str(PROJECT_ROOT / "storage" / "student_progress.sqlite3")
))
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def _connect():
    connection = sqlite3.connect(DB_PATH, timeout=15)
    connection.row_factory = sqlite3.Row
    return connection


def initialize():
    with _connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS activities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                activity_type TEXT NOT NULL,
                subject TEXT NOT NULL,
                title TEXT NOT NULL,
                detail TEXT NOT NULL DEFAULT '',
                earned_marks REAL,
                total_marks REAL,
                percentage REAL,
                created_at TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE INDEX IF NOT EXISTS idx_activities_created
            ON activities(created_at DESC)
        """)
        db.execute("""
            CREATE INDEX IF NOT EXISTS idx_activities_subject
            ON activities(subject)
        """)


def record_learning(subject: str, question: str, answer: str = "") -> dict[str, Any]:
    initialize()
    created_at = datetime.now(timezone.utc).isoformat()
    title = question.strip()[:240] or "Learning question"
    detail = answer.strip()[:1200]
    with _connect() as db:
        cursor = db.execute("""
            INSERT INTO activities
            (activity_type, subject, title, detail, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, ("learning", subject, title, detail, created_at))
        activity_id = cursor.lastrowid
    return {"id": activity_id, "activity_type": "learning", "subject": subject,
            "title": title, "created_at": created_at}


def record_exam(subject: str, topic: str, earned_marks: float,
                total_marks: float, percentage: float) -> dict[str, Any]:
    initialize()
    created_at = datetime.now(timezone.utc).isoformat()
    title = topic.strip()[:240] or "Practice examination"
    detail = f"{earned_marks:g}/{total_marks:g}"
    with _connect() as db:
        cursor = db.execute("""
            INSERT INTO activities
            (activity_type, subject, title, detail, earned_marks,
             total_marks, percentage, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, ("exam", subject, title, detail, earned_marks,
              total_marks, percentage, created_at))
        activity_id = cursor.lastrowid
    return {"id": activity_id, "activity_type": "exam", "subject": subject,
            "title": title, "earned_marks": earned_marks,
            "total_marks": total_marks, "percentage": percentage,
            "created_at": created_at}


def get_summary():
    initialize()
    with _connect() as db:
        totals = db.execute("""
            SELECT
              SUM(CASE WHEN activity_type='learning' THEN 1 ELSE 0 END) AS learning_count,
              SUM(CASE WHEN activity_type='exam' THEN 1 ELSE 0 END) AS exam_count,
              AVG(CASE WHEN activity_type='exam' THEN percentage END) AS average_score,
              COUNT(*) AS total_activities
            FROM activities
        """).fetchone()

        rows = db.execute("""
            SELECT subject,
                   SUM(CASE WHEN activity_type='learning' THEN 1 ELSE 0 END) AS learning_count,
                   SUM(CASE WHEN activity_type='exam' THEN 1 ELSE 0 END) AS exam_count,
                   AVG(CASE WHEN activity_type='exam' THEN percentage END) AS average_score
            FROM activities
            GROUP BY subject
        """).fetchall()

        recent = db.execute("""
            SELECT id, activity_type, subject, title, detail,
                   earned_marks, total_marks, percentage, created_at
            FROM activities
            ORDER BY id DESC
            LIMIT 12
        """).fetchall()

    by_subject = {}
    for row in rows:
        by_subject[row["subject"]] = {
            "learning_count": row["learning_count"] or 0,
            "exam_count": row["exam_count"] or 0,
            "average_score": round(row["average_score"], 1)
                if row["average_score"] is not None else None,
        }

    return {
        "learning_count": totals["learning_count"] or 0,
        "exam_count": totals["exam_count"] or 0,
        "average_score": round(totals["average_score"], 1)
            if totals["average_score"] is not None else None,
        "total_activities": totals["total_activities"] or 0,
        "by_subject": by_subject,
        "recent": [dict(row) for row in recent],
        "database": str(DB_PATH),
    }
