"""
EduGenie AI - AI Roadmap Module
Uses the centralized Gemini service to generate structured weekly learning roadmaps.
"""

from typing import Dict, Any
from ai.gemini_service import gemini_service
from config.prompts import ROADMAP_SYSTEM_PROMPT, ROADMAP_USER_PROMPT_TEMPLATE
from learning.roadmap import build_fallback_roadmap

def generate_ai_roadmap(course: str, topic: str, skill_level: str,
                        duration_weeks: int, hours_per_week: int, language: str) -> Dict[str, Any]:
    """Generates a personalized roadmap using Gemini with structured JSON output."""
    if not gemini_service.is_available():
        return build_fallback_roadmap(course, topic, skill_level, duration_weeks, hours_per_week, language)

    prompt = ROADMAP_USER_PROMPT_TEMPLATE.format(
        course=course,
        topic=topic,
        skill_level=skill_level,
        duration_weeks=duration_weeks,
        hours_per_week=hours_per_week,
        language=language
    )

    try:
        data = gemini_service.generate_json(
            prompt=prompt,
            system_instruction=ROADMAP_SYSTEM_PROMPT,
            temperature=0.2
        )
        if isinstance(data, dict) and "weeks" in data:
            return data
        return build_fallback_roadmap(course, topic, skill_level, duration_weeks, hours_per_week, language)
    except Exception:
        # Graceful fallback to algorithmic roadmap
        return build_fallback_roadmap(course, topic, skill_level, duration_weeks, hours_per_week, language)
