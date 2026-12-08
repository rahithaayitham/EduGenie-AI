"""
EduGenie AI - Application Configuration
Centralized configuration, constants, and settings for EduGenie AI.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# App Metadata
APP_NAME = "EduGenie AI"
APP_SUBTITLE = "Intelligent Academic Success Platform"
APP_VERSION = "1.0.0"
APP_TAGLINE = "Empowering Students with AI-Driven Personalized Learning"

# Directories
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = BASE_DIR / "uploads"
EXPORTS_DIR = BASE_DIR / "exports"
ASSETS_DIR = BASE_DIR / "assets"

DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

# Database
DB_PATH = os.getenv("DB_PATH", str(DATA_DIR / "edugenie.db"))

# Gemini API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
# Use the stable current flash model for optimal speed, quality, and low token usage
GEMINI_MODEL = "gemini-3.6-flash"

# Courses & Topics Catalog
COURSE_CATALOG = {
    "Artificial Intelligence & Machine Learning": [
        "Introduction to AI & Machine Learning",
        "Supervised Learning (Regression & Classification)",
        "Unsupervised Learning (Clustering & Dimensionality Reduction)",
        "Neural Networks & Deep Learning",
        "Natural Language Processing (NLP)",
        "Computer Vision",
        "Reinforcement Learning",
        "Model Evaluation & Hyperparameter Tuning"
    ],
    "Data Science & Analytics": [
        "Python for Data Science (NumPy, Pandas)",
        "Exploratory Data Analysis & Visualization",
        "Statistical Inference & Hypothesis Testing",
        "SQL & Relational Databases",
        "Big Data Processing & ETL Pipelines",
        "Feature Engineering & Selection",
        "Time Series Analysis & Forecasting"
    ],
    "Computer Science Core": [
        "Data Structures & Algorithms",
        "Object-Oriented Programming (OOP)",
        "Database Management Systems (DBMS)",
        "Operating Systems & Process Management",
        "Computer Networks & Protocols",
        "Software Engineering & Design Patterns",
        "Web Technologies & RESTful APIs"
    ],
    "Mathematics for Computing": [
        "Linear Algebra & Matrix Operations",
        "Calculus & Gradient Descent",
        "Probability & Random Variables",
        "Discrete Mathematics & Graph Theory",
        "Optimization Methods"
    ],
    "Cybersecurity & Cloud Computing": [
        "Network Security Fundamentals",
        "Cryptography & Encryption Standards",
        "Cloud Architecture (AWS / GCP / Azure)",
        "Ethical Hacking & Vulnerability Assessment",
        "DevSecOps & Secure Coding"
    ]
}

# Skill Levels
SKILL_LEVELS = ["Beginner", "Intermediate", "Advanced"]

# Supported Languages
SUPPORTED_LANGUAGES = [
    "English",
    "Spanish",
    "French",
    "German",
    "Hindi",
    "Mandarin",
    "Arabic",
    "Bengali",
    "Portuguese"
]

# Summary Modes
SUMMARY_MODES = [
    "Short Notes",
    "Exam Notes",
    "Detailed Summary",
    "Bullet Points"
]

# Quiz Difficulties
QUIZ_DIFFICULTIES = ["Easy", "Medium", "Hard"]

# Gamification Rules
XP_RULES = {
    "login_daily": 10,
    "quiz_completed": 30,
    "quiz_high_score": 50,      # Score >= 80%
    "quiz_perfect_score": 100,  # Score == 100%
    "flashcard_review_deck": 20,
    "summary_created": 25,
    "roadmap_task_completed": 15,
    "ai_chatbot_query": 5,
    "ai_content_studied": 15
}

# Badges Catalog
BADGES = {
    "first_step": {
        "id": "first_step",
        "name": "First Step",
        "icon": "🌱",
        "description": "Registered and completed profile setup",
        "xp_required": 0
    },
    "learner": {
        "id": "learner",
        "name": "Learner",
        "icon": "📘",
        "description": "Generated first learning roadmap and completed 3 tasks",
        "xp_required": 50
    },
    "dedicated": {
        "id": "dedicated",
        "name": "Dedicated",
        "icon": "🔥",
        "description": "Maintained a 3-day continuous learning streak",
        "xp_required": 150
    },
    "scholar": {
        "id": "scholar",
        "name": "Scholar",
        "icon": "🎓",
        "description": "Accumulated over 300 XP and reviewed 5 flashcard decks",
        "xp_required": 300
    },
    "quiz_master": {
        "id": "quiz_master",
        "name": "Quiz Master",
        "icon": "🏆",
        "description": "Scored 90%+ on 3 or more academic quizzes",
        "xp_required": 500
    },
    "roadmap_champion": {
        "id": "roadmap_champion",
        "name": "Roadmap Champion",
        "icon": "👑",
        "description": "Completed 100% of a multi-week course roadmap",
        "xp_required": 750
    }
}

# Level Progression (XP thresholds)
LEVEL_THRESHOLDS = [
    (1, 0, "Novice Scholar"),
    (2, 100, "Apprentice"),
    (3, 250, "Practitioner"),
    (4, 500, "Master Student"),
    (5, 1000, "Academic Sage"),
    (6, 2000, "Grandmaster")
]
