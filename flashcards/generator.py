"""
EduGenie AI - Flashcard Generator & Manager
"""

from typing import List, Dict, Any, Optional
from ai.flashcards import generate_ai_flashcards
from database.database import save_flashcards, get_flashcards, update_flashcard_mastery, get_flashcard_decks

def create_and_store_deck(user_id: int, deck_name: str, topic: str,
                          text_source: str, num_cards: int = 5,
                          language: str = "English") -> int:
    """Generates flashcards from notes and saves the deck to SQLite."""
    cards = generate_ai_flashcards(text=text_source, topic=topic, num_cards=num_cards, language=language)
    return save_flashcards(user_id=user_id, deck_name=deck_name, topic=topic, cards=cards)
