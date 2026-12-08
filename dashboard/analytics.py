"""
EduGenie AI - Analytics Computation Engine
Calculates student statistics, quiz metrics, roadmap completion rates, and learning trends.
"""

from typing import Dict, Any, List
import pandas as pd
import numpy as np
from database.database import (
    get_quiz_results, get_latest_roadmap, get_all_roadmaps,
    get_study_plans, get_gamification, get_user_summaries, get_flashcards
)
from config.config import LEVEL_THRESHOLDS

def get_student_dashboard_metrics(user_id: int) -> Dict[str, Any]:
    """Computes all high-level metric summaries for the student dashboard."""
    # 1. Quizzes
    quiz_results = get_quiz_results(user_id)
    total_quizzes = len(quiz_results)
    if total_quizzes > 0:
        avg_score = round(sum(q["percentage"] for q in quiz_results) / total_quizzes, 1)
        highest_score = max(q["percentage"] for q in quiz_results)
    else:
        avg_score = 0.0
        highest_score = 0.0

    # 2. Roadmap & Progress
    latest_rm = get_latest_roadmap(user_id)
    total_subtopics = 0
    completed_subtopics_count = 0
    roadmap_progress_pct = 0.0

    if latest_rm and latest_rm.get("roadmap_data"):
        weeks = latest_rm["roadmap_data"].get("weeks", [])
        for w in weeks:
            total_subtopics += len(w.get("subtopics", []))
        completed_list = latest_rm.get("completed_topics_list", [])
        completed_subtopics_count = len(completed_list)
        if total_subtopics > 0:
            roadmap_progress_pct = round((completed_subtopics_count / total_subtopics) * 100, 1)

    # 3. Gamification
    gamification = get_gamification(user_id)
    total_xp = gamification.get("total_xp", 0)
    current_level = gamification.get("level", 1)
    streak_days = gamification.get("streak_days", 1)
    badges = gamification.get("badges", ["first_step"])

    # Determine current level title and next level threshold
    level_title = "Novice Scholar"
    next_level_xp = 100
    for lvl, threshold, title in LEVEL_THRESHOLDS:
        if current_level == lvl:
            level_title = title
    for lvl, threshold, _ in LEVEL_THRESHOLDS:
        if lvl == current_level + 1:
            next_level_xp = threshold
            break

    # 4. Study Planner Tasks
    plans = get_study_plans(user_id)
    total_tasks = len(plans)
    completed_tasks = sum(1 for p in plans if p["status"] == "Completed")
    pending_tasks = total_tasks - completed_tasks

    # 5. Summaries & Flashcards count
    summaries = get_user_summaries(user_id)
    flashcards = get_flashcards(user_id)

    return {
        "total_quizzes": total_quizzes,
        "avg_quiz_score": avg_score,
        "highest_quiz_score": highest_score,
        "latest_roadmap": latest_rm,
        "total_subtopics": total_subtopics,
        "completed_subtopics": completed_subtopics_count,
        "roadmap_progress_pct": roadmap_progress_pct,
        "total_xp": total_xp,
        "level": current_level,
        "level_title": level_title,
        "next_level_xp": next_level_xp,
        "streak_days": streak_days,
        "badges_count": len(badges),
        "badges_list": badges,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "total_summaries": len(summaries),
        "total_flashcards": len(flashcards),
        "recent_quizzes": quiz_results[:5]
    }
