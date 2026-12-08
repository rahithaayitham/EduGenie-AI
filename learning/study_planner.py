"""
EduGenie AI - Study Planner Generator & Task Scheduler
Generates practical daily study timetables distributed across preferred days and deadlines.
"""

from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional
from database.database import add_study_task, get_study_plans, update_study_task_status, delete_study_task

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def generate_study_schedule(user_id: int, topic: str, hours_per_week: int,
                            selected_days: List[str], exam_date: Optional[date] = None,
                            start_date: Optional[date] = None) -> List[int]:
    """
    Generates a realistic daily study timetable mapped to specific calendar dates.
    Saves created tasks into the SQLite database.
    """
    if not start_date:
        start_date = date.today()

    if not selected_days:
        selected_days = ["Monday", "Wednesday", "Friday"]

    if exam_date and exam_date > start_date:
        total_days_span = (exam_date - start_date).days
        total_weeks = max(1, total_days_span // 7)
    else:
        total_weeks = 4
        total_days_span = total_weeks * 7

    mins_per_session = max(30, int((hours_per_week * 60) / max(1, len(selected_days))))

    task_templates = [
        ("Conceptual Reading", "Review fundamental theory, definitions, and lecture slides."),
        ("Active Practice & Exercises", "Solve 5-10 targeted problem sets and code/math examples."),
        ("Flashcard & Memory Drill", "Review flashcard decks to reinforce long-term memory."),
        ("Deep Dive & Summary Notes", "Synthesize lecture notes and create structured study summaries."),
        ("Self-Assessment & Mock Quiz", "Take an AI-generated practice quiz to evaluate weak areas."),
        ("Revision & Error Analysis", "Re-examine missed quiz questions and refine difficult formulas.")
    ]

    created_task_ids = []
    current_day = start_date
    task_idx = 0

    while current_day <= start_date + timedelta(days=total_days_span):
        day_name = DAY_NAMES[current_day.weekday()]
        if day_name in selected_days:
            template_title, template_desc = task_templates[task_idx % len(task_templates)]
            task_name = f"[{topic}] {template_title}: {template_desc}"

            task_id = add_study_task(
                user_id=user_id,
                topic=topic,
                date_str=current_day.strftime("%Y-%m-%d"),
                task=task_name,
                estimated_minutes=mins_per_session
            )
            created_task_ids.append(task_id)
            task_idx += 1

        current_day += timedelta(days=1)

    return created_task_ids
