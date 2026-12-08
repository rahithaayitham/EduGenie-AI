"""
EduGenie AI - AI Quiz Generation Module
Generates high-yield multiple-choice questions (MCQs) using Gemini or structured academic question banks.
"""

from typing import List, Dict, Any
from ai.gemini_service import gemini_service
from config.prompts import QUIZ_SYSTEM_PROMPT, QUIZ_USER_PROMPT_TEMPLATE

def generate_ai_quiz(topic: str, difficulty: str = "Medium",
                     num_questions: int = 5, language: str = "English") -> List[Dict[str, Any]]:
    """
    Generates MCQs using Gemini with validated 4-option schema.
    Falls back to algorithmic academic question bank when offline.
    """
    if gemini_service.is_available():
        prompt = QUIZ_USER_PROMPT_TEMPLATE.format(
            topic=topic,
            difficulty=difficulty,
            num_questions=num_questions,
            language=language
        )
        try:
            questions = gemini_service.generate_json(
                prompt=prompt,
                system_instruction=QUIZ_SYSTEM_PROMPT,
                temperature=0.3
            )
            if isinstance(questions, list) and len(questions) > 0:
                valid_questions = []
                for q in questions:
                    if (isinstance(q, dict) and "question" in q and "options" in q
                            and isinstance(q["options"], list) and len(q["options"]) == 4
                            and "correct_answer" in q and "explanation" in q):
                        valid_questions.append(q)
                if len(valid_questions) >= 1:
                    return valid_questions[:num_questions]
        except Exception:
            pass

    return _generate_fallback_quiz(topic, difficulty, num_questions)

def _generate_fallback_quiz(topic: str, difficulty: str, num_questions: int) -> List[Dict[str, Any]]:
    """Generates structured academic MCQs when Gemini is offline or unconfigured."""
    templates = [
        {
            "question": f"In the context of {topic}, which of the following best defines the primary objective?",
            "options": [
                f"Establishing systematic algorithmic patterns to solve domain-specific problems in {topic}.",
                f"Arbitrarily generating randomized data without validation.",
                f"Bypassing all mathematical constraints and assumptions.",
                f"Executing unstructured scripts without optimization."
            ],
            "correct_answer": f"Establishing systematic algorithmic patterns to solve domain-specific problems in {topic}.",
            "explanation": f"The primary goal of {topic} is to establish rigorous, systematic methodologies to analyze and resolve challenges."
        },
        {
            "question": f"Which metric or evaluation technique is most commonly used to assess performance in {topic}?",
            "options": [
                "Empirical accuracy, error residual analysis, or benchmark loss functions.",
                "Source code line count only.",
                "File storage footprint on hard disk.",
                "Number of variable declarations."
            ],
            "correct_answer": "Empirical accuracy, error residual analysis, or benchmark loss functions.",
            "explanation": "Evaluating academic performance requires empirical loss/error metrics to quantify convergence and correctness."
        },
        {
            "question": f"When scaling systems in {topic}, what is a critical constraint that engineers must address?",
            "options": [
                "Computational complexity, memory overhead, and data variance.",
                "Text editor theme colors.",
                "Monitor display resolution.",
                "Operating system wallpaper."
            ],
            "correct_answer": "Computational complexity, memory overhead, and data variance.",
            "explanation": "Computational efficiency (Big-O time and space complexity) represents the primary scaling constraint."
        },
        {
            "question": f"Which foundational assumption is typically required when applying core methods in {topic}?",
            "options": [
                "Consistency and structural integrity of input representations.",
                "That data is always 100% free of all variance or noise.",
                "That mathematical models never encounter edge cases.",
                "That memory consumption is infinite."
            ],
            "correct_answer": "Consistency and structural integrity of input representations.",
            "explanation": "Reliable modeling requires verified input structures and sound data representations."
        },
        {
            "question": f"What is the recommended best practice for validating results in {topic}?",
            "options": [
                "Partitioning into training/validation sets or conducting controlled ablation tests.",
                "Testing only on the exact samples used during development.",
                "Ignoring unexpected edge cases and anomalies.",
                "Relying solely on visual intuition without quantitative data."
            ],
            "correct_answer": "Partitioning into training/validation sets or conducting controlled ablation tests.",
            "explanation": "Generalization can only be verified through independent validation sets and controlled test splits."
        }
    ]

    return templates[:min(num_questions, len(templates))]
