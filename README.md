# 🧞 EduGenie AI – Intelligent Academic Success Platform

![EduGenie AI Banner](assets/logo.png)

> **Empowering Students with AI-Driven Personalized Learning**  
> *Diploma in AI & ML Capstone Project*

---

## 📖 1. Project Overview

**EduGenie AI** is a full-featured, production-ready personalized academic learning platform built with Python, Streamlit, SQLite, and Google Gemini models. 

EduGenie AI transforms academic syllabi and course materials into structured, adaptive learning roadmaps, interactive study plans, active recall flashcards, AI-evaluated self-assessment quizzes, and multi-format lecture note summaries.

---

## ✨ 2. Key Features

### 🔐 Multi-Tenant Authentication & Student Profiles
- **Salted Password Hashing:** Cryptographic PBKDF2-HMAC-SHA256 with unique per-user salts.
- **Strict Data Isolation:** Every query enforces `user_id` ownership across all tables.
- **Profile Customization:** Academic skill levels (*Beginner*, *Intermediate*, *Advanced*), preferred language, and avatar settings.

### 🗺️ Personalized Learning Roadmaps & Study Planner
- **Custom Curriculums:** Multi-week structured roadmap with subtopics, estimated study hours, curated resources, and practice milestones.
- **Dynamic Timetable:** Schedule daily study sessions mapped to upcoming exam dates with interactive completion checkboxes.

### 🤖 24/7 AI Academic Study Chatbot
- **Conversational Tutor:** Context-aware Q&A maintaining student chat history in SQLite.
- **Concise & Detailed Modes:** Switch between high-yield intuitive summaries and rigorous mathematical/code breakdowns.

### 📄 Multi-Format AI Notes Summarizer
- **Document Extractors:** Seamlessly extracts text from **PDF**, **DOCX**, **PPTX**, and **TXT** files.
- **4 Summary Modes:** *Short Notes*, *Exam Notes*, *Detailed Summary*, and *Bullet Points*.
- **Preservation:** Accurately retains formulas, scientific terminology, and key definitions.

### 🗂️ Active Recall Flashcard Generator
- **Interactive 3D Study Deck:** Flip flashcards, reveal explanations, and rate mastery (*Learning*, *Reviewing*, *Mastered*).
- **Deck Management:** Filter cards by subject or export decks for offline review.

### ✍️ AI-Generated Quizzes & Immediate Feedback
- **Adaptive MCQs:** 4-option questions generated across *Easy*, *Medium*, and *Hard* difficulties.
- **Instant Analytics:** Color-coded question-by-question explanations, score percentages, and time tracking.

### 🏆 Gamification & Progress Analytics
- **XP Progression & Levels:** Earn experience points by completing study tasks, taking quizzes, and reviewing flashcards.
- **6 Achievement Badges:** *First Step*, *Learner*, *Dedicated*, *Scholar*, *Quiz Master*, and *Roadmap Champion*.
- **Learning Streak:** Consecutive daily learning streak counter.
- **Plotly Visualizations:** Donut syllabus charts, quiz performance trends, and learning engagement breakdown.

---

## 🛠️ 3. Technology Stack

| Category | Technologies |
|---|---|
| **Frontend UI** | Streamlit, HTML5, Custom Glassmorphic CSS Design System |
| **Backend & Logic** | Python 3.10+ |
| **Database** | SQLite (WAL Mode, Thread-Safe, Foreign Key Constraints) |
| **Generative AI** | Google GenAI Python SDK (`google-genai`), Gemini 2.5 Flash |
| **Document Processing** | `pypdf`, `python-docx`, `python-pptx` |
| **Data Analytics & ML** | `pandas`, `numpy`, `scikit-learn` |
| **Visualization** | `plotly` |
| **Testing** | `pytest` |

---

## 📁 4. Project Structure

