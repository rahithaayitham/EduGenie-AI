"""
Unit Tests for Quiz Generation, Evaluation, and Scoring
"""

import pytest
import os
from ai.quiz import generate_ai_quiz
from quiz.evaluator import evaluate_quiz_submission, record_quiz_completion
from quiz.scoring import calculate_xp_earned
from database.database import create_user, get_quiz_results, get_gamification
from authentication.password import generate_salt, hash_password

def test_quiz_generation_schema():
    questions = generate_ai_quiz(topic="Linear Regression", difficulty="Medium", num_questions=3)
    assert len(questions) == 3
    for q in questions:
        assert "question" in q
        assert "options" in q
        assert len(q["options"]) == 4
        assert "correct_answer" in q
        assert "explanation" in q

def test_quiz_evaluation():
    questions = [
        {
            "question": "What is 2+2?",
            "options": ["3", "4", "5", "6"],
            "correct_answer": "4",
            "explanation": "2+2=4"
        },
        {
            "question": "What is 3*3?",
            "options": ["6", "7", "8", "9"],
            "correct_answer": "9",
            "explanation": "3*3=9"
        }
    ]

    # Both correct
    user_ans = {0: "4", 1: "9"}
    res = evaluate_quiz_submission(questions, user_ans)
    assert res["score"] == 2
    assert res["percentage"] == 100.0
    assert res["correct_answers"] == 2

    # One correct, one wrong
    user_ans_mixed = {0: "4", 1: "6"}
    res_mixed = evaluate_quiz_submission(questions, user_ans_mixed)
    assert res_mixed["score"] == 1
    assert res_mixed["percentage"] == 50.0
    assert res_mixed["incorrect_answers"] == 1

def test_quiz_scoring_and_xp():
    assert calculate_xp_earned(5, 5, 100.0) == 180  # 30 + 50 + 100
    assert calculate_xp_earned(4, 5, 80.0) == 80    # 30 + 50
    assert calculate_xp_earned(2, 5, 40.0) == 30    # 30

def test_quiz_result_database_persistence():
    salt = generate_salt()
    rand_email = f"quizzer_{os.urandom(4).hex()}@edugenie.ai"
    uid = create_user("Quizzer", rand_email, hash_password("p", salt), salt)
    assert uid is not None

    q_data = [{"question": "Q?", "options": ["A","B","C","D"], "correct_answer": "A", "explanation": "E"}]
    eval_res = evaluate_quiz_submission(q_data, {0: "A"})
    res_id = record_quiz_completion(uid, "Deep Learning", "Hard", eval_res, time_taken_seconds=45)
    assert res_id > 0

    results = get_quiz_results(uid)
    assert len(results) == 1
    assert results[0]["topic"] == "Deep Learning"
    assert results[0]["percentage"] == 100.0

    # Verify XP increased
    gam = get_gamification(uid)
    assert gam["total_xp"] >= 180
