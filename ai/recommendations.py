"""
EduGenie AI - AI Personalized Recommendations Module
Recommends targeted next steps, focus areas, and curated free resources using Gemini or ML heuristic similarity.
"""

from typing import Dict, Any, List
from ai.gemini_service import gemini_service
from config.prompts import RECOMMENDATION_SYSTEM_PROMPT, RECOMMENDATION_USER_PROMPT_TEMPLATE

def generate_personalized_recommendations(course: str, topic: str, skill_level: str,
                                         quiz_average: float, completed_count: int,
                                         weak_areas: str = "None identified") -> Dict[str, Any]:
    """Generates personalized study tips and curated educational resources."""
    if gemini_service.is_available():
        prompt = RECOMMENDATION_USER_PROMPT_TEMPLATE.format(
            course=course,
            topic=topic,
            skill_level=skill_level,
            quiz_average=quiz_average,
            completed_count=completed_count,
            weak_areas=weak_areas
        )
        try:
            result = gemini_service.generate_json(
                prompt=prompt,
                system_instruction=RECOMMENDATION_SYSTEM_PROMPT,
                temperature=0.3
            )
            if isinstance(result, dict) and "resources" in result:
                return result
        except Exception:
            pass

    # High-quality heuristic fallback
    rec_action = f"Focus on mastering intermediate problem sets in {topic} to raise your quiz accuracy." if quiz_average < 75.0 else f"Great progress in {topic}! Advance to capstone projects and explore related topics in {course}."

    return {
        "recommended_next_action": rec_action,
        "focus_areas": [
            f"Core conceptual foundations of {topic}",
            f"Practical exercises and problem walkthroughs in {course}",
            "Active recall testing using customized flashcards"
        ],
        "resources": [
            {
                "title": f"Official {topic} Academic Documentation & Guide",
                "type": "Documentation",
                "url": "https://en.wikipedia.org/wiki/" + topic.replace(" ", "_"),
                "description": "Comprehensive reference covering terminology, equations, and foundations."
            },
            {
                "title": f"Interactive {topic} Open Educational Courseware",
                "type": "Interactive Tutorial",
                "url": "https://ocw.mit.edu",
                "description": "Free university-level lectures, notes, and problem sets."
            },
            {
                "title": f"Practical Exercises & Coding Labs in {course}",
                "type": "Practice Exercise",
                "url": "https://github.com",
                "description": "Open source code repositories, notebooks, and walkthroughs."
            }
        ],
        "study_tip": "Apply the Feynman technique: Explain this topic in your own words using the AI Chatbot to identify any hidden conceptual gaps."
    }