```
EduGenie-AI/
├── app.py                      # Main landing page & navigation router
├── requirements.txt            # Application dependencies
├── .env.example                # Template environment variables
├── .env                        # Local configuration & GEMINI_API_KEY
├── .gitignore                  # Git ignore rules
├── README.md                   # Complete documentation
│
├── assets/
│   ├── logo.png                # Platform brand logo
│   └── styles.css              # Custom CSS design system
│
├── config/
│   ├── __init__.py
│   ├── config.py               # Configuration constants, courses catalog, XP rules
│   ├── prompts.py              # Centralized prompt templates for Gemini AI
│   └── ui.py                   # UI styling and layout helpers
│
├── database/
│   ├── __init__.py
│   ├── database.py             # SQLite query layer with user isolation
│   ├── init_db.py              # Table creation & schema migrations
│   └── models.py               # Entity data classes
│
├── authentication/
│   ├── __init__.py
│   ├── auth.py                 # Streamlit session state manager & login gate
│   ├── login.py                # Login controller & verification
│   ├── register.py             # User registration & input validation
│   └── password.py             # Cryptographic PBKDF2-HMAC-SHA256 hashing
│
├── ai/
│   ├── __init__.py
│   ├── gemini_service.py       # Centralized Gemini Client (Google GenAI SDK)
│   ├── chatbot.py              # Academic chat reasoning & memory
│   ├── summarizer.py           # Multi-mode document summarization
│   ├── flashcards.py           # Flashcard generator & JSON parser
│   ├── roadmap.py              # Curriculum generator
│   ├── quiz.py                 # 4-option MCQ generator
│   └── recommendations.py      # Personalized academic recommender
│
├── learning/
│   ├── __init__.py
│   ├── roadmap.py              # Roadmap business logic & fallback engine
│   ├── study_planner.py        # Dynamic calendar scheduler
│   ├── content.py              # Educational lesson creator
│   └── resources.py            # Curated academic resource finder
│
├── quiz/
│   ├── __init__.py
│   ├── quiz_manager.py         # Quiz session coordinator
│   ├── evaluator.py            # Answer evaluation & feedback generator
│   └── scoring.py              # XP rules & score calculation
│
├── notes/
│   ├── __init__.py
│   ├── readers.py              # Unified document reader factory
│   ├── pdf_reader.py           # PDF extractor (pypdf)
│   ├── docx_reader.py          # Word extractor (python-docx)
│   └── pptx_reader.py          # PowerPoint extractor (python-pptx)
│
├── flashcards/
│   ├── __init__.py
│   ├── generator.py            # Flashcard deck creator
│   └── manager.py              # Deck reviewer & mastery tracker
│
├── dashboard/
│   ├── __init__.py
│   ├── analytics.py            # Metric calculations & averages
│   ├── charts.py               # Plotly interactive graphs
│   └── gamification.py         # XP & badge UI components
│
├── pages/
│   ├── 1_Login_Register.py     # Auth portal (Login / Register)
│   ├── 2_Dashboard.py          # Student control center & metrics
│   ├── 3_Profile.py            # Profile & password management
│   ├── 4_Course_Selection.py   # Catalog browser & topic selector
│   ├── 5_Learning_Roadmap.py   # Interactive roadmap visualizer
│   ├── 6_Study_Planner.py      # Dynamic timetable & checklist
│   ├── 7_AI_Content.py         # In-depth educational lessons
│   ├── 8_Quiz.py               # Interactive quiz portal
│   ├── 9_Progress.py           # Detailed analytics & recommendations
│   ├── 10_Gamification.py      # Badges showcase & XP leaderboard
│   ├── 11_AI_Chatbot.py        # Academic tutor chatbot
│   ├── 12_Notes_Summarizer.py  # PDF/DOCX/PPTX/TXT summarizer
│   ├── 13_Flashcard_Generator.py # Active recall study cards
│   └── 14_Settings.py          # Theme, language & API configuration
│
├── uploads/                    # Temporary uploaded notes
├── exports/                    # Exported study materials
├── data/                       # SQLite database directory
└── tests/                      # Automated test suite
```

---

## 🚀 5. Installation & Setup

### Step 1: Clone or Navigate to the Project
```bash
cd EduGenie-AI
```

### Step 2: Set Up a Python Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Gemini API Key
Create a `.env` file in the root directory (or copy from `.env.example`):
```env
GEMINI_API_KEY=your_gemini_api_key_here
APP_ENV=development
DB_PATH=data/edugenie.db
```
*(You can also configure your Gemini API Key directly inside the app on the **Settings** page!)*

---

## 🏃 6. Running the Application

Launch the Streamlit web server:
```bash
streamlit run app.py
```

Open your browser and navigate to:
```
http://localhost:8501
```

---

## 🧪 7. Running Automated Tests

Run the full test suite with `pytest`:
```bash
pytest tests/ -v
```

Test Coverage Includes:
- `test_auth.py`: Password hashing, validation, registration, login.
- `test_database.py`: CRUD operations, user isolation checks.
- `test_gemini_service.py`: Centralized service, JSON cleaning/repair, error handling.
- `test_roadmap.py`: Roadmap schema, stats calculation, study planner.
- `test_notes.py`: TXT, DOCX, PPTX extractors & summary persistence.
- `test_quiz.py`: MCQ validation, answer evaluation, scoring, XP updates.
- `test_gamification.py`: XP award triggers, badge unlock logic, streaks.

---

## 🔒 8. Security & Data Privacy
- **No Plaintext Passwords:** Passwords are salted and hashed using PBKDF2-HMAC-SHA256.
- **Strict User Isolation:** All database tables enforce `user_id` foreign keys and query boundaries.
- **Token-Efficient AI Usage:** Prompts are centralized, token-optimized, and deduplicated via in-memory caching.
- **Offline Resilience:** If API quota is reached or no internet connection is available, EduGenie's intelligent fallback engines seamlessly supply structured curriculums, questions, and notes without crashing.


## Large Notes / Document Support
- Streamlit upload and WebSocket limits are increased from the default 200 MB to 1 GB.
- Notes summarization no longer truncates the document to 15,000 characters.
- Large extracted documents are split into bounded sections, summarized, and hierarchically merged.
- For very large files, processing time and Gemini API usage increase with document size.

## Scanned PDF / OCR support
EduGenie detects PDFs with little or no selectable text and attempts OCR automatically.
Python OCR packages are included in `requirements.txt`. On Windows, install **Tesseract OCR** separately and ensure `tesseract.exe` is in PATH. Then restart the terminal and EduGenie. This is required for scanned textbooks, photographed notes, and image-only PDF pages.
