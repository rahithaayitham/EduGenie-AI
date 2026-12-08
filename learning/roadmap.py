"""
EduGenie AI - Learning Roadmap Business Logic
Handles curriculum structuring, offline/fallback roadmap generation, and completion tracking.
"""

from typing import Dict, Any, List, Optional
import json
from database.database import save_roadmap, get_latest_roadmap, get_all_roadmaps, toggle_roadmap_subtopic

def build_fallback_roadmap(course: str, topic: str, skill_level: str,
                           duration_weeks: int, hours_per_week: int, language: str) -> Dict[str, Any]:
    """
    Generates a structured, high-quality academic roadmap algorithmically
    when offline or when Gemini API is unavailable or unconfigured.
    """
    weeks = []
    milestone_prefixes = [
        ("Fundamentals & Conceptual Foundation", ["Core principles & terminology", "Theoretical underpinnings", "Environment & tool setup", "Key definitions & axioms"]),
        ("Intermediate Mechanics & Application", ["Algorithmic workflows & patterns", "Practical implementation & syntax", "Data manipulation & standard libraries", "Case study review"]),
        ("Advanced Techniques & Optimization", ["Performance tuning & edge cases", "System design & best practices", "Integration & debugging strategies", "Architectural patterns"]),
        ("Capstone Mastery & Exam Review", ["Comprehensive review & synthesis", "Mock examination / practice assessment", "Mini-project implementation", "Final knowledge check"])
    ]

    for w_idx in range(1, duration_weeks + 1):
        preset_idx = min(w_idx - 1, len(milestone_prefixes) - 1)
        theme, sub_templates = milestone_prefixes[preset_idx]

        subtopics = [
            f"{topic}: {sub_templates[0]} (Part {w_idx})",
            f"{topic}: {sub_templates[1]}",
            f"{topic}: {sub_templates[2]}"
        ]

        resources = [
            f"Official Academic Documentation for {topic}",
            f"Interactive Tutorial & Practical Lab on {theme}",
            f"Video Lecture Series: {topic} Mastery"
        ]

        practice = f"Complete a hands-on {topic} challenge implementing concepts from Week {w_idx}."

        weeks.append({
            "week_number": w_idx,
            "title": f"Week {w_idx}: {theme} in {topic}",
            "estimated_hours": hours_per_week,
            "subtopics": subtopics,
            "learning_resources": resources,
            "practice_task": practice
        })

    return {
        "course": course,
        "topic": topic,
        "skill_level": skill_level,
        "duration_weeks": duration_weeks,
        "hours_per_week": hours_per_week,
        "language": language,
        "summary": f"A comprehensive {duration_weeks}-week {skill_level} learning roadmap for {topic} ({course}).",
        "weeks": weeks
    }

def calculate_roadmap_stats(roadmap_data: Dict[str, Any], completed_subtopics: List[str]) -> Dict[str, Any]:
    """Calculates completion percentages and remaining hours."""
    weeks = roadmap_data.get("weeks", [])
    total_subtopics = sum(len(w.get("subtopics", [])) for w in weeks)
    completed_count = len(completed_subtopics)
    total_hours = sum(w.get("estimated_hours", 0) for w in weeks)

    pct = round((completed_count / total_subtopics * 100) if total_subtopics > 0 else 0.0, 1)

    return {
        "total_weeks": len(weeks),
        "total_subtopics": total_subtopics,
        "completed_subtopics_count": completed_count,
        "completion_percentage": pct,
        "total_estimated_hours": total_hours
    }
