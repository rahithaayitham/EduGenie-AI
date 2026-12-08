"""
EduGenie AI - Quiz Manager & Scoring
"""

from typing import List, Dict, Any, Optional
from ai.quiz import generate_ai_quiz
from quiz.evaluator import evaluate_quiz_submission, record_quiz_completion
from database.database import get_quiz_results

def start_new_quiz_session(topic: str, difficulty: str = "Medium",
                           num_questions: int = 5, language: str = "English") -> List[Dict[str, Any]]:
    """Fetches or generates a new set of questions for the quiz session."""
    return generate_ai_quiz(
        topic=topic,
        difficulty=difficulty,
        num_questions=num_questions,
        language=language
    )
