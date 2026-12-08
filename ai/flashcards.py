"""
EduGenie AI - AI Flashcard Generation Module
Generates testable Q&A flashcards using Gemini or heuristic text extraction.
"""

from typing import List, Dict, Any
from ai.gemini_service import gemini_service
from config.prompts import FLASHCARD_SYSTEM_PROMPT, FLASHCARD_USER_PROMPT_TEMPLATE

def generate_ai_flashcards(text: str, topic: str, num_cards: int = 5,
                           language: str = "English") -> List[Dict[str, str]]:
    """
    Generates Q&A flashcard pairs from study text using Gemini.
    Falls back to heuristic extraction if Gemini is unavailable.
    """
    truncated_text = text[:8000] if len(text) > 8000 else text

    if gemini_service.is_available():
        prompt = FLASHCARD_USER_PROMPT_TEMPLATE.format(
            num_cards=num_cards,
            language=language,
            topic=topic,
            text=truncated_text
        )
        try:
            cards = gemini_service.generate_json(
                prompt=prompt,
                system_instruction=FLASHCARD_SYSTEM_PROMPT,
                temperature=0.3
            )
            if isinstance(cards, list) and len(cards) > 0:
                valid_cards = []
                for c in cards:
                    if isinstance(c, dict) and "question" in c and "answer" in c:
                        valid_cards.append({
                            "question": c["question"],
                            "answer": c["answer"],
                            "difficulty": c.get("difficulty", "Medium")
                        })
                if valid_cards:
                    return valid_cards
        except Exception:
            pass

    return _generate_fallback_flashcards(truncated_text, topic, num_cards)

def _generate_fallback_flashcards(text: str, topic: str, num_cards: int) -> List[Dict[str, str]]:
    """Generates structured flashcards when Gemini is offline."""
    lines = [l.strip() for l in text.split("\n") if len(l.strip()) > 20]

    cards = []
    if lines:
        for i in range(min(num_cards, len(lines))):
            line = lines[i]
            cards.append({
                "question": f"What is the key significance of: '{line[:80]}...' in {topic}?",
                "answer": f"{line} This is a fundamental concept in {topic}.",
                "difficulty": "Medium" if i % 2 == 0 else "Hard"
            })

    # If not enough lines, fill with standard topic questions
    while len(cards) < num_cards:
        idx = len(cards) + 1
        cards.append({
            "question": f"What is the core definition and primary objective of {topic} (Part {idx})?",
            "answer": f"{topic} provides foundational principles and mechanisms for solving academic and practical challenges.",
            "difficulty": "Easy" if idx == 1 else "Medium"
        })

    return cards
