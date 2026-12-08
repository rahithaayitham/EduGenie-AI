"""
EduGenie AI - Database Access Layer
Encapsulated, secure SQLite query operations enforcing user isolation.
"""

import sqlite3
import json
from datetime import datetime, timezone, date, timedelta
from typing import Optional, List, Dict, Any, Tuple
from config.config import DB_PATH, XP_RULES, BADGES, LEVEL_THRESHOLDS
from database.init_db import get_db_connection, init_database
from database.models import (
    User, RoadmapRecord, StudyPlanTask, LearningResource,
    ProgressRecord, QuizResult, ChatMessage, SummaryRecord,
    FlashcardRecord, GamificationRecord, UserSettings
)

# Initialize tables on import if needed
init_database()

def _get_utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

def _get_utc_today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")

# ==============================================================================
# USER OPERATIONS
# ==============================================================================

def create_user(name: str, email: str, password_hash: str, salt: str,
                skill_level: str = "Beginner", preferred_language: str = "English") -> Optional[int]:
    """Creates a new user record and initializes gamification and settings."""
    conn = get_db_connection()
    cursor = conn.cursor()
    now = _get_utc_now_iso()
    today_str = _get_utc_today_str()

    try:
        cursor.execute("""
            INSERT INTO users (name, email, password_hash, salt, skill_level, preferred_language, created_at, last_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (name.strip(), email.strip().lower(), password_hash, salt, skill_level, preferred_language, now, now))
        user_id = cursor.lastrowid

        # Initialize Gamification
        cursor.execute("""
            INSERT INTO gamification (user_id, total_xp, level, streak_days, last_streak_date, badges_json, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_id, 0, 1, 1, today_str, json.dumps(["first_step"]), now))

        # Initialize User Settings
        cursor.execute("""
            INSERT INTO user_settings (user_id, theme, language, notifications_enabled, detailed_explanations, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, "Dark", preferred_language, 1, 0, now))

        conn.commit()
        return user_id
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()

def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    """Fetches user record by email."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email.strip().lower(),))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    """Fetches user record by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def update_user_profile(user_id: int, name: str, skill_level: str, preferred_language: str,
                        current_course: str = "", current_topic: str = "") -> bool:
    """Updates user profile information."""
    conn = get_db_connection()
    cursor = conn.cursor()
    now = _get_utc_now_iso()
    cursor.execute("""
        UPDATE users
        SET name = ?, skill_level = ?, preferred_language = ?, current_course = ?, current_topic = ?, last_active = ?
        WHERE id = ?
    """, (name.strip(), skill_level, preferred_language, current_course, current_topic, now, user_id))
    conn.commit()
    conn.close()
    return True

def update_user_password(user_id: int, new_password_hash: str, new_salt: str) -> bool:
    """Updates user password hash and salt."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE users SET password_hash = ?, salt = ? WHERE id = ?
    """, (new_password_hash, new_salt, user_id))
    conn.commit()
    conn.close()
    return True

# ==============================================================================
# ROADMAP OPERATIONS
# ==============================================================================

