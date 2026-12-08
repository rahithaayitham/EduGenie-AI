"""
Unit Tests for Learning Roadmap and Study Planner Logic
"""

import pytest
import os
from datetime import date, timedelta
from learning.roadmap import build_fallback_roadmap, calculate_roadmap_stats
from learning.study_planner import generate_study_schedule
from database.database import (
    create_user, save_roadmap, get_latest_roadmap, toggle_roadmap_subtopic,
    get_study_plans, update_study_task_status
)
from authentication.password import generate_salt, hash_password

def test_fallback_roadmap_structure():
    rm = build_fallback_roadmap(
        course="Computer Science",
        topic="Data Structures",
        skill_level="Intermediate",
        duration_weeks=4,
        hours_per_week=6,
        language="English"
    )
    assert rm["course"] == "Computer Science"
    assert rm["topic"] == "Data Structures"
    assert len(rm["weeks"]) == 4
    for w in rm["weeks"]:
        assert "subtopics" in w
        assert len(w["subtopics"]) >= 3
        assert "learning_resources" in w
        assert "practice_task" in w

def test_roadmap_stats_calculation():
    rm = build_fallback_roadmap("AI", "NLP", "Beginner", 2, 5, "English")
    stats = calculate_roadmap_stats(rm, [])
    assert stats["total_weeks"] == 2
    assert stats["completed_subtopics_count"] == 0
    assert stats["completion_percentage"] == 0.0

    # Mark 2 subtopics complete
    sub1 = rm["weeks"][0]["subtopics"][0]
    sub2 = rm["weeks"][0]["subtopics"][1]
    stats_updated = calculate_roadmap_stats(rm, [sub1, sub2])
    assert stats_updated["completed_subtopics_count"] == 2
    assert stats_updated["completion_percentage"] > 0.0

def test_study_planner_generation_and_storage():
    salt = generate_salt()
    rand_email = f"planner_{os.urandom(4).hex()}@edugenie.ai"
    uid = create_user("Planner Student", rand_email, hash_password("pwd", salt), salt)
    assert uid is not None

    task_ids = generate_study_schedule(
        user_id=uid,
        topic="Neural Networks",
        hours_per_week=6,
        selected_days=["Monday", "Wednesday", "Friday"],
        start_date=date(2026, 9, 1),
        exam_date=date(2026, 9, 29)
    )
    assert len(task_ids) > 0

    plans = get_study_plans(uid)
    assert len(plans) == len(task_ids)
    assert plans[0]["status"] == "Pending"

    # Mark complete
    update_study_task_status(plans[0]["id"], uid, "Completed")
    updated_plans = get_study_plans(uid)
    assert updated_plans[0]["status"] == "Completed"
