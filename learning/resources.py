"""
EduGenie AI - Curated Educational Resources & Recommendations
"""

from typing import List, Dict, Any
from ai.recommendations import generate_personalized_recommendations

def get_recommended_resources(course: str, topic: str, skill_level: str,
                              quiz_average: float, completed_count: int) -> Dict[str, Any]:
    """Fetches tailored recommendations and open resources for the student."""
    return generate_personalized_recommendations(
        course=course,
        topic=topic,
        skill_level=skill_level,
        quiz_average=quiz_average,
        completed_count=completed_count
    )