def save_roadmap(user_id: int, course: str, topic: str, skill_level: str,
                 duration_weeks: int, hours_per_week: int, language: str,
                 roadmap_dict: Dict[str, Any]) -> int:
    """Saves a generated learning roadmap for the student."""
    conn = get_db_connection()
    cursor = conn.cursor()
    now = _get_utc_now_iso()
    cursor.execute("""
        INSERT INTO roadmaps (user_id, course, topic, skill_level, duration_weeks, hours_per_week, language, roadmap_json, completed_topics, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, course, topic, skill_level, duration_weeks, hours_per_week, language,
          json.dumps(roadmap_dict), json.dumps([]), now))
    roadmap_id = cursor.lastrowid

    # Update active course and topic in user profile
    cursor.execute("""
        UPDATE users SET current_course = ?, current_topic = ? WHERE id = ?
    """, (course, topic, user_id))

    conn.commit()
    conn.close()
    return roadmap_id

def get_latest_roadmap(user_id: int) -> Optional[Dict[str, Any]]:
    """Fetches the most recent roadmap for the student."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM roadmaps WHERE user_id = ? ORDER BY id DESC LIMIT 1
    """, (user_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        data = dict(row)
        data["roadmap_data"] = json.loads(data["roadmap_json"]) if data["roadmap_json"] else {}
        data["completed_topics_list"] = json.loads(data["completed_topics"]) if data["completed_topics"] else []
        return data
    return None

def get_all_roadmaps(user_id: int) -> List[Dict[str, Any]]:
    """Fetches all roadmaps belonging to the student."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM roadmaps WHERE user_id = ? ORDER BY id DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    results = []
    for r in rows:
        d = dict(r)
        d["roadmap_data"] = json.loads(d["roadmap_json"]) if d["roadmap_json"] else {}
        d["completed_topics_list"] = json.loads(d["completed_topics"]) if d["completed_topics"] else []
        results.append(d)
    return results

def toggle_roadmap_subtopic(roadmap_id: int, user_id: int, subtopic_name: str) -> bool:
    """Toggles completion of a subtopic inside a roadmap."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT completed_topics FROM roadmaps WHERE id = ? AND user_id = ?", (roadmap_id, user_id))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return False

    completed = json.loads(row["completed_topics"]) if row["completed_topics"] else []
    was_added = False
    if subtopic_name in completed:
        completed.remove(subtopic_name)
    else:
        completed.append(subtopic_name)
        was_added = True

    cursor.execute("""
        UPDATE roadmaps SET completed_topics = ? WHERE id = ? AND user_id = ?
    """, (json.dumps(completed), roadmap_id, user_id))
    conn.commit()
    conn.close()

    if was_added:
        award_xp(user_id, XP_RULES["roadmap_task_completed"])
    return True

# ==============================================================================
# STUDY PLANNER OPERATIONS
# ==============================================================================

def add_study_task(user_id: int, topic: str, date_str: str, task: str, estimated_minutes: int = 45) -> int:
    """Adds a task to the study planner."""
    conn = get_db_connection()
    cursor = conn.cursor()
    now = _get_utc_now_iso()
    cursor.execute("""
        INSERT INTO study_plans (user_id, topic, date, task, estimated_minutes, status, created_at)
        VALUES (?, ?, ?, ?, ?, 'Pending', ?)
    """, (user_id, topic, date_str, task, estimated_minutes, now))
    task_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return task_id

def get_study_plans(user_id: int) -> List[Dict[str, Any]]:
    """Fetches all study planner tasks for a user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM study_plans WHERE user_id = ? ORDER BY date ASC, id ASC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def update_study_task_status(task_id: int, user_id: int, status: str) -> bool:
    """Updates a task status (Pending / Completed)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE study_plans SET status = ? WHERE id = ? AND user_id = ?", (status, task_id, user_id))
    conn.commit()
    conn.close()

    if status == "Completed":
        award_xp(user_id, XP_RULES["roadmap_task_completed"])
    return True

def delete_study_task(task_id: int, user_id: int) -> bool:
    """Deletes a task from the study planner."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM study_plans WHERE id = ? AND user_id = ?", (task_id, user_id))
    conn.commit()
    conn.close()
    return True

# ==============================================================================
# CHAT HISTORY OPERATIONS
# ==============================================================================

def save_chat_message(user_id: int, role: str, message: str, session_id: str = "default") -> int:
    """Saves a single chat message (user or assistant)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    now = _get_utc_now_iso()
    cursor.execute("""
        INSERT INTO chat_history (user_id, session_id, role, message, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (user_id, session_id, role, message, now))
    msg_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return msg_id

def get_chat_history(user_id: int, session_id: str = "default", limit: int = 50) -> List[Dict[str, Any]]:
    """Fetches recent chat history for a session."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM chat_history
        WHERE user_id = ? AND session_id = ?
        ORDER BY id ASC
        LIMIT ?
    """, (user_id, session_id, limit))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def clear_chat_history(user_id: int, session_id: str = "default") -> bool:
    """Clears chat history for a session."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM chat_history WHERE user_id = ? AND session_id = ?", (user_id, session_id))
    conn.commit()
    conn.close()
    return True

# ==============================================================================
# NOTES SUMMARIZER OPERATIONS
# ==============================================================================

def save_summary(user_id: int, file_name: str, file_type: str, mode: str,
                 original_text: str, summary_text: str) -> int:
    """Saves an AI-generated note summary."""
    conn = get_db_connection()
    cursor = conn.cursor()
    now = _get_utc_now_iso()
    cursor.execute("""
        INSERT INTO summaries (user_id, file_name, file_type, mode, original_text, summary_text, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (user_id, file_name, file_type, mode, original_text, summary_text, now))
    summary_id = cursor.lastrowid
    conn.commit()
    conn.close()

    award_xp(user_id, XP_RULES["summary_created"])
    return summary_id

