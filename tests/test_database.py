"""
Unit Tests for Database Operations and User Data Isolation
"""

import pytest
import os
import json
from database.database import (
    create_user, get_user_by_id, get_user_by_email,
    save_roadmap, get_latest_roadmap, get_all_roadmaps, toggle_roadmap_subtopic,
    add_study_task, get_study_plans, update_study_task_status,
    save_chat_message, get_chat_history, clear_chat_history,
    save_summary, get_user_summaries,
    save_flashcards, get_flashcards, update_flashcard_mastery,
    save_quiz_result, get_quiz_results,
    get_gamification, award_xp, update_user_settings, get_user_settings
)
from authentication.password import generate_salt, hash_password

def test_database_crud_and_user_isolation():
    # 1. Create two distinct users
    salt1 = generate_salt()
    uid1 = create_user("User One", f"u1_{os.urandom(4).hex()}@test.com", hash_password("pass1", salt1), salt1)
    salt2 = generate_salt()
    uid2 = create_user("User Two", f"u2_{os.urandom(4).hex()}@test.com", hash_password("pass2", salt2), salt2)

    assert uid1 is not None and uid2 is not None
    assert uid1 != uid2

    # 2. Roadmap Isolation
    rm_dict1 = {"weeks": [{"week_number": 1, "subtopics": ["Python Basics"]}]}
    rm_dict2 = {"weeks": [{"week_number": 1, "subtopics": ["Java Basics"]}]}
    save_roadmap(uid1, "Python Course", "Basics", "Beginner", 4, 5, "English", rm_dict1)
    save_roadmap(uid2, "Java Course", "OOP", "Intermediate", 6, 8, "English", rm_dict2)

    rm1 = get_latest_roadmap(uid1)
    rm2 = get_latest_roadmap(uid2)
    assert rm1["course"] == "Python Course"
    assert rm2["course"] == "Java Course"

    # User 1 should only have 1 roadmap
    assert len(get_all_roadmaps(uid1)) == 1
    assert len(get_all_roadmaps(uid2)) == 1

    # 3. Study Planner Isolation
    t1 = add_study_task(uid1, "Python", "2026-08-20", "Read Chapter 1", 30)
    t2 = add_study_task(uid2, "Java", "2026-08-21", "Write Classes", 45)

    u1_plans = get_study_plans(uid1)
    u2_plans = get_study_plans(uid2)
    assert len(u1_plans) == 1
    assert u1_plans[0]["task"] == "Read Chapter 1"
    assert len(u2_plans) == 1
    assert u2_plans[0]["task"] == "Write Classes"

    # 4. Chat History Isolation
    save_chat_message(uid1, "user", "Hello from User 1")
    save_chat_message(uid2, "user", "Hello from User 2")

    u1_chat = get_chat_history(uid1)
    u2_chat = get_chat_history(uid2)
    assert len(u1_chat) == 1 and u1_chat[0]["message"] == "Hello from User 1"
    assert len(u2_chat) == 1 and u2_chat[0]["message"] == "Hello from User 2"

    # 5. Summaries Isolation
    save_summary(uid1, "notes.pdf", "PDF", "Short Notes", "Orig text 1", "Summary 1")
    save_summary(uid2, "slides.pptx", "PPTX", "Exam Notes", "Orig text 2", "Summary 2")
    assert len(get_user_summaries(uid1)) == 1
    assert get_user_summaries(uid1)[0]["file_name"] == "notes.pdf"
    assert len(get_user_summaries(uid2)) == 1
    assert get_user_summaries(uid2)[0]["file_name"] == "slides.pptx"

    # 6. Flashcards Isolation
    save_flashcards(uid1, "Python Deck", "Variables", [{"question": "Q1", "answer": "A1"}])
    save_flashcards(uid2, "Java Deck", "Interfaces", [{"question": "Q2", "answer": "A2"}])
    assert len(get_flashcards(uid1)) == 1
    assert get_flashcards(uid1)[0]["question"] == "Q1"
    assert len(get_flashcards(uid2)) == 1
    assert get_flashcards(uid2)[0]["question"] == "Q2"

    # 7. Quiz Results Isolation
    save_quiz_result(uid1, "AI Intro", "Easy", 5, 5, 100.0, 45)
    save_quiz_result(uid2, "Databases", "Hard", 10, 7, 70.0, 120)
    assert len(get_quiz_results(uid1)) == 1
    assert get_quiz_results(uid1)[0]["percentage"] == 100.0
    assert len(get_quiz_results(uid2)) == 1
    assert get_quiz_results(uid2)[0]["percentage"] == 70.0

    # 8. Gamification & Badges
    g1 = get_gamification(uid1)
    assert g1["total_xp"] > 0
    assert "first_step" in g1["badges"]

    # Award large XP and check leveling
    aw = award_xp(uid1, 550)
    assert aw["level"] >= 4
    assert "quiz_master" in aw["badges"]
