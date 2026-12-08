"""
EduGenie AI - Database Models & Schema Definitions
Data structures and dataclasses for all SQLite entities.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from datetime import datetime

@dataclass
class User:
    id: Optional[int] = None
    name: str = ""
    email: str = ""
    password_hash: str = ""
    salt: str = ""
    skill_level: str = "Beginner"
    preferred_language: str = "English"
    current_course: str = ""
    current_topic: str = ""
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    last_active: str = field(default_factory=lambda: datetime.utcnow().isoformat())

@dataclass
class RoadmapRecord:
    id: Optional[int] = None
    user_id: int = 0
    course: str = ""
    topic: str = ""
    skill_level: str = "Beginner"
    duration_weeks: int = 4
    hours_per_week: int = 5
    language: str = "English"
    roadmap_json: str = "{}"
    completed_topics: str = "[]"
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

@dataclass
class StudyPlanTask:
    id: Optional[int] = None
    user_id: int = 0
    topic: str = ""
    date: str = ""
    task: str = ""
    estimated_minutes: int = 45
    status: str = "Pending"  # Pending, Completed
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

@dataclass
class LearningResource:
    id: Optional[int] = None
    user_id: int = 0
    topic: str = ""
    skill_level: str = "Beginner"
    title: str = ""
    resource_type: str = "Article"  # Article, Video, Docs, Practice
    url: str = ""
    description: str = ""
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

@dataclass
class ProgressRecord:
    id: Optional[int] = None
    user_id: int = 0
    course: str = ""
    topic: str = ""
    subtopic: str = ""
    status: str = "In Progress"  # In Progress, Completed
    time_spent_minutes: int = 0
    completed_at: Optional[str] = None

@dataclass
class QuizResult:
    id: Optional[int] = None
    user_id: int = 0
    topic: str = ""
    difficulty: str = "Medium"
    total_questions: int = 5
    score: int = 0
    percentage: float = 0.0
    time_taken_seconds: int = 0
    taken_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

@dataclass
class ChatMessage:
    id: Optional[int] = None
    user_id: int = 0
    session_id: str = "default"
    role: str = "user"  # user, assistant
    message: str = ""
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

@dataclass
class SummaryRecord:
    id: Optional[int] = None
    user_id: int = 0
    file_name: str = "Untitled"
    file_type: str = "TXT"
    mode: str = "Short Notes"
    original_text: str = ""
    summary_text: str = ""
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

@dataclass
class FlashcardRecord:
    id: Optional[int] = None
    user_id: int = 0
    deck_name: str = "Default Deck"
    topic: str = ""
    question: str = ""
    answer: str = ""
    difficulty: str = "Medium"
    review_count: int = 0
    mastery_level: str = "Learning"  # Learning, Reviewing, Mastered
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

@dataclass
class GamificationRecord:
    id: Optional[int] = None
    user_id: int = 0
    total_xp: int = 0
    level: int = 1
    streak_days: int = 1
    last_streak_date: str = field(default_factory=lambda: datetime.utcnow().strftime("%Y-%m-%d"))
    badges_json: str = "[\"first_step\"]"
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

@dataclass
class UserSettings:
    id: Optional[int] = None
    user_id: int = 0
    theme: str = "Dark"
    language: str = "English"
    notifications_enabled: int = 1
    detailed_explanations: int = 0
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