def get_user_summaries(user_id: int) -> List[Dict[str, Any]]:
    """Fetches all saved summaries for a user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM summaries WHERE user_id = ? ORDER BY id DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def delete_summary(summary_id: int, user_id: int) -> bool:
    """Deletes a summary record."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM summaries WHERE id = ? AND user_id = ?", (summary_id, user_id))
    conn.commit()
    conn.close()
    return True

# ==============================================================================
# FLASHCARD OPERATIONS
# ==============================================================================

def save_flashcards(user_id: int, deck_name: str, topic: str,
                    cards: List[Dict[str, str]]) -> int:
    """Saves a batch of flashcards to SQLite."""
    conn = get_db_connection()
    cursor = conn.cursor()
    now = _get_utc_now_iso()
    count = 0
    for card in cards:
        cursor.execute("""
            INSERT INTO flashcards (user_id, deck_name, topic, question, answer, difficulty, review_count, mastery_level, created_at)
            VALUES (?, ?, ?, ?, ?, ?, 0, 'Learning', ?)
        """, (user_id, deck_name, topic, card.get("question", ""), card.get("answer", ""), card.get("difficulty", "Medium"), now))
        count += 1
    conn.commit()
    conn.close()

    award_xp(user_id, XP_RULES["flashcard_review_deck"])
    return count

def get_flashcards(user_id: int, deck_name: Optional[str] = None) -> List[Dict[str, Any]]:
    """Fetches flashcards for a user, optionally filtered by deck."""
    conn = get_db_connection()
    cursor = conn.cursor()
    if deck_name:
        cursor.execute("SELECT * FROM flashcards WHERE user_id = ? AND deck_name = ? ORDER BY id ASC", (user_id, deck_name))
    else:
        cursor.execute("SELECT * FROM flashcards WHERE user_id = ? ORDER BY id DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def update_flashcard_mastery(card_id: int, user_id: int, mastery_level: str) -> bool:
    """Updates mastery level of a flashcard (Learning, Reviewing, Mastered)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE flashcards
        SET mastery_level = ?, review_count = review_count + 1
        WHERE id = ? AND user_id = ?
    """, (mastery_level, card_id, user_id))
    conn.commit()
    conn.close()
    return True

def delete_flashcard(card_id: int, user_id: int) -> bool:
    """Deletes a single flashcard."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM flashcards WHERE id = ? AND user_id = ?", (card_id, user_id))
    conn.commit()
    conn.close()
    return True

def get_flashcard_decks(user_id: int) -> List[str]:
    """Gets list of distinct deck names for a user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT deck_name FROM flashcards WHERE user_id = ?", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [r["deck_name"] for r in rows]

# ==============================================================================
# QUIZ OPERATIONS
# ==============================================================================

