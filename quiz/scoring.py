"""
EduGenie AI - Quiz Scoring Utilities
"""

def calculate_xp_earned(score: int, total: int, percentage: float) -> int:
    """Calculates total XP awarded for a quiz."""
    base_xp = 30
    if percentage >= 80.0:
        base_xp += 50
    if percentage == 100.0:
        base_xp += 100
    return base_xp
