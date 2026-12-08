"""
EduGenie AI - Flashcard Review Manager
"""

from typing import List, Dict, Any, Optional
from database.database import get_flashcards, update_flashcard_mastery, delete_flashcard

def get_study_deck(user_id: int, deck_name: Optional[str] = None) -> List[Dict[str, Any]]:
    """Fetches cards for an interactive study session."""
    return get_flashcards(user_id=user_id, deck_name=deck_name)

def record_card_review(card_id: int, user_id: int, mastery: str) -> bool:
    """Updates mastery status (Learning, Reviewing, Mastered)."""
    return update_flashcard_mastery(card_id=card_id, user_id=user_id, mastery_level=mastery)