def save_quiz_result(user_id: int, topic: str, difficulty: str,
                     total_questions: int, score: int, percentage: float,
                     time_taken_seconds: int = 0) -> int:
    """Saves quiz evaluation result and updates XP/gamification."""
    conn = get_db_connection()
    cursor = conn.cursor()
    now = _get_utc_now_iso()
    cursor.execute("""
        INSERT INTO quiz_results (user_id, topic, difficulty, total_questions, score, percentage, time_taken_seconds, taken_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, topic, difficulty, total_questions, score, percentage, time_taken_seconds, now))
    result_id = cursor.lastrowid
    conn.commit()
    conn.close()

    # Award XP based on performance
    xp = XP_RULES["quiz_completed"]
    if percentage >= 80.0:
        xp += XP_RULES["quiz_high_score"]
    if percentage == 100.0:
        xp += XP_RULES["quiz_perfect_score"]
    award_xp(user_id, xp)

    return result_id

def get_quiz_results(user_id: int) -> List[Dict[str, Any]]:
    """Fetches quiz attempt history for a user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM quiz_results WHERE user_id = ? ORDER BY id DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

# ==============================================================================
# GAMIFICATION & PROGRESS OPERATIONS
# ==============================================================================

def get_gamification(user_id: int) -> Dict[str, Any]:
    """Fetches gamification stats for a user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM gamification WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        d = dict(row)
        d["badges"] = json.loads(d["badges_json"]) if d["badges_json"] else []
        return d
    return {
        "user_id": user_id,
        "total_xp": 0,
        "level": 1,
        "streak_days": 1,
        "last_streak_date": _get_utc_today_str(),
        "badges": ["first_step"],
        "updated_at": _get_utc_now_iso()
    }

def award_xp(user_id: int, xp_amount: int) -> Dict[str, Any]:
    """Awards XP to a user, handles level progression and badge unlocks."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM gamification WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    now = _get_utc_now_iso()

    if not row:
        conn.close()
        return {}

    current_xp = row["total_xp"] + xp_amount
    badges = json.loads(row["badges_json"]) if row["badges_json"] else []

    # Calculate Level based on XP thresholds
    level = 1
    for lvl, threshold, _ in LEVEL_THRESHOLDS:
        if current_xp >= threshold:
            level = lvl

    # Check Badge Unlocks
    if current_xp >= 50 and "learner" not in badges:
        badges.append("learner")
    if current_xp >= 150 and "dedicated" not in badges:
        badges.append("dedicated")
    if current_xp >= 300 and "scholar" not in badges:
        badges.append("scholar")
    if current_xp >= 500 and "quiz_master" not in badges:
        badges.append("quiz_master")
    if current_xp >= 750 and "roadmap_champion" not in badges:
        badges.append("roadmap_champion")

    cursor.execute("""
        UPDATE gamification
        SET total_xp = ?, level = ?, badges_json = ?, updated_at = ?
        WHERE user_id = ?
    """, (current_xp, level, json.dumps(badges), now, user_id))
    conn.commit()
    conn.close()
    return {"total_xp": current_xp, "level": level, "badges": badges}

def update_learning_streak(user_id: int) -> int:
    """Updates the continuous learning streak for the user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM gamification WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return 1

    today = date.today()
    last_date_str = row["last_streak_date"]
    streak_days = row["streak_days"]
    now_iso = _get_utc_now_iso()

    try:
        last_date = datetime.strptime(last_date_str, "%Y-%m-%d").date()
    except Exception:
        last_date = today

    diff = (today - last_date).days
    if diff == 1:
        streak_days += 1
        cursor.execute("""
            UPDATE gamification
            SET streak_days = ?, last_streak_date = ?, updated_at = ?
            WHERE user_id = ?
        """, (streak_days, today.strftime("%Y-%m-%d"), now_iso, user_id))
    elif diff > 1:
        streak_days = 1
        cursor.execute("""
            UPDATE gamification
            SET streak_days = 1, last_streak_date = ?, updated_at = ?
            WHERE user_id = ?
        """, (today.strftime("%Y-%m-%d"), now_iso, user_id))

    conn.commit()
    conn.close()
    return streak_days

# ==============================================================================
# SETTINGS OPERATIONS
# ==============================================================================

def get_user_settings(user_id: int) -> Dict[str, Any]:
    """Fetches user preferences and settings."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM user_settings WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return {"user_id": user_id, "theme": "Dark", "language": "English", "notifications_enabled": 1, "detailed_explanations": 0}

def update_user_settings(user_id: int, theme: str, language: str,
                         notifications_enabled: int, detailed_explanations: int) -> bool:
    """Updates user settings in SQLite."""
    conn = get_db_connection()
    cursor = conn.cursor()
    now = _get_utc_now_iso()
    cursor.execute("""
        UPDATE user_settings
        SET theme = ?, language = ?, notifications_enabled = ?, detailed_explanations = ?, updated_at = ?
        WHERE user_id = ?
    """, (theme, language, notifications_enabled, detailed_explanations, now, user_id))
    conn.commit()
    conn.close()
    return True
