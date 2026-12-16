"""Analytics and study-goal calculations using the existing student progress database."""
from datetime import datetime, timedelta, timezone, date
from typing import Any
from src.progress_store import _connect, initialize as initialize_progress


def _today() -> date:
    return datetime.now(timezone.utc).date()


def initialize() -> None:
    initialize_progress()
    with _connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS study_goals (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                daily_learning_target INTEGER NOT NULL DEFAULT 3,
                weekly_learning_target INTEGER NOT NULL DEFAULT 15,
                weekly_exam_target INTEGER NOT NULL DEFAULT 3,
                updated_at TEXT NOT NULL
            )
        """)
        db.execute("""
            INSERT OR IGNORE INTO study_goals
            (id, daily_learning_target, weekly_learning_target, weekly_exam_target, updated_at)
            VALUES (1, 3, 15, 3, ?)
        """, (datetime.now(timezone.utc).isoformat(),))
        db.execute("""
            CREATE TABLE IF NOT EXISTS achievement_unlocks (
                achievement_id TEXT PRIMARY KEY,
                unlocked_at TEXT NOT NULL
            )
        """)


def update_goals(daily_learning_target: int, weekly_learning_target: int,
                 weekly_exam_target: int) -> dict[str, int]:
    initialize()
    daily_learning_target = max(1, min(50, int(daily_learning_target)))
    weekly_learning_target = max(1, min(250, int(weekly_learning_target)))
    weekly_exam_target = max(1, min(30, int(weekly_exam_target)))
    with _connect() as db:
        db.execute("""
            UPDATE study_goals SET daily_learning_target=?, weekly_learning_target=?,
                weekly_exam_target=?, updated_at=? WHERE id=1
        """, (daily_learning_target, weekly_learning_target, weekly_exam_target,
              datetime.now(timezone.utc).isoformat()))
    return {"daily_learning_target": daily_learning_target,
            "weekly_learning_target": weekly_learning_target,
            "weekly_exam_target": weekly_exam_target}


def get_analytics() -> dict[str, Any]:
    initialize()
    today = _today()
    start_week = today - timedelta(days=6)
    start_iso = datetime.combine(start_week, datetime.min.time(), timezone.utc).isoformat()
    with _connect() as db:
        activities = db.execute("""
            SELECT id, activity_type, subject, title, percentage, created_at
            FROM activities ORDER BY created_at ASC
        """).fetchall()
        goal_row = db.execute("SELECT daily_learning_target, weekly_learning_target, weekly_exam_target FROM study_goals WHERE id=1").fetchone()

    daily = {}
    active_dates = set()
    subject_counts = {"python": {"learning": 0, "exams": 0},
                      "cpp": {"learning": 0, "exams": 0},
                      "dsa": {"learning": 0, "exams": 0}}
    score_trend = []
    week_learning = 0
    week_exams = 0
    today_learning = 0
    for row in activities:
        try:
            stamp = datetime.fromisoformat(row["created_at"].replace("Z", "+00:00"))
            day = stamp.astimezone(timezone.utc).date()
        except Exception:
            continue
        day_key = day.isoformat()
        active_dates.add(day)
        entry = daily.setdefault(day_key, {"learning": 0, "exams": 0})
        kind = row["activity_type"]
        subject = row["subject"]
        if kind == "learning":
            entry["learning"] += 1
            if subject in subject_counts: subject_counts[subject]["learning"] += 1
            if day >= start_week: week_learning += 1
            if day == today: today_learning += 1
        elif kind == "exam":
            entry["exams"] += 1
            if subject in subject_counts: subject_counts[subject]["exams"] += 1
            if day >= start_week: week_exams += 1
            score_trend.append({"date": day_key, "score": round(float(row["percentage"] or 0), 1),
                                "topic": row["title"], "subject": subject})

    weekly_activity = []
    for offset in range(7):
        day = start_week + timedelta(days=offset)
        counts = daily.get(day.isoformat(), {"learning": 0, "exams": 0})
        weekly_activity.append({"date": day.isoformat(), "label": day.strftime("%a"),
                                "learning": counts["learning"], "exams": counts["exams"],
                                "total": counts["learning"] + counts["exams"]})

    # Current streak counts consecutive UTC dates ending today; if no activity today,
    # allow a streak that ended yesterday to remain visible for the day.
    cursor = today if today in active_dates else today - timedelta(days=1)
    streak = 0
    while cursor in active_dates:
        streak += 1
        cursor -= timedelta(days=1)

    goals = dict(goal_row) if goal_row else {"daily_learning_target": 3,
        "weekly_learning_target": 15, "weekly_exam_target": 3}
    learning_total = sum(1 for a in activities if a["activity_type"] == "learning")
    achievement_rules = [
        ("first-question", "First Step", "Asked your first learning question.", learning_total >= 1),
        ("ten-questions", "Curious Mind", "Completed 10 learning interactions.", learning_total >= 10),
        ("first-exam", "Exam Starter", "Completed your first practice exam.", len(score_trend) >= 1),
        ("five-exams", "Practice Pro", "Completed 5 practice exams.", len(score_trend) >= 5),
        ("three-day-streak", "Consistent Learner", "Reached a 3-day study streak.", streak >= 3),
        ("all-subjects", "Explorer", "Studied Python, C++, and DSA.", all(subject_counts[s]["learning"] > 0 for s in subject_counts)),
    ]
    # Persist unlocks so earned badges never disappear when a streak later resets.
    with _connect() as db:
        for achievement_id, _title, _description, qualifies in achievement_rules:
            if qualifies:
                db.execute("INSERT OR IGNORE INTO achievement_unlocks(achievement_id, unlocked_at) VALUES (?, ?)",
                           (achievement_id, datetime.now(timezone.utc).isoformat()))
        unlocked = {row["achievement_id"] for row in db.execute("SELECT achievement_id FROM achievement_unlocks").fetchall()}
    achievements = [{"id": achievement_id, "title": title, "description": description,
                     "earned": achievement_id in unlocked}
                    for achievement_id, title, description, _qualifies in achievement_rules]
    total_learning = learning_total
    return {
        "timezone": "UTC",
        "streak_days": streak,
        "active_days_total": len(active_dates),
        "weekly_activity": weekly_activity,
        "weekly_learning": week_learning,
        "weekly_exams": week_exams,
        "today_learning": today_learning,
        "goals": goals,
        "goal_progress": {
            "daily_learning_percent": min(100, round(today_learning / goals["daily_learning_target"] * 100)),
            "weekly_learning_percent": min(100, round(week_learning / goals["weekly_learning_target"] * 100)),
            "weekly_exam_percent": min(100, round(week_exams / goals["weekly_exam_target"] * 100)),
        },
        "courses": [{"subject": s, "learning_count": v["learning"], "exam_count": v["exams"],
                     "total_activity": v["learning"] + v["exams"]} for s, v in subject_counts.items()],
        "score_trend": score_trend[-10:],
        "achievements": achievements,
        "totals": {"learning": total_learning, "exams": len(score_trend),
                   "activities": len(activities)},
    }
