"""
EduGenie AI - Quiz Evaluator & Scorer
Evaluates student answers, calculates percentages, awards XP, and stores results in SQLite.
"""

from typing import List, Dict, Any, Tuple
from database.database import save_quiz_result

def evaluate_quiz_submission(questions: List[Dict[str, Any]], user_answers: Dict[int, str]) -> Dict[str, Any]:
    """
    Evaluates student answers against ground truth correct answers.
    Returns structured results including score, percentage, and detailed feedback.
    """
    total = len(questions)
    correct_count = 0
    incorrect_count = 0
    feedback_details = []

    for idx, q in enumerate(questions):
        user_choice = user_answers.get(idx, "").strip()
        correct_choice = q.get("correct_answer", "").strip()
        is_correct = (user_choice == correct_choice)

        if is_correct:
            correct_count += 1
        else:
            incorrect_count += 1

        feedback_details.append({
            "question_index": idx + 1,
            "question_text": q["question"],
            "options": q["options"],
            "user_choice": user_choice,
            "correct_choice": correct_choice,
            "is_correct": is_correct,
            "explanation": q.get("explanation", "Review core definitions for this topic.")
        })

    pct = round((correct_count / total * 100) if total > 0 else 0.0, 1)

    return {
        "total_questions": total,
        "correct_answers": correct_count,
        "incorrect_answers": incorrect_count,
        "score": correct_count,
        "percentage": pct,
        "feedback_details": feedback_details
    }

def record_quiz_completion(user_id: int, topic: str, difficulty: str,
                           eval_result: Dict[str, Any], time_taken_seconds: int = 0) -> int:
    """Saves quiz evaluation result to SQLite and awards appropriate XP."""
    return save_quiz_result(
        user_id=user_id,
        topic=topic,
        difficulty=difficulty,
        total_questions=eval_result["total_questions"],
        score=eval_result["score"],
        percentage=eval_result["percentage"],
        time_taken_seconds=time_taken_seconds
    )
